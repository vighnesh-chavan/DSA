/* Checks the teaching content embedded in every generated page (no browser needed).

   node src/test_events.js [DIR]      default src/site/lessons

   Every page needs both approaches; each step must change the picture or the facts, name a
   step of the plan and give a reason; the picture keeps the same panels throughout; the
   last frame states the answer; nothing in the walkthrough may read like source code.   */
const fs=require('fs'),path=require('path'),dir=process.argv[2]||path.join(__dirname,'site/lessons');
const CODE=/==|\+=|-=|!=|<=|>=|\blen\(|\brange\(|\bself\.|\w\[\w+\]|\b[a-z]+_[a-z_]+\b|\/\/|\*\*/;
let pages=0,frames=0,old=[],bad=[];
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.html'))){
 const html=fs.readFileSync(path.join(dir,f),'utf8');pages++;
 if(!html.includes('id="walk"')){old.push(f);continue}
 // The shared favicon beside the site is the one linked file allowed.
 if(/<(script|link|img)[^>]+(src|href)=/.test(html.replace('<link rel="icon" type="image/svg+xml" href="../favicon.svg">','')))bad.push(f+': loads an external file');
 const line=html.slice(html.lastIndexOf('\nlesson(')+8,html.lastIndexOf(');</script>')),data=JSON.parse(line.replace(/\\u003c/g,'<'));
 for(const mode of ['brute','fast']){
  const {frames:fs2,plan}=data[mode],say=(i,t)=>bad.push(f+' '+mode+' step '+i+': '+t),sig=v=>JSON.stringify(v.map(p=>[p.t,p.label,p.side])),first=sig(fs2[0].view);
  if(fs2.length<3)say(0,'only '+fs2.length+' frames');
  fs2.forEach((x,i)=>{frames++;
   if(!x.title||!x.say)say(i,'missing headline or reason');
   if(sig(x.view)!==first)say(i,'panels appear or disappear');
   for(const t of [x.title,x.say,x.calc||'',...plan])if(CODE.test(t.replace(/"[^"]*"/g,'')))say(i,'reads like code: '+t);
   if(i&&JSON.stringify([x.view,x.facts])===JSON.stringify([fs2[i-1].view,fs2[i-1].facts]))say(i,'nothing visible changed');
   if(i&&i<fs2.length-1&&!(x.plan in plan))say(i,'no plan step highlighted')});
  const end=fs2.at(-1);if(end.facts?.[0]?.[0]!=='Answer')say(fs2.length-1,'does not state the answer');
 }
}
bad.slice(0,60).forEach(x=>console.log(x));
console.log(pages+' pages, '+frames+' frames: '+(bad.length?bad.length+' problems':'no problems')+(old.length?'; '+old.length+' pages still on the old walkthrough':''));
process.exitCode=bad.length||old.length?1:0;
