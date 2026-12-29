/* DOM-stub runtime check for every lesson, independent of browser layout. */
const fs=require('fs'),vm=require('vm'),path=require('path');
const root=process.argv[2]||'site/lessons';let total=0,frames=0,unchanged=[];
for(const name of fs.readdirSync(root).filter(x=>x.endsWith('.html'))){
 const file=path.join(root,name),html=fs.readFileSync(file,'utf8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1];const els={};
 function make(){return {innerHTML:"",textContent:"",disabled:false,style:{},setAttribute(){},querySelector(){return null},querySelectorAll(){return []},clientHeight:100}}
 let doc={documentElement:{dataset:{theme:"dark"}},getElementById(id){return els[id]??(els[id]=make())}};
 let c=vm.createContext({document:doc,console});vm.runInContext(code,c);
 for(const mode of ["brute","fast"]){
  els[mode].onclick();if(!els.prev.disabled)throw Error(name+" reset");
  let steps=0,prior=els.visual.innerHTML+els.state.innerHTML;
  while(!els.next.disabled){els.next.onclick();if(++steps>40000)throw Error("stuck "+name);let current=els.visual.innerHTML+els.state.innerHTML;if(current===prior)unchanged.push([name,mode,steps+1]);prior=current}
  if(!els.operation.innerHTML.includes("Result:"))throw Error("no result "+name);
  els.prev.onclick();els.next.onclick();els.reset.onclick();
  if(!els.step.textContent.startsWith("Step 1 of"))throw Error("reset failed "+name);
  frames+=steps+1;
 }
 total++;
}
console.log("Checked both modes on "+total+" lessons, "+frames+" frames.");
if(unchanged.length){console.error("No visual changes:",JSON.stringify(unchanged));process.exitCode=1}
