"""Build the study site into src/site.

  python3 src/build.py                 every page
  python3 src/build.py --group a_a     one priority group (sheet letter _ group letter)
  python3 src/build.py --only 1,206    single lessons (loads every scene file)
  --out DIR                            write somewhere other than src/site
"""
import ast, argparse, copy, html, importlib, json, pathlib, re, sys, random
from collections import deque
from lessons import LESSONS
from study_examples import apply_examples
from study_flow import apply_study_flow, STUDY_GUIDANCE
from study_notes import DRY, PUZZLE, STUDY_SETS, WHY, add_dry_runs, study_set
from study_practice import apply_study_practice
import scene as scene_engine
cli=argparse.ArgumentParser();cli.add_argument('--group');cli.add_argument('--only');cli.add_argument('--out')
cli=cli.parse_args()
apply_examples(LESSONS)
for file in sorted((pathlib.Path(__file__).parent/'scenes').glob('?_?.py')):
    if not cli.group or file.stem==cli.group:importlib.import_module('scenes.'+file.stem)
apply_examples(LESSONS,scene_engine.EXAMPLES)
add_dry_runs(LESSONS)
from explain import walkthrough
from group_a_review import AUXILIARY_SPACE, RESULT_NOTES, REVIEWED_GROUPS, breakdown_for, group_of
from structures import *
ROOT=pathlib.Path(__file__).parent
roadmap=json.loads((ROOT/'roadmap.json').read_text())
css=(ROOT/'page.css').read_text()
base_js=(ROOT/'base.js').read_text();stage_js=base_js+(ROOT/'stage.js').read_text()
OUT=pathlib.Path(cli.out) if cli.out else ROOT/'site'
OUT.mkdir(exist_ok=True,parents=True)
# Keep one canonical favicon at the repository root; copy it into build output.
if OUT.resolve() != ROOT.parent.resolve():
    (OUT/'favicon.svg').write_bytes((ROOT.parent/'favicon.svg').read_bytes())
def e(v): return html.escape(str(v))
def dump(v): return json.dumps(v,ensure_ascii=False)
def steady(v):
    # Highlights built from sets of nodes come out in any order; sort them so rebuilding gives the same file.
    if isinstance(v,dict):return {k:dict(sorted(x.items(),key=lambda q:str(q[0]))) if k in ('mark','sub') and isinstance(x,dict) else steady(x) for k,x in v.items()}
    return [steady(x) for x in v] if isinstance(v,(list,tuple)) else v
def run(code,args,id):
    ns={"ListNode":ListNode,"Node":GraphNode if id==133 else Node,"TreeNode":TreeNode};compiled=compile(code,'lesson.py','exec');exec(compiled,ns)
    f=next(value for key,value in ns.items() if callable(value) and key not in ("ListNode","Node","TreeNode"))
    inputs=prepare(id,copy.deepcopy(args)) if id in LINK_IDS else prepare_tree(id,copy.deepcopy(args)) if id in TREE_IDS or id in TREE_RETURN_IDS else prepare_graph(copy.deepcopy(args)) if id==133 else copy.deepcopy(args); original_count=len(ListNode.registry) if id in LINK_IDS else len(GraphNode.registry) if id==133 else 0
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
    random.seed(0)
    return normalize(f(**inputs))
def filename(row):return f"{row['sheet'][0].lower()}-{row['serial']:02d}-{row['id']}.html"
def shell(title,body,script='',css=css,js=base_js,favicon_href='favicon.svg'):
    icon = f'<link rel="icon" type="image/svg+xml" href="{e(favicon_href)}">'
    return f'<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · DSA Study</title>{icon}<style>{css}</style></head><body><main>{body}</main><script>{js}\n{script}</script></body></html>'
def header(eyebrow,title,sub):return f'<header><div class="eyebrow">{e(eyebrow)}</div><h1>{e(title)}</h1><p class="muted">{e(sub)}</p><button class="theme" id="theme" aria-label="Switch to light theme">☀</button></header>'
def pycode(code):return '<pre><code>'+e(code)+'</code></pre>'
def check_cards(id,kind,code,frames):
    """Refuse to build a page whose value cards are not variables of the code shown on it."""
    tree=ast.parse(code);known={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.arg for n in ast.walk(tree) if isinstance(n,ast.arg)}
    shown=[{card[0] for card in frame.get('facts',[])} for frame in frames[1:-1]]
    unknown=set().union(*shown,{card[0] for card in frames[0].get('facts',[])})-known
    assert not unknown,f'{id} {kind}: value cards that are not variables in the code: {sorted(unknown)}'
    assert any(shown),f'{id} {kind}: no value card in any step'
    # An arrow must use the name in the code. These words would leave a beginner guessing which variable is meant.
    vague={'now','start','end','L','R','curr','prev','first','second'}-known
    arrows={str(p[0]).split()[0] for frame in frames[1:-1] for panel in frame['view'] if panel['t']!='grid' for p in panel.get('ptr',[])+panel.get('nptr',[])}
    assert not arrows&vague,f'{id} {kind}: arrows must use names from the code, not {sorted(arrows&vague)}'
    for i,frame in enumerate(frames):
        names=[card[0] for card in frame.get('facts',[])]
        assert len(names)==len(set(names)),f'{id} {kind} step {i}: the same value card twice: {names}'
def lesson_page(row,lesson):
    id=row['id'];data={}
    for kind in ('brute','fast'):
        for args,expected in [(lesson['args'],lesson['expected'])]+lesson['tests']:
            result=run(lesson[kind],args,id)
            assert result==expected,(id,kind,args,result,expected)
        data[kind]=steady(scene_engine.frames(id,kind,lesson[kind],lesson['args'],lesson['expected']))
        frames=data[kind]['frames'];live=[frame.pop('live',[]) for frame in frames];reviewed=group_of(row) in REVIEWED_GROUPS
        if reviewed or id in AUXILIARY_SPACE and not any(frame.get('facts') for frame in frames[:-1]):
            # A reviewed scene may still show an input worth keeping in view, or name a variable to always show or reword.
            # A leading "=" shows a variable the engine cannot see yet; the value "hidden" leaves one out, such as a constant lookup table.
            named=[{card[0].lstrip('='):card for card in frame.get('facts',[])} if reviewed else {} for frame in frames]
            shown={card[0] for cards in live for card in cards}
            inputs=[[[name,*card[1:]] for name,card in cards.items() if card[1]!='hidden' and (name in lesson['args'] or name=='answer' and 'answer' not in shown or card[0][0]=='=')] for cards in named]
            live=[[card for card in values if cards.get(card[0],card)[1]!='hidden' and cards.get(card[0],card)[0][0]!='='] for values,cards in zip(live,named)]
            live=[[cards.get(card[0],card) for card in values] for values,cards in zip(live,named)]
            live=scene_engine.value_cards(live,5-max(map(len,inputs)),{name for cards in named for name,card in cards.items() if card[1]!='hidden'})
            for frame,kept,values in zip(frames[:-1],inputs,live): frame['facts']=kept+values
        if reviewed: frames[-1]['facts']=[card for card in frames[-1]['facts'] if card[0]=='Answer']
        check_cards(id,kind,lesson[kind],frames)
    lessons=[r for r in roadmap if r['id'] in LESSONS];i=lessons.index(row)
    nav='<nav class="nav"><a href="../index.html">← Roadmap</a>'+ (f'<a href="{filename(lessons[i+1])}">Next: {e(lessons[i+1]["title"])} →</a>' if i+1<len(lessons) else '')+'</nav>'
    goal=header(f'{row["sheet"]} · {row["group"]} · Sr no. {row["serial"]} · LC #{id}',row['title'],row['difficulty']+' · '+row['type'])
    example='<div class="example"><b>Input</b><code>'+e(dump(lesson['args']))+'</code><b>Output</b><code>'+e(dump(lesson['expected']))+'</code></div>'
    if id in (26,27,443): example += "<p class=muted>The answer below shows two things: k, and the first k values of the changed array. The function itself returns only k.</p>"
    if id in RESULT_NOTES: example += f'<p class="muted">{e(RESULT_NOTES[id])}</p>'
    visual='''<section class="walk" id="walk"><div class="walk-top"><h2>Walkthrough</h2><div class="approaches" role="group" aria-label="Choose approach"><button id="brute" aria-pressed="true">'''+e(lesson.get('brute_name','Brute force'))+'''</button><button id="fast" aria-pressed="false">Optimized</button></div></div><div id="visual"></div><div id="story" aria-live="polite"></div><div class="dock"><button id="reset" title="Start again" aria-label="Reset">↺</button><button id="prev">← Previous</button><button id="next" class="primary">Next step →</button><input type="range" id="progress" min="0" max="1" value="0" aria-label="Jump to step"><small id="step"></small></div><details id="historyBox"><summary>Steps so far</summary><ol id="history"></ol></details><div id="measure" aria-hidden="true"></div></section>'''
    edges='<section><h2>Edge cases</h2><ul>'+''.join('<li>'+e(x)+'</li>' for x in lesson['edges'])+'</ul></section>'
    sections=''
    for kind,title,reason,complexity in [('brute',lesson.get('brute_name','Brute force'),'brute_reason','brute_complexity'),('fast','Optimized approach','fast_reason','fast_complexity')]:
        breakdown = breakdown_for(row, kind)
        sections+=f'<section><h2>{title}</h2><h3>Thought process</h3><p>{e(lesson[reason])}</p><h3>Python implementation</h3>{pycode(lesson[kind])}{walkthrough(lesson[kind], breakdown)}<h3>Complexity</h3><p>{e(lesson[complexity])}</p></section>'
    tests='<section><h2>Test cases</h2><p class="muted">Both approaches passed these checks, including the main example, during generation.</p><div class="table-wrap"><table><thead><tr><th>Input</th><th>Expected</th><th>Result</th></tr></thead><tbody>'+''.join(f'<tr><td><code>{e(dump(args))}</code></td><td><code>{e(dump(expected))}</code></td><td class="answer">Pass</td></tr>' for args,expected in [(lesson['args'],lesson['expected'])]+lesson['tests'])+'</tbody></table></div></section>'
    question,answer=lesson['quiz']
    quiz=f'<section><h2>Interview check</h2><p>{e(question)}</p><details><summary>Reveal answer</summary><p>{e(answer)}</p></details></section>'
    body=nav+goal+'<p>'+e(lesson['goal'])+'</p>'+example+f'<p><a href="{e(row["url"])}">Practice on LeetCode</a></p>'+visual+edges+sections+tests+quiz+nav
    page = shell(row['title'],body,'lesson('+dump(data).replace('</','<\\/')+');',css,stage_js,favicon_href='../favicon.svg')
    if study_set(row) in STUDY_SETS:
        assert id in WHY, f'{id}: write its WHY text in study_notes.py'
        page = apply_study_practice(apply_study_flow(page, WHY[id], DRY.get(id), RESULT_NOTES.get(id)), PUZZLE.get(id))
    return page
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
body+='<section><div class="grid"><div><div class="stat">'+str(len(LESSONS))+'/400</div><small>Lessons published</small></div><div><div class="stat">4</div><small>Roadmap sheets</small></div><div><div class="stat" id="studied">0</div><small>Marked studied on this device</small></div></div><p class="muted">Source: ProductBased-Roadmap · DSA tabs A–D</p>'+STUDY_GUIDANCE+'</section>'
body+='<section><h2>Questions</h2><div class="tabs" id="sheets"></div><div class="toolbar" id="groups"></div><input class="filter" type="search" id="filter" placeholder="Search problem, pattern or LeetCode number" aria-label="Search questions"><div class="toolbar"><p class="muted" id="count" aria-live="polite"></p><span class="spacer"></span><button id="clearFilters" type="button">Clear filters</button></div><ul class="list" id="questions"></ul></section><footer>Study progress is saved locally in this browser. Pending entries link to the original practice problem, not a finished lesson.</footer>'
home_js=r'''
const roadmap=DATA;
const sheets=[...new Set(roadmap.map(x=>x.sheet))],groups=["Group A","Group B","Group C","Group D","Group E"];
const words=text=>text.toLowerCase().match(/[a-z0-9]+/g)||[];
const searchWords=new Map(roadmap.map(row=>[row.id,words(`${row.title} ${row.type}`)]));
let sheet=null,group=null,studied={};
try{studied=JSON.parse(localStorage.getItem("dsa-study-v1")||"{}")}catch{}
function oneTypo(term,word){
 if(Math.abs(term.length-word.length)>1)return false;
 if(term.length>word.length)[term,word]=[word,term];
 let i=0;
 while(i<term.length&&term[i]===word[i])i++;
 if(term.length<word.length)return term.slice(i)===word.slice(i+1);
 return term.slice(i+1)===word.slice(i+1)||
   (term[i]===word[i+1]&&term[i+1]===word[i]&&term.slice(i+2)===word.slice(i+2));
}
function search(rows,query){
 const id=query.match(/^(?:(?:lc|leetcode)\s*#?\s*|#\s*)?(\d+)$/i);
 if(id){
  const number=Number(id[1]);
  if(roadmap.some(row=>row.id===number)||id[0]!==id[1])return rows.filter(row=>row.id===number);
  return rows.filter(row=>row.serial===number||String(row.id).includes(id[1]));
 }
 const terms=words(query);
 const direct=(term,word)=>term.length<3?word.startsWith(term):word.includes(term);
 const matches=(row,fuzzy)=>terms.every(term=>term===String(row.id)||searchWords.get(row.id).some(word=>
   direct(term,word)||(fuzzy&&/^[a-z]{4,}$/.test(term)&&oneTypo(term,word))));
 const exact=rows.filter(row=>matches(row,false));
 return exact.length?exact:rows.filter(row=>matches(row,true));
}
function update(){for(let [id,items,active,select] of [["sheets",sheets,sheet,x=>sheet=sheet===x?null:x],["groups",groups,group,x=>group=group===x?null:x]]){let box=$(id);box.replaceChildren();items.forEach(x=>{let b=document.createElement("button");b.textContent=x;b.setAttribute("aria-pressed",x===active);b.onclick=()=>{select(x);update()};box.append(b)})}
const q=$("filter").value.trim();
const filtered=roadmap.filter(x=>(!sheet||x.sheet===sheet)&&(!group||x.group===group));
const rows=q?search(filtered,q):filtered;
$("count").textContent=rows.length+" questions · "+rows.filter(x=>x.ready).length+" published";
$("clearFilters").disabled=!sheet&&!group&&!$("filter").value;
$("questions").innerHTML=rows.map(x=>'<li><span class="num">'+x.serial+'</span><div class="label"><a href="'+esc(x.ready?x.path:x.url)+'">'+esc(x.title)+'</a><small>LC #'+x.id+' · '+esc(x.type)+' · '+esc(x.difficulty)+'</small><small>'+esc(x.sheet)+' · '+esc(x.group)+'</small></div><span class="pill '+(x.ready?'done':'muted')+'">'+(x.ready?'Ready':'Pending')+'</span>'+(x.ready?'<input class="check" type="checkbox" aria-label="Mark '+esc(x.title)+' studied" data-id="'+x.id+'" '+(studied[x.id]?'checked':'')+'>':'')+'</li>').join("");
$("studied").textContent=Object.values(studied).filter(Boolean).length;
$("questions").querySelectorAll("input").forEach(c=>c.onchange=()=>{studied[c.dataset.id]=c.checked;try{localStorage.setItem("dsa-study-v1",JSON.stringify(studied))}catch{};update()})}
$("filter").oninput=update;$("clearFilters").onclick=()=>{sheet=null;group=null;$("filter").value="";update()};update();
'''.replace('DATA',dump(metadata))
(OUT/'index.html').write_text(shell('Roadmap',body,home_js))
(OUT/'.nojekyll').touch()
