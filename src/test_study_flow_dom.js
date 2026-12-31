/* Browser-independent regression checks for the study flow.
   node src/test_study_flow_dom.js [--dir DIR] [--baseline DIR] [--only 1,206] [--group a_b,b_b]

   Checks static markup and data fidelity, and executes the actual generated
   JavaScript and its event handlers with a minimal DOM stand-in. This is NOT
   a browser/layout, accessibility, or manual pedagogy check. Run
   test_study_flow.js and test_visual_quality.js in Chromium for those checks.
*/
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict');
const options=process.argv.slice(2);
function option(k,d){const i=options.indexOf(k);if(i<0)return d;if(!options[i+1]||options[i+1].startsWith('--'))throw Error('Missing '+k+' value');return options.splice(i,2)[1]}
const dir=path.resolve(option('--dir',path.join(__dirname,'site','lessons'))),baseline=option('--baseline'),only=option('--only'),group=option('--group');
if(options.length)throw Error('Unknown argument '+options.join(' '));
const roadmap=JSON.parse(fs.readFileSync(path.join(__dirname,'roadmap.json'),'utf8'));
const ids=only?new Set(only.split(',').map(Number)):null;
// Every enabled set by default; --group a_b,b_b tests some of them.
const setOf=r=>(r.sheet[0]+'_'+r.group.at(-1)).toLowerCase(),enabled=JSON.parse(fs.readFileSync(path.join(__dirname,'study_sets.json'),'utf8')),sets=new Set(group?group.split(','):enabled);
for(const s of sets)if(!enabled.includes(s))throw Error('Set not enabled: '+s);
const rows=roadmap.filter(r=>sets.has(setOf(r))&&(!ids||ids.has(r.id)));
if(!rows.length||(ids&&rows.length!==ids.size))throw Error('Select valid lesson IDs');
const filenames=rows.map(r=>r.sheet[0].toLowerCase()+'-'+String(r.serial).padStart(2,'0')+'-'+r.id+'.html');
function unescapeHTML(s){return s.replace(/&(#x[0-9a-f]+|#\d+|amp|quot|apos|lt|gt);/gi,(whole,entity)=>entity[0]==='#'?String.fromCodePoint(entity[1].toLowerCase()==='x'?parseInt(entity.slice(2),16):Number(entity.slice(1))):({amp:'&',quot:'"',apos:"'",lt:'<',gt:'>'})[entity.toLowerCase()]||whole)}
const plain=s=>unescapeHTML(String(s||'').replace(/<[^>]*>/g,'')).trim();
const markup=html=>html.replace(/<script\b[^>]*>[\s\S]*?<\/script\s*>/gi,'').replace(/<style\b[^>]*>[\s\S]*?<\/style\s*>/gi,'');
const attributes=s=>Object.fromEntries([...s.matchAll(/([^\s=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s]+)))?/g)].map(([,key,dq,sq,bare])=>[key,unescapeHTML(dq??sq??bare??'')]));
const tags=s=>[...s.matchAll(/<([a-z][a-z0-9-]*)\b([^<>]*)>/gi)].map(m=>({tag:m[1].toLowerCase(),attrs:attributes(m[2]),start:m.index,end:m.index+m[0].length}));
function parseJSONAfter(html,key){
 const start=html.lastIndexOf(key)+key.length;
 if(start<key.length||!['{','['].includes(html[start]))throw Error('Missing JSON payload after '+key);
 let depth=0,string=false,escape=false;
 for(let i=start;i<html.length;i++){
  const ch=html[i];
  if(string){if(escape)escape=false;else if(ch==='\\')escape=true;else if(ch==='"')string=false;continue}
  if(ch==='"')string=true;
  else if(ch==='{'||ch==='[')depth++;
  else if(ch==='}'||ch===']'){depth--;if(depth===0)return JSON.parse(html.slice(start,i+1))}
 }
 throw Error('Unterminated JSON after '+key);
}
function staticCheck(html,original){
 const m=markup(html),all=tags(m),byId=new Map();
 for(const t of all)if(t.attrs.id){assert(!byId.has(t.attrs.id),'duplicate id '+t.attrs.id);byId.set(t.attrs.id,t)}
 const find=id=>{assert(byId.has(id),'missing #'+id);return byId.get(id)};
 const before=(a,b)=>assert(find(a).start<find(b).start,a+' must precede '+b);
 const nextButton=find('next');assert.equal(plain(m.slice(nextButton.end,m.indexOf('</button>',nextButton.end))),'Next step →','Keep original walkthrough Next button label');
 assert(!byId.has('study-attempt')&&!m.includes('study-flow-route')&&!m.includes('15–20 minutes'),'repeated study guidance belongs on the roadmap');
 for(const [a,b] of [['study-intuition','walk'],['walk','study-dry-run'],['study-dry-run','study-practice'],['study-practice','study-why'],['study-why','study-source'],['study-source','study-implement'],['visual','story'],['story','next']])before(a,b);
 for(const id of ['study-intuition-brute','study-intuition-fast','study-dry-run-answer','study-source-brute','study-source-fast','study-tests']){
  const tag=find(id);assert.equal(tag.tag,'details',id+' must have native reveal');assert(!Object.hasOwn(tag.attrs,'open'),id+' initially open');
 }
 for(const id of ['study-puzzle-answer','study-flash-answer'])assert(Object.hasOwn(find(id).attrs,'hidden'),id+' initially revealed');
 const code=id=>{
  const tag=find(id);assert.equal(tag.tag,'code',id+' missing code element');
  return plain(m.slice(tag.end,m.indexOf('</code>',tag.end)));
 };
 const example=plain(m.match(/<div class="example">[\s\S]*?<code>([\s\S]*?)<\/code>/)?.[1]);
 const dryInput=code('study-dry-run-input'),dryAnswer=code('study-dry-run-expected');
 assert(dryInput&&dryAnswer,'empty independent example or answer');
 assert.notEqual(dryInput,example,'independent example repeats worked example');
 const cases=[...m.matchAll(/<tr>\s*<td>\s*<code>([\s\S]*?)<\/code>\s*<\/td>\s*<td>\s*<code>([\s\S]*?)<\/code>/g)].map(x=>[plain(x[1]),plain(x[2])]);
 assert(cases.some(([input,answer])=>input===dryInput&&answer===dryAnswer),'dry-run input/answer not in verified test table');
 const source=find('study-source').start;
 assert([...m.matchAll(/<pre\b/g)].every(t=>t.index>source),'Python preformatted code shown before source section');
 const trace=parseJSONAfter(html,'\nlesson('),practice=parseJSONAfter(html,'const practice=');
 assert.equal(practice.puzzles.length,2,'should have one puzzle per approach');
 for(const [i,mode] of ['brute','fast'].entries()){
  const p=practice.puzzles[i],frames=trace[mode].frames;
  assert(p.step>=1&&p.step<frames.length,'puzzle does not use intermediate frame');
  assert.equal(p.total,frames.length);
  assert.deepEqual(p.before,frames[p.step-1],mode+' puzzle state differs from walkthrough');
  assert.deepEqual(p.after,frames[p.step],mode+' puzzle answer differs from next walkthrough frame');
  assert(p.after.title&&p.after.say,mode+' puzzle has no explanation');
 }
 assert.equal(practice.flash.length,4,'should have four flashcards');
 for(const mode of ['brute','fast']){const tag=find('study-why-'+mode),why=plain(m.slice(tag.end,m.indexOf('</p>',tag.end)));assert(why.length>40&&!practice.flash.some(c=>c.answer===why),mode+' why text is missing or repeats a flashcard')}
 for(const card of practice.flash){assert(card.question&&card.answer&&card.answer.length,'empty flashcard')}
 if(original){assert.deepEqual(trace,parseJSONAfter(original,'\nlesson('),'original authored walkthrough trace was modified');
  const oldPre=[...markup(original).matchAll(/<pre\b[^>]*>[\s\S]*?<\/pre>/g)].map(x=>x[0]);
  const newPre=[...m.matchAll(/<pre\b[^>]*>[\s\S]*?<\/pre>/g)].map(x=>x[0]);
  assert.deepEqual(newPre,oldPre,'Python source or its breakdown changed');
 }
 return {trace,practice,byId};
}

class Element {
 constructor(tag,attrs,width){
  this.tagName=tag.toUpperCase();this.attrs={...attrs};this.id=attrs.id||'';this.hidden=Object.hasOwn(attrs,'hidden');this.disabled=Object.hasOwn(attrs,'disabled');this.open=Object.hasOwn(attrs,'open');this.value=attrs.value||'';this.max=attrs.max||'';this.style={setProperty:(k,v)=>this.style[k]=v};this.dataset={};this.clientWidth=width;this.offsetHeight=0;this.children=[];this.listeners={};this._html='';this._text='';
 }
 setAttribute(k,v){this.attrs[k]=String(v)}
 getAttribute(k){return this.attrs[k]??null}
 removeAttribute(k){delete this.attrs[k]}
 set innerHTML(v){this._html=String(v);this._text='';this.children=[]}
 get innerHTML(){return this._html}
 set textContent(v){this._text=String(v);this._html='';this.children=[]}
 get textContent(){return this._text||plain(this._html)+this.children.map(ch=>ch.textContent||'').join('')}
 replaceChildren(...children){this._html='';this._text='';this.children=children}
 append(...children){this.children.push(...children)}
 appendChild(child){this.append(child);return child}
 addEventListener(name,handler){(this.listeners[name]??=[]).push(handler)}
 dispatchEvent(e){e.target=this;this['on'+e.type]?.(e);for(const fn of this.listeners[e.type]||[])fn(e);return true}
 click(){if(!this.disabled)this.dispatchEvent({type:'click',target:this,preventDefault(){}})}
 focus(){}
 scrollIntoView(){}
 getBoundingClientRect(){return {top:0,bottom:0,left:0,right:0}}
 querySelectorAll(){return []}
 querySelector(){return null}
}
function runDOM(html,data,width){
 const {trace,practice,byId}=data;
 const nodes=new Map([...byId].map(([id,t])=>[id,new Element(t.tag,t.attrs,width)]));
 const $=id=>{assert(nodes.has(id),'script referenced missing #'+id);return nodes.get(id)};
 const root=new Element('html',{},width);root.dataset.theme='dark';
 const document={getElementById:id=>nodes.get(id)||null,createElement:name=>new Element(name,{},width),documentElement:root,querySelector:selector=>selector.startsWith('#')?nodes.get(selector.slice(1))||null:selector==='.dock'?new Element('div',{},width):null,querySelectorAll:()=>[]};
 const context={document,window:{innerHeight:800,addEventListener(){}},console,clearTimeout(){},setTimeout(){},requestAnimationFrame:f=>f(),MutationObserver:class{observe(){}disconnect(){}}};
 vm.createContext(context);
 for(const script of html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi))vm.runInContext(script[1],context,{timeout:10000});
 $('theme').click();assert.equal(root.dataset.theme,'light');$('theme').click();assert.equal(root.dataset.theme,'dark');
 let frames=0;
 for(const mode of ['brute','fast']){
  $(mode).click();const end=trace[mode].frames.length-1;
  assert.equal(Number($('progress').value),0);
  assert($('prev').disabled);
  
  const states=[$('visual').innerHTML];
  for(let i=1;i<=end;i++){
   $('next').click();frames++;
   assert.equal(Number($('progress').value),i,mode+' step failed');
   assert.equal($('step').textContent,'Step '+(i+1)+' of '+(end+1));
   assert($('visual').innerHTML&&$('story').innerHTML,'walkthrough did not render');
   states.push($('visual').innerHTML);
  }
  assert($('next').disabled,'Next not disabled at last step');
  if(end>0){$('prev').click();assert.equal(Number($('progress').value),end-1);
   assert.equal($('visual').innerHTML.replace(/ chg|chg /g,''),states[end-1].replace(/ chg|chg /g,''));
   $('reset').click();assert.equal(Number($('progress').value),0);
  }
 }
 for(const p of practice.puzzles){
  const view=$('study-puzzle-view').innerHTML;
  const facts=$('study-puzzle-facts').innerHTML;
  assert(view,'puzzle view missing');assert($('study-puzzle-answer').hidden,'puzzle answer initially visible');
  $('study-puzzle-prediction').value='My prediction';$('study-puzzle-reveal').click();
  assert(!$('study-puzzle-answer').hidden,'puzzle reveal failed');
  assert.equal($('study-puzzle-result-title').textContent,'Actual next state: '+p.after.title);
  assert($('study-puzzle-result').innerHTML,'puzzle result view missing');
  assert(view!==$('study-puzzle-result').innerHTML||facts!==$('study-puzzle-result-facts').innerHTML,'puzzle answer has same state as question');
  assert($('study-puzzle-result-why').textContent.includes(p.after.say),'actual explanation missing');
  $('study-puzzle-reset').click();assert($('study-puzzle-answer').hidden,'puzzle reset did not hide answer');assert.equal($('study-puzzle-prediction').value,'');assert.equal($('study-puzzle-view').innerHTML,view);
  $('study-puzzle-switch').click();
 }
 for(let i=0;i<practice.flash.length;i++){
  const card=practice.flash[i];
  assert.equal($('study-flash-question').textContent,card.question);
  assert($('study-flash-answer').hidden,'new flashcard answer visible');
  $('study-flash-reveal').click();
  assert(!$('study-flash-answer').hidden,'flashcard did not reveal');
  assert($('study-flash-answer').textContent.trim(),'reveal contains no answer');
  $('study-flash-reveal').click();
  assert($('study-flash-answer').hidden,'flashcard did not hide answer');
  if(i<practice.flash.length-1)$('study-flash-next').click();
 }
 assert($('study-flash-next').disabled,'last card Next not disabled');
 $('study-flash-prev').click();assert.equal($('study-flash-question').textContent,practice.flash.at(-2).question);
 assert($('study-flash-answer').hidden,'Previous exposed answer');
 return frames;
}

const failures=[];let verified=0,steps=0;
for(const file of filenames){
 try{
  const html=fs.readFileSync(path.join(dir,file),'utf8'),original=baseline?fs.readFileSync(path.join(baseline,file),'utf8'):null;
  const data=staticCheck(html,original);
  for(const width of [1000,320])steps+=runDOM(html,data,width);
  verified++;
 }catch(e){failures.push(file+': '+e.message)}
}
failures.forEach(e=>console.error(e));
console.log(verified+'/'+filenames.length+' pages in '+[...sets].join(' ')+' passed static and DOM-stub script checks; '+steps+' walkthrough transitions; '+failures.length+' failures. No browser layout check performed.');
process.exitCode=failures.length?1:0;
