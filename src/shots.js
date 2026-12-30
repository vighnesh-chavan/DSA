/* Contact sheet of walkthrough frames, for reviewing how lessons really look.

   node src/shots.js OUT.png WxH ID:MODE:STEP ...     STEP is a number, a share such as 30%, "mid" or "end"
   --dir DIR   lessons folder (default src/site/lessons)     --cols N   sheet columns
   Needs playwright-core (NODE_PATH may point to it) and a Chromium build (CHROMIUM). */
const path=require('path'),fs=require('fs');
let args=process.argv.slice(2),opt=(k,d)=>{const i=args.indexOf(k);return i<0?d:args.splice(i,2)[1]};
const dir=path.resolve(opt('--dir',path.join(__dirname,'site/lessons'))),cols=+opt('--cols',2),theme=opt('--theme','dark'),[out,vp,...items]=args,[w,h]=vp.split('x').map(Number);
const {launch}=require('./browser.js');
(async()=>{
 const b=await launch(),files=fs.readdirSync(dir),shots=new Array(items.length);let next=0;
 await Promise.all(Array.from({length:Math.min(5,items.length)},async()=>{
  const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('PAGE ERROR',p.url().split('/').pop(),e.message));
  while(next<items.length){const k=next++,[id,mode,step]=items[k].split(':'),f=files.find(x=>x.endsWith('-'+id+'.html'));
   await p.goto('file://'+path.join(dir,f));
   await p.evaluate(([m,s,t])=>{document.documentElement.dataset.theme=t;document.getElementById(m).click();const r=document.getElementById('progress');r.value=s==='end'?r.max:s==='mid'?Math.round(r.max/2):s.endsWith('%')?Math.round(r.max*parseFloat(s)/100):s;r.oninput?.();document.getElementById('walk').scrollIntoView();document.getElementById('historyBox').hidden=true},[mode,step,theme]);
   shots[k]=(await p.screenshot({animations:'disabled',clip:{x:0,y:0,width:w,height:Math.min(h,await p.evaluate(()=>Math.ceil(document.getElementById('walk').getBoundingClientRect().bottom)+6))}})).toString('base64')}
 }));
 const sheet=await b.newPage({viewport:{width:w*cols+10*(cols+1),height:400}});
 await sheet.setContent('<body style="margin:10px;background:#555;display:grid;gap:10px;grid-template-columns:repeat('+cols+','+w+'px);align-items:start;font:700 18px sans-serif;color:#fff">'+shots.map((s,i)=>'<div>'+items[i]+'<img style="display:block" src="data:image/png;base64,'+s+'"></div>').join('')+'</body>');
 await sheet.waitForTimeout(100);await sheet.screenshot({path:out,fullPage:true});await b.close();
})();
