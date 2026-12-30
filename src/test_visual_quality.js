const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('node:assert/strict');
const root=process.argv[2]||'site/lessons';
function open(name){
 const html=fs.readFileSync(path.join(root,name),'utf8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1],els={};
 const doc={documentElement:{dataset:{theme:'dark'}},getElementById(id){return els[id]??={innerHTML:'',textContent:'',value:'',disabled:false,setAttribute(){},querySelector(){return null}}}};
 vm.runInContext(code,vm.createContext({document:doc,console}));return els;
}
let x=open('b-01-206.html');x.fast.onclick();assert.match(x.visual.innerHTML,/Reverse the linked list/);
x.next.onclick();assert.match(x.operation.innerHTML,/Save the next reference/);assert.match(x.visual.innerHTML,/next node/);
x.next.onclick();assert.match(x.operation.innerHTML,/Reverse the current link/);assert.match(x.visual.innerHTML,/arrow-green/);
assert.match(x.state.innerHTML,/prev/);assert.match(x.state.innerHTML,/curr/);x.progress.value=10;x.progress.oninput();assert.equal(x.step.textContent,'Step 11 of 22');assert.match(x.history.innerHTML,/Reverse/);
x.reset.onclick();assert.match(x.step.textContent,/Step 1 of/);
x=open('a-10-11.html');x.fast.onclick();x.next.onclick();x.next.onclick();assert.match(x.operation.innerHTML,/min\(8, 7\) × \(8 − 1\) = 49/);assert.match(x.operation.innerHTML,/Move R to 7/);assert.match(x.visual.innerHTML,/width = 7/);assert.match(x.history.innerHTML,/49/);
x=open('a-19-42.html');assert.match(x.visual.innerHTML,/Actual trapped water/);assert.match(x.visual.innerHTML,/waterIndex/);
x=open('b-02-141.html');x.fast.onclick();x.next.onclick();assert.match(x.visual.innerHTML,/Follow the cycle/);assert.match(x.visual.innerHTML,/slow/);assert.match(x.visual.innerHTML,/fast/);
let pages=0;for(let f of fs.readdirSync(root).filter(f=>f.endsWith('.html'))){let h=fs.readFileSync(path.join(root,f),'utf8');for(let id of ['progress','history','stageTitle','iteration','visual','state'])assert.match(h,new RegExp('id="'+id+'"'));assert.match(h,/Teaching-focused renderer/);pages++}
assert.equal(pages,400);console.log('Visual quality contract passed for all 400 pages; targeted pointer, cycle, water, seek and history checks passed.');
