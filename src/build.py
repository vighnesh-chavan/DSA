import copy, html, json, pathlib, re, sys, random
from collections import deque
from lessons import LESSONS
from explain import logic, walkthrough
ROOT=pathlib.Path(__file__).parent
roadmap=json.loads((ROOT/'roadmap.json').read_text())
css=(ROOT/'style.css').read_text()
js=(ROOT/'visual.js').read_text()
OUT=ROOT/'site'
OUT.mkdir(exist_ok=True)
def e(v): return html.escape(str(v))
def dump(v): return json.dumps(v,ensure_ascii=False)
def clean(v):
    if isinstance(v,dict): return {str(k):clean(value) for k,value in v.items()}
    if isinstance(v,(list,tuple,deque)): return [clean(x) for x in v]
    if isinstance(v,set): return [clean(x) for x in sorted(v,key=repr)]
    if isinstance(v,(str,int,float,bool,type(None))):return v
    return None
def run(code,args,id,trace=False):
    ns={};compiled=compile(code,'lesson.py','exec');exec(compiled,ns)
    f=next(value for key,value in ns.items() if callable(value))
    inputs=copy.deepcopy(args); steps=[]; counted=set(); previous=None
    def tracer(frame,event,arg):
        nonlocal previous
        if frame.f_code!=f.__code__:return None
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
            if event=='return':
                step.update(done=True,result=clean([arg,inputs["chars" if id==443 else "nums"][:arg]] if id in (26,27,443) else inputs[{48:"matrix",73:"matrix",283:"nums",88:"nums1",189:"nums"}[id]] if id in (48,73,283,88,189) else arg),line=None)
            elif re.match(r'^(if|elif|while) ',statement):
                cond=statement.split(' # ')[0].rstrip(':').split(' ',1)[1]
                try: step['condition']=bool(eval(cond,frame.f_globals,frame.f_locals))
                except Exception: pass
            if not steps or steps[-1]!=step:steps.append(step)
            previous={'statement':statement,'state':state}
        return tracer
    random.seed(0)
    if trace:sys.settrace(tracer)
    try: result=f(**inputs)
    finally:sys.settrace(None)
    if id in (26,27,443):result=[result,inputs['chars' if id==443 else 'nums'][:result]]
    if id in (48,73,283,88,189):result=inputs[{48:'matrix',73:'matrix',283:'nums',88:'nums1',189:'nums'}[id]]
    return result,steps
def filename(row):return f"{row['sheet'][0].lower()}-{row['serial']:02d}-{row['id']}.html"
def shell(title,body,script=''):
    return f'<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · DSA Study</title><style>{css}</style></head><body><main>{body}</main><script>{js}\n{script}</script></body></html>'
def header(eyebrow,title,sub):return f'<header><div class="eyebrow">{e(eyebrow)}</div><h1>{e(title)}</h1><p class="muted">{e(sub)}</p><button class="theme" id="theme" aria-label="Switch to light theme">☀</button></header>'
def pycode(code):return '<pre><code>'+e(code)+'</code></pre>'
def lesson_page(row,lesson):
    id=row['id']; data={'meta':row,'args':lesson['args']}
    for kind in ('brute','fast'):
        for args,expected in [(lesson['args'],lesson['expected'])]+lesson['tests']:
            result,_=run(lesson[kind],args,id)
            assert result==expected,(id,kind,args,result,expected)
        result,steps=run(lesson[kind],lesson['args'],id,True)
        assert steps[-1]['result']==clean(lesson['expected'])
        data[kind]={'code':lesson[kind],'trace':steps,'logic':[logic(line) for line in lesson[kind].splitlines()]}
    lessons=[r for r in roadmap if r['id'] in LESSONS];i=lessons.index(row)
    nav='<nav class="nav"><a href="../index.html">← Roadmap</a>'+ (f'<a href="{filename(lessons[i+1])}">Next: {e(lessons[i+1]["title"])} →</a>' if i+1<len(lessons) else '')+'</nav>'
    goal=header(f'{row["sheet"]} · {row["group"]} · Sr no. {row["serial"]} · LC #{id}',row['title'],row['difficulty']+' · '+row['type'])
    example='<div class="example"><b>Input</b><br><code>'+e(dump(lesson['args']))+'</code><br><b>Expected output</b><br><code>'+e(dump(lesson['expected']))+'</code></div>'
    if id in (26,27,443): example += "<p class=muted>Tests display [returned k, mutated array[:k]]. The function itself returns k.</p>"
    special='<p class="muted">The blue areas represent the water that physically exists before any calculation. Dark blue indicates indices already processed.</p>' if id==42 else ''
    visual=f'''<section><h2>Interactive dry run</h2>{special}<div class="toolbar"><button id="brute" aria-pressed="true">Brute force</button><button id="fast" aria-pressed="false">Optimized</button></div><div id="visual"></div><div class="toolbar"><button id="prev">Previous</button><button id="next">Next</button><button id="reset">Reset</button><span class="spacer"></span><small id="step" aria-live="polite"></small></div><progress id="progress"></progress><div class="operation" id="operation" aria-live="polite"></div><p class="muted" id="change"></p><div class="state" id="state"></div><details><summary>Python line-by-line trace</summary><pre class="trace-code" id="traceCode"></pre></details><p class="muted">Follow the logic and data changes rather than Python syntax: the current operation runs next, with actual values before it runs. The full solution and separate code breakdown are below.</p></section>'''
    edges='<section><h2>Edge cases</h2><ul>'+''.join('<li>'+e(x)+'</li>' for x in lesson['edges'])+'</ul></section>'
    sections=''
    for kind,title,reason,complexity in [('brute','Brute force','brute_reason','brute_complexity'),('fast','Optimized approach','fast_reason','fast_complexity')]:
        sections+=f'<section><h2>{title}</h2><h3>Thought process</h3><p>{e(lesson[reason])}</p><h3>Python implementation</h3>{pycode(lesson[kind])}{walkthrough(lesson[kind])}<h3>Complexity</h3><p>{e(lesson[complexity])}</p></section>'
    tests='<section><h2>Test cases</h2><p class="muted">Both approaches passed these checks, including the main example, during generation.</p><div class="table-wrap"><table><thead><tr><th>Input</th><th>Expected</th><th>Result</th></tr></thead><tbody>'+''.join(f'<tr><td><code>{e(dump(args))}</code></td><td><code>{e(dump(expected))}</code></td><td class="answer">Pass</td></tr>' for args,expected in [(lesson['args'],lesson['expected'])]+lesson['tests'])+'</tbody></table></div></section>'
    question,answer=lesson['quiz']
    quiz=f'<section><h2>Interview check</h2><p>{e(question)}</p><details><summary>Reveal answer</summary><p>{e(answer)}</p></details></section>'
    body=nav+goal+'<p>'+e(lesson['goal'])+'</p>'+example+f'<p><a href="{e(row["url"])}">Practice on LeetCode</a></p>'+visual+edges+sections+tests+quiz+nav
    return shell(row['title'],body,'lesson('+dump(data).replace('</','<\\/')+');')
(OUT/'lessons').mkdir(exist_ok=True)
for row in roadmap:
    if row['id'] in LESSONS:(OUT/'lessons'/filename(row)).write_text(lesson_page(row,LESSONS[row['id']]))
print(f"Generated {len(LESSONS)} verified lessons")
# Homepage shows every row, preserving sheet/priority/serial ordering.
metadata=[dict(r,ready=r['id'] in LESSONS,path='lessons/'+filename(r)) for r in roadmap]
body=header('Python · Interview preparation','DSA Study','Study in roadmap order: sheet → priority group → original serial number.')
body+='<section><div class="grid"><div><div class="stat">'+str(len(LESSONS))+'/400</div><small>Lessons published</small></div><div><div class="stat">4</div><small>Roadmap sheets</small></div><div><div class="stat" id="studied">0</div><small>Marked studied on this device</small></div></div><p class="muted">Source: ProductBased-Roadmap · DSA tabs A–D</p></section>'
body+='<section><h2>Questions</h2><div class="tabs" id="sheets"></div><div class="toolbar" id="groups"></div><input class="filter" type="search" id="filter" placeholder="Search problem, pattern or LeetCode number" aria-label="Filter questions"><p class="muted" id="count"></p><ul class="list" id="questions"></ul></section><footer>Study progress is saved locally in this browser. Pending entries link to the original practice problem, not a finished lesson.</footer>'
home_js=r'''
const roadmap=DATA;
const sheets=[...new Set(roadmap.map(x=>x.sheet))],groups=["Group A","Group B","Group C","Group D","Group E"];
let sheet=sheets[0],group=groups[0],studied={};
try{studied=JSON.parse(localStorage.getItem("dsa-study-v1")||"{}")}catch{}
function update(){for(let [id,items,active,select] of [["sheets",sheets,sheet,x=>sheet=x],["groups",groups,group,x=>group=x]]){let box=$(id);box.replaceChildren();items.forEach(x=>{let b=document.createElement("button");b.textContent=x;b.setAttribute("aria-pressed",x===active);b.onclick=()=>{select(x);update()};box.append(b)})}
let q=$("filter").value.trim().toLowerCase();let rows=roadmap.filter(x=>x.sheet===sheet&&x.group===group&&(!q||[x.title,x.id,x.type,x.serial].some(t=>String(t).toLowerCase().includes(q))));
$("count").textContent=rows.length+" questions · "+rows.filter(x=>x.ready).length+" published";
$("questions").innerHTML=rows.map(x=>'<li><span class="num">'+x.serial+'</span><div class="label"><a href="'+esc(x.ready?x.path:x.url)+'">'+esc(x.title)+'</a><small>LC #'+x.id+' · '+esc(x.type)+' · '+esc(x.difficulty)+'</small></div><span class="pill '+(x.ready?'done':'muted')+'">'+(x.ready?'Ready':'Pending')+'</span>'+(x.ready?'<input class="check" type="checkbox" aria-label="Mark '+esc(x.title)+' studied" data-id="'+x.id+'" '+(studied[x.id]?'checked':'')+'>':'')+'</li>').join("");
$("studied").textContent=Object.values(studied).filter(Boolean).length;
$("questions").querySelectorAll("input").forEach(c=>c.onchange=()=>{studied[c.dataset.id]=c.checked;try{localStorage.setItem("dsa-study-v1",JSON.stringify(studied))}catch{};update()})}
$("filter").oninput=update;update();
'''.replace('DATA',dump(metadata))
(OUT/'index.html').write_text(shell('Roadmap',body,home_js))
(OUT/'.nojekyll').touch()
