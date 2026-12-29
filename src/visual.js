"use strict";
const $=id=>document.getElementById(id);
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const show=x=>typeof x==="string"?JSON.stringify(x):JSON.stringify(x);
function theme(){let root=document.documentElement;let light=root.dataset.theme==="light";root.dataset.theme=light?"dark":"light";$("theme").textContent=light?"☀":"☾";$("theme").setAttribute("aria-label",light?"Switch to light theme":"Switch to dark theme")}
$("theme").onclick=theme;
function pointerNames(state,n,i){return Object.keys(state).filter(k=>/^(left|right|index|other|first|buy|sell|center|scan_left|scan_right|read|write|mid|low|high)$/.test(k)&&state[k]===i&&i>=0&&i<n)}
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
 let left=state.left,right=state.right;if(id===11&&(left===undefined||right===undefined)){left=0;right=n-1;}
 if(id===11&&Number.isInteger(left)&&Number.isInteger(right)&&left<right&&right<n&&left>=0){let level=Math.min(a[left],a[right]);out+='<rect x="'+(15+(left+.5)*gap)+'" y="'+(base-level*scale)+'" width="'+((right-left)*gap)+'" height="'+level*scale+'" fill="var(--water)" opacity=".65" rx="2"/>'}
 a.forEach((v,i)=>{let x=15+(i+.5)*gap;let level=id===42?Math.min(Math.max(...a.slice(0,i+1)),Math.max(...a.slice(i))):v;
 if(id===42&&level>v)out+='<rect x="'+(x-gap/2+1)+'" y="'+(base-level*scale)+'" width="'+(gap-2)+'" height="'+((level-v)*scale)+'" fill="'+(step.counted?.includes(i)?'var(--counted)':'var(--water)')+'" rx="2"><title>Index '+i+': '+(level-v)+' water units</title></rect>';
 let p=pointerNames(state,n,i);let chosen=p.length>0;
 out+='<rect x="'+(x-bar/2)+'" y="'+(base-v*scale)+'" width="'+bar+'" height="'+Math.max(2,v*scale)+'" fill="var(--wall)" stroke="'+(chosen?'var(--accent)':'none')+'" stroke-width="3" rx="2"/><text x="'+x+'" y="'+(base-v*scale-5)+'" text-anchor="middle">'+v+'</text><text x="'+x+'" y="222" text-anchor="middle" class="muted">'+i+'</text><text x="'+x+'" y="240" text-anchor="middle" font-weight="bold">'+esc(p.join('/'))+'</text>';
 });
 return '<div class="scroller"><svg class="chart" viewBox="0 0 '+w+' 255" role="img" aria-label="Elevation bars, water and pointer positions">'+out+'<path d="M15 '+base+' H'+(w-15)+'" stroke="var(--border)"/></svg></div><div class="water-legend"><span><i class="swatch" style="background:var(--wall)"></i>Elevation / wall</span><span><i class="swatch" style="background:var(--water)"></i>'+(id===42?'Physically trapped water':'Current container')+'</span>'+(id===42?'<span><i class="swatch" style="background:var(--counted)"></i>Counted water</span>':'')+'</div>';
}
function explain(line,step){
 if(!line)return "Execution finished. The returned result is shown below.";
 if(line.includes(" # "))return line.split(" # ").slice(1).join(" # ");
 let s=line.trim();
 if(s.startsWith("if ")||s.startsWith("elif ")||s.startsWith("while "))return (step.condition===undefined?"Evaluate the condition.":("Condition is "+(step.condition?"true":"false")+". ")+(step.condition?"Enter this block.":"Skip this block or finish the loop."));
 if(s.startsWith("for "))return "Advance the loop to the next item, or exit it when no items remain.";
 if(s.startsWith("return "))return "Return the computed answer and stop.";
 if(s.startsWith("break"))return "Stop the current loop; no more candidates in it need checking.";
 if(s.startsWith("continue"))return "Skip this iteration and proceed to the next candidate.";
 if(s.includes("total_water += water"))return "Add this index's trapped water to the running total.";
 if(s.includes("limiting_height ="))return "The shorter wall determines the highest water level before overflow.";
 if(s.includes("area = width"))return "Multiply current width by the limiting height to measure this container.";
 if(s.includes("left_max = max"))return "Update the highest boundary encountered from the left.";
 if(s.includes("right_max = max"))return "Update the highest boundary encountered from the right.";
 if(s.includes("water ="))return "Subtract the elevation at the active index from its limiting boundary height.";
 if(s.includes("required_sum ="))return "Compute the earlier prefix sum that would make the difference equal k.";
 if(s.includes("current_sum += number"))return "Include the incoming value in the running sum.";
 if(s.includes("current_sum -= nums[left]"))return "Remove the outgoing value before moving the left boundary.";
 if(s.includes("max_length = max"))return "Compare the current valid length with the best result so far.";
 if(s.includes("max_area = max"))return "Keep the largest area measured so far.";
 if(s.includes("left += 1"))return "Advance the left boundary by one position.";
 if(s.includes("right -= 1"))return "Move the right boundary inward by one position.";
 if(s.includes("+=")||s.includes("-=")||s.includes("*="))return "Update the variable on the left using the value on the right.";
 if(s.includes("="))return "Evaluate the right-hand side and assign it to the variable or location on the left.";
 return "Execute the highlighted statement; inspect the updated state on the next step.";
}
function lesson(data){
 let mode="brute",pos=0,trace,code;let inspected=5;const windowed=/Sliding Window/.test(data.meta.type)||[3,424,209,76].includes(data.meta.id);
 function render(){
 trace=data[mode].trace;code=data[mode].code.split("\n");let step=trace[pos],prev=trace[pos-1]?.state||{},state=step.state;
 $("brute").setAttribute("aria-pressed",mode==="brute");$("fast").setAttribute("aria-pressed",mode==="fast");
 $("step").textContent="Step "+(pos+1)+" of "+trace.length;$("progress").value=pos;$("progress").max=Math.max(1,trace.length-1);
 $("prev").disabled=pos===0;$("next").disabled=pos===trace.length-1;
 let visual="";
 if(data.meta.id===42||data.meta.id===11)visual=waterChart(data.args.height,state,data.meta.id,step);
 else if(data.meta.id===380){visual=cells(state.values||[],state,"Dense values list",false)+cells(data.args.operations,state,"Operation sequence",false);}
 else for(let [key,value] of Object.entries(data.args)){if(Array.isArray(value)||typeof value==="string")visual+=cells(state[key]??value,state,key,windowed&&key!=="t");}
 if(data.meta.id===42)visual+='<label for="waterIndex">Inspect index</label> <select id="waterIndex">'+data.args.height.map((v,i)=>'<option value="'+i+'" '+(i===inspected?'selected':'')+'>'+i+'</option>').join('')+'</select><p id="waterDetail"></p><div class="example"><b>Physical total:</b> 6 units · <b>Counted:</b> '+(state.total_water??0)+' units. Each blue band shows its real trapped volume.</div>';
 if(data.meta.id===11&&Number.isInteger(state.left)&&Number.isInteger(state.right)&&state.left<state.right){let width=state.right-state.left,lim=Math.min(data.args.height[state.left],data.args.height[state.right]);visual+='<div class="example">Current walls: width '+width+' × limiting height '+lim+' = <b>'+width*lim+'</b>. Best recorded: '+(state.max_area||0)+'</div>'}
 $("visual").innerHTML=visual;
 if(data.meta.id===42){const report=()=>{let a=data.args.height,i=inspected,lp=Math.max(...a.slice(0,i+1)),rp=Math.max(...a.slice(i));$("waterDetail").textContent="Index "+i+": min("+lp+", "+rp+") − elevation "+a[i]+" = "+(Math.min(lp,rp)-a[i])+" unit(s) of physically trapped water."};$("waterIndex").onchange=()=>{inspected=Number($("waterIndex").value);report()};report()}
 let changed=Object.keys(state).filter(k=>JSON.stringify(state[k])!==JSON.stringify(prev[k])&&!Object.hasOwn(data.args,k));
 $("state").innerHTML=Object.entries(state).filter(([k,v])=>!Object.hasOwn(data.args,k)||JSON.stringify(v)!==JSON.stringify(data.args[k])).map(([k,v])=>'<div class="'+(changed.includes(k)?'changed':'')+'"><b>'+esc(k)+'</b><code>'+esc(show(v))+'</code></div>').join("")||'<div class="muted">Initial state — no local variables assigned yet.</div>';
 let line=step.line?code[step.line-1]:"";
 $("operation").innerHTML=step.done?'<b class="answer">Returned: '+esc(show(step.result))+'</b>':'<b>Next logic step</b><p><code>'+esc(line?.trim()||"Initialize function")+'</code></p><p>'+esc(data[mode].logic?.[step.line-1]||explain(line,step))+'</p>'+(step.condition!==undefined?'<p><b>Condition:</b> '+(step.condition?'true — follow this branch':'false — skip this branch / finish loop')+'</p>':'');
 $("change").textContent=pos===0?"Ready to execute the first statement.":changed.length?"Changed: "+changed.map(k=>k+" = "+show(state[k])).join(" · "):"No tracked variable changed on the previous statement.";
 $("traceCode").innerHTML=code.map((l,i)=>'<span class="trace-line '+(i+1===step.line?'active':'')+'"><span class="ln">'+(i+1)+'</span>'+esc(l)+'</span>').join("");
 let active=$("traceCode").querySelector(".active");if(active){let parent=$("traceCode");parent.scrollTop=Math.max(0,active.offsetTop-parent.offsetTop-parent.clientHeight/2)}
 }
 $("brute").onclick=()=>{mode="brute";pos=0;render()};$("fast").onclick=()=>{mode="fast";pos=0;render()};$("prev").onclick=()=>{if(pos>0)pos--;render()};$("next").onclick=()=>{if(pos<trace.length-1)pos++;render()};$("reset").onclick=()=>{pos=0;render()};render();
}
