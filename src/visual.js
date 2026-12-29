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
function lesson(data){
 let mode="brute",pos=0,trace;let inspected=5;const windowed=/Sliding Window/.test(data.meta.type)||[3,424,209,76].includes(data.meta.id);
 function render(){
 trace=data[mode].events;let step=trace[pos],prev=trace[pos-1]?.state||{},state=step.state;
 $("brute").setAttribute("aria-pressed",mode==="brute");$("fast").setAttribute("aria-pressed",mode==="fast");
 $("step").textContent="Step "+(pos+1)+" of "+trace.length;$("progress").value=pos;$("progress").max=Math.max(1,trace.length-1);
 $("prev").disabled=pos===0;$("next").disabled=pos===trace.length-1;
 let visual="";
 if(data.meta.id===42||data.meta.id===11)visual=waterChart(data.args.height,state,data.meta.id,step);
 else if(data.meta.id===380){visual=cells(state.values||[],state,"Dense values list",false)+cells(data.args.operations,state,"Operation sequence",false);}
 else for(let [key,value] of Object.entries(data.args)){if(Array.isArray(value)||typeof value==="string")visual+=cells(state[key]??value,state,key,windowed&&key!=="t");}
 if(data.meta.id===42)visual+='<label for="waterIndex">Inspect index</label> <select id="waterIndex">'+data.args.height.map((v,i)=>'<option value="'+i+'" '+(i===inspected?'selected':'')+'>'+i+'</option>').join('')+'</select><p id="waterDetail"></p><div class="example"><b>Physical total:</b> '+data.args.height.reduce((sum,h,i,a)=>sum+Math.min(Math.max(...a.slice(0,i+1)),Math.max(...a.slice(i)))-h,0)+' units · <b>Counted:</b> '+(state.total_water??0)+' units. Each blue band shows its real trapped volume.</div>';
 if(data.meta.id===11&&Number.isInteger(state.left)&&Number.isInteger(state.right)&&state.left<state.right){let width=state.right-state.left,lim=Math.min(data.args.height[state.left],data.args.height[state.right]);visual+='<div class="example">Current walls: width '+width+' × limiting height '+lim+' = <b>'+width*lim+'</b>. Best recorded: '+(state.max_area||0)+'</div>'}
 if(step.done)visual+='<div class="example answer"><b>Final answer: </b>'+esc(show(step.result))+'</div>';
 $("visual").innerHTML=visual;
 if(data.meta.id===42){const report=()=>{let a=data.args.height,i=inspected,lp=Math.max(...a.slice(0,i+1)),rp=Math.max(...a.slice(i));$("waterDetail").textContent="Index "+i+": min("+lp+", "+rp+") − elevation "+a[i]+" = "+(Math.min(lp,rp)-a[i])+" unit(s) of physically trapped water."};$("waterIndex").onchange=()=>{inspected=Number($("waterIndex").value);report()};report()}

 let changed=Object.keys(state).filter(k=>JSON.stringify(state[k])!==JSON.stringify(prev[k])&&!Object.hasOwn(data.args,k));
 const human=k=>k.replace(/_/g," ");
 let working=Object.entries(state).filter(([k,v])=>!Object.hasOwn(data.args,k)||JSON.stringify(v)!==JSON.stringify(data.args[k])).filter(([k,v])=>v!==null&&!["m","n","delta_row","delta_col","original","directions"].includes(k));
 function mini(v){
   if(Array.isArray(v)) return '<div class="mini-list">'+v.map(x=>'<span>'+esc(typeof x==="string"?x:show(x))+'</span>').join("")+'</div>';
   if(v && typeof v==="object")return '<div class="mini-map">'+Object.entries(v).map(([k,v])=>'<span><b>'+esc(k)+'</b><i>'+esc(show(v))+'</i></span>').join("")+'</div>';
   return '<span class="metric">'+esc(show(v))+'</span>';
 }
 $("state").innerHTML=working.map(([k,v])=>'<div class="'+(changed.includes(k)?'changed':'')+'"><b>'+esc(human(k))+'</b>'+mini(v)+'</div>').join("")||'<div class="muted">Ready: the original input is shown above.</div>';
 $("operation").innerHTML=step.done?'<b class="answer">Result: '+esc(show(step.result))+'</b><p>'+esc(step.logic)+'</p>':'<b>'+esc(step.title)+'</b><p>'+esc(step.logic)+'</p>';
 $("change").textContent=step.phase==="start"?"Choose Next to see the first algorithm action.":step.done?"Completed — the answer is visible above.":step.decision!==undefined?("Decision: "+(step.decision?"condition met":"condition not met")):"";

 }
 $("brute").onclick=()=>{mode="brute";pos=0;render()};$("fast").onclick=()=>{mode="fast";pos=0;render()};$("prev").onclick=()=>{if(pos>0)pos--;render()};$("next").onclick=()=>{if(pos<trace.length-1)pos++;render()};$("reset").onclick=()=>{pos=0;render()};render();
}
