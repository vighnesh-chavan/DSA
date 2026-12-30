/* Teaching-focused renderer. Every view is derived from verified algorithm events.
   No source lines or executable code are displayed in the interaction. */
const palette=['green','orange','blue','purple','pink'];
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const nameOf=k=>({previous:'prev',current:'curr',next_node:'next node',max_area:'Max area',total_water:'Total water',max_length:'Best length',current_sum:'Current sum',max_sum:'Best sum',min_price:'Lowest price',max_profit:'Best profit',dp:'DP table',bit:'Fenwick tree',seen:'Visited',last_seen:'Last seen at index',parent:'Parent / representative',answer:'Answer',results:'Operation results',group_prev:'Group predecessor',group_next:'Group boundary',kth_node:'kth node',left_max:'Left maximum',right_max:'Right maximum',left:'Left',right:'Right',mid:'Midpoint',min_stack:'Minimum stack',remaining:'Remaining',tails:'Smallest tails',prefix:'Prefix totals',suffix:'Suffix totals',order:'Order',counts:'Frequency',first_index:'First occurrence',required:'Required counts',window_counts:'Window counts'})[k]||k.replace(/_/g,' ');
const val=v=>v===null?'None':v===undefined?'—':v?.node?String(v.value)+(typeof v.key!=='undefined'?' (key '+v.key+')':''):Array.isArray(v)?v.map(x=>typeof x==='object'&&x!==null?val(x):String(x??'None')).join(', '):typeof v==='object'?Object.entries(v).map(([k,x])=>k+': '+val(x)).join(' · '):String(v);
const pcolor=k=>['left','previous','slow','list1','first','head','read','buy','low'].includes(k)?'green':['right','current','fast','list2','second','write','sell','high','node','index','row','col'].includes(k)?'orange':['next_node','group_next','mid','tail','next_first','next_second','kth_node'].includes(k)?'blue':'purple';
const shade=c=>'var(--v-'+c+')';
const legend=(items)=>'<div class="diagram-legend">'+items.map(([c,t])=>'<span><i style="background:'+shade(c)+'"></i>'+esc(t)+'</span>').join('')+'</div>';
const block=(label,inner,sub='')=>'<div class="diagram-block"><div class="diagram-heading"><b>'+esc(label)+'</b>'+(sub?'<small>'+esc(sub)+'</small>':'')+'</div>'+inner+'</div>';
const scalar=(label,value,color='blue',delta='')=>'<div class="stat-tile" style="--tile-accent:'+shade(color)+'"><small>'+esc(label)+'</small><strong>'+esc(val(value))+'</strong>'+(delta?'<span class="stat-delta">'+esc(delta)+'</span>':'')+'</div>';
const svgWrap=(w,h,body,label,min=w)=>'<div class="diagram-scroll"><svg class="diagram-svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" style="min-width:'+Math.min(min,1000)+'px" role="img" aria-label="'+esc(label)+'">'+body+'</svg></div>';
const defs=()=>'<defs>'+['green','orange','blue','purple','neutral'].map(c=>'<marker id="arrow-'+c+'" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto-start-reverse"><path d="M0 0 L7 3.5 L0 7 Z" fill="'+shade(c)+'"/></marker>').join('')+'</defs>';
const txt=(x,y,content,color='var(--text)',size=16,weight=600,anchor='middle')=>'<text x="'+x+'" y="'+y+'" fill="'+color+'" font-size="'+size+'" font-weight="'+weight+'" text-anchor="'+anchor+'">'+esc(content)+'</text>';
const arrow=(d,c='neutral',dash=false,width=2.5)=>'<path d="'+d+'" fill="none" stroke="'+shade(c)+'" stroke-width="'+width+'" '+(dash?'stroke-dasharray="5 5" ':'')+'marker-end="url(#arrow-'+c+')"/>';
const isNum=x=>Number.isFinite(x);
function arrayPointers(s,key,id,n){
 let keys=['left','right','index','other','first','second','buy','sell','center','read','write','mid','low','high','marker','diagonal','start','end','i','j','kth','position','previous','split','peak','top','bottom','last','next_index','scan','current_index','left_index','right_index'];
 // Only indices relevant to this input; never reuse a numeric search bound as an array index.
 if(['operations','queries','wordDict','dictionary','edges','prerequisites','flights','times','intervals','points','courses','clips','meetings','envelopes'].includes(key))return {};
 if([875,1011,1482,69,410,1283,2187,1552].includes(id))keys=keys.filter(k=>!['left','right','low','high','mid','start','end'].includes(k));
 if(['s1','word1','text1','nums1','l1'].includes(key))keys=keys.filter(k=>!['j','right','second'].includes(k));
 if(['s2','word2','text2','nums2','l2','t'].includes(key))keys=keys.filter(k=>!['i','left','first'].includes(k));
 const result={};keys.forEach(k=>{let x=s[k];if(Number.isInteger(x)&&x>=0&&x<n)(result[x]??=[]).push(k)});
 return result;
}
function strip(values,label,opts={}){
 const a=typeof values==='string'?Array.from(values):values;if(!Array.isArray(a))return '';
 const p=opts.pointers||{},prev=opts.prior||[],range=opts.range,visited=opts.visited||[],dim=opts.dimOutside;
 const active=Object.keys(p).length>0;
 const content=a.length?'<div class="diagram-scroll"><div class="array-strip">'+a.map((v,i)=>{
  let ps=p[i]||[],inRange=range&&i>=range[0]&&i<=range[1],changed=Array.isArray(prev)&&i<prev.length&&!same(v,prev[i]),fresh=opts.compare&&i>=prev.length;
  let color=ps.length?pcolor(ps[0]):changed||fresh||visited.includes(i)?'green':inRange?'blue':'neutral';
  let classes=['array-cell',inRange?'in-range':'',ps.length?'pointed':'',changed||fresh?'updated':'',dim&&range&&!inRange?'dimmed':''].join(' ');
  return '<div class="'+classes+'" style="--cell-accent:'+shade(color)+'"><div class="pointer-labels">'+ps.map(k=>'<span style="color:'+shade(pcolor(k))+'">'+esc(nameOf(k))+'<i>↓</i></span>').join('')+'</div><div class="array-value">'+esc(v===' '?'␠':val(v))+'</div><small class="array-index">'+(opts.indices===false?'':i)+'</small></div>';
 }).join('')+'</div></div>':'<div class="empty-state">Empty</div>';
 let sub=range?'Selected '+range[0]+'–'+range[1]+' · '+(range[1]-range[0]+1)+' positions':opts.sub||'';
 return block(label,content,sub);
}
function matrixView(a,label,state,prior=[],opts={}){
 if(!Array.isArray(a)||!a.some(Array.isArray))return '';
 let R=a.length,C=Math.max(...a.map(x=>Array.isArray(x)?x.length:1)),r=opts.row??state.row??state.r,c=opts.col??state.col??state.c;
 if(opts.dp){r=opts.row??state.row??state.i??state.left;c=opts.col??state.col??state.j??state.right}
 let coord=Array.isArray(state.cell)?state.cell:Array.isArray(state.position)?state.position:null;if(coord?.length===2&&!opts.dp){r=coord[0];c=coord[1]}
 const visited=[state.visited,state.used,state.seen,state.component,state.path,state.selected].filter(Array.isArray).flat(1).filter(x=>Array.isArray(x)&&x.length===2);
 let html='<div class="diagram-scroll"><div class="teaching-matrix" style="grid-template-columns:30px repeat('+C+',minmax(45px,max-content))"><span></span>'+Array.from({length:C},(_,i)=>'<span class="axis">'+esc(opts.cols?.[i]??i)+'</span>').join('');
 a.forEach((row,i)=>{html+='<span class="axis">'+esc(opts.rows?.[i]??i)+'</span>';for(let j=0;j<C;j++){
 let v=row[j],empty=j>=row.length,focus=i===r&&j===c,depends=opts.dependencies&&Number.isInteger(r)&&Number.isInteger(c)&&((i===r-1&&j===c)||(i===r&&j===c-1)||(i===r-1&&j===c-1)),done=visited.some(x=>x[0]===i&&x[1]===j),changed=prior[i]&& !same(prior[i][j],v);
 let cl=focus?'matrix-focus':changed?'matrix-updated':done?'matrix-visited':depends?'matrix-neighbor':'';
 html+='<div class="matrix-tile '+cl+(empty?' matrix-empty':'')+'" title="Row '+i+', column '+j+'">'+(empty?'':esc(val(v)))+'</div>';
 }});
 html+='</div></div>';
 let sub=Number.isInteger(r)&&Number.isInteger(c)?'Active cell ('+r+', '+c+')':'';
 return block(label,html+(opts.dp?legend([['orange','Current cell'],['green','Changed value'],...(opts.dependencies?[['blue','Predecessor cells']]:[])]):legend([['orange','Current cell'],['green','Visited / changed']])),sub);
}
function waterV2(a,s,id,step,mode){
 let n=a.length,w=Math.max(500,n*59+66),base=206,gap=(w-70)/n,scale=158/Math.max(1,...a),x=i=>35+(i+.5)*gap,y=h=>base-h*scale;
 let l=s.left,r=s.right,valid=Number.isInteger(l)&&Number.isInteger(r)&&l<r&&r<n;
 let out=defs(),idx=id===42?(s.index??step.activeIndex??((step.counted||[]).at(-1))):null;
 const levels=a.map((v,i)=>Math.min(Math.max(...a.slice(0,i+1)),Math.max(...a.slice(i))));
 for(let v=0;v<=Math.max(...a);v+=Math.max(1,Math.ceil(Math.max(...a)/4)))out+='<line x1="22" y1="'+y(v)+'" x2="'+(w-22)+'" y2="'+y(v)+'" stroke="var(--border)" stroke-dasharray="3 5" opacity=".6"/>';
 if(id===11&&valid){let lim=Math.min(a[l],a[r]);out+='<rect x="'+x(l)+'" y="'+y(lim)+'" width="'+(x(r)-x(l))+'" height="'+lim*scale+'" fill="var(--v-water)" rx="2"/>'+txt((x(l)+x(r))/2,y(lim)+17,'water level '+lim,'var(--v-blue)',13,700);}
 if(id===42){a.forEach((v,i)=>{let units=levels[i]-v;if(units>0){let done=step.counted?.includes(i);out+='<rect x="'+(x(i)-gap*.47)+'" y="'+y(levels[i])+'" width="'+gap*.94+'" height="'+units*scale+'" fill="'+(done?'var(--v-counted)':'var(--v-water)')+'" stroke="var(--v-blue)" stroke-width="1" rx="3"/>';out+=txt(x(i),y(levels[i])+Math.min(20,units*scale*.65),units,done?'white':'var(--v-blue)',14,700)}});}
 a.forEach((v,i)=>{
  let c=i===l?'green':i===r?'orange':i===idx?'orange':'neutral',active=c!=='neutral',dim=id===11&&mode==='fast'&&valid&&(i<l||i>r);
  let bar=id===11?9:gap*.72;
  out+='<rect x="'+(x(i)-bar/2)+'" y="'+y(v)+'" width="'+bar+'" height="'+Math.max(3,v*scale)+'" rx="'+(id===11?4:3)+'" fill="'+(active?shade(c):'var(--wall)')+'" opacity="'+(dim?.24:1)+'"/>';
  out+=txt(x(i),y(v)-9,v,active?shade(c):'var(--text)',19,700);
  out+=txt(x(i),base+25,i,dim?'var(--muted)':'var(--text)',14,500);
  let labels=[];if(i===l)labels.push('L');if(i===r)labels.push('R');if(i===idx)labels.push('count');
  if(labels.length)out+=txt(x(i),base+47,labels.join(' / '),shade(c),15,750);
 });
 out+='<line x1="20" y1="'+base+'" x2="'+(w-20)+'" y2="'+base+'" stroke="var(--v-neutral)" stroke-width="1.4"/>';
 if(id===11&&valid&&mode==='fast'&&!step.done){let m=a[l]<a[r]?l:r,dir=m===l?1:-1;out+=arrow('M'+x(m)+' '+(base+67)+' L'+(x(m)+dir*gap*.67)+' '+(base+67),m===l?'green':'orange',false,3);}
 if(id===11&&valid){out+='<path d="M'+x(l)+' '+(base+83)+' v7 H'+x(r)+' v-7" fill="none" stroke="var(--v-blue)" stroke-width="1.5"/>'+txt((x(l)+x(r))/2,base+106,'width = '+(r-l),'var(--v-blue)',13,650);}
 const h=id===11?base+116:base+60;
 return block(id===11?'Water between the selected walls':'Actual trapped water above each elevation',svgWrap(w,h,out,id===11?'Container with selected left and right walls':'Elevation and physical water units',Math.min(w,n*40+34))+legend(id===11?[['green','Left pointer'],['orange','Right pointer'],['blue','Water / width']]:[['blue','Physical water'],['green','Processed water is dark blue'],['orange','Current endpoint']]));
}
function nodeViewV2(nodes,s,prior,data,step,mode){
 const id=data.meta.id,old=Object.fromEntries((prior||[]).map(n=>[n.id,n])),by=Object.fromEntries(nodes.map(n=>[n.id,n]));
 const initial=data.brute.events[0].graph||data.fast.events[0].graph||[],orig=new Set(initial.map(n=>n.id));
 let ordered=[...nodes],rows=[];
 if(id===146&&s.head?.node){let seen=new Set(),a=[],n=by[s.head.node];while(n&&!seen.has(n.id)){a.push(n);seen.add(n.id);n=by[n.next]}rows.push(a);let detached=nodes.filter(n=>!seen.has(n.id));if(detached.length)rows.push(detached);}
 else if(id===138){rows=[nodes.filter(n=>orig.has(n.id)),nodes.filter(n=>!orig.has(n.id))].filter(r=>r.length)}
 else{
  // Keep original node positions stable. The changed links, not shifting values, show reversal.
  let dummy=s.dummy?.node||s.group_prev?.node&& !orig.has(s.group_prev.node)?s.dummy?.node||s.group_prev?.node:null;
  if(dummy&&by[dummy])ordered=[by[dummy],...nodes.filter(n=>n.id!==dummy)];
  const heads=['head','list1','list2','headA','headB','l1','l2'].map(k=>data.fast.events[0].state[k]?.node).filter(Boolean);
  if(heads.length>1){let seen=new Set();for(let h of heads){let chain=[],n=initial.find(x=>x.id===h);while(n&&!seen.has(n.id)&&by[n.id]){seen.add(n.id);chain.push(by[n.id]);n=initial.find(x=>x.id===n.next)}if(chain.length)rows.push(chain)}let rest=ordered.filter(n=>!seen.has(n.id));if(rest.length)rows.push(rest)}
  else rows=[ordered];
 }
 rows=rows.flatMap(r=>{let chunks=[];for(let i=0;i<r.length;i+=8)chunks.push(r.slice(i,i+8));return chunks});
 let max=Math.max(1,...rows.map(r=>r.length)),w=Math.max(420,max*96+128),spacing=134,h=rows.length*spacing+9,coords={},np={};
 rows.forEach((row,j)=>row.forEach((n,i)=>{coords[n.id]=[w/2+(i-(row.length-1)/2)*96,66+j*spacing]}));
 const ptrs=Object.entries(s).filter(([k,v])=>v?.node&&coords[v.node]&&k!=='head'&&k!=='dummy');
 if(s.head?.node&&coords[s.head.node]&&id!==206)ptrs.unshift(['head',s.head]);
 if(id===206&&step.done){let newHead=mode==='fast'?s.previous:initial.at(-1);if(newHead){let ref=newHead.node?newHead:{node:newHead.id,value:newHead.value};if(!ptrs.some(([k])=>k==='new head'))ptrs.push(['new head',ref])}}
 if(id===206&&mode==='fast'&&step.phase==='start'&&s.head?.node&&!ptrs.some(([k])=>k==='current'))ptrs.push(['current',s.head]);
 if(id===206&&mode==='brute'&&!step.done&&Number.isInteger(s.index)&&s.nodes?.[s.index]?.node)ptrs.push(['rewire',s.nodes[s.index]]);
 ptrs.forEach(([k,v])=>(np[v.node]??=[]).push(k));
 let reversed=new Set();if(id===206&&orig.size){for(const n of nodes){let o=initial.find(x=>x.id===n.id);if(o&&o.next!==n.next)reversed.add(n.id)}}
 const visited=new Set((Array.isArray(s.seen)?s.seen:[]).filter(x=>x?.node).map(x=>x.node));
 let out=defs();
 const explicitNone=id===206&&mode==='fast',leftNull=34,rightNull=w-34,baseY=66;
 // None is a reference target, not an allocated dummy node.
 const nullBox=(x,roles)=>{let h='<rect x="'+(x-25)+'" y="'+(baseY-13)+'" width="50" height="26" rx="6" fill="var(--viz-cell)" stroke="var(--v-neutral)" stroke-dasharray="3 3"/>'+txt(x,baseY+5,'None','var(--muted)',13,650);roles.forEach((k,i)=>{let top=i%2===0,y=top?baseY-31:baseY+40,c=pcolor(k);h+=txt(x,y,nameOf(k),shade(c),13,750)+arrow(top?'M'+x+' '+(y+4)+' L'+x+' '+(baseY-15):'M'+x+' '+(y-12)+' L'+x+' '+(baseY+15),c,k==='next_node',1.7)});return h};
 if(explicitNone&&(!s.previous?.node||reversed.size))out+=nullBox(leftNull,!s.previous?.node?['previous']:[]);
 if(explicitNone&&(nodes.some(n=>n.next===null&&!reversed.has(n.id))||!s.current?.node&&step.phase!=='start'))out+=nullBox(rightNull,step.phase!=='start'&&!s.current?.node?['current',...(!s.next_node?.node?['next_node']:[])]:[]);
 const collected=new Set(id===206&&mode==='brute'&&Array.isArray(s.nodes)?s.nodes.map(v=>v?.node):[]);
 for(const n of nodes){let [x,y]=coords[n.id];for(let kind of ['next','prev','random']){
  let dest=n[kind],target=coords[dest],changed=old[n.id]&&old[n.id][kind]!==dest,c=kind==='random'?'purple':kind==='prev'?'neutral':changed||reversed.has(n.id)?'green':'blue';
  if(!target){if(kind==='next'&&dest===null){let dir=reversed.has(n.id)?-1:1;let end=explicitNone?(dir===-1?leftNull+27:rightNull-27):x+dir*52;out+=arrow('M'+(x+dir*30)+' '+y+' L'+end+' '+y,c,false,2);if(!explicitNone)out+=txt(end+dir*3,y+18,'None','var(--muted)',11,500,dir===1?'start':'end');}continue;}
  let [tx,ty]=target,dx=tx-x,dy=ty-y,d;
  if(dx===0&&dy===0)d='M'+(x-12)+' '+(y-27)+' C'+(x-50)+' '+(y-67)+' '+(x+50)+' '+(y-67)+' '+(x+12)+' '+(y-27);
  else if(dy===0&&Math.abs(dx)<=106&&kind==='next')d='M'+(x+Math.sign(dx)*30)+' '+y+' L'+(tx-Math.sign(dx)*32)+' '+ty;
  else if(dy===0){let height=kind==='prev'?45:kind==='random'?-43:Math.sign(dx)>0?-38:48;d='M'+x+' '+(y+Math.sign(height)*26)+' Q'+((x+tx)/2)+' '+(y+height-Math.sign(-height)*Math.min(24,Math.abs(dx)*.07))+' '+tx+' '+(ty+Math.sign(height)*28);}
  else d='M'+(x+Math.sign(dx||1)*30)+' '+y+' C'+(x+Math.sign(dx||1)*47)+' '+y+' '+(tx-Math.sign(dx||1)*47)+' '+ty+' '+(tx-Math.sign(dx||1)*32)+' '+ty;
  out+=arrow(d,c,kind!=='next',changed?3.7:2.4);
 }}
 for(const n of nodes){let [x,y]=coords[n.id],ps=np[n.id]||[],c=reversed.has(n.id)||visited.has(n.id)?'green':ps.length?pcolor(ps[0]):'neutral',filled=reversed.has(n.id)||visited.has(n.id);let label=n.key!==undefined?n.key+': '+n.value:String(n.value);if(collected.has(n.id)&&!reversed.has(n.id)&&!ps.length)c='blue';
  out+='<rect x="'+(x-30)+'" y="'+(y-25)+'" width="60" height="50" rx="10" fill="'+(filled?'var(--v-success-bg)':'var(--viz-cell)')+'" stroke="'+shade(c)+'" stroke-width="'+(ps.length?3:2)+'"/>'+txt(x,y+7,label,'var(--text)',label.length>6?13:21,750);
  if(collected.has(n.id)&&!reversed.has(n.id)&&!step.done)out+=txt(x,y+39,'saved',shade('blue'),10,650);
  if(n.key!==undefined||id===138||label.length>6)out+=txt(x,y+40,id===138?(orig.has(n.id)?'original':'copy')+' '+n.id:'','var(--muted)',10,500);
  ps.slice(0,4).forEach((k,j)=>{let top=j%2===0,offset=Math.floor(j/2)*19,py=top?y-40-offset:y+52+offset,c=pcolor(k);out+=txt(x,py,nameOf(k),shade(c),12,750);out+=arrow(top?'M'+x+' '+(py+4)+' L'+x+' '+(y-29):'M'+x+' '+(py-12)+' L'+x+' '+(y+30),c,k==='next_node',1.7);});
 }
 let sub=id===206?'Node values stay fixed; arrows are the actual next references.':id===138?'Original and cloned nodes occupy separate rows.':'Arrows connect node identities, not just matching values.';
 return block(id===206?'Reverse the linked list':id===146?'Least recent → most recent':id===138?'Original and independent copy':'Live node connections',svgWrap(w,h,out,'Linked list nodes, live arrows, and pointer positions',Math.min(w,max*68+65))+legend(id===206?[['green','Reversed links / prev'],['orange','curr'],['blue',mode==='fast'?'Saved next':'Collected reference']]:[['green','Changed / visited'],['orange','Active pointer'],['blue','Next reference'],['purple','Other reference']]),sub);
}
function mapView(obj,label,prior={},active){
 if(!obj||typeof obj!=='object'||Array.isArray(obj)||obj.node)return '';
 const entries=Object.entries(obj);
 return block(label,entries.length?'<div class="map-grid">'+entries.map(([k,v])=>'<div class="map-entry '+(!same(prior?.[k],v)?'new-entry':'')+(String(active)===k?' active-entry':'')+'"><span>'+esc(k)+'</span><i>→</i><b>'+esc(val(v))+'</b></div>').join('')+'</div>':'<div class="empty-state">No entries yet</div>','Key → value');
}
function pile(values,label,prior=[],queue=false,source=null){
 if(!Array.isArray(values))return '';
 const a=queue?values:[...values].reverse();
 const cells=a.map((v,i)=>{let raw=queue?i:values.length-1-i,changed=!same(prior[raw],v),desc=source&&Number.isInteger(v)&&v>=0&&v<source.length?'index '+v+' · value '+source[v]:val(v);return '<div class="pile-item '+(changed?'pile-new':'')+'">'+esc(desc)+'</div>'});
 return block(label,'<div class="'+(queue?'queue-lane':'stack-tower')+'"><small class="pile-end">'+(queue?'FRONT →':'TOP ↓')+'</small>'+(cells.length?cells.join(queue?'<span class="queue-arrow">→</span>':''):'<span class="empty-state">Empty</span>')+(queue?'<small class="pile-end">← BACK</small>':'<small class="pile-end">BOTTOM</small>')+'</div>');
}
function intervalView(sets,title){
 let all=sets.flatMap(s=>s.values).filter(a=>Array.isArray(a)&&a.length===2&&a.every(isNum));if(!all.length)return '';
 let lo=Math.min(...all.map(a=>a[0])),hi=Math.max(...all.map(a=>a[1])),w=520,x=v=>54+(v-lo)*420/Math.max(1,hi-lo),y=30,body='';
 const ticks=[...new Set(all.flat())].sort((a,b)=>a-b);
 ticks.forEach(t=>{body+='<line x1="'+x(t)+'" y1="15" x2="'+x(t)+'" y2="'+(all.length*31+sets.length*28+32)+'" stroke="var(--border)" stroke-dasharray="3 4"/>';});
 sets.forEach(set=>{if(!set.values.length)return;body+=txt(10,y,set.label,shade(set.color),12,700,'start');y+=22;set.values.forEach(a=>{if(!Array.isArray(a)||a.length!==2||!a.every(isNum))return;body+='<line x1="'+x(a[0])+'" x2="'+x(a[1])+'" y1="'+y+'" y2="'+y+'" stroke="'+shade(set.color)+'" stroke-width="11" stroke-linecap="round"/>'+txt(x(a[0]),y-8,a[0],'var(--text)',11)+txt(x(a[1]),y-8,a[1],'var(--text)',11);y+=30;});y+=6;});
 body+='<line x1="54" x2="474" y1="'+y+'" y2="'+y+'" stroke="var(--v-neutral)"/>';
 ticks.forEach(t=>{body+=txt(x(t),y+18,t,'var(--muted)',10,500)});
 return block(title,svgWrap(w,y+28,body,title,400));
}
function histogram(values,s,prior,label,mode,id){
 if(!values.length||!values.every(isNum))return '';
 let n=values.length,w=Math.max(360,n*53+24),base=155,max=Math.max(1,...values),min=Math.min(0,...values),scale=120/(max-min),zero=base+min*scale,gap=(w-24)/n,p=arrayPointers(s,'nums',id,n),out='';
 for(let i=0;i<n;i++){let v=values[i],x=12+(i+.5)*gap,y=zero-v*scale,active=p[i]?.length,changed=prior?.length===n&&!same(prior[i],v),color=active?pcolor(p[i][0]):changed?'green':'neutral';out+='<rect x="'+(x-gap*.32)+'" y="'+Math.min(zero,y)+'" width="'+gap*.64+'" height="'+Math.max(2,Math.abs(v*scale))+'" rx="4" fill="'+shade(color)+'" opacity="'+(active||changed?1:.6)+'"/>'+txt(x,v>=0?y-5:y+15,v,'var(--text)',14,650)+txt(x,base+24,i,'var(--muted)',12,500);if(active)out+=txt(x,base+42,p[i].map(nameOf).join('/'),shade(color),11,700)}
 out+='<line x1="8" x2="'+(w-8)+'" y1="'+zero+'" y2="'+zero+'" stroke="var(--border)"/>';
 return block(label,svgWrap(w,base+54,out,label,Math.min(w,n*40+20)));
}
function recursionV2(path,previous){
 if(!path?.length)return '';
 return block('Recursive call stack', '<div class="call-stack">'+path.map((f,i)=>'<div class="call-frame '+(i===path.length-1?'current-frame':'')+'"><small>Depth '+(i+1)+'</small><div>'+esc(Object.entries(f.values||{}).map(([k,v])=>nameOf(k)+': '+val(v)).join(' · ')||'Explore subproblem')+'</div></div>').join('<div class="call-arrow">↓</div>')+'</div>','The active branch is at the bottom');
}
function opLane(a,s){
 if(!Array.isArray(a))return '';
 let idx=Array.isArray(s.results)?s.results.length-1:Array.isArray(s.answer)?s.answer.length-1:-1;
 if(Array.isArray(s.operation)){let i=a.findIndex((x,i)=>i>=Math.max(0,idx)&&same(x,s.operation));if(i>=0)idx=i;}
 return block('Operation sequence','<div class="diagram-scroll"><div class="operation-lane">'+a.map((o,i)=>'<div class="op-chip '+(i===idx?'op-current':i<idx?'op-done':'')+'"><small>'+(i+1)+'</small><b>'+esc(val(o))+'</b></div>').join('')+'</div></div>',idx>=0?'Request '+(idx+1)+' of '+a.length:'');
}
function linkRefList(values,label,prior){
 return strip(values.map(v=>v?.node?v.value:v),label,{prior:(prior||[]).map(v=>v?.node?v.value:v),compare:true});
}
function simpleValue(v){return v===null||['number','string','boolean'].includes(typeof v)||v?.node}
function changedKeys(s,p){return Object.keys(s).filter(k=>!same(s[k],p[k]))}
function activeMetrics(data,s,p,step,mode){
 const id=data.meta.id,a=data.args;
 let keys=[];
 if(id===206&&mode==='fast')keys=['previous','current','next_node'];
 else if(id===206&&mode==='brute'){return step.done?scalar('New head',step.result[0],'green'):scalar('Collected',s.nodes?.length??0,'blue')+(s.current?.node?scalar('Current node',s.current,'orange'):Number.isInteger(s.index)&&s.nodes?.[s.index]?.node?scalar('Reconnecting',s.nodes[s.index],'orange'):'');}
 else if(id===25&&mode==='fast')keys=['group_prev','kth_node','group_next','previous','current','next_node'];
 else if(id===11)keys=['left','right','area','max_area'];
 else if(id===42)keys=['left','right','index','left_max','right_max','water','total_water'];
 else if(id===141||id===142)keys=['slow','fast','current'];
 else if(id===1)keys=['number','complement','target','left','right','index'];
 else if(id===53)keys=['number','current_sum','max_sum','left','right','index'];
 else if(id===424)keys=['left','right','max_frequency','max_length','k'];
 else if(id===3)keys=['left','right','char','max_length'];
 else if(id===121)keys=['buy','sell','price','min_price','max_profit'];
 else if(id===70)keys=['step','previous','current'];
 else if(id===69)keys=['left','mid','right','square','best'];
 else if(id===322)keys=['total','coin','remaining'];
 else if(id===72||id===1143||id===97)keys=['row','col','i','j'];
 const desired=['left','right','low','high','mid','start','end','index','current','previous','next_node','slow','fast','row','col','i','j','char','number','value','target','total','count','best','max_length','min_length','max_sum','current_sum','balance','cost','profit','area','max_area','length','size','remaining','distance','node','neighbor','course','dependent','key','action','candidate','day','capacity'];
 const scalarKeys=Object.keys(s).filter(k=>simpleValue(s[k])&&(s[k]!==null||s[k]?.node||keys.includes(k))&&(!Object.hasOwn(a,k)||!same(s[k],a[k])||['target','k','amount','capacity'].includes(k)));
 if(!keys.length)keys=[...new Set([...desired.filter(k=>scalarKeys.includes(k)),...scalarKeys.filter(k=>!same(s[k],p[k]))])].slice(0,8);
 // Prefer live metrics, and don't repeat raw input scalars unless they constrain the operation.
 let chosen=keys.filter(k=>Object.hasOwn(s,k)||id===206&&mode==='fast');
 if(!chosen.length&&step.phase==='start')chosen=Object.keys(a).filter(k=>simpleValue(a[k])&&typeof a[k]!=='string').slice(0,5);
 return chosen.map((k,i)=>{
 let v=Object.hasOwn(s,k)?s[k]:(id===206&&k==='current'?s.head:null),old=p[k],c=k.includes('best')||k.startsWith('max')||k.startsWith('total')?'green':pcolor(k);
 let delta=isNum(v)&&isNum(old)&&v!==old?((v-old>0?'+':'')+(v-old)):simpleValue(old)&&old!==undefined&&!same(old,v)&&String(val(old)).length<22?'was '+val(old):'';
 return scalar(nameOf(k),v,c,delta);
 }).join('');
}
function concreteAction(data,step,prior,mode){
 let s=step.state,p=prior||{},a=data.args,id=data.meta.id;
 if(step.done)return {title:'Result',formula:val(step.result),reason:id===206?'The arrows now lead from the new head to the old head, which points to None.':step.logic};
 if(step.phase==='start')return id===206&&mode==='fast'?{title:'Initialize the pointers',formula:'prev → None · curr → head',reason:'The reversed chain is empty. curr points at node 1; save the next reference before reversing its arrow.'}:{title:'Start with the input',formula:'',reason:step.logic};
 let formula='',reason=step.logic,title=step.title;
 if(id===11&&isNum(s.left)&&isNum(s.right)){
  let l=s.left,r=s.right,L=a.height[l],R=a.height[r],area=(r-l)*Math.min(L,R);formula='min('+L+', '+R+') × ('+r+' − '+l+') = '+area;
  reason=mode==='fast'?('Move '+(L<R?'L to '+(l+1):'R to '+(r-1))+'. '+(L<R?'The left wall is shorter.':L>R?'The right wall is shorter.':'Both walls are equal in height.')+' Keeping the limiting wall and narrowing the container cannot improve the area. '+(s.max_area>(p.max_area??0)?'New maximum: '+s.max_area+'.':'Maximum remains '+s.max_area+'.')):'The pair holds '+area+' units. Compare with the greatest area so far ('+s.max_area+'), then evaluate another pair.';
 }else if(id===42){let i=s.index??step.activeIndex??s.left;let h=a.height[i];if(isNum(h)){let boundary=mode==='brute'?Math.min(s.left_max,s.right_max):i===s.left?s.left_max:s.right_max;formula=(mode==='brute'?'min('+s.left_max+', '+s.right_max+')':String(boundary))+' − '+h+' = '+(s.water??0)+' unit(s)';}}
 else if(id===206&&mode==='fast'){
 const c=s.current?.value??'None',prev=s.previous?.value??'None',n=s.next_node?.value??'None';
 if(title.startsWith('Save'))formula='Keep next node '+n+' before changing '+c+'’s arrow';
 else if(title.startsWith('Reverse'))formula=c+' → '+prev;
 else if(title.startsWith('Advance the reversed'))formula='prev now points to '+prev;
 else if(title.startsWith('Advance to'))formula='curr now points to '+c;
 }else if([1,167].includes(id)){let arr=a.nums||a.numbers;if(isNum(s.left)&&isNum(s.right)){let l=s.left,r=s.right,sum=arr[l]+arr[r];formula=arr[l]+' + '+arr[r]+' = '+sum+' '+(sum===a.target?'✓':sum<a.target?'<':'>')+(sum!==a.target?' '+a.target:'');reason=sum===a.target?'The target is reached: return these two distinct positions.':id===167&&mode==='fast'?(sum<a.target?'Too small: advance L to get a larger sum.':'Too large: move R left to get a smaller sum.'):'This pair does not reach the target. Reject it and try the next pair.';}else if(isNum(s.number)){let found=s.seen&&Object.hasOwn(s.seen,s.complement);formula=a.target+' − '+s.number+' = '+s.complement+(found?' · found at index '+s.seen[s.complement]:' · not in map');reason=found?'The missing value was stored earlier. Return its index and the current index.':'The missing value has not appeared yet. Store '+s.number+' at index '+s.index+' and continue.';}}
 else if(id===53&&isNum(s.current_sum))formula='Current sum '+s.current_sum+' · best '+s.max_sum;
 else if(id===121&&isNum(s.max_profit))formula='Best profit '+s.max_profit+(isNum(s.min_price)?' · lowest buy '+s.min_price:'');
 else if(id===3&&isNum(s.left)&&isNum(s.right))formula='Window "'+a.s.slice(s.left,s.right+1)+'" · length '+(s.right-s.left+1)+' · best '+s.max_length;
 else if(id===424&&isNum(s.left)&&isNum(s.right))formula='Length '+(s.right-s.left+1)+' − max frequency '+s.max_frequency+' = '+(s.right-s.left+1-s.max_frequency)+' replacements';
 else if(id===560&&isNum(s.prefix_sum))formula='Prefix '+s.prefix_sum+' − target '+a.k+' = '+(s.prefix_sum-a.k);
 else if(id===322&&isNum(s.total)&&isNum(s.coin)&&Array.isArray(s.dp))formula='Amount '+s.total+' · coin '+s.coin+' · best '+val(s.dp[s.total]);
 else if(id===72&&Array.isArray(s.dp)&&isNum(s.row)&&isNum(s.col)){let r=s.row,c=s.col;formula='Cost for "'+a.word1.slice(0,r)+'" → "'+a.word2.slice(0,c)+'" = '+val(s.dp[r]?.[c]);}
 else if(id===70&&isNum(s.current))formula='Ways to reach stair '+s.step+' = '+s.current;
 else if(id===739&&isNum(s.previous)&&isNum(s.index))formula='Day '+s.index+' − day '+s.previous+' = '+(s.index-s.previous)+' days';
 else if(id===141||id===142){if(s.slow?.node&&s.fast?.node)formula='slow: '+s.slow.value+' · fast: '+s.fast.value+(s.slow.node===s.fast.node?' · same node!':' · different nodes');}
 else if(Array.isArray(s.dp)&&Array.isArray(s.dp[0])){let r=s.row??s.i??s.left,c=s.col??s.j??s.right;if(isNum(r)&&isNum(c)&&s.dp[r]?.[c]!==undefined)formula='Cell ('+r+', '+c+') → '+val(s.dp[r][c]);}
 else if(s.operation)formula='Request: '+val(s.operation)+(Array.isArray(s.results)&&s.results.at(-1)!==null?' · result '+val(s.results.at(-1)):'');
 else if(isNum(s.left)&&isNum(s.right)&&Array.isArray(a.nums)&&s.left>=0&&s.right<a.nums.length&&s.left<=s.right)formula='Positions '+s.left+'–'+s.right+' · '+val(a.nums.slice(s.left,s.right+1));
 // Otherwise summarize concrete changed working values; the rationale remains problem-specific.
 if(!formula){let ks=changedKeys(s,p).filter(k=>!Object.hasOwn(a,k)&&simpleValue(s[k])&&s[k]!==null).slice(0,4);formula=ks.map(k=>nameOf(k)+': '+val(s[k])).join(' · ');}
 return {title,formula,reason};
}
function diagram(data,step,prior,mode){
 const a=data.args,s=step.state,p=prior?.state||{},id=data.meta.id,type=data.meta.type;
 let out='',rendered=new Set(),panels=[];
 const add=(html,key)=>{if(html){out+=html;panels.push({html,key});if(key)rendered.add(key)}};
 // Do not draw a second copy of a linked list merely because the trace
 // contains the references in an auxiliary array. Reverse List shows the
 // collection directly on its original nodes.
 const redundantReference=k=>id===206&&['nodes','head'].includes(k);
 if(id===206){rendered.add('nodes');rendered.add('head')}
 const rangeType=/Sliding Window|Two Pointers|Kadane|Prefix Sum|Binary Search/.test(type)||[5,647,152,53,2281].includes(id);
 if(step.graph?.length)add(([141,142].includes(id)?cycleGraph(step.graph,s,data,step):null)||nodeViewV2(step.graph,s,prior?.graph,data,step,mode),'graph');
 else if(step.tree?.length)add(block('Binary tree',treeView(step.tree,s,prior?.tree)+legend([['orange','Current node'],['green','Changed node'],['neutral','Other nodes']]), 'Actual parent and child links'),'tree');
 else if(step.network?.length)add(block('Live network',networkView(step.network,s)),'network');
 else if(id===11||id===42)add(waterV2(a.height,s,id,step,mode),'height');
 else {
 let network=graphLesson(data,s);
 if(id===1584&&Array.isArray(a.points)){let pts=a.points,x0=Math.min(...pts.map(p=>p[0])),x1=Math.max(...pts.map(p=>p[0])),y0=Math.min(...pts.map(p=>p[1])),y1=Math.max(...pts.map(p=>p[1])),w=430,h=280,x=v=>35+(v-x0)*360/Math.max(1,x1-x0),y=v=>h-35-(v-y0)*210/Math.max(1,y1-y0),body=defs();let active=s.node??s.index??s.u,used=s.used||s.visited||s.connected||[];pts.forEach((p,i)=>{let c=i===active?'orange':Array.isArray(used)&&used.includes(i)?'green':'neutral';body+='<circle cx="'+x(p[0])+'" cy="'+y(p[1])+'" r="14" fill="var(--viz-cell)" stroke="'+shade(c)+'" stroke-width="3"/>'+txt(x(p[0]),y(p[1])+5,i,'var(--text)',12)+txt(x(p[0]),y(p[1])-19,'('+p.join(',')+')','var(--muted)',11)});add(block('Manhattan geometry',svgWrap(w,h,body,'Points on a plane',330)),'points');}
 if(network){add(block('Graph structure',network+legend([['orange','Active vertex / edge'],['green','Visited / completed'],['neutral','Other vertices']]), 'Follow the active vertex and its frontier.'),'network');for(let k of ['edges','connections','prerequisites','relations','meetings','times','flights','graph','rooms','manager','redEdges','blueEdges','dislikes','edgeList'])rendered.add(k)}
 const intervalType=/Interval|Calendar|Range Module|Balloon/.test(data.meta.title)||/Intervals|Sweep Line/.test(type)||[715,729,731,732,452].includes(id);
 if(intervalType){
  let sets=[];const input=a.intervals||a.points; if(Array.isArray(input)&&input.every(x=>Array.isArray(x)&&x.length===2&&x.every(isNum)))sets.push({label:'Original ranges',values:input,color:'neutral'});
  for(let [k,c] of [['work','blue'],['answer','green'],['booked','blue'],['intervals','green'],['doubles','orange'],['remaining','blue']]){
   if(Array.isArray(s[k])&&s[k].some(x=>Array.isArray(x)&&x.length===2&&x.every(isNum))&&!same(s[k],input))sets.push({label:nameOf(k),values:s[k],color:c});
  }
  if(isNum(s.start)&&isNum(s.end))sets.push({label:'Current request',values:[[s.start,s.end]],color:'orange'});
  if([715].includes(id)&&isNum(s.left)&&isNum(s.right))sets.push({label:'Current request',values:[[s.left,s.right]],color:'orange'});
  if(sets.length&&sets.some(x=>x.values.length)){add(intervalView(sets,'Intervals on a number line'));for(let k of ['intervals','points','work','answer','booked','doubles','remaining'])if(sets.some(x=>x.values===s[k]||x.values===a[k]))rendered.add(k)}
 }
 for(let [k,v] of Object.entries(a)){
  if(rendered.has(k)||k==='operations'||k==='queries')continue;
   if(([739,1944,84,2866,2355,901,121,123,122].includes(id))&&['temperatures','heights','maxHeights','books','prices'].includes(k))continue;
  if(Array.isArray(v)||typeof v==='string'){
   let live=s[k]??v;if(!Array.isArray(live)&&typeof live!=='string')live=v;
   if(mode==='fast'&&Array.isArray(s.dp)&&Array.isArray(s.dp[0])&&typeof live==='string'&&Object.values(a).filter(x=>typeof x==='string').length===2&&[72,97,1143,115,583,712].includes(id))continue;
   if(Array.isArray(live)&&live.some(Array.isArray)&&/^(matrix|board|grid|image|heights|isConnected|obstacleGrid|dungeon|triangle|mat|forest)$/.test(k))add(matrixView(live,nameOf(k),s,p[k]),k);
   else {let n=live.length,ptr=arrayPointers(s,k,id,n),range=rangeType&&isNum(s.left)&&isNum(s.right)&&s.left>=0&&s.right<n&&s.left<=s.right?[s.left,s.right]:null;
   add(strip(live,nameOf(k),{pointers:ptr,prior:p[k]??v,range,dimOutside:/Binary Search|Sliding Window/.test(type),indices:!['dictionary','wordDict','words','intervals','points','courses'].includes(k)}),k)}
  }
 }
 }
 if(step.tree?.length&&Array.isArray(s.nums)&&!same(s.nums,a.nums))add(strip(s.nums,'Current subarray',{prior:p.nums||[],compare:true}),'nums');
 if(Array.isArray(a.operations))add(opLane(a.operations,s),'operations');
 if(Array.isArray(a.queries))add(opLane(a.queries,s),'queries');
 if(id===70&&mode==='fast'){let n=a.n,st=s.step??0,v=[];let x=1,y=1;for(let i=0;i<=n;i++){let ways=i===0?1:i===1?1:x+y;if(i>=2){x=y;y=ways}v.push(i<=st?ways:'?')}let body=defs(),w=Math.max(340,(n+1)*58+36),base=190;v.forEach((value,i)=>{let x=20+i*58,y=base-i*20;body+='<rect x="'+x+'" y="'+y+'" width="54" height="'+(base+22-y)+'" fill="'+(i===st?'var(--v-success-bg)':'var(--viz-cell)')+'" stroke="'+shade(i===st?'green':'neutral')+'" rx="4"/>'+txt(x+27,y-7,value,'var(--text)',16,700)+txt(x+27,y+17,i,'var(--muted)',12,600)});add(block('Ways to reach each stair',svgWrap(w,base+36,body,'Staircase and number of ways',Math.min(w,430))),'stairs');}
 if([69,875,1011,1482,410,1283,2187,1552].includes(id)&&isNum(s.left??s.low)&&isNum(s.right??s.high)){let l=s.left??s.low,r=s.right??s.high,m=s.mid??s.speed??s.day??s.capacity;let lo=Math.min(l,r,isNum(m)?m:l),hi=Math.max(l,r,isNum(m)?m:r),w=420,x=v=>35+(v-lo)*350/Math.max(1,hi-lo),body='<line x1="35" x2="385" y1="49" y2="49" stroke="var(--v-blue)" stroke-width="7" stroke-linecap="round"/>'+txt(x(l),30,'Low '+l,'var(--v-green)',13,700)+txt(x(r),80,'High '+r,'var(--v-orange)',13,700);if(isNum(m))body+='<circle cx="'+x(m)+'" cy="49" r="8" fill="var(--v-orange)"/>'+txt(x(m),106,'Candidate '+m,'var(--v-orange)',13,700);add(block('Candidate search range',svgWrap(w,117,body,'Binary search on feasible values',330)));}
 if([51,52].includes(id)){let cols=s.path||s.cols||[],n=a.n;let board=Array.from({length:n},(_,r)=>Array.from({length:n},(_,c)=>cols[r]===c?'♛':(r+c)%2?'·':' '));add(matrixView(board,'Chessboard · placed queens',s,[],{}),'queens')}
 if(id===287&&mode==='fast')add(block('Follow indices as next references',indexGraph(a.nums,s)),'indexGraph');
 if(id===622&&Array.isArray(s.buffer)){let b=s.buffer,n=b.length,w=300,r=98,body=defs();b.forEach((v,i)=>{let angle=(i/n*2-.5)*Math.PI,x=w/2+r*Math.cos(angle),y=w/2+r*Math.sin(angle),active=i===s.front;body+='<circle cx="'+x+'" cy="'+y+'" r="25" fill="var(--viz-cell)" stroke="'+shade(active?'orange':'blue')+'" stroke-width="2"/>'+txt(x,y+6,val(v),'var(--text)',17,700)+txt(x,y+40,i,'var(--muted)',12,500)});body+=txt(w/2,w/2,'Size '+s.size,'var(--text)',18);add(block('Circular queue',svgWrap(w,w,body,'Circular queue buffer',280)),'buffer')}
 if(id===1482&&s.day!==undefined)add(strip(a.bloomDay.map(x=>x<=s.day?'✓':'·'),'Ready flowers at day '+s.day,{visited:a.bloomDay.map((x,i)=>x<=s.day?i:-1)}));
 if(id===1011&&s.capacity!==undefined){let loads=[[]],load=0;for(let x of a.weights){if(load+x>s.capacity){loads.push([]);load=0}loads.at(-1).push(x);load+=x}loads.forEach((v,i)=>add(strip(v,'Day '+(i+1)+' · load '+v.reduce((x,y)=>x+y,0),{indices:false})));}
 if(id===909){let b=a.board,n=b.length;add(matrixView(b.map((row,r)=>row.map((v,c)=>{let d=n-1-r,t=d*n+(d%2===0?c+1:n-c);return v===-1?t:t+' → '+v})),'Board square transitions',s,[]));}
 if([85,84,2866,2355,739,1944,901,121,123,122].includes(id)){
  const k=id===85?'heights':id===739?'temperatures':id===1944||id===84?'heights':id===2866?'maxHeights':id===2355?'books':'prices',v=s[k]??a[k];
  if(Array.isArray(v)&&v.every(isNum))add(histogram(v,s,p[k]||[],id===85?'Current row histogram':id===739?'Temperatures by day':id===121||id===122||id===123?'Price by day':'Height / value profile',mode,id),k)
 }
 if(Array.isArray(s.dp)){
  if(s.dp.some(Array.isArray)){
   let strings=Object.entries(a).filter(([k,v])=>typeof v==='string');
   let rows,cols;if(strings.length>=2){let x=strings[0][1],y=strings[1][1];if(s.dp.length===x.length+1&&s.dp[0].length===y.length+1){rows=['∅',...x];cols=['∅',...y]}}
   add(matrixView(s.dp,'Dynamic programming table',s,p.dp,{dp:true,rows,cols,dependencies:[72,1143,97,221,62,63].includes(id)}),'dp');
  }else{
   let at=s.total??s.index??s.end??s.col??s.value??s.right??s.subtotal??s.step;
   let pointers=isNum(at)&&at>=0&&at<s.dp.length?{[at]:['current']}:{};add(strip(s.dp,'Dynamic programming states',{pointers,prior:p.dp||[],compare:true}),'dp')
  }
 }
 const heapKeys=['heap','lower','upper','buys','sells','occupied','free','busy','available'];
 for(let k of heapKeys){if(!Array.isArray(s[k])||rendered.has(k))continue;
  let use=k==='heap'||k==='lower'||k==='upper'||['buys','sells','occupied','free','busy'].includes(k)||(k==='available'&&id===1942);
  if(!use)continue;let neg=k==='lower'||k==='buys'||(k==='heap'&&[973,1046,2208,630,857].includes(id));
  add(block(k==='lower'?'Smaller half · max heap':k==='upper'?'Larger half · min heap':nameOf(k)+' · '+(neg?'max heap':'heap'),heapView(s[k],nameOf(k),neg)),k)
 }
 if([208,211,212,648,677,820].includes(id)&&s.root&&typeof s.root==='object'&&!s.root.node)add(block('Prefix tree',trieView(s.root,id)), 'root');
 if(Array.isArray(s.bit))add(strip(s.bit,'Fenwick partial sums',{prior:p.bit,compare:true,pointers:arrayPointers(s,'bit',id,s.bit.length)}),'bit');
 if(step.call_path?.length)add(recursionV2(step.call_path,prior?.call_path),'call_path');
 // Visualize the actual auxiliary structure; not a wall of serialized locals.
 const queueKeys=['queue','deque','frontier','radiant','dire','incoming','outgoing','pending','waiting'];
 const stackKeys=['stack','min_stack','first','second','transfer','operators','values_stack','node_stack'];
 let inputNumbers=a.nums||a.temperatures||a.prices||a.heights||a.strength||a.books||a.maxHeights;
 const indexStackIds=[739,84,85,907,2104,962,1019,1475,2281,2355,2454,503,496,1944];
 for(let k of [...queueKeys,...stackKeys])if(Array.isArray(s[k])&&!rendered.has(k)){
  const q=queueKeys.includes(k),source=!q&&indexStackIds.includes(id)&&Array.isArray(inputNumbers)&&id!==1944?inputNumbers:null;
  add(pile(s[k],nameOf(k)+(q?' · queue':' · stack'),p[k]||[],q,source),k);
 }
 const primaryArrays=['sorted_s','sorted_t','squares','reversed_copy','choices','parts','chosen','unique','tokens','candidate','differences','p','row','answer','results','output','result','path','current_path','ordered','nodes','copies','visited','seen','completed','order','prefix','suffix','double','tails','values','work','remaining','sorted_values','ranked','selected','parent','rank','indegree','distance','distances','labels','component','reach','raster','palindrome','left','right','greed','cookies','digits','groups','words','pieces','chars','buffer','available','counts','frequency','frequencies','buckets','window','matched','collected','unmatched','buildable','reachable','booked','doubles','covered','land','islands','children','requirements'];
 for(let k of primaryArrays){
  let v=s[k];if(rendered.has(k)||!Array.isArray(v)||Object.hasOwn(a,k)&&same(v,a[k]))continue;
  if(v.some(Array.isArray)&&['distance','reach','raster','palindrome','labels'].includes(k)){add(matrixView(v,nameOf(k),s,p[k]),k);continue}
  if(v.length>50)continue;
  add(v.some(x=>x?.node)?linkRefList(v,nameOf(k)+' · node references',p[k]):strip(v,nameOf(k),{prior:p[k]||[],compare:true,indices:!['seen','visited','completed','groups','words','pieces','selected','remaining','unmatched','buildable','reachable','land','covered'].includes(k)}),k);
 }
 const mapKeys=['counts','seen','last_seen','prefix_counts','first_index','first','required','window_counts','frequency','positions','mapping','forward','backward','values','nodes','clones','memo','cache','lookup','ends','remaining','parent','rank','distance','best','changes','groups','jumps','neighbors','adjacency','indices','available','buckets','ranks','last','buildable'];
 for(let k of mapKeys){let v=s[k];if(rendered.has(k)||!v||typeof v!=='object'||Array.isArray(v)||v.node)continue;
  const entries=Object.entries(v);if(entries.length>32){const changes=entries.filter(([key,value])=>!same(p[k]?.[key],value)).slice(-12);add(mapView(Object.fromEntries(changes.length?changes:entries.slice(-12)),nameOf(k)+' · recent entries',p[k],s.key??s.number??s.char),k)}
  else add(mapView(v,nameOf(k),p[k]||{},s.key??s.number??s.char),k)
 }
 // A scalar-only problem still gets a concrete diagram of its changing quantities.
 if(!out){let numbers=Object.entries(s).filter(([k,v])=>simpleValue(v)&&v!==null).slice(0,10);add(block('Current quantities','<div class="metric-row">'+numbers.map(([k,v])=>scalar(nameOf(k),v,pcolor(k))).join('')+'</div>'))}
 // Specific intermediate collections not shared by other algorithms still have
 // a named visual lane, rather than disappearing in a raw local-variable dump.
 for(const [k,v] of Object.entries(s)){
  if(rendered.has(k)||!Array.isArray(v)||same(v,p[k])||Object.hasOwn(a,k)&&same(v,a[k])||v.length>50)continue;
  if(['directions','graph','adj','adjacency','requirements','symbols','scales','small','tens'].includes(k))continue;
  add(v.some(x=>x?.node)?linkRefList(v,nameOf(k)+' · references',p[k]):strip(v,nameOf(k),{prior:p[k]||[],compare:true,indices:!['candidate','choices','chosen','path','tokens','parts'].includes(k)}),k);
 }
 // Rank active, meaningful structures instead of rendering every local
 // variable below the main visual. Supporting diagrams remain available.
 const coreKeys=new Set(['graph','tree','network','height','dp','queens','indexGraph','buffer','root','bit','stairs']);
 const score=(panel,i)=>{let k=panel.key;let special=coreKeys.has(k)?100:0;if(k==='call_path')special=!same(step.call_path,prior?.call_path)?98:10;if(k===undefined)special=42;let changing=k!==undefined&&!same(s[k],p[k])?65:0;let input=k!==undefined&&Object.hasOwn(a,k)?24:0;let aux=['nodes','copies','seen','visited','answer','results','output','result','ordered','work','remaining'].includes(k)?-7:0;return special+changing+input+aux-i*.02};
 const ranked=panels.map((p,i)=>({...p,i,score:score(p,i)})).sort((a,b)=>b.score-a.score);
 let chosen=ranked.slice(0,2);
 if(id===206)chosen=ranked.filter(p=>p.key==='graph').slice(0,1);
 else if([11,42].includes(id))chosen=ranked.filter(p=>p.key==='height').slice(0,1);
 else if(ranked.length>2&&ranked[2].score>=58&&ranked[2].key!==undefined&&Object.hasOwn(a,ranked[2].key)&&ranked.slice(0,2).every(p=>p.key!==undefined&&Object.hasOwn(a,p.key)))chosen=ranked.slice(0,3);
 // Preserve logical input order for adjacent arrays; prefer structural views
 // (e.g. DP table, tree, graph) over generic auxiliary views.
 if(!chosen.some(p=>coreKeys.has(p.key)||p.key==='call_path'))chosen.sort((a,b)=>a.i-b.i);
 let picked=new Set(chosen.map(p=>p.i));let visible=chosen.map(p=>p.html).join('');
 let extra=panels.filter((p,i)=>!picked.has(i)&&!redundantReference(p.key)).map(p=>p.html).join('');
 // A terminal marker changes the stage without another redundant answer box.
 if(step.done)visible+='<div class="diagram-complete" aria-label="Algorithm completed">✓ Complete</div>';
 return {html:visible||out,extra,count:chosen.length,rendered};
}
function historyView(trace,pos,data,mode){
 let start=Math.max(1,pos-7),rows=trace.slice(start,pos+1);if(!rows.length)return '<div class="empty-state">Advance to see the decisions and their results.</div>';
 if(data.meta.id===11){return '<div class="table-wrap"><table><thead><tr><th>Pair</th><th>L</th><th>R</th><th>Area</th><th>Best</th><th>Next move</th></tr></thead><tbody>'+rows.filter(x=>!x.done).map((step,i)=>{let s=step.state,l=s.left,r=s.right;return '<tr><td>'+(start+i)+'</td><td>'+l+'</td><td>'+r+'</td><td>'+s.area+'</td><td class="answer">'+s.max_area+'</td><td>'+(mode==='fast'?(data.args.height[l]<data.args.height[r]?'L →':'← R'):'Next pair')+'</td></tr>'}).join('')+'</tbody></table></div>';}
 return '<div class="history-list">'+rows.map((e,i)=>{let action=concreteAction(data,e,trace[start+i-1]?.state,mode);return '<div class="history-row"><span class="history-number">'+(start+i)+'</span><div><b>'+esc(action.title)+'</b>'+(action.formula?'<small>'+esc(action.formula)+'</small>':'')+'</div></div>'}).join('')+'</div>'+(start>1?'<small class="muted">Showing the latest eight actions. Use the slider to revisit earlier steps.</small>':'');
}
function lesson(data){
 let mode='brute',pos=0,inspected=5;
 const stageTitle=()=>data.meta.id===206?'Reverse the linked list':data.meta.id===11?'Two-wall container':data.meta.id===42?'Trapped rain water':data.meta.title;
 function render(){
  let trace=data[mode].events,step=trace[pos],previous=trace[pos-1],s=step.state,p=previous?.state||{};
  $('brute').setAttribute('aria-pressed',mode==='brute');$('fast').setAttribute('aria-pressed',mode==='fast');
  $('stageTitle').textContent=stageTitle();
  $('iteration').textContent=step.done?'Complete':pos===0?'Ready':'Action '+pos+' of '+(trace.length-2);
  $('step').textContent='Step '+(pos+1)+' of '+trace.length;
  $('percent').textContent=Math.round(pos*100/Math.max(1,trace.length-1))+'% complete';
  $('progress').max=trace.length-1;$('progress').value=pos;
  $('prev').disabled=pos===0;$('next').disabled=pos===trace.length-1;
  const scene=diagram(data,step,previous,mode);
  let html=scene.html;
  if(data.meta.id===42){let a=data.args.height;html+='<div class="water-inspect"><label for="waterIndex">Inspect an elevation</label> <select id="waterIndex">'+a.map((v,i)=>'<option value="'+i+'" '+(i===inspected?'selected':'')+'>Index '+i+'</option>').join('')+'</select><p id="waterDetail"></p></div>';}
  $('visual').innerHTML=html;
  $('visual').className='visual-stage'+(scene.count>1?' has-pair':'');
  $('supporting').innerHTML=scene.extra||'';
  $('supportDetails').hidden=!scene.extra;
  if(!scene.extra)$('supportDetails').open=false;
  if(data.meta.id===42){let report=()=>{let a=data.args.height,i=inspected,L=Math.max(...a.slice(0,i+1)),R=Math.max(...a.slice(i));$('waterDetail').textContent='Index '+i+': min('+L+', '+R+') − '+a[i]+' = '+(Math.min(L,R)-a[i])+' water unit(s).'};$('waterIndex').onchange=()=>{inspected=Number($('waterIndex').value);report()};report();}
  let metrics=activeMetrics(data,s,p,step,mode);
  $('state').innerHTML=metrics;
  $('state').hidden=!metrics;
  const act=concreteAction(data,step,p,mode);
  $('operation').innerHTML=step.done?'<b class="answer">Result: '+esc(val(step.result))+'</b><p>'+esc(act.reason)+'</p>':'<b>'+esc(act.title)+'</b>'+(act.formula?'<div class="formula">'+esc(act.formula)+'</div>':'')+'<p>'+esc(act.reason)+'</p>';
  $('change').textContent=step.phase==='start'?'Use Next step to follow the first decision.':step.done?'Walkthrough complete.':step.decision!==undefined?'Decision: '+(step.decision?'condition met':'condition not met'):'';
  $('history').innerHTML=historyView(trace,pos,data,mode);
  const working=Object.entries(s).filter(([k,v])=>!Object.hasOwn(data.args,k)||!same(v,data.args[k])).filter(([k,v])=>v!==null);
  $('working').innerHTML=working.map(([k,v])=>'<div class="working-item"><small>'+esc(nameOf(k))+'</small><span>'+esc(val(v))+'</span></div>').join('')||'<p class="muted">No working values yet.</p>';
 }
 $('brute').onclick=()=>{mode='brute';pos=0;render()};$('fast').onclick=()=>{mode='fast';pos=0;render()};
 $('prev').onclick=()=>{if(pos>0)pos--;render()};$('next').onclick=()=>{if(pos<data[mode].events.length-1)pos++;render()};
 $('reset').onclick=()=>{pos=0;render()};$('progress').oninput=()=>{pos=Math.max(0,Math.min(data[mode].events.length-1,Number($('progress').value)));render()};render();
}
function cycleGraph(nodes,s,data,step){
 const by=Object.fromEntries(nodes.map(n=>[n.id,n])),seq=[],seen=new Map();let n=by[s.head?.node||nodes[0]?.id];
 while(n&&!seen.has(n.id)){seen.set(n.id,seq.length);seq.push(n);n=by[n.next]}
 if(!n)return null;
 let entry=seen.get(n.id),lead=seq.slice(0,entry),ring=seq.slice(entry),w=Math.max(420,lead.length*74+330),h=265,cx=w-150,cy=135,rx=ring.length===1?0:96,ry=ring.length===1?0:77,coords={},body=defs();
 lead.forEach((n,i)=>coords[n.id]=[35+i*74,cy]);
 ring.forEach((n,i)=>{let angle=Math.PI+i*2*Math.PI/ring.length;coords[n.id]=[cx+rx*Math.cos(angle),cy+ry*Math.sin(angle)]});
 const found=new Set(Array.isArray(s.seen)?s.seen.map(v=>v?.node):[]);
 seq.forEach(n=>{let [x,y]=coords[n.id],q=coords[n.next];if(!q)return;let [u,v]=q,dx=u-x,dy=v-y,d=Math.hypot(dx,dy);if(d<1){body+=arrow('M'+(x-15)+' '+(y-18)+' C'+(x-55)+' '+(y-66)+' '+(x+55)+' '+(y-66)+' '+(x+15)+' '+(y-18),'blue');return}body+=arrow('M'+(x+dx/d*23)+' '+(y+dy/d*23)+' L'+(u-dx/d*25)+' '+(v-dy/d*25),'blue');});
 seq.forEach(n=>{let [x,y]=coords[n.id],slow=s.slow?.node===n.id,fast=s.fast?.node===n.id,cur=s.current?.node===n.id,c=slow?'green':fast||cur?'orange':found.has(n.id)?'green':'neutral';body+='<circle cx="'+x+'" cy="'+y+'" r="23" fill="'+(slow||found.has(n.id)?'var(--v-success-bg)':'var(--viz-cell)')+'" stroke="'+shade(c)+'" stroke-width="'+(slow||fast||cur?4:2)+'"/>'+txt(x,y+6,n.value,'var(--text)',18,750);const side=ring.includes(n)&&x>=cx;const label=(text,color,dy)=>side?txt(x+30,y+dy,text,shade(color),13,750,'start'):txt(x,y+(dy<0?-31:43),text,shade(color),13,750);if(slow)body+=label('slow','green',-8);if(fast)body+=label('fast','orange',12);if(cur)body+=label('current','orange',-8);if(n.id===seq[entry].id)body+=txt(x,y+60,'cycle entry','var(--v-purple)',11,650);});
 return block('Follow the cycle',svgWrap(w,h,body,'A list entering a directed cycle',Math.min(w,410))+legend([['green','Slow / visited'],['orange','Fast / current'],['blue','Next reference']]),'The tail points back to an earlier node, rather than None.');
}
