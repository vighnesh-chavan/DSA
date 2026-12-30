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
const search=q=>{els.filter.value=q;els.filter.oninput()};
const ids=()=>Array.from(els.questions.innerHTML.matchAll(/LC #(\d+)/g),m=>Number(m[1]));
count(400);assert.equal(selected(),0);assert.equal(els.clearFilters.disabled,true);
assert.equal(els.studied.textContent,1);
click('sheets','D. Advanced');count(100);
click('groups','Group B');count(20);
click('sheets','D. Advanced');count(80);
click('groups','Group B');count(400);
search('Trapping Rain Water');count(1);assert.deepEqual(ids(),[42]);
const stock=[121,122,309,123,188];
search('time buy');assert.deepEqual(ids(),stock);
search('  BUY, tImE  ');assert.deepEqual(ids(),stock);
search('tiem buy');assert.deepEqual(ids(),stock);
search('traping rain');assert.deepEqual(ids(),[42]);
search('array greedy');assert.ok(ids().includes(121));
for(const query of ['121','#121','LC #121','LeetCode 121']){
 search(query);assert.deepEqual(ids(),[121]);
}
search('time buy');click('sheets','D. Advanced');assert.deepEqual(ids(),stock.slice(1));
click('groups','Group A');assert.deepEqual(ids(),[122]);
search('121');count(0);
assert.equal(els.clearFilters.disabled,false);
els.clearFilters.onclick();count(400);assert.equal(els.filter.value,'');assert.equal(selected(),0);assert.equal(els.studied.textContent,1);
click('sheets','A. Basics');click('groups','Group A');els.filter.value='no-match-xyz';els.filter.oninput();count(0);
els.clearFilters.onclick();count(400);assert.equal(selected(),0);assert.equal(els.filter.value,'');assert.equal(els.clearFilters.disabled,true);
console.log('Roadmap regression passed: filters, word search, typos, problem numbers, order, and saved study progress.');
