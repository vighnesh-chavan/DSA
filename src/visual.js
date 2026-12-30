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
 if(a.some(Array.isArray)&&(label==="matrix"||label==="board"||label==="grid"||label==="image"||label==="heights"||label==="isConnected"||label==="obstacleGrid"||label==="dungeon"||label==="triangle")){
 let width=Math.max(...a.map(row=>row.length));return '<div class="muted">'+esc(label)+'</div><div class="scroller"><div class="matrix" style="grid-template-columns:repeat('+width+',minmax(44px,1fr))">'+a.flatMap((row,r)=>Array.from({length:width},(_,c)=>c<row.length?row[c]:null).map((v,c)=>'<span class="value '+((r===state.row&&(c===state.col||state.col===undefined))||(state.visited||state.used||state.seen||state.selected||state.component||[]).some?.(v=>Array.isArray(v)&&v[0]===r&&v[1]===c)?'selected':'')+'" title="row '+r+', column '+c+'">'+esc(v===null?'·':show(v))+'</span>')).join('')+'</div></div>';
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
function treeView(nodes,state,prior){
 const by=Object.fromEntries(nodes.map(n=>[n.id,n])),child=new Set(nodes.flatMap(n=>[n.left,n.right]).filter(Boolean)),pos={},seen=new Set;let counter=0,maxDepth=0;
 function visit(id,d){if(!id||seen.has(id))return;seen.add(id);let n=by[id];visit(n.left,d+1);pos[id]=[35+counter++*69,37+d*83];maxDepth=Math.max(maxDepth,d);visit(n.right,d+1)}
 nodes.filter(n=>!child.has(n.id)).forEach(n=>{visit(n.id,0);counter++});nodes.forEach(n=>visit(n.id,0));
 let w=Math.max(345,counter*69),h=100+maxDepth*83,out='';
 const pointers={};for(const [k,v] of Object.entries(state)){if(v?.node)(pointers[v.node]??=[]).push(k)}
 const old=Object.fromEntries((prior||[]).map(n=>[n.id,n]));
 const activeSet=new Set(Object.values(state).filter(v=>v?.node).map(v=>v.node));
 for(let n of nodes){let [x,y]=pos[n.id];for(let c of [n.left,n.right])if(pos[c])out+='<path d="M'+x+' '+y+' L'+pos[c][0]+' '+pos[c][1]+'" stroke="'+(activeSet.has(n.id)&&activeSet.has(c)?'var(--v-orange)':'var(--v-neutral)')+'" stroke-width="2.5"/>'}
 for(let n of nodes){if(n.next&&pos[n.next]){let [x,y]=pos[n.id],[tx,ty]=pos[n.next];out+='<path d="M'+(x+20)+' '+y+' L'+(tx-20)+' '+ty+'" stroke="var(--accent)" stroke-width="2" stroke-dasharray="5 4"/>'}}
 for(let n of nodes){let [x,y]=pos[n.id],p=pointers[n.id]||[],changed=old[n.id]&&JSON.stringify(old[n.id])!==JSON.stringify(n);out+='<circle cx="'+x+'" cy="'+y+'" r="24" fill="'+(changed?'var(--v-success-bg)':'var(--viz-cell)')+'" stroke="'+(changed?'var(--v-green)':p.length?'var(--v-orange)':'var(--v-neutral)')+'" stroke-width="'+(changed||p.length?3:2)+'"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle" font-weight="700">'+esc(n.value)+'</text><text x="'+x+'" y="'+(y+42)+'" text-anchor="middle" font-size="12">'+esc(p.join("/"))+'</text>'}
 return '<div class="muted">Binary tree · highlighted nodes are current references</div><div class="scroller"><svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Binary tree with current node pointers">'+out+'</svg></div>';
}
function networkView(nodes,state){
 let w=Math.max(320,nodes.length*46),h=Math.max(260,w*.7),pos={},out='';
 nodes.forEach((n,i)=>{let a=(i/nodes.length*2-.5)*Math.PI;pos[n.id]=[w/2+(w/2-32)*Math.cos(a),h/2+(h/2-32)*Math.sin(a)]});
 const active=new Set(Object.values(state).filter(v=>v?.node).map(v=>v.node));let drawn=new Set;
 for(let n of nodes)for(let v of n.neighbors||[]){if(!pos[v])continue;let key=[n.id,v].sort().join(":");if(drawn.has(key))continue;drawn.add(key);out+='<path d="M'+pos[n.id].join(' ')+' L'+pos[v].join(' ')+'" stroke="var(--border)" stroke-width="2"/>'}
 for(let n of nodes){let [x,y]=pos[n.id];out+='<circle cx="'+x+'" cy="'+y+'" r="21" fill="var(--raised)" stroke="'+(active.has(n.id)?'var(--accent)':'var(--border)')+'" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle">'+esc(n.value)+'</text>'}
 return '<div class="muted">Network connections</div><div class="scroller"><svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+out+'</svg></div>';
}
function graphLesson(data,state){
 let a=data.args,id=data.meta.id,labels=[],edges=[],directed=false;
 if([207,210].includes(id)){labels=Array.from({length:a.numCourses},(_,i)=>i);edges=a.prerequisites.map(([x,y])=>[y,x]);directed=true}
 else if([1971,310,1319,2316,1192,1334,1557].includes(id)){labels=Array.from({length:a.n},(_,i)=>i);edges=a.edges||a.connections;directed=id===1557}
 else if(id===547||id===924){let g=a.isConnected||a.graph;labels=g.map((_,i)=>i);edges=g.flatMap((row,u)=>row.flatMap((v,i)=>v&&i>u?[[u,i]]:[]))}
 else if(id===399){labels=[...new Set(a.equations.flat())];edges=a.equations.map((e,i)=>[...e,a.values[i]]);directed=true}
 else if(id===332){labels=[...new Set(a.tickets.flat())];edges=a.tickets;directed=true}
 else if(id===1722){labels=a.source.map((_,i)=>i);edges=a.allowedSwaps}
 else if(id===1579){labels=Array.from({length:a.n},(_,i)=>i+1);edges=a.edges.map(([t,u,v])=>[u,v,'type '+t])}
 else if(id===990){labels=[...new Set(a.equations.flatMap(e=>[e[0],e[3]]))];edges=a.equations.map(e=>[e[0],e[3],e.slice(1,3)])}
 else if(id===947){labels=a.stones.map((_,i)=>i);edges=a.stones.flatMap((x,i)=>a.stones.flatMap((y,j)=>j>i&&(x[0]===y[0]||x[1]===y[1])?[[i,j]]:[]))}
 else if(id===815){labels=a.routes.map((_,i)=>'Bus '+i);edges=a.routes.flatMap((x,i)=>a.routes.flatMap((y,j)=>j>i&&x.some(v=>y.includes(v))?[[labels[i],labels[j]]]:[]))}
 else if(id===2115){labels=[...new Set([...a.recipes,...a.ingredients.flat()])];edges=a.ingredients.flatMap((items,i)=>items.map(v=>[v,a.recipes[i]]));directed=true}
 else if(id===1697){labels=Array.from({length:a.n},(_,i)=>i);edges=a.edgeList}
 else if(id===1462){labels=Array.from({length:a.numCourses},(_,i)=>i);edges=a.prerequisites;directed=true}
 else if(id===2050){labels=Array.from({length:a.n},(_,i)=>i+1);edges=a.relations;directed=true}
 else if(id===2092){labels=Array.from({length:a.n},(_,i)=>i);edges=a.meetings.filter(e=>state.time===undefined||e[2]===state.time)}
 else if(id===1129){labels=Array.from({length:a.n},(_,i)=>i);edges=[...a.redEdges.map(e=>[...e,"red"]),...a.blueEdges.map(e=>[...e,"blue"])];directed=true}
 else if(id===684){labels=Array.from({length:a.edges.length},(_,i)=>i+1);edges=a.edges}
 else if(id===743){labels=Array.from({length:a.n},(_,i)=>i+1);edges=a.times;directed=true}
 else if(id===787){labels=Array.from({length:a.n},(_,i)=>i);edges=a.flights;directed=true}
 else if(id===797||id===847){labels=a.graph.map((_,i)=>i);edges=a.graph.flatMap((ns,u)=>ns.map(v=>[u,v]));directed=true}
 else if(id===886){labels=Array.from({length:a.n},(_,i)=>i+1);edges=a.dislikes}
 else if(id===841){labels=a.rooms.map((_,i)=>i);edges=a.rooms.flatMap((ns,u)=>ns.map(v=>[u,v]));directed=true}
 else if(id===1376){labels=Array.from({length:a.n},(_,i)=>i);edges=a.manager.flatMap((boss,i)=>boss<0?[]:[[boss,i,a.informTime[boss]]]);directed=true}
 else if(id===1514){labels=Array.from({length:a.n},(_,i)=>i);edges=a.edges.map(([u,v],i)=>[u,v,a.succProb[i]])}
 else if(id===785){labels=a.graph.map((_,i)=>i);edges=a.graph.flatMap((ns,u)=>ns.filter(v=>u<v).map(v=>[u,v]))}
 else if(id===127||id===433){labels=[...new Set([a.beginWord??a.startGene,...(a.wordList??a.bank)])];edges=labels.flatMap((x,i)=>labels.slice(i+1).filter(y=>Array.from(x).filter((c,j)=>c!==y[j]).length===1).map(y=>[x,y]))}
 else return "";
 const w=Math.max(320,labels.length*52),h=Math.max(260,w*.72),pos={};labels.forEach((n,i)=>{let a=(i/labels.length*2-.5)*Math.PI;pos[n]=[w/2+(w/2-37)*Math.cos(a),h/2+(h/2-37)*Math.sin(a)]});
 const current=[state.node,state.course,state.source,state.target,state.neighbor,state.dependent,state.a,state.b,state.word,state.candidate,state.u,state.v,state.city,state.vertex,state.parent_node,state.recipe,state.stop].filter(x=>x!==undefined);
 let out='<defs><marker id="garr" markerWidth="7" markerHeight="7" refX="7" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="var(--accent)"/></marker></defs>';
 for(let [u,v,weight] of edges){let [x,y]=pos[u],[tx,ty]=pos[v],d=Math.hypot(tx-x,ty-y)||1,dx=(tx-x)/d,dy=(ty-y)/d;out+='<path d="M'+(x+dx*23)+' '+(y+dy*23)+' L'+(tx-dx*23)+' '+(ty-dy*23)+'" stroke="'+(current.includes(u)&&current.includes(v)?'var(--v-orange)':weight==='red'?'#e47878':weight==='blue'?'var(--v-blue)':'var(--v-neutral)')+'" stroke-width="2.5" '+(directed?'marker-end="url(#garr)"':'')+'/>';if(weight!==undefined)out+='<text x="'+((x+tx)/2)+'" y="'+((y+ty)/2-4)+'" text-anchor="middle" font-size="12">'+weight+'</text>'}
 for(let n of labels){let [x,y]=pos[n],color=state.color?.[n],done=[state.completed,state.order,state.seen,state.visited,state.known,state.infected,state.reached].some(x=>Array.isArray(x)&&x.includes(n));let fill=color===0?'var(--v-success-bg)':color===1?'var(--v-water)':done?'var(--v-success-bg)':'var(--viz-cell)';out+='<circle cx="'+x+'" cy="'+y+'" r="23" fill="'+fill+'" stroke="'+(current.includes(n)?'var(--v-orange)':done?'var(--v-green)':'var(--v-neutral)')+'" stroke-width="3"/><text x="'+x+'" y="'+(y+5)+'" font-size="14" text-anchor="middle">'+esc(n)+'</text>';let label=state.distance?.[n]??state.indegree?.[n]??(id===1514?state.best?.[n]:undefined);if(label!==undefined)out+='<text x="'+x+'" y="'+(y+37)+'" text-anchor="middle" font-size="11">'+esc(label)+'</text>'}
 return '<div class="muted">'+(directed?'Directed graph':'Undirected graph')+'</div><div class="scroller"><svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+out+'</svg></div>';
}
function trieView(root,kind){
 const nodes=[],links=[];let next=0,maxDepth=0;
 function walk(obj,depth,char,parent){let id=next++;const node={id,depth,char,end:!!obj["#"]||(kind===820&&Object.keys(obj).length===0),total:obj.total,x:0};nodes.push(node);maxDepth=Math.max(maxDepth,depth);if(parent!==null)links.push([parent,id]);const children=Object.keys(obj).filter(k=>k!=="#"&&obj[k]&&typeof obj[k]==="object");if(!children.length)node.x=next*45;else{let ids=children.map(k=>walk(obj[k],depth+1,k,id));node.x=ids.reduce((sum,id)=>sum+nodes[id].x,0)/ids.length}return id;}
 walk(root,0,"root",null);let w=Math.max(320,...nodes.map(n=>n.x+35)),h=(maxDepth+1)*65+20,out="";
 for(let [a,b] of links){let p=nodes[a],q=nodes[b];out+='<path d="M'+p.x+' '+(30+p.depth*65)+' L'+q.x+' '+(30+q.depth*65)+'" stroke="var(--border)" stroke-width="2"/>'}
 for(let n of nodes)out+='<circle cx="'+n.x+'" cy="'+(30+n.depth*65)+'" r="19" fill="var(--raised)" stroke="'+(n.end?'var(--green)':'var(--border)')+'" stroke-width="2"/><text x="'+n.x+'" y="'+(35+n.depth*65)+'" text-anchor="middle" font-size="12">'+esc(n.char)+(n.total!==undefined?" · "+n.total:"")+'</text>';
 return '<div class="muted">Trie · '+(kind===677?'node labels include aggregate prefix totals':'green outline marks complete words or encoded suffix leaves')+'</div><div class="scroller"><svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+out+'</svg></div>';
}
