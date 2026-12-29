"use strict";
const $=id=>document.getElementById(id);
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const show=x=>typeof x==="string"?JSON.stringify(x):JSON.stringify(x);
function theme(){let root=document.documentElement;let light=root.dataset.theme==="light";root.dataset.theme=light?"dark":"light";$("theme").textContent=light?"☀":"☾";$("theme").setAttribute("aria-label",light?"Switch to light theme":"Switch to dark theme")}
$("theme").onclick=theme;
function pointerNames(state,n,i){return Object.keys(state).filter(k=>/^(left|right|index|other|first|second|buy|sell|center|scan_left|scan_right|read|write|mid|low|high|marker|diagonal)$/.test(k)&&state[k]===i&&i>=0&&i<n)}
function cells(value,state,label,windowed){
 let a=typeof value==="string"?Array.from(value):value;
 if(!Array.isArray(a))return "";
 if(a.some(Array.isArray)&&(label==="matrix"||label==="board")){
 let width=a[0].length;return '<div class="muted">'+esc(label)+'</div><div class="scroller"><div class="matrix" style="grid-template-columns:repeat('+width+',minmax(44px,1fr))">'+a.flatMap((row,r)=>row.map((v,c)=>'<span class="value '+(r===state.row&&(c===state.col||state.col===undefined)?'selected':'')+'" title="row '+r+', column '+c+'">'+esc(show(v))+'</span>')).join('')+'</div></div>';
 }
 return '<div class="muted">'+esc(label)+'</div><div class="scroller"><div class="cells">'+a.map((v,i)=>{let p=pointerNames(state,a.length,i);let win=windowed&&Number.isInteger(state.left)&&Number.isInteger(state.right)&&i>=state.left&&i<=state.right;return '<div class="cell '+(p.length?'selected ':'')+(win?'window':'')+'"><span class="marker">'+esc(p.join(' · '))+'</span><span class="value">'+esc(typeof v==='string'?(v===' '?'␠':v):show(v))+'</span><span class="index">'+i+'</span></div>'}).join('')+'</div></div>';
}
function waterChart(a,state,id,step){
 let n=a.length,w=Math.max(360,n*42+32),gap=(w-30)/n,bar=Math.min(26,gap*.62),base=205,scale=152/Math.max(1,...a),out='';
 let left=state.left,right=state.right;
 if(id===11&&Number.isInteger(left)&&Number.isInteger(right)&&left<right&&right<n&&left>=0){let level=Math.min(a[left],a[right]);out+='<rect x="'+(15+(left+.5)*gap)+'" y="'+(base-level*scale)+'" width="'+((right-left)*gap)+'" height="'+level*scale+'" fill="var(--water)" opacity=".65" rx="2"/>'}
 a.forEach((v,i)=>{let x=15+(i+.5)*gap;let level=id===42?Math.min(Math.max(...a.slice(0,i+1)),Math.max(...a.slice(i))):v;
 if(id===42&&level>v)out+='<rect x="'+(x-gap/2+1)+'" y="'+(base-level*scale)+'" width="'+(gap-2)+'" height="'+((level-v)*scale)+'" fill="'+(step.counted?.includes(i)?'var(--counted)':'var(--water)')+'" rx="2"><title>Index '+i+': '+(level-v)+' water units</title></rect>';
 let p=pointerNames(state,n,i);let chosen=p.length>0;
 out+='<rect x="'+(x-bar/2)+'" y="'+(base-v*scale)+'" width="'+bar+'" height="'+Math.max(2,v*scale)+'" fill="var(--wall)" stroke="'+(chosen?'var(--accent)':'none')+'" stroke-width="3" rx="2"/><text x="'+x+'" y="'+(base-v*scale-5)+'" text-anchor="middle">'+v+'</text><text x="'+x+'" y="222" text-anchor="middle" class="muted">'+i+'</text><text x="'+x+'" y="240" text-anchor="middle" font-weight="bold">'+esc(p.join('/'))+'</text>';
 });
 return '<div class="scroller"><svg class="chart" viewBox="0 0 '+w+' 255" role="img" aria-label="Elevation bars, water and pointer positions">'+out+'<path d="M15 '+base+' H'+(w-15)+'" stroke="var(--border)"/></svg></div><div class="water-legend"><span><i class="swatch" style="background:var(--wall)"></i>Elevation / wall</span><span><i class="swatch" style="background:var(--water)"></i>'+(id===42?'Physically trapped water':'Current container')+'</span>'+(id===42?'<span><i class="swatch" style="background:var(--counted)"></i>Counted water</span>':'')+'</div>';
}
function nodeGraph(nodes,state,prior){
 const n=nodes.length,w=Math.max(350,n*83+25),base=106,h=255;
 const pos=Object.fromEntries(nodes.map((v,i)=>[v.id,42+i*83]));
 const old=Object.fromEntries((prior||[]).map(x=>[x.id,x]));
 const pointers={};
 for(const [k,v] of Object.entries(state))if(v&&typeof v==="object"&&v.node){(pointers[v.node]??=[]).push(k)}
 let out='<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="var(--accent)"/></marker><marker id="ran" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="var(--green)"/></marker></defs>';
 for(const node of nodes){
   let x=pos[node.id];
   for(const kind of ["next","prev","random"]){
     let to=node[kind],tx=pos[to];if(tx===undefined)continue;
     let random=kind==="random",prev=kind==="prev",stroke=random?"var(--green)":prev?"var(--muted)":"var(--accent)",dash=random?' stroke-dasharray="5 4"':"",d="";
     if(x===tx)d="M"+(x-8)+" "+(base-19)+" C"+(x-35)+" "+(base-65)+","+(x+35)+" "+(base-65)+","+(x+8)+" "+(base-19);
     else if(!random&&!prev&&tx>x&&tx-x<=84)d="M"+(x+27)+" "+base+" L"+(tx-27)+" "+base;
     else if(random||prev||tx>x)d="M"+x+" "+(base-20)+" Q"+((x+tx)/2)+" "+(base-35-Math.min(50,Math.abs(x-tx)*.20))+" "+tx+" "+(base-20);
     else d="M"+x+" "+(base+20)+" Q"+((x+tx)/2)+" "+(base+40+Math.min(46,Math.abs(x-tx)*.14))+" "+tx+" "+(base+20);
     out+='<path d="'+d+'" fill="none" stroke="'+stroke+'" stroke-width="2" marker-end="url(#'+(random?'ran':'arr')+')"'+dash+'><title>'+esc(node.id+" "+kind+" → "+to)+'</title></path>';
   }
 }
 for(const node of nodes){
   let x=pos[node.id],active=(pointers[node.id]||[]),changed=old[node.id]&&JSON.stringify(old[node.id])!==JSON.stringify(node);let label="key" in node?node.key+": "+node.value:node.value;
   out+='<rect x="'+(x-27)+'" y="'+(base-20)+'" width="54" height="40" rx="9" fill="var(--raised)" stroke="'+(changed?'var(--green)':active.length?'var(--accent)':'var(--border)')+'" stroke-width="'+(active.length||changed?3:1)+'"/><text x="'+x+'" y="'+(base+5)+'" font-weight="700" text-anchor="middle">'+esc(label)+'</text><text x="'+x+'" y="'+(base+34)+'" text-anchor="middle" class="muted">'+esc(node.id)+'</text>';
   active.slice(0,4).forEach((p,j)=>out+='<text x="'+x+'" y="'+(base+59+j*14)+'" text-anchor="middle" fill="var(--accent)" font-size="10" font-weight="650">'+esc(p)+'</text>');
   if(!node.next)out+='<text x="'+x+'" y="'+(base-28)+'" text-anchor="middle" class="muted" font-size="10">next: null</text>';
 }
 return '<div class="muted">Linked nodes · arrows show real references</div><div class="scroller"><svg class="node-graph" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Linked nodes and their pointer arrows">'+out+'</svg></div><p class="muted">Blue: next link · dashed green: random link · gray: previous link. Green outline: changed node.</p>';
}
function heapView(values,label,negate=false){
 let a=values.map(x=>Array.isArray(x)?(negate?-x[0]:x[0]):negate?-x:x),n=a.length;
 if(!n)return '<div class="muted">'+esc(label)+' · empty</div>';
 let depth=Math.floor(Math.log2(n))+1,w=Math.max(270,2**(depth-1)*58),h=depth*65+28;
 const xy=i=>{let d=Math.floor(Math.log2(i+1)),k=i-(2**d-1);return [w*(k+.5)/2**d,28+d*65]};
 let out='';
 a.forEach((v,i)=>{if(i){let [x,y]=xy(i),[px,py]=xy((i-1)>>1);out+='<path d="M'+px+' '+py+' L'+x+' '+y+'" stroke="var(--border)" stroke-width="2"/>'}});
 a.forEach((v,i)=>{let [x,y]=xy(i);out+='<circle cx="'+x+'" cy="'+y+'" r="21" fill="var(--raised)" stroke="'+(i?'var(--border)':'var(--accent)')+'" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle" font-weight="700">'+esc(v)+'</text>'});
 return '<div class="muted">'+esc(label)+' · root: '+esc(a[0])+'</div><div class="scroller"><svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+'">'+out+'</svg></div>';
}
function recursionView(path){
 if(!path?.length)return '';
 return '<div class="muted">Active recursive choices (root → current call)</div><div class="recursion-view">'+path.map((f,i)=>'<div class="recursion-level" style="margin-left:'+Math.min(i,6)*12+'px"><span class="muted">Depth '+i+'</span> <b>'+esc(Object.entries(f.values).map(([k,v])=>k.replace(/_/g," ")+": "+show(v)).join(" · "))+'</b></div>').join('')+'</div>';
}
function indexGraph(nums,state){
 const w=Math.max(340,nums.length*75),y=82,step=w/nums.length;
 let out='<defs><marker id="edge" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="var(--accent)"/></marker></defs>';
 nums.forEach((v,i)=>{let x=(i+.5)*step,tx=(v+.5)*step;let d=i===v?'M'+(x-8)+' '+(y-19)+' C'+(x-35)+' 15,'+(x+35)+' 15,'+(x+8)+' '+(y-19):'M'+x+' '+(y-20)+' Q'+((x+tx)/2)+' '+Math.max(2,y-40-Math.abs(v-i)*12)+' '+tx+' '+(y-20);out+='<path d="'+d+'" fill="none" stroke="var(--accent)" marker-end="url(#edge)"/>'});
 nums.forEach((v,i)=>{let x=(i+.5)*step,p=["slow","fast","entry"].filter(k=>state[k]===i);out+='<rect x="'+(x-22)+'" y="'+(y-20)+'" width="44" height="40" rx="8" fill="var(--raised)" stroke="'+(p.length?'var(--accent)':'var(--border)')+'" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle">'+v+'</text><text x="'+x+'" y="'+(y+38)+'" text-anchor="middle" class="muted">'+i+'</text><text x="'+x+'" y="'+(y+57)+'" text-anchor="middle" font-size="10">'+esc(p.join("/"))+'</text>'});
 return '<div class="muted">Each index points to its stored value</div><div class="scroller"><svg width="'+w+'" height="150" viewBox="0 0 '+w+' 150">'+out+'</svg></div>';
}
function lesson(data){
 let mode="brute",pos=0,trace;let inspected=5;const windowed=/Sliding Window/.test(data.meta.type)||[3,424,209,76].includes(data.meta.id);
 function render(){
 trace=data[mode].events;let step=trace[pos],prev=trace[pos-1]?.state||{},state=step.state;
 $("brute").setAttribute("aria-pressed",mode==="brute");$("fast").setAttribute("aria-pressed",mode==="fast");
 $("step").textContent="Step "+(pos+1)+" of "+trace.length;$("progress").value=pos;$("progress").max=Math.max(1,trace.length-1);
 $("prev").disabled=pos===0;$("next").disabled=pos===trace.length-1;
 let visual="";
 if(step.graph && step.graph.length)visual=nodeGraph(step.graph,state,trace[pos-1]?.graph);
 else if(data.meta.id===42||data.meta.id===11)visual=waterChart(data.args.height,state,data.meta.id,step);
 else if(data.meta.id===380){visual=cells(state.values||[],state,"Dense values list",false)+cells(data.args.operations,state,"Operation sequence",false);}
 else for(let [key,value] of Object.entries(data.args)){if(Array.isArray(value)||typeof value==="string")visual+=cells(state[key]??value,[875,1011,1482].includes(data.meta.id)?{}:state,key,(windowed||[33,153].includes(data.meta.id))&&key!=="t");}
 if(data.meta.id===287&&mode==="fast")visual+=indexGraph(data.args.nums,state);
 if(Array.isArray(state.palindrome))visual+=cells(state.palindrome,{row:state.left,col:state.right},"matrix",false);
 if(data.meta.id===1482&&state.day!==undefined)visual+='<div class="cells">'+data.args.bloomDay.map((x,i)=>'<div class="cell"><span class="value '+(x<=state.day?'window':'')+'">'+(x<=state.day?'✓':'·')+'</span><span class="index">'+x+'</span></div>').join('')+'</div><p>Candidate day '+state.day+' · ready flowers marked ✓</p>';
 if(data.meta.id===1011&&state.capacity!==undefined){let loads=[[]],load=0;for(const x of data.args.weights){if(load+x>state.capacity){loads.push([]);load=0}loads.at(-1).push(x);load+=x}visual+=loads.map((v,i)=>cells(v,{},"Day "+(i+1)+" · load "+v.reduce((a,b)=>a+b,0),false)).join("");}
 if([51,52].includes(data.meta.id)){let cols=state.path||state.cols||[],n=data.args.n;visual+='<div class="matrix" style="grid-template-columns:repeat('+n+',minmax(28px,1fr))">'+Array.from({length:n*n},(_,i)=>{let r=Math.floor(i/n),c=i%n;return '<span class="value '+(cols[r]===c?'selected':(r+c)%2?'window':'')+'">'+(cols[r]===c?'♛':'·')+'</span>'}).join('')+'</div>';}
 if(data.meta.id===622&&Array.isArray(state.buffer)){const b=state.buffer,n=b.length,w=270,r=82;let out="";b.forEach((v,i)=>{let a=(i/n*2-.5)*Math.PI,x=w/2+r*Math.cos(a),y=w/2+r*Math.sin(a),active=i===state.front;out+='<circle cx="'+x+'" cy="'+y+'" r="24" fill="var(--raised)" stroke="'+(active?'var(--accent)':'var(--border)')+'" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle">'+esc(v??"·")+'</text><text x="'+x+'" y="'+(y+37)+'" text-anchor="middle" class="muted">'+i+'</text>'});visual+='<svg width="270" height="270" viewBox="0 0 270 270">'+out+'<text x="135" y="135" text-anchor="middle">Size '+state.size+'</text></svg>';}
 if(Array.isArray(state.buys))visual+=heapView(state.buys,"Buy price max-heap",true);
 if(Array.isArray(state.sells))visual+=heapView(state.sells,"Sell price min-heap");
 if(Array.isArray(state.occupied))visual+=heapView(state.occupied,"Occupied chairs · departure times");
 if(Array.isArray(state.available)&&data.meta.id===1942)visual+=heapView(state.available,"Available chair numbers");
 if(Array.isArray(state.free))visual+=heapView(state.free,"Available room numbers");
 if(Array.isArray(state.busy))visual+=heapView(state.busy,"Busy rooms · finish times");
 if(step.call_path)visual+=recursionView(step.call_path);
 if(Array.isArray(state.heap))visual+=heapView(state.heap,data.meta.id===973?"Max-heap of squared distances":[1046,2208].includes(data.meta.id)?"Max-heap":"Min-heap",[973,1046,2208].includes(data.meta.id));
 if(Array.isArray(state.lower))visual+=heapView(state.lower,"Lower half · max-heap",true);
 if(Array.isArray(state.upper))visual+=heapView(state.upper,"Upper half · min-heap");
 if(data.meta.id===875&&state.hours!==undefined)visual+='<div class="example">Candidate speed: <b>'+esc(state.speed??state.mid)+'</b> bananas/hour · Hours needed: <b>'+esc(state.hours)+'</b> / '+esc(data.args.h)+'</div>';
 if(data.meta.id===42)visual+='<label for="waterIndex">Inspect index</label> <select id="waterIndex">'+data.args.height.map((v,i)=>'<option value="'+i+'" '+(i===inspected?'selected':'')+'>'+i+'</option>').join('')+'</select><p id="waterDetail"></p><div class="example"><b>Physical total:</b> '+data.args.height.reduce((sum,h,i,a)=>sum+Math.min(Math.max(...a.slice(0,i+1)),Math.max(...a.slice(i)))-h,0)+' units · <b>Counted:</b> '+(state.total_water??0)+' units. Each blue band shows its real trapped volume.</div>';
 if(data.meta.id===11&&Number.isInteger(state.left)&&Number.isInteger(state.right)&&state.left<state.right){let width=state.right-state.left,lim=Math.min(data.args.height[state.left],data.args.height[state.right]);visual+='<div class="example">Current walls: width '+width+' × limiting height '+lim+' = <b>'+width*lim+'</b>. Best recorded: '+(state.max_area||0)+'</div>'}
 if(step.done)visual+='<div class="example answer"><b>Final answer: </b>'+esc(show(step.result))+'</div>';
 $("visual").innerHTML=visual;
 if(data.meta.id===42){const report=()=>{let a=data.args.height,i=inspected,lp=Math.max(...a.slice(0,i+1)),rp=Math.max(...a.slice(i));$("waterDetail").textContent="Index "+i+": min("+lp+", "+rp+") − elevation "+a[i]+" = "+(Math.min(lp,rp)-a[i])+" unit(s) of physically trapped water."};$("waterIndex").onchange=()=>{inspected=Number($("waterIndex").value);report()};report()}

 let changed=Object.keys(state).filter(k=>JSON.stringify(state[k])!==JSON.stringify(prev[k])&&!Object.hasOwn(data.args,k));
 const human=k=>k.replace(/_/g," ");
 let working=Object.entries(state).filter(([k,v])=>!Object.hasOwn(data.args,k)||JSON.stringify(v)!==JSON.stringify(data.args[k])).filter(([k,v])=>v!==null&&!["m","n","delta_row","delta_col","original","directions"].includes(k));
 function mini(v,k){
   if(Array.isArray(v) && ["stack","min_stack","incoming","outgoing","first","second"].includes(k))return '<div class="stack-top">TOP</div><div class="stack-view">'+[...v].reverse().map(x=>'<span>'+esc(show(x))+'</span>').join("")+'</div>';
   if(Array.isArray(v)) return '<div class="mini-list">'+v.map(x=>'<span>'+esc(typeof x==="string"?x:show(x))+'</span>').join("")+'</div>';
   if(v && typeof v==="object")return '<div class="mini-map">'+Object.entries(v).map(([k,v])=>'<span><b>'+esc(k)+'</b><i>'+esc(show(v))+'</i></span>').join("")+'</div>';
   return '<span class="metric">'+esc(show(v))+'</span>';
 }
 $("state").innerHTML=working.map(([k,v])=>'<div class="'+(changed.includes(k)?'changed':'')+'"><b>'+esc(human(k))+'</b>'+mini(v,k)+'</div>').join("")||'<div class="muted">Ready: the original input is shown above.</div>';
 $("operation").innerHTML=step.done?'<b class="answer">Result: '+esc(show(step.result))+'</b><p>'+esc(step.logic)+'</p>':'<b>'+esc(step.title)+'</b><p>'+esc(step.logic)+'</p>';
 $("change").textContent=step.phase==="start"?"Choose Next to see the first algorithm action.":step.done?"Completed — the answer is visible above.":step.decision!==undefined?("Decision: "+(step.decision?"condition met":"condition not met")):"";

 }
 $("brute").onclick=()=>{mode="brute";pos=0;render()};$("fast").onclick=()=>{mode="fast";pos=0;render()};$("prev").onclick=()=>{if(pos>0)pos--;render()};$("next").onclick=()=>{if(pos<trace.length-1)pos++;render()};$("reset").onclick=()=>{pos=0;render()};render();
}
