"""Build the study site into src/site.

  python3 src/build.py                 every page
  python3 src/build.py --group a_a     one priority group (sheet letter _ group letter)
  python3 src/build.py --only 1,206    single lessons (loads every scene file)
  --out DIR                            write somewhere other than src/site
"""
import argparse, copy, html, importlib, json, pathlib, re, sys, random
from collections import deque
from lessons import LESSONS
from study_examples import apply_examples
import scene as scene_engine
cli=argparse.ArgumentParser();cli.add_argument('--group');cli.add_argument('--only');cli.add_argument('--out')
cli=cli.parse_args()
apply_examples(LESSONS)
for file in sorted((pathlib.Path(__file__).parent/'scenes').glob('?_?.py')):
    if not cli.group or file.stem==cli.group:importlib.import_module('scenes.'+file.stem)
apply_examples(LESSONS,scene_engine.EXAMPLES)
from explain import walkthrough
from events import event_frames
from structures import *
ROOT=pathlib.Path(__file__).parent
roadmap=json.loads((ROOT/'roadmap.json').read_text())
css=(ROOT/'style.css').read_text()
js=(ROOT/'visual.js').read_text()+'\n'+(ROOT/'teaching.js').read_text()
new_css=(ROOT/'page.css').read_text()
base_js=(ROOT/'base.js').read_text();stage_js=base_js+(ROOT/'stage.js').read_text()
OUT=pathlib.Path(cli.out) if cli.out else ROOT/'site'
OUT.mkdir(exist_ok=True,parents=True)
def e(v): return html.escape(str(v))
def dump(v): return json.dumps(v,ensure_ascii=False)
def clean(v):
    if isinstance(v,__import__('fractions').Fraction):return str(v)
    if isinstance(v,(ListNode,TreeNode,GraphNode)):return {"node":v.uid,"value":v.val}
    if isinstance(v,dict): return {str(k):clean(value) for k,value in v.items()}
    if isinstance(v,(list,tuple,deque)): return [clean(x) for x in v]
    if isinstance(v,set): return [clean(x) for x in sorted(v,key=repr)]
    if isinstance(v,float) and not __import__("math").isfinite(v):return "+∞" if v>0 else "−∞"
    if isinstance(v,(str,int,float,bool,type(None))):return v
    return None
def run(code,args,id,trace=False):
    ns={"ListNode":ListNode,"Node":GraphNode if id==133 else Node,"TreeNode":TreeNode};compiled=compile(code,'lesson.py','exec');exec(compiled,ns)
    f=next(value for key,value in ns.items() if callable(value) and key not in ("ListNode","Node","TreeNode"))
    inputs=prepare(id,copy.deepcopy(args)) if id in LINK_IDS else prepare_tree(id,copy.deepcopy(args)) if id in TREE_IDS or id in TREE_RETURN_IDS else prepare_graph(copy.deepcopy(args)) if id==133 else copy.deepcopy(args); original_count=len(ListNode.registry) if id in LINK_IDS else len(GraphNode.registry) if id==133 else 0; steps=[]; counted=set(); previous=None; root_frame=None
    def normalize(arg):
        if id in LIST_RETURN_IDS:return serialize_list(arg)
        if id==114:return serialize_tree(inputs["root"])
        if id in (116,117):
            out=[];start=arg
            while start:
                node=start;next_start=None;seen=set()
                while node:
                    assert node not in seen;seen.add(node);out.append(node.val)
                    next_start=next_start or node.left or node.right;node=node.next
                out.append("#");start=next_start
            return out
        if id in TREE_RETURN_IDS:return serialize_tree(arg)
        if id==733:return arg
        if id in (236,235):return arg.val if arg else None
        if id==133:return serialize_graph(arg,original_count)
        if id==138:return serialize_random(arg,original_count)
        if id==142:return ListNode.registry.index(arg) if arg else -1
        if id==876:return serialize_list(arg)
        if id==237:return serialize_list(ListNode.registry[0])
        if id==37:return inputs["board"]
        if id==160:
            if arg is None:return None
            def identities(head):
                seen=set()
                while head and head not in seen:seen.add(head);head=head.next
                return seen
            assert arg in identities(inputs["headA"]) & identities(inputs["headB"])
            return arg.val
        if id in (26,27,443):return [arg,inputs["chars" if id==443 else "nums"][:arg]]
        if id in (48,73,283,88,189,344,75):return inputs[{48:"matrix",73:"matrix",283:"nums",88:"nums1",189:"nums",344:"s",75:"nums"}[id]]
        if id==78:return sorted(arg)
        return arg
    def tracer(frame,event,arg):
        nonlocal previous,root_frame
        if frame.f_code.co_filename!='lesson.py':return None
        if frame.f_code.co_name in ('<genexpr>','<listcomp>','<dictcomp>','<setcomp>'):return None
        if root_frame is None:root_frame=frame
        if event in ('line','return'):
            state=clean({k:v for k,v in frame.f_locals.items() if k!='random'})
            line=frame.f_lineno; statement=code.splitlines()[line-1].strip()
            if id==42 and previous and previous['statement'].startswith('total_water +='):
                p=previous['state']
                # In two-pointer mode the branch can be inferred from the following pointer increment.
                next_stmt=statement
                idx=p.get('index') if 'index' in p else p.get('left' if next_stmt.startswith('left +=') else 'right')
                if idx is not None: counted.add(idx)
            step={'line':line,'state':state}
            if id==42:step['counted']=sorted(counted)
            if id in LINK_IDS:step['graph']=graph()
            if id in TREE_IDS or id in TREE_RETURN_IDS:step['tree']=tree_graph()
            if id==133:step['network']=graph_nodes()
            if frame is not root_frame:
                call_path=[];walker=frame
                while walker and walker.f_code.co_filename=='lesson.py':
                    if walker is not root_frame:
                        details={k:v for k,v in walker.f_locals.items() if k in ('path','start','index','opened','closed','remaining','target','node','current','row','col')}
                        call_path.append({'name':walker.f_code.co_name,'values':clean(details)})
                    walker=walker.f_back
                step['call_path']=list(reversed(call_path))
            if event=='return':
                step['line']=None
                if frame is root_frame:step.update(done=True,result=clean(normalize(arg)))
            elif re.match(r'^(if|elif|while) ',statement):
                cond=statement.split(' # ')[0].rstrip(':').split(' ',1)[1]
                try:
                    import ast
                    parsed=ast.parse(cond,mode='eval')
                    if not any(isinstance(x,ast.Call) and not (isinstance(x.func,ast.Name) and x.func.id in ('len','min','max','abs','sum','all','any')) for x in ast.walk(parsed)):
                        step['condition']=bool(eval(cond,frame.f_globals,frame.f_locals))
                except Exception: pass
            if not steps or steps[-1]!=step:steps.append(step)
            previous={'statement':statement,'state':state}
        return tracer
    random.seed(0)
    if trace:sys.settrace(tracer)
    try: result=f(**inputs)
    finally:sys.settrace(None)
    result=normalize(result)
    return result,steps
def filename(row):return f"{row['sheet'][0].lower()}-{row['serial']:02d}-{row['id']}.html"
def shell(title,body,script='',css=new_css,js=base_js):
    return f'<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · DSA Study</title><style>{css}</style></head><body><main>{body}</main><script>{js}\n{script}</script></body></html>'
def header(eyebrow,title,sub):return f'<header><div class="eyebrow">{e(eyebrow)}</div><h1>{e(title)}</h1><p class="muted">{e(sub)}</p><button class="theme" id="theme" aria-label="Switch to light theme">☀</button></header>'
def pycode(code):return '<pre><code>'+e(code)+'</code></pre>'
def lesson_page(row,lesson):
    id=row['id']; data={'meta':row,'args':lesson['args']}
    staged=(id,'brute') in scene_engine.SCENES and (id,'fast') in scene_engine.SCENES
    if staged:data={}
    for kind in ('brute','fast'):
        for args,expected in [(lesson['args'],lesson['expected'])]+lesson['tests']:
            result,_=run(lesson[kind],args,id)
            assert result==expected,(id,kind,args,result,expected)
        if staged:
            data[kind]=scene_engine.frames(id,kind,lesson[kind],lesson['args'],lesson['expected']);continue
        result,steps=run(lesson[kind],lesson['args'],id,True)
        assert steps[-1]['result']==clean(lesson['expected'])
        data[kind]={'events':event_frames(id,kind,lesson[kind],steps,lesson['args'],lesson)}
    lessons=[r for r in roadmap if r['id'] in LESSONS];i=lessons.index(row)
    nav='<nav class="nav"><a href="../index.html">← Roadmap</a>'+ (f'<a href="{filename(lessons[i+1])}">Next: {e(lessons[i+1]["title"])} →</a>' if i+1<len(lessons) else '')+'</nav>'
    goal=header(f'{row["sheet"]} · {row["group"]} · Sr no. {row["serial"]} · LC #{id}',row['title'],row['difficulty']+' · '+row['type'])
    br='' if staged else '<br>'
    example='<div class="example"><b>Input</b>'+br+'<code>'+e(dump(lesson['args']))+'</code>'+br+'<b>'+('Output' if staged else 'Expected output')+'</b>'+br+'<code>'+e(dump(lesson['expected']))+'</code></div>'
    if id in (26,27,443): example += "<p class=muted>Tests display [returned k, mutated array[:k]]. The function itself returns k.</p>"
    visual=f'''<section class="walkthrough"><h2>Interactive algorithm walkthrough</h2><div class="approaches" role="group" aria-label="Choose approach"><button id="brute" aria-pressed="true">Brute force</button><button id="fast" aria-pressed="false">Optimized</button></div><div class="walk-dock"><div class="stage-header"><h3 id="stageTitle">Algorithm visualization</h3><span id="iteration" class="stage-badge"></span></div><div class="walk-nav"><div class="walk-controls"><button id="reset" title="Restart walkthrough" aria-label="Reset">↺</button><button id="prev">← Previous</button><button id="next" class="primary">Next →</button></div><div class="walk-seek"><div class="step-meta"><small id="step" aria-live="polite"></small><small id="percent"></small></div><input type="range" id="progress" min="0" max="1" value="0" aria-label="Jump to algorithm step"></div></div></div><div class="focus-stage"><div id="visual" class="visual-stage" tabindex="0" aria-label="Current algorithm diagram"></div><div class="state" id="state"></div><div class="operation" id="operation" aria-live="polite"></div><p class="muted" id="change" hidden></p></div><details class="support-details" id="supportDetails" hidden><summary>Supporting structures</summary><div id="supporting" class="visual-stage"></div></details><details class="history"><summary>Execution history</summary><div id="history"></div></details><details class="work-details"><summary>Inspect working state</summary><div id="working"></div></details></section>'''
    if staged:visual='''<section class="walk" id="walk"><div class="walk-top"><h2>Walkthrough</h2><div class="approaches" role="group" aria-label="Choose approach"><button id="brute" aria-pressed="true">Brute force</button><button id="fast" aria-pressed="false">Optimized</button></div></div><div id="visual"></div><div id="story" aria-live="polite"></div><div class="dock"><button id="reset" title="Start again" aria-label="Reset">↺</button><button id="prev">← Previous</button><button id="next" class="primary">Next step →</button><input type="range" id="progress" min="0" max="1" value="0" aria-label="Jump to step"><small id="step"></small></div><details id="historyBox"><summary>Steps so far</summary><ol id="history"></ol></details><div id="measure" aria-hidden="true"></div></section>'''
    edges='<section><h2>Edge cases</h2><ul>'+''.join('<li>'+e(x)+'</li>' for x in lesson['edges'])+'</ul></section>'
    sections=''
    for kind,title,reason,complexity in [('brute','Brute force','brute_reason','brute_complexity'),('fast','Optimized approach','fast_reason','fast_complexity')]:
        sections+=f'<section><h2>{title}</h2><h3>Thought process</h3><p>{e(lesson[reason])}</p><h3>Python implementation</h3>{pycode(lesson[kind])}{walkthrough(lesson[kind])}<h3>Complexity</h3><p>{e(lesson[complexity])}</p></section>'
    tests='<section><h2>Test cases</h2><p class="muted">Both approaches passed these checks, including the main example, during generation.</p><div class="table-wrap"><table><thead><tr><th>Input</th><th>Expected</th><th>Result</th></tr></thead><tbody>'+''.join(f'<tr><td><code>{e(dump(args))}</code></td><td><code>{e(dump(expected))}</code></td><td class="answer">Pass</td></tr>' for args,expected in [(lesson['args'],lesson['expected'])]+lesson['tests'])+'</tbody></table></div></section>'
    question,answer=lesson['quiz']
    quiz=f'<section><h2>Interview check</h2><p>{e(question)}</p><details><summary>Reveal answer</summary><p>{e(answer)}</p></details></section>'
    body=nav+goal+'<p>'+e(lesson['goal'])+'</p>'+example+f'<p><a href="{e(row["url"])}">Practice on LeetCode</a></p>'+visual+edges+sections+tests+quiz+nav
    return shell(row['title'],body,'lesson('+dump(data).replace('</','<\\/')+');',new_css,stage_js) if staged else shell(row['title'],body,'lesson('+dump(data).replace('</','<\\/')+');',css,js)
(OUT/'lessons').mkdir(exist_ok=True)
only={int(x) for x in cli.only.split(',')} if cli.only else None
built=0
for row in roadmap:
    if cli.group and f"{row['sheet'][0]}_{row['group'][-1]}".lower()!=cli.group:continue
    if only and row['id'] not in only:continue
    (OUT/'lessons'/filename(row)).write_text(lesson_page(row,LESSONS[row['id']]));built+=1
print(f"Generated {built} verified lessons, {len({i for i,_ in scene_engine.SCENES})} with authored scenes")
if cli.group or only:sys.exit()
# Homepage shows every row, preserving sheet/priority/serial ordering.
metadata=[dict(r,ready=r['id'] in LESSONS,path='lessons/'+filename(r)) for r in roadmap]
body=header('Python · Interview preparation','DSA Study','Study in roadmap order: sheet → priority group → original serial number.')
body+='<section><div class="grid"><div><div class="stat">'+str(len(LESSONS))+'/400</div><small>Lessons published</small></div><div><div class="stat">4</div><small>Roadmap sheets</small></div><div><div class="stat" id="studied">0</div><small>Marked studied on this device</small></div></div><p class="muted">Source: ProductBased-Roadmap · DSA tabs A–D</p></section>'
body+='<section><h2>Questions</h2><div class="tabs" id="sheets"></div><div class="toolbar" id="groups"></div><input class="filter" type="search" id="filter" placeholder="Search problem, pattern or LeetCode number" aria-label="Filter questions"><div class="toolbar"><p class="muted" id="count" aria-live="polite"></p><span class="spacer"></span><button id="clearFilters" type="button">Clear filters</button></div><ul class="list" id="questions"></ul></section><footer>Study progress is saved locally in this browser. Pending entries link to the original practice problem, not a finished lesson.</footer>'
home_js=r'''
const roadmap=DATA;
const sheets=[...new Set(roadmap.map(x=>x.sheet))],groups=["Group A","Group B","Group C","Group D","Group E"];
let sheet=null,group=null,studied={};
try{studied=JSON.parse(localStorage.getItem("dsa-study-v1")||"{}")}catch{}
function update(){for(let [id,items,active,select] of [["sheets",sheets,sheet,x=>sheet=sheet===x?null:x],["groups",groups,group,x=>group=group===x?null:x]]){let box=$(id);box.replaceChildren();items.forEach(x=>{let b=document.createElement("button");b.textContent=x;b.setAttribute("aria-pressed",x===active);b.onclick=()=>{select(x);update()};box.append(b)})}
let q=$("filter").value.trim().toLowerCase();let rows=roadmap.filter(x=>(!sheet||x.sheet===sheet)&&(!group||x.group===group)&&(!q||[x.title,x.id,x.type,x.serial].some(t=>String(t).toLowerCase().includes(q))));
$("count").textContent=rows.length+" questions · "+rows.filter(x=>x.ready).length+" published";
$("clearFilters").disabled=!sheet&&!group&&!$("filter").value;
$("questions").innerHTML=rows.map(x=>'<li><span class="num">'+x.serial+'</span><div class="label"><a href="'+esc(x.ready?x.path:x.url)+'">'+esc(x.title)+'</a><small>LC #'+x.id+' · '+esc(x.type)+' · '+esc(x.difficulty)+'</small><small>'+esc(x.sheet)+' · '+esc(x.group)+'</small></div><span class="pill '+(x.ready?'done':'muted')+'">'+(x.ready?'Ready':'Pending')+'</span>'+(x.ready?'<input class="check" type="checkbox" aria-label="Mark '+esc(x.title)+' studied" data-id="'+x.id+'" '+(studied[x.id]?'checked':'')+'>':'')+'</li>').join("");
$("studied").textContent=Object.values(studied).filter(Boolean).length;
$("questions").querySelectorAll("input").forEach(c=>c.onchange=()=>{studied[c.dataset.id]=c.checked;try{localStorage.setItem("dsa-study-v1",JSON.stringify(studied))}catch{};update()})}
$("filter").oninput=update;$("clearFilters").onclick=()=>{sheet=null;group=null;$("filter").value="";update()};update();
'''.replace('DATA',dump(metadata))
(OUT/'index.html').write_text(shell('Roadmap',body,home_js))
(OUT/'.nojekyll').touch()
