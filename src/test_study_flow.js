/* Browser regression checks for the visualization-first study experience.

   node src/test_study_flow.js [--dir DIR] [--only 1,206] [--group a_b,b_b] [--sheet a] [--workers 4]

   Opens each selected lesson at desktop and phone widths in real Chromium.
   Checks the intended study order, code/answer concealment, existing walkthrough
   controls in both modes, independent dry-run reveal, actual prediction practice,
   flashcard navigation, UI overflow, and uncaught browser errors. This complements
   the algorithm and visual-quality checks; it does not replace the manual learner
   review in docs/interactive-testing-guide.md.
*/
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{launch}=require('./browser.js');
const args=process.argv.slice(2);
function option(key,defaultValue){
 const i=args.indexOf(key);
 if(i<0)return defaultValue;
 if(!args[i+1]||args[i+1].startsWith('--'))throw Error('Missing value for '+key);
 return args.splice(i,2)[1];
}
const dir=path.resolve(option('--dir',path.join(__dirname,'site/lessons')));
const only=option('--only'),group=option('--group'),sheet=option('--sheet'),workers=Number(option('--workers','4'));
if(args.length||!Number.isInteger(workers)||workers<1)throw Error('Invalid arguments: '+args.join(' '));
const ids=only?new Set(only.split(',').map(Number)):null;
const roadmap=JSON.parse(fs.readFileSync(path.join(__dirname,'roadmap.json'),'utf8'));
// Every enabled set by default; --group a_b,b_b tests some of them.
const setOf=r=>(r.sheet[0]+'_'+r.group.at(-1)).toLowerCase(),enabled=JSON.parse(fs.readFileSync(path.join(__dirname,'study_sets.json'),'utf8')),sets=new Set(group?group.split(','):enabled);
for(const s of sets)if(!enabled.includes(s))throw Error('Set not enabled: '+s);
const rows=roadmap.filter(r=>sets.has(setOf(r))&&(!ids||ids.has(r.id))&&(!sheet||r.sheet[0].toLowerCase()===sheet.toLowerCase()));
if(!rows.length)throw Error('No lessons selected');
if(ids&&rows.length!==ids.size)throw Error('At least one requested ID is not in the selected sets');
const files=rows.map(row=>({title:row.title,file:row.sheet[0].toLowerCase()+'-'+String(row.serial).padStart(2,'0')+'-'+row.id+'.html'}));
const views=[[1366,768],[390,844]];

function inspect(){
 const errors=[];
 const $=id=>document.getElementById(id);
 const check=(condition,message)=>{if(!condition)errors.push(message)};
 const visible=el=>{
  if(!el||!el.getClientRects().length)return false;
  for(let ancestor=el;ancestor;ancestor=ancestor.parentElement){
   if(ancestor.hidden||getComputedStyle(ancestor).visibility==='hidden'||getComputedStyle(ancestor).display==='none')return false;
   if(ancestor.tagName==='DETAILS'&&!ancestor.open&&ancestor!==el&&!ancestor.querySelector(':scope > summary')?.contains(el))return false;
  }
  return true;
 };
 const before=(a,b)=>!!(a&&b&&(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING));
 const clean=el=>el.innerHTML.replace(/ chg|chg /g,'');
 const detailOpen=(el,expected,label)=>{
  if(!el||el.tagName!=='DETAILS'){errors.push(label+' is not a details element');return false}
  check(el.open===expected,label+' incorrect open state');
  return true;
 };
 const click=id=>{const el=$(id);if(!el){errors.push('Missing #'+id);return false}
  check(visible(el),'#'+id+' is not visible');
  check(!el.disabled,'#'+id+' unexpectedly disabled');
  if(el.disabled)return false;
  el.click();return true;
 };
 const detailsClick=el=>el?.querySelector(':scope > summary')?.click();
 const order=['study-intuition','walk','study-dry-run','study-practice','study-why','study-source','study-implement'];
 const required=[...order,'study-intuition-brute','study-intuition-fast','study-predict','study-dry-run-answer','study-source-brute','study-source-fast','study-tests',
  'visual','story','prev','next','reset','progress','step','brute','fast','study-dry-run-input','study-dry-run-expected',
  'study-puzzle-view','study-puzzle-facts','study-puzzle-result','study-puzzle-result-facts','study-puzzle-prediction','study-puzzle-reveal','study-puzzle-answer','study-puzzle-switch','study-puzzle-reset',
  'study-flash-question','study-flash-answer','study-flash-reveal','study-flash-next','study-flash-prev','study-flash-progress'];
 const missing=required.filter(id=>!$(id));
 if(missing.length)return {errors:['Missing required study controls/sections: '+missing.join(', ')],steps:0};
 check($('next').textContent.trim()==='Next step →','Keep original walkthrough Next button label');
 check(!$('study-attempt')&&!document.querySelector('.study-flow-route')&&!document.querySelector('main').textContent.includes('15–20 minutes'),'Repeated study guidance belongs on roadmap');
 // Preserve the approved learning order, with both approaches' Python last.
 for(const [first,second] of order.slice(1).map((id,i)=>[order[i],id]))
  check(before($(first),$(second)),'Study order: '+first+' should precede '+second);
 const layout=label=>{
  check(document.documentElement.scrollWidth<=innerWidth+1,label+': page scrolls horizontally');
  for(const id of order){
   const el=$(id),box=el.getBoundingClientRect();
   if(visible(el))check(box.left>=-1&&box.right<=innerWidth+1,label+': #'+id+' extends past viewport');
  }
 };
 const hiddenSource=()=>{
  for(const mode of ['brute','fast']){
   const section=$('study-source-'+mode);
   check(section.querySelector('pre code')!=null,mode+' implementation missing');
   check([...section.querySelectorAll('pre')].every(el=>!visible(el)),mode+' source/breakdown visible before reveal');
  }
  check([...$('walk').querySelectorAll('pre')].every(el=>!visible(el)),'Python shown inside walkthrough');
 };
 hiddenSource();layout('Initial');
 detailOpen($('study-tests'),false,'Verified test answers');
 check(!visible($('study-tests').querySelector('table')),'Verified test answers visible before reveal');
 for(const mode of ['brute','fast']){
  const d=$('study-intuition-'+mode);
  if(detailOpen(d,false,mode+' intuition')){
   detailsClick(d);check(d.open,mode+' intuition did not reveal');
   check([...d.children].some(el=>el.tagName!=='SUMMARY'&&visible(el)&&el.textContent.trim()),mode+' intuition reveals no explanation');
   detailsClick(d);check(!d.open,mode+' intuition did not collapse');
  }
 }
 let steps=0;
 const visual=$('visual'),story=$('story'),progress=$('progress'),step=$('step'),next=$('next'),prev=$('prev'),dock=document.querySelector('.dock');
 check(before(visual,story)&&before(story,dock),'Walkthrough controls not after diagram and explanation');
 const picture=()=>clean(visual)+clean(story);
 for(const mode of ['brute','fast']){
  click(mode);
  const end=Number(progress.max);
  check(Number.isInteger(end)&&end>=0&&end<10000,mode+': invalid walkthrough length');
  if(!Number.isInteger(end)||end<0||end>=10000)continue;
  check(Number(progress.value)===0&&prev.disabled,mode+': did not start at first step');
  check(step.textContent==='Step 1 of '+(end+1),mode+': wrong initial step count');
  const first=picture();
  const seen=[first];
  for(let i=1;i<=end;i++){
   check(!next.disabled,mode+' step '+i+': Next disabled before last frame');
   if(next.disabled)break;
   if(i===1)check(visible($('study-predict'))&&$('study-predict').textContent.trim(),mode+': no prediction prompt before revealing the next step');
   next.click();steps++;
   check(Number(progress.value)===i&&step.textContent==='Step '+(i+1)+' of '+(end+1),mode+' step '+i+': Next failed to advance exactly one step');
   check(visual.textContent.trim()||visual.querySelector('svg'),mode+' step '+i+': empty diagram');
   check(story.textContent.trim(),mode+' step '+i+': empty reasoning');
   if(i===1||i===end)layout(mode+' step '+i);
   seen.push(picture());
  }
  check(next.disabled,mode+': Next still enabled at final step');
  if(end>0){
   prev.click();
   check(Number(progress.value)===end-1,mode+': Previous failed');
   check(picture()===seen[end-1],mode+': Previous displays a different frame');
   next.click();check(picture()===seen[end],mode+': return to final frame differs');
   const mid=end>>1;
   progress.value=mid;progress.dispatchEvent(new Event('input',{bubbles:true}));
   check(Number(progress.value)===mid&&picture()===seen[mid],mode+': slider seek did not restore the right frame');
   $('reset').click();
   check(Number(progress.value)===0&&picture()===first,mode+': reset did not restore initial frame');
  }
 }
 const dry=$('study-dry-run-answer'),mainExample=document.querySelector('.example code');
 check(mainExample&&$('study-dry-run-input').textContent!==mainExample.textContent,'Independent dry-run example repeats the worked input');
 check(!visible($('study-dry-run-expected')),'Independent dry-run expected value visible before reveal');
 if(detailOpen(dry,false,'Independent dry-run answer')){
  detailsClick(dry);check(dry.open&&visible($('study-dry-run-expected')),'Independent dry-run answer did not reveal');
  check([...dry.children].some(el=>el.tagName!=='SUMMARY'&&visible(el)&&el.textContent.trim()),'Dry-run reveal has no visible answer');
  detailsClick(dry);check(!dry.open,'Independent dry-run answer did not collapse');
 }
 const puzzle=$('study-puzzle-view'),puzzleAnswer=$('study-puzzle-answer'),prediction=$('study-puzzle-prediction');
 const puzzleRound=mode=>{
  check(visible(puzzle)&&!!(puzzle.textContent.trim()||puzzle.querySelector('svg')),mode+': empty prediction diagram');
  check(!visible(puzzleAnswer),mode+': puzzle answer visible before reveal');
  const state=clean(puzzle),facts=$('study-puzzle-facts').innerHTML;
  prediction.value='My prediction';
  prediction.dispatchEvent(new Event('input',{bubbles:true}));
  click('study-puzzle-reveal');
  check(visible(puzzleAnswer)&&puzzleAnswer.textContent.trim(),mode+': puzzle did not reveal an explanation');
  check(visible($('study-puzzle-result'))&&clean($('study-puzzle-result'))&&(clean($('study-puzzle-result'))!==state||$('study-puzzle-result-facts').innerHTML!==facts),mode+': puzzle did not render the next frame');
  for(const id of ['study-puzzle-view','study-puzzle-result'])for(const c of $(id).querySelectorAll('th,td'))for(const n of c.childNodes)if(n.nodeType===3)for(const m of n.data.matchAll(/[\w'-]+/g)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);if(new Set([...r.getClientRects()].map(b=>Math.round(b.top))).size>1)check(false,mode+': puzzle table word split over lines: "'+m[0]+'"')}
  for(const id of ['study-puzzle-view','study-puzzle-result'])for(const b of $(id).querySelectorAll('table'))check(b.getBoundingClientRect().right<=$(id).getBoundingClientRect().right+1,mode+': puzzle table is cut off at the right');
  layout(mode+' puzzle reveal');
  click('study-puzzle-reset');
  check(!visible(puzzleAnswer),mode+': puzzle answer visible after reset');
  check(clean(puzzle)===state,mode+': puzzle reset changed current frame');
  check(!prediction.value,mode+': puzzle prediction not cleared on reset');
 };
 puzzleRound('First mode');
 click('study-puzzle-switch');
 puzzleRound('Second mode');
 const q=$('study-flash-question'),a=$('study-flash-answer'),flashProgress=$('study-flash-progress');
 const firstQ=q.textContent,firstProgress=flashProgress.textContent;
 check(firstQ.trim()&&firstProgress.trim(),'Initial flashcard lacks question/progress');
 check(!visible(a),'Flashcard answer visible before reveal');
 click('study-flash-reveal');check(visible(a)&&a.textContent.trim(),'Flashcard reveal has no visible answer');
 layout('Flashcard answer');
 click('study-flash-next');check(!visible(a),'Next flashcard shows answer automatically');check(q.textContent!==firstQ&&flashProgress.textContent!==firstProgress,'Next flashcard did not advance');
 click('study-flash-reveal');check(visible(a)&&a.textContent.trim(),'Second flashcard failed to reveal');
 click('study-flash-prev');check(q.textContent===firstQ&&flashProgress.textContent===firstProgress&&!visible(a),'Previous flashcard failed to restore hidden first answer');
 hiddenSource();
 for(const mode of ['brute','fast']){
  const d=$('study-source-'+mode);
  if(detailOpen(d,false,mode+' source')){
   detailsClick(d);check(d.open&&visible(d.querySelector('pre code')),mode+' complete code did not reveal');
   layout(mode+' source reveal');
   detailsClick(d);check(!d.open,mode+' complete code did not collapse');
  }
 }
 hiddenSource();layout('Final');
 return {errors:[...new Set(errors)],steps};
}

(async()=>{
 let done=0,cursor=0,steps=0,viewsDone=0;const failures=[];
 const b=await launch();
 try{
  await Promise.all(Array.from({length:Math.min(workers,files.length)},async()=>{
   const p=await b.newPage();
   p.setDefaultTimeout(15000);
   let label='';
   p.on('pageerror',e=>failures.push(label+' · page error: '+e.message));
   while(cursor<files.length){
    const row=files[cursor++];
    if(!fs.existsSync(path.join(dir,row.file))){failures.push(row.file+' · missing page');continue}
    for(const [w,h] of views){
     label=row.file+' '+w+'×'+h;
     try{
      await p.setViewportSize({width:w,height:h});
      await p.goto(pathToFileURL(path.join(dir,row.file)).href,{waitUntil:'load',timeout:20000});
      const checked=await p.evaluate(inspect);
      viewsDone++;steps+=checked.steps;
      checked.errors.forEach(error=>failures.push(label+' · '+error));
     }catch(e){failures.push(label+' · '+e.message)}
    }
    done++;
   }
   await p.close();
  }));
 }finally{await b.close()}
 failures.sort().forEach(x=>console.error(x));
 console.log(done+'/'+files.length+' lessons in '+[...sets].join(' ')+'; '+viewsDone+'/'+(files.length*views.length)+' browser views; '+steps+' forward walkthrough transitions; '+(failures.length?failures.length+' failures':'no flow/interaction failures'));
 process.exitCode=failures.length?1:0;
})().catch(e=>{console.error(e);process.exitCode=1});
