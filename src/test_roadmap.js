/* Offline regression for all filter states in the generated roadmap. */
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(process.argv[2]||'site/index.html','utf8');
const code=html.match(/<script>([\s\S]*)<\/script>/)[1];
const els={};
function make(){return {children:[],attributes:{},innerHTML:'',textContent:'',value:'',disabled:false,setAttribute(k,v){this.attributes[k]=String(v)},append(v){this.children.push(v)},replaceChildren(){this.children=[]},querySelectorAll(){return []}}}
const doc={getElementById(id){return els[id]??(els[id]=make())},createElement(){return make()}};
const state={document:doc,localStorage:{getItem(){return '{"1":true}'}},console};
vm.runInContext(code,vm.createContext(state));
const assert=require('node:assert/strict');
const count=n=>{assert.equal((els.questions.innerHTML.match(/<li>/g)||[]).length,n);assert.ok(els.count.textContent.startsWith(n+' questions'))};
const click=(id,text)=>els[id].children.find(x=>x.textContent===text).onclick();
const selected=()=>[...els.sheets.children,...els.groups.children].filter(x=>x.attributes['aria-pressed']==='true').length;
count(400);assert.equal(selected(),0);assert.equal(els.clearFilters.disabled,true);
assert.equal(els.studied.textContent,1);
click('sheets','D. Advanced');count(100);
click('groups','Group B');count(20);
click('sheets','D. Advanced');count(80);
click('groups','Group B');count(400);
els.filter.value='Trapping Rain Water';els.filter.oninput();count(1);
assert.equal(els.clearFilters.disabled,false);
els.clearFilters.onclick();count(400);assert.equal(els.filter.value,'');assert.equal(selected(),0);assert.equal(els.studied.textContent,1);
click('sheets','A. Basics');click('groups','Group A');els.filter.value='no-match-xyz';els.filter.oninput();count(0);
els.clearFilters.onclick();count(400);assert.equal(selected(),0);assert.equal(els.filter.value,'');assert.equal(els.clearFilters.disabled,true);
console.log('Roadmap filter regression passed: 400 default, sheet/group combinations, global search, deselection, clear filters, and study progress preservation.');
