/* Looks at every frame of every lesson in a real browser, at desktop and phone size.

   node src/test_visual_quality.js [--group a_a] [--only 1,206] [--dir DIR]

   Each kind of problem is reported once per page, view and approach, at its first step.
   Fails on: page errors, sideways page scroll, overlapping or clipped labels, tiny text,
   a stage that changes height between steps, a walkthrough that does not fit the desktop
   screen, or controls that do not step, reset and seek to the same picture.            */
const fs=require('fs'),path=require('path'),{launch}=require('./browser.js');
let args=process.argv.slice(2),opt=(k,d)=>{const i=args.indexOf(k);return i<0?d:args.splice(i,2)[1]};
const dir=path.resolve(opt('--dir',path.join(__dirname,'site/lessons'))),group=opt('--group'),only=opt('--only');
const map=JSON.parse(fs.readFileSync(path.join(__dirname,'roadmap.json'))),want=new Set(only?only.split(',').map(Number):map.filter(r=>!group||(r.sheet[0]+'_'+r.group.at(-1)).toLowerCase()===group).map(r=>r.id));
const files=map.filter(r=>want.has(r.id)).map(r=>r.sheet[0].toLowerCase()+'-'+String(r.serial).padStart(2,'0')+'-'+r.id+'.html');
const VIEWS=[[1366,768],[390,844]];
function inspect(vh){
 const out=[],$=id=>document.getElementById(id),walk=$('walk'),said=new Set(),say=(m,i,t)=>{const k=m+t.replace(/\d+/g,'');if(!said.has(k)&&out.length<12){said.add(k);out.push(m+' step '+i+': '+t)}};
 if(!walk)return ['no authored walkthrough'];
 for(const mode of ['brute','fast']){
  $(mode).click();const last=+$('progress').max,seen=[];let H=null;
  if(!$('prev').disabled||$('step').textContent!=='Step 1 of '+(last+1))say(mode,0,'does not open at step 1');
  for(let i=0;i<=last;i++){
   if(i)$('next').click();seen.push($('visual').innerHTML.replace(/ chg|chg /g,''));
   const box=walk.getBoundingClientRect(),dock=document.querySelector('.dock').getBoundingClientRect(),h=Math.round($('visual').offsetHeight+$('story').offsetHeight);
   if(H===null)H=h;else if(Math.abs(h-H)>1)say(mode,i,'height jumps from '+H+' to '+h);
   const need=Math.round($('visual').offsetHeight+$('story').offsetHeight+dock.height+($('visual').getBoundingClientRect().top-box.top));
   if(!i&&!($('visual').getBoundingClientRect().bottom<=$('story').getBoundingClientRect().top+1&&$('visual').compareDocumentPosition($('story'))&4&&$('story').compareDocumentPosition(document.querySelector('.dock'))&4))say(mode,i,'controls must come below the diagram and explanation');
   if(need>vh)say(mode,i,'needs '+need+'px but the screen is '+vh+'px');
   walk.scrollIntoView();const over=Math.round($('story').lastElementChild.getBoundingClientRect().bottom-document.querySelector('.dock').getBoundingClientRect().top);if(over>0)say(mode,i,'explanation hidden behind the controls by '+over+'px');
   if(document.documentElement.scrollWidth>innerWidth)say(mode,i,'page scrolls sideways');
   for(const c of $('visual').querySelectorAll('th,td'))for(const n of c.childNodes)if(n.nodeType===3)for(const m of n.data.matchAll(/[\w'-]+/g)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);if(new Set([...r.getClientRects()].map(b=>Math.round(b.top))).size>1)say(mode,i,'table word split over lines: "'+m[0]+'"')}
   for(const b of $('visual').querySelectorAll('.kv b,.op b')){const r=document.createRange();r.selectNodeContents(b);if(r.getClientRects().length>1)say(mode,i,'label broken over lines: "'+b.textContent+'"')}
   for(const s of $('visual').querySelectorAll('[data-op]')){const o=s.querySelector('.now');if(o){const a=o.getBoundingClientRect(),c=s.getBoundingClientRect();if(a.left<c.left-1||a.right>c.right+1)say(mode,i,'current call is cut off')}}
   for(const svg of $('visual').querySelectorAll('.panel-graph svg,.panel-tree svg')){const cs=[...svg.querySelectorAll('circle')].map(c=>[+c.getAttribute('cx'),+c.getAttribute('cy'),+c.getAttribute('r')]);
    for(let a=0;a<cs.length;a++)for(let b=a+1;b<cs.length;b++){const d=Math.hypot(cs[a][0]-cs[b][0],cs[a][1]-cs[b][1]);if(d>1&&d<cs[a][2]+cs[b][2]-1)say(mode,i,'nodes overlap')}}
   for(const svg of $('visual').querySelectorAll('svg')){
    for(const q of svg.querySelectorAll('path,rect,circle')){const b=q.getBBox();if(b.x<-1.5||b.y<-1.5||b.x+b.width>+svg.getAttribute('width')+1.5||b.y+b.height>+svg.getAttribute('height')+1.5){say(mode,i,'drawing cut off at the edge');break}}
    const W=+svg.getAttribute('width'),Hh=+svg.getAttribute('height'),ts=[...svg.querySelectorAll('text')].filter(t=>t.textContent).map(t=>{const b=t.getBBox(),f=+t.getAttribute('font-size');return {x:b.x,r:b.x+b.width,y:b.y+b.height*.22,b:b.y+b.height*.8,s:t.textContent,f}});
    for(const t of ts){if(t.f<11)say(mode,i,'tiny text "'+t.s+'"');if(t.x<-2||t.r>W+2||t.y<-2||t.b>Hh+2)say(mode,i,'label cut off: "'+t.s+'"')}
    for(let a=0;a<ts.length;a++)for(let b=a+1;b<ts.length;b++){const p=ts[a],q=ts[b],w=Math.min(p.r,q.r)-Math.max(p.x,q.x),h=Math.min(p.b,q.b)-Math.max(p.y,q.y);if(w>2.5&&h>2.5)say(mode,i,'labels overlap: "'+p.s+'" and "'+q.s+'"')}
   }
  }
  if(!$('next').disabled)say(mode,last,'Next still enabled at the end');
  const clean=()=>$('visual').innerHTML.replace(/ chg|chg /g,'');
  $('prev').click();if(clean()!==seen[Math.max(0,last-1)])say(mode,last-1,'Previous shows a different picture');
  const mid=last>>1;$('progress').value=mid;$('progress').oninput();if(clean()!==seen[mid])say(mode,mid,'seeking shows a different picture');
  $('reset').click();if(clean()!==seen[0])say(mode,0,'Reset shows a different picture');
 }
 return out;
}
(async()=>{
 const b=await launch(),bad=[];let n=0,k=0;
 await Promise.all(Array.from({length:6},async()=>{const p=await b.newPage();let name='';p.on('pageerror',e=>bad.push(name+' · page error: '+e.message));
  while(k<files.length){name=files[k++];for(const [w,h] of VIEWS){await p.setViewportSize({width:w,height:h});await p.goto('file://'+path.join(dir,name));for(const x of await p.evaluate(inspect,h))bad.push(name+' '+w+'px · '+x)}n++}
 }));
 await b.close();bad.sort().forEach(x=>console.log(x));console.log(n+' lessons checked at '+VIEWS.map(v=>v.join('×')).join(' and ')+': '+(bad.length?bad.length+' problems':'no problems'));process.exitCode=bad.length?1:0;
})();
