/* Scene renderer. Frames arrive fully resolved from scene.py: this file only draws
   them, at real pixel sizes for the available width, so text never gets scaled down. */
const K=t=>'var(--k-'+(t||'plain')+')';
const clamp=(lo,x,hi)=>Math.max(lo,Math.min(hi,x));
const tw=(s,fs)=>{let w=0;for(const c of String(s))w+=/[ilI1.,:'|!()\[\] ]/.test(c)?.36:/[mwMW@%]/.test(c)?.9:.6;return w*fs};
const T=(x,y,s,o={})=>'<text x="'+x+'" y="'+y+'" text-anchor="'+(o.a||'middle')+'" font-size="'+(o.s||14)+'" font-weight="'+(o.w||600)+'" fill="'+(o.c||'var(--text)')+'"'+(o.halo?' class="halo"':'')+(o.o?' opacity="'+o.o+'"':'')+'>'+esc(s)+'</text>';
let uid=0;
const svg=(w,h,body,label,focus)=>'<div class="scroll"'+(focus!==undefined&&focus!==null?' data-fx="'+Math.round(focus)+'"':'')+'><svg width="'+Math.ceil(w)+'" height="'+Math.ceil(h)+'" viewBox="0 0 '+Math.ceil(w)+' '+Math.ceil(h)+'" role="img" aria-label="'+esc(label)+'">'+body+'</svg></div>';
/* Arrow with its own head: straight or quadratic. */
function arrow(x1,y1,x2,y2,t,o={}){
 let c=K(t),w=o.w||2.4,d,ang;
 if(o.q){d='M'+x1+' '+y1+' Q'+o.q[0]+' '+o.q[1]+' '+x2+' '+y2;ang=Math.atan2(y2-o.q[1],x2-o.q[0])}
 else{d='M'+x1+' '+y1+' L'+x2+' '+y2;ang=Math.atan2(y2-y1,x2-x1)}
 let line='<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"'+(o.dash?' stroke-dasharray="5 5"':'')+' stroke-linecap="round"/>';
 if(o.head===false)return line;
 const L=o.hl||9,a=.46,p=s=>(x2-L*Math.cos(ang+s))+' '+(y2-L*Math.sin(ang+s));
 return line+'<path d="M'+x2+' '+y2+' L'+p(a)+' L'+p(-a)+' Z" fill="'+c+'"/>';
}
const group=ptr=>{const m={};(ptr||[]).forEach(p=>(m[Array.isArray(p[1])?p[1].join():p[1]]??=[]).push(p));return m};
/* Pointer labels beneath column i, one per line, with a small upward tick. */
const under=(x,y,ps,d=0)=>ps.length?arrow(x,y+13+d,x,y+1,ps[0][2],{w:2,hl:7})+ps.map((p,j)=>T(Math.max(x,tw(p[0],14)*.6+3),y+28+d+j*17,p[0],{s:14,w:700,c:K(p[2]),halo:1})).join(''):'';
/* Pointers under a row of columns. Labels that would touch a neighbour drop to a lower line. */
function pointers(cols,y,W=1e9){
 const taken=[];let out='',txt='',rows=0; /* labels go on top of every arrow, so no arrow crosses a name */
 cols.sort((a,b)=>a[0]-b[0]).forEach(([x,ps])=>{const w=Math.max(...ps.map(q=>tw(q[0],14)))/2+5;let r=0;while(taken.some(t=>t.x+t.w>x-w&&t.x-t.w<x+w&&t.r<r+ps.length&&r<t.r+t.n))r++;
  taken.push({x,w,r,n:ps.length});rows=Math.max(rows,r+ps.length);const d=r*17;
  out+=arrow(x,y+13+d,x,y+1,ps[0][2],{w:2,hl:7});txt+=ps.map((q,j)=>T(Math.min(W-tw(q[0],14)*.6-3,Math.max(x,tw(q[0],14)*.6+3)),y+28+d+j*17,q[0],{s:14,w:700,c:K(q[2]),halo:1})).join('')});
 return [out+txt,rows];
}
const tokFill=t=>t&&t!=='plain'&&t!=='dim'?'color-mix(in srgb,'+K(t)+' 20%,var(--cell))':'var(--cell)';

const NARY=[[19,46,14],[16,38,10],[14,30,8]]; // text size, box height, gap
/* Height a graph needs so that nodes stacked above each other keep a visible edge between them. */
function tall(p,r,w,mx,my,h,W){
 let need=h;p.xy.forEach((a,i)=>p.xy.forEach((b,k)=>{const dy=Math.abs(a[1]-b[1]);if(k>i&&dy>.05&&Math.abs(a[0]-b[0])*(w-2*mx)<2*r+4)need=Math.max(need,(2*r+(W<500&&h<200?14:20))/dy+2*my)}));
 return Math.min(need,Math.max(h,330));
}
const draw={
array(p,W,old){
 const n=p.v.length,ends=p.ends?1:0,slots=n+2*ends,fsMax=p.small?17:21,cap=p.small?46:62;
 if(!n)return '<div class="empty">empty</div>';
 const gap=slots>14?4:7,longest=Math.max(...p.v.map(s=>String(s).length));
 let size=clamp(p.small?28:34,(W-gap*(slots-1)-12)/slots,cap);
 const fs=clamp(14,size*.36,fsMax),need=Math.max(...p.v.map(s=>tw(s,fs)))+14;
 let cw=Math.max(size,need);const H=clamp(34,Math.min(size,cap),p.small?42:58),w=slots*cw+gap*(slots-1)+12;
 const arcs=p.arcs||[],arcH=arcs.length?Math.max(...arcs.map(a=>18+Math.min(34,Math.abs(a[0]-a[1])*9)+(a[3]?14:0))):0;
 const x=i=>6+(i+ends)*(cw+gap)+cw/2,y=arcH+5,by=group(p.ptr),heads=p.heads;
 let out='';
 if(p.win){const [a,b,t]=p.win;out+='<rect x="'+(x(a)-cw/2-gap/2+.5)+'" y="'+(y-5)+'" width="'+((b-a+1)*(cw+gap)-1)+'" height="'+(H+10)+'" rx="12" fill="color-mix(in srgb,'+K(t)+' 16%,transparent)" stroke="'+K(t)+'" stroke-width="1.5"/>'}
 p.v.forEach((v,i)=>{const t=(p.mark||{})[i],pt=by[i]?.[0]?.[2],c=t||pt,chg=old&&old.v.length&&old.v[i]!==v;
  out+='<g'+(t==='dim'?' opacity=".34"':'')+(chg?' class="chg"':'')+'><rect x="'+(x(i)-cw/2)+'" y="'+y+'" width="'+cw+'" height="'+H+'" rx="9" fill="'+tokFill(t)+'" stroke="'+(c&&c!=='dim'?K(c):'var(--line)')+'" stroke-width="'+(c&&c!=='dim'?2.5:1.5)+'"/>'+T(x(i),y+H/2+fs*.35,v===' '?'␣':v,{s:fs,w:700})+'</g>';
  if(p.idx!==0||heads)out+=T(x(i),y+H+19,heads?heads[i]??'':i,{s:12.5,w:500,c:'var(--muted)',o:t==='dim'?.5:0})});
 arcs.forEach(([a,b,t,s])=>{const h=18+Math.min(34,Math.abs(a-b)*9),mx=(x(a)+x(b))/2;out+=arrow(x(a),y-3,x(b),y-3,t,{q:[mx,y-3-h*1.7],hl:8,head:!p.plain});if(s)out+=T(mx,y-h-2,s,{s:12.5,w:700,c:K(t),halo:1})});
 const base=y+H+(p.idx!==0||heads?24:4);const [lab,rows]=pointers(Object.entries(by).filter(([i])=>+i>=-ends&&+i<n+ends).map(([i,ps])=>[x(+i),ps]),base,w);out+=lab;
 const f=(p.ptr||[]).filter(q=>q[1]>=0&&q[1]<n).map(q=>x(q[1])),mk=Object.entries(p.mark||{}).filter(([,t])=>t==='active'||t==='good').map(([i])=>x(+i));
 const fx=f.length?f.reduce((a,b)=>a+b)/f.length:mk.length?mk.at(-1):p.win?x(p.win[1]):null;
 return svg(w,base+(rows?14+rows*17:0)+2,out,p.label,fx);
},
bars(p,W){
 const n=p.v.length,gapMax=p.thin?92:78,g=clamp(26,(W-20)/n,gapMax),w=n*g+20,hi=Math.max(1,p.hi||0,...p.v,...(p.level?[p.level[0]]:[]),...Object.values(p.water||{}).map(q=>q[0]),p.box?p.box[2]:0),lo=Math.min(0,...p.v);
 const plot=W<500?165:215,s=plot/(hi-lo),top=28,zero=top+hi*s,bot=top+plot,x=i=>10+(i+.5)*g,y=v=>zero-v*s,by=group(p.ptr),fs=g<42?14:18;let out='',late='';
 if(p.box){const [l,r,h,t,s2]=p.box,x1=p.thin?x(l):x(l)-g/2+1,x2=p.thin?x(r):x(r)+g/2-1;const b='<rect x="'+x1+'" y="'+y(h)+'" width="'+Math.max(0,x2-x1)+'" height="'+(zero-y(h))+'" fill="color-mix(in srgb,'+K(t)+' 34%,transparent)" stroke="'+K(t)+'" stroke-width="'+(p.thin?0:2)+'"/>';if(p.thin)out+=b;else late+=b;if(s2&&!p.thin)late+=T((x1+x2)/2,zero-9,s2,{s:14,w:700,c:K(t),halo:1})}
 for(const [i,[lv,t]] of Object.entries(p.water||{}))if(lv>p.v[i])out+='<rect x="'+(x(+i)-g/2)+'" y="'+y(lv)+'" width="'+g+'" height="'+(y(p.v[i])-y(lv))+'" fill="color-mix(in srgb,'+K(t)+' '+(t==='info'?34:62)+'%,transparent)"/>'+T(x(+i),(y(lv)+y(p.v[i]))/2+5,'+'+(lv-p.v[i]),{s:14,w:700,halo:1});
 p.v.forEach((v,i)=>{const t=(p.mark||{})[i]||by[i]?.[0]?.[2],bw=p.thin?(t&&t!=='dim'?12:8):g*.7,c=t&&t!=='dim'?K(t):'var(--bar)',h=Math.max(3,Math.abs(v)*s);
  out+='<g'+(t==='dim'?' opacity=".3"':'')+'><rect x="'+(x(i)-bw/2)+'" y="'+(v>=0?zero-h:zero)+'" width="'+bw+'" height="'+h+'" rx="'+(p.thin?bw/2:4)+'" fill="'+c+'"/>'+((p.water||{})[i]&&p.water[i][0]>v?(h>24?T(x(i),zero-h+18,v,{s:14,w:700,c:'var(--bg)'}):h>13?T(x(i),zero-h/2+4,v,{s:12,w:700,c:'var(--bg)'}):''):T(x(i),v>=0?zero-h-7:zero+h+16,v<0?'−'+-v:v,{s:fs,w:700}))+T(x(i),bot+(lo<0?34:19),i,{s:13,w:500,c:'var(--muted)'})+'</g>'});
 out+=late+'<path d="M4 '+zero+' H'+(w-4)+'" stroke="var(--muted)" stroke-width="1.5"/>';
 if(p.level)out+='<path d="M4 '+y(p.level[0])+' H'+(w-4)+'" stroke="'+K('alt')+'" stroke-width="2" stroke-dasharray="6 5"/>'+T(w-6,y(p.level[0])-6,p.level[1]??'',{s:13,a:'end',c:K('alt'),halo:1});
 const base=bot+(lo<0?39:24);const [lab,rows]=pointers(Object.entries(by).filter(([i])=>+i>=0&&+i<n).map(([i,ps])=>[x(+i),ps]),base,w);out+=lab;
 const f=(p.ptr||[]).filter(q=>q[1]>=0&&q[1]<n).map(q=>x(q[1]));
 return svg(w,base+(rows?14+rows*17:0)+4,out,p.label,f.length?f.reduce((a,b)=>a+b)/f.length:null);
},
grid(p,W,old,side){
 const R=p.v.length;if(!R)return '<div class="empty">empty</div>';
 const C=Math.max(...p.v.map(r=>r.length)),ax=p.axis!==0,rh=p.rh||(ax?p.v.map((_,i)=>i):null),ch=p.ch||(ax?Array.from({length:C},(_,i)=>i):null);
 const L=rh?Math.max(20,Math.max(...rh.map(s=>tw(s,14)))+12):0,top=ch?24:2,gap=p.blocks?2:4,budget=(W<500?330:350);
 let sz=clamp(Math.min(30,p.cell||30),Math.min((W-L-4)/C-gap,(budget-top)/R-gap),p.cell||(R*C<=30?54:48));const fs=clamp(13,sz*.38,19);
 const need=Math.max(0,...p.v.flat().filter(v=>v!==null).map(v=>tw(v,fs)))+10,cw=Math.max(sz,need);
 const x=c=>L+c*(cw+gap)+cw/2+(p.blocks?Math.floor(c/p.blocks)*5:0),y=r=>top+r*(sz+gap)+sz/2+(p.blocks?Math.floor(r/p.blocks)*5:0),m=p.mark||{},by=group(p.ptr);let out='',fx=null;
 if(ch)ch.forEach((s,c)=>out+=T(x(c),15,s,{s:14,w:p.ch?700:500,c:p.ch?'var(--text)':'var(--muted)'}));
 if(rh)rh.forEach((s,r)=>out+=T(L-9,y(r)+5,s,{s:14,w:p.rh?700:500,a:'end',c:p.rh?'var(--text)':'var(--muted)'}));
 p.v.forEach((row,r)=>row.forEach((v,c)=>{const t=m[r+','+c],chg=old&&old.v[r]&&old.v[r][c]!==undefined&&old.v[r][c]!==v;if(t==='active')fx=x(c);
  out+='<g'+(t==='dim'?' opacity=".34"':'')+(chg?' class="chg"':'')+'><rect x="'+(x(c)-cw/2)+'" y="'+(y(r)-sz/2)+'" width="'+cw+'" height="'+sz+'" rx="7" fill="'+(v===null?'transparent':tokFill(t))+'" stroke="'+(t&&t!=='dim'?K(t):'var(--line)')+'" stroke-width="'+(t&&t!=='dim'?2.5:1.2)+'"'+(v===null?' stroke-dasharray="3 4"':'')+'/>'+(v===null||v===''?'':T(x(c),y(r)+fs*.36,v,{s:fs,w:700}))+'</g>'}));
 (p.arrows||[]).forEach(([a,b,t])=>{const x1=x(a[1]),y1=y(a[0]),x2=x(b[1]),y2=y(b[0]),d=Math.hypot(x2-x1,y2-y1)||1,ux=(x2-x1)/d,uy=(y2-y1)/d,k=Math.min(sz,cw)*.36;out+=p.plain?'<line x1="'+(x1+ux*k)+'" y1="'+(y1+uy*k)+'" x2="'+(x2-ux*k)+'" y2="'+(y2-uy*k)+'" stroke="'+K(t)+'" stroke-width="2.6"/>':arrow(x1+ux*k,y1+uy*k,x2-ux*k,y2-uy*k,t,{w:2.6,hl:9})});
 let extra=0;for(const [k,ps] of Object.entries(by)){const [r,c]=k.split(',').map(Number);if(r<0||c<0||r>=R||c>=C)continue;fx??=x(c);const s=ps.map(q=>q[0]).join('/');out+='<rect x="'+(x(c)-cw/2-2)+'" y="'+(y(r)-sz/2-2)+'" width="'+(cw+4)+'" height="'+(sz+4)+'" rx="8" fill="none" stroke="'+K(ps[0][2])+'" stroke-width="2.5"/>'+T(x(c),y(r)+sz/2-2,s,{s:11,w:800,c:K(ps[0][2]),halo:1})}
 return svg(x(C-1)+cw/2+4,y(R-1)+sz/2+4+extra,out,p.label,fx);
},
linked(p,W){
 const rows=p.rows,longest=Math.max(1,...rows.map(r=>r.length)),flds=new Set(rows.flat().flatMap(n=>Object.keys(n.l))),fs0=W<500?17:21;
 const slim=p.tight&&W<500,nw=clamp(slim?34:W<500?40:60,Math.max(...rows.flat().map(n=>tw(n.v,n.v==='dummy'?13:fs0)))+(slim?10:18),96),NB=W<500?40:50,left=p.ln?NB+(W<500?24:42):slim?14:6,ga=clamp(slim?12:W<500?22:34,(W-left-NB-50-longest*nw)/Math.max(1,longest-1),70),nh=W<500?46:58;
 const pos={},by=group(p.ptr),mark=p.mark||{},where={};let out='',lab='';
 rows.forEach((r,j)=>r.forEach((n,i)=>where[n.id]=[j,i]));
 const arcOf=(n,f)=>{const a=where[n.id],b=where[n.l[f]];return !b?0:(a[0]!==b[0]?0:(f!=='next'||Math.abs(a[1]-b[1])!==1)?Math.abs(a[1]-b[1])||1:0)};
 const own=p.ring!==undefined?[]:rows.map(r=>[Math.max(0,...r.flatMap(n=>Object.keys(n.l).map(f=>f==='next'?arcOf(n,f):0))),Math.max(0,...r.flatMap(n=>Object.keys(n.l).map(f=>f!=='next'&&f!=='prev'?(p.nr&&n.l[f]===null?1:arcOf(n,f)):0))),r.some((n,i)=>i<r.length-1&&n.l.next===null&&!(p.ln&&i===0))?14:0]);if(p.probe)return own;
 const rises=own.map((o,j)=>o.map((v,k)=>Math.max(v,p.rise?.[j]?.[k]||0)));
 let y=4,ys=[],rowW=0;const drop={};
 if(p.ring===undefined)rows.forEach(r=>{let end=-1e9,low=0;r.forEach((n,i)=>{const ps=by[n.id],gap=i<r.length-1&&n.l.next===null&&!(p.ln&&i===0)?left+i*(nw+ga)+nw+7+20:-1e9;if(!ps){if(gap>end){end=gap;low=0}return}const x=left+i*(nw+ga)+nw/2,h=Math.max(...ps.map(q=>tw(q[0],14)))*.55+3,stub=i<r.length-1&&n.l.next===null&&h*2>nw+8;low=stub||x-h<end&&!low?1:0;drop[n.id]=low;end=Math.max(end,x+h,low?-1e9:gap)})});
 if(p.ring!==undefined){ // lead-in plus a real circle
  const r=rows[0],lead=r.slice(0,p.ring),ring=r.slice(p.ring),k=ring.length,g2=Math.min(ga,46),rad=Math.max(k<3?64:k<5?88:96,(nw+44)*k/(2*Math.PI)),cx=6+(lead.length?lead.length*(nw+g2):84)+rad+nw/2,cy=rad*.86+nh/2+36;
  lead.forEach((n,i)=>pos[n.id]=[6+i*(nw+g2)+nw/2,cy]);ring.forEach((n,i)=>{const a=Math.PI+i*2*Math.PI/k;pos[n.id]=[cx+rad*Math.cos(a),cy+rad*.86*Math.sin(a)]});
  rowW=cx+rad+nw/2+46;y=cy+rad*.86+nh/2+44+(p.sub?16:0);ys=[cy];
 }else rows.forEach((r,j)=>{const [up,rnd,stub]=rises[j],rise=Math.max(up?16+up*9:0,rnd?26+rnd*9:0),dn=Math.max(0,...r.map(n=>(by[n.id]||[]).length+(drop[n.id]||0))),nl=(p.nptr||[]).length&&j===0?1+(p.ln?1:0):0;
  const cy=y+Math.min(rise,70)+nh/2+2;ys.push(cy);r.forEach((n,i)=>pos[n.id]=[left+i*(nw+ga)+nw/2,cy]);
  y=cy+nh/2+Math.max(dn,nl)*17+(dn||nl?18:6)+Math.max(p.sub?16:0,dn||nl?0:stub)+(flds.has('prev')?8:0)+8;rowW=Math.max(rowW,left+r.length*(nw+ga)-ga+44+NB)});
 const lone=(p.nptr||[]).filter(q=>q[1]==='left'),first=(by[rows[0]?.[0]?.id]||[]),dip=p.ln&&lone.length&&first.length&&!drop[rows[0][0].id]&&(Math.max(...lone.map(q=>tw(q[0],14)))+Math.max(...first.map(q=>tw(q[0],14))))/2+8>left+nw/2-6-NB/2?17*first.length+9:0;
 const box=(x,y,on)=>'<rect x="'+(x-NB/2)+'" y="'+(y-14)+'" width="'+NB+'" height="28" rx="7" fill="none" stroke="'+(on?K(on):'var(--line)')+'" stroke-width="'+(on?2.2:1.4)+'" stroke-dasharray="4 3"/>'+T(x,y+5,'None',{s:14,w:600,c:'var(--muted)'});
 const N={left:[],right:[]};(p.nptr||[]).forEach(q=>N[q[1]==='left'?'left':'right'].push([q[0],0,q[2]]));
 const row0=rows[0]||[],rx=left+Math.max(0,row0.length*(nw+ga)-ga)+36+NB/2,ry=ys[0]??30;let nullR=p.ring===undefined&&N.right.length>0;
 rows.flat().forEach(n=>{const [x,y]=pos[n.id],[j,i]=where[n.id],r=rows[j];Object.keys(n.l).forEach(f=>{const to=n.l[f],chg=(n.chg||[]).includes(f),t=chg?'good':f==='random'?'alt':f==='prev'?'dim':(mark[n.id]==='done'||mark[n.id]==='good')?'done':'link',w=chg?3.2:2.2;
  if(to===null||!pos[to]){if(f==='random'&&to===null&&p.nr){out+=arrow(x-9,y-nh/2-2,x-9,y-nh/2-17,t,{w,dash:1,hl:7})+T(x-4,y-nh/2-22,'None',{s:12,c:'var(--muted)',halo:1});return}if(f!=='next'||(to!==null))return;
   if(i===r.length-1){const ex=x+nw/2+(j===0&&p.ring===undefined?36:26);out+=arrow(x+nw/2+3,y,ex-3,y,t,{w});if(j===0&&p.ring===undefined)nullR=true;else out+=T(ex+3,y+5,'None',{s:13,a:'start',c:'var(--muted)'})}
   else if(p.ln&&i===0)out+=arrow(x-nw/2-3,y,8+NB,y,t,{w});
   else{out+=arrow(x+nw/2-9,y+nh/2+1,x+nw/2+3,y+nh/2+13,t,{w:2,hl:7})+T(x+nw/2+7,y+nh/2+24,'None',{s:12,a:'middle',c:'var(--muted)',halo:1})}return}
  const [u,v]=pos[to],dx=u-x,dy=v-y;
  if(p.ring!==undefined){if(to===n.id){out+=arrow(x-10,y-nh/2,x+12,y-nh/2-2,t,{q:[x,y-nh/2-60],w});return}const d=Math.hypot(dx,dy),ux=dx/d,uy=dy/d,e=Math.min(nw/2/Math.max(.01,Math.abs(ux)),nh/2/Math.max(.01,Math.abs(uy)))+4;out+=arrow(x+ux*e,y+uy*e,u-ux*e,v-uy*e,t,{w});return}
  if(to===n.id){out+=arrow(x-10,y-nh/2-1,x+11,y-nh/2-2,t,{q:[x,y-nh/2-46],w,dash:f!=='next'});return}
  if(where[to][0]===j){if(f==='next'&&Math.abs(where[to][1]-i)===1){const s=Math.sign(dx),off=flds.has('prev')?-7:rows[j].some(m=>m.id===to&&m.l.next===n.id)?s*7:0;out+=arrow(x+s*(nw/2+3),y+off,u-s*(nw/2+4),v+off,t,{w})}
   else if(f==='prev'&&Math.abs(where[to][1]-i)===1){const s=Math.sign(dx);out+=arrow(x+s*(nw/2+3),y+9,u-s*(nw/2+4),v+9,t,{w:1.8,hl:7})}
   else{const k=Math.abs(where[to][1]-i),h=Math.min(70,16+k*9),o=f==='random'?6:0;out+=arrow(x+Math.sign(dx)*6+o,y-nh/2-2,u-Math.sign(dx)*6+o,v-nh/2-3,t,{q:[(x+u)/2,y-nh/2-h*1.75],w,dash:f!=='next'})}}
  else{const s=Math.sign(dy),sx=x+(dx>=0?1:-1)*Math.min(nw/2-8,Math.abs(dx)/4);out+=arrow(sx,y+s*(nh/2+2),u-(dx>=0?1:-1)*Math.min(nw/2-8,Math.abs(dx)/4),v-s*(nh/2+3),t,{w,dash:f==='random'})}})});
 rows.flat().forEach(n=>{const [x,y]=pos[n.id],ps=by[n.id]||[],t=mark[n.id]||ps[0]?.[2],dm=n.v==='dummy',fs=dm?13:fs0;
  out+='<g'+(mark[n.id]==='dim'?' opacity=".4"':'')+'><rect x="'+(x-nw/2)+'" y="'+(y-nh/2)+'" width="'+nw+'" height="'+nh+'" rx="11" fill="'+(mark[n.id]?tokFill(mark[n.id]):'var(--cell)')+'" stroke="'+(t&&t!=='dim'?K(t):'var(--line)')+'" stroke-width="'+(t&&t!=='dim'?2.8:1.6)+'"'+(dm?' stroke-dasharray="5 4"':'')+'/>'+T(x,y+fs*.36,n.v,{s:fs,w:700})+'</g>';
  let o=y+nh/2+2;if(p.sub&&p.sub[n.id]!==undefined){out+=T(x,o+13,p.sub[n.id],{s:12.5,c:'var(--muted)',halo:1});o+=16}if(ps.length)lab+=p.ring===0&&n===rows[0][0]?arrow(x-nw/2-18,y,x-nw/2-3,y,ps[0][2],{w:2,hl:7})+ps.map((q,j)=>T(x-nw/2-22,y+5+(j-(ps.length-1)/2)*17,q[0],{s:14,w:700,a:'end',c:K(q[2]),halo:1})).join(''):p.ring!==undefined&&y<ys[0]-20?arrow(x,y-nh/2-14,x,y-nh/2-3,ps[0][2],{w:2,hl:7})+T(x,y-nh/2-19,ps.map(q=>q[0]).join(' · '),{s:14,w:700,c:K(ps[0][2]),halo:1}):under(x,o,ps,(drop[n.id]||0)*17)});
 if(p.ln){out+=box(6+NB/2,ry,N.left[0]?.[2]);if(N.left.length)lab+=under(6+NB/2,ry+16,N.left,dip)}
 if(nullR){out+=box(rx,ry,N.right[0]?.[2]);if(N.right.length)lab+=under(rx,ry+16,N.right)}
 else if(N.right.length)lab+=T(rowW-4,ry,N.right.map(q=>q[0]).join(', ')+' → None',{s:13,a:'end',c:K(N.right[0][2])});
 const f=(p.ptr||[]).filter(q=>pos[q[1]]).map(q=>pos[q[1]][0]);
 return svg(Math.max(rowW,120),y,out+lab,p.label,f.length?f.reduce((a,b)=>a+b)/f.length:null);
},
tree(p,W){
 const by={},pos={};p.nodes.forEach(n=>by[n.id]=n);let k=0,D=0;
 const go=(id,d)=>{const n=by[id];if(!n||pos[id])return;pos[id]=[0,d];go(n.l,d+1);pos[id]=[k++,d];D=Math.max(D,d);go(n.r,d+1)};(p.roots||[]).forEach((r,i)=>{if(i)k+=.6;go(r,0)});
 if(!k)return '<div class="empty">empty tree</div>';
 const ps=group(p.ptr),sub=p.sub||{},hasL=(p.ptr||[]).length>0,g=clamp(40,(W-24)/k,68),r=g<46?18:W<500||g<60?22:26,lh=clamp(56,(330-r*2)/Math.max(1,D),hasL||Object.keys(sub).length?(D>2&&!Object.keys(sub).length?78:84):72),x=id=>12+(pos[id][0]+.5)*g,y=id=>r+(hasL?24:6)+pos[id][1]*lh;let out='',lab='',fx=null;
 p.nodes.forEach(n=>{[n.l,n.r].forEach(c=>{if(pos[c]){const on=(p.mark||{})[n.id]&&(p.mark||{})[c]&&!['dim','plain'].includes(p.mark[c]);out+='<path d="M'+x(n.id)+' '+y(n.id)+' L'+x(c)+' '+y(c)+'" stroke="'+(on?K(p.mark[c]):'var(--link)')+'" stroke-width="'+(on?3:2)+'"/>'}});if(n.n&&pos[n.n])lab+=arrow(x(n.id)+r+2,y(n.id),x(n.n)-r-3,y(n.n),'info',{dash:1,w:2})});
 p.nodes.forEach(n=>{const t=(p.mark||{})[n.id]||ps[n.id]?.[0]?.[2],X=x(n.id),Y=y(n.id),fs=String(n.v).length>3?13:17;if(t==='active'||fx===null&&ps[n.id])fx=X;
  out+='<circle cx="'+X+'" cy="'+Y+'" r="'+r+'" fill="var(--panel)"/><g'+(t==='dim'?' opacity=".38"':'')+'><circle cx="'+X+'" cy="'+Y+'" r="'+r+'" fill="'+tokFill(t)+'" stroke="'+(t&&t!=='dim'?K(t):'var(--line)')+'" stroke-width="'+(t&&t!=='dim'?3:1.8)+'"/>'+T(X,Y+fs*.35,n.v,{s:fs,w:700})+'</g>';
  if(ps[n.id])lab+=T(X,Y-r-7,ps[n.id].map(q=>q[0]).join(' · '),{s:13,w:700,c:K(ps[n.id][0][2]),halo:1});
  if(sub[n.id]!==undefined)lab+=T(X,Y+r+15,sub[n.id],{s:13,w:700,c:K('alt'),halo:1})});
 return svg(24+k*g,r*2+(hasL?28:10)+D*lh+(Object.keys(sub).length?18:2),out+lab,p.label,fx);
},
nary(p,W){
 const ns=p.nodes;if(!ns.length)return '<div class="empty">empty</div>';
 const by={},kids={},pos={};ns.forEach(n=>{by[n[0]]=n;(kids[n[1]]??=[]).push(n[0])});const roots=ns.filter(n=>n[1]===null||!by[n[1]]).map(n=>n[0]);
 const [fs,bh,g]=NARY[p.size??NARY.length-1],bw=n=>Math.max(bh+4,tw(n[2],fs)+18);let D=0;
 const wide=id=>{const c=kids[id]||[];return by[id].w=Math.max(bw(by[id]),c.reduce((a,k)=>a+wide(k)+g,-g))};
 const put=(id,x,d)=>{D=Math.max(D,d);const c=kids[id]||[],tot=c.reduce((a,k)=>a+by[k].w+g,-g);let q=x+(by[id].w-tot)/2;c.forEach(k=>{put(k,q,d+1);q+=by[k].w+g});pos[id]=[c.length?(pos[c[0]][0]+pos[c.at(-1)][0])/2:x+by[id].w/2,d]};
 let X=4;roots.forEach(r=>{wide(r);put(r,X,0);X+=by[r].w+g});
 if(p.probe)return X<=W&&D*(bh+24)+bh<=(W<500?210:260);
 const lh=clamp(46,(340-bh)/Math.max(1,D),bh+(bh>30?28:36)),y=d=>bh/2+3+d*lh;let out='',fx=null;
 ns.forEach(n=>{if(pos[n[1]]){const [x,d]=pos[n[0]],[u,e]=pos[n[1]],on=!['dim','plain'].includes(n[3]);out+='<path d="M'+u+' '+(y(e)+bh/2)+' C'+u+' '+(y(e)+lh*.55)+' '+x+' '+(y(d)-lh*.5)+' '+x+' '+(y(d)-bh/2)+'" fill="none" stroke="'+(on?K(n[3]):'var(--link)')+'" stroke-width="'+(on?2.6:1.6)+'"/>';if(n[4])out+=T((x+u)/2,(y(d)+y(e))/2+4,n[4],{s:12,halo:1,c:'var(--muted)'})}});
 ns.forEach(n=>{const [x,d]=pos[n[0]],w=bw(n),t=n[3];if(t==='active')fx=x;out+='<g'+(t==='dim'?' opacity=".55"':'')+'><rect x="'+(x-w/2)+'" y="'+(y(d)-bh/2)+'" width="'+w+'" height="'+bh+'" rx="'+(w<=bh+6?bh/2:9)+'" fill="'+(t==='plain'||t==='dim'?'var(--cell)':'color-mix(in srgb,'+K(t)+' 20%,var(--cell))')+'" stroke="'+(t==='plain'||t==='dim'?'var(--line)':K(t))+'" stroke-width="'+(t==='active'?2.8:1.6)+'"/>'+T(x,y(d)+fs*.35,n[2],{s:fs,w:650})+'</g>'});
 return svg(X,y(D)+bh/2+4,out,p.label,fx);
},
graph(p,W){
 const n=p.v.length,r=clamp(W<500&&p.h<200?17:W<500||p.h<200?19:24,Math.max(...p.v.map(s=>tw(s,15)))/2+8,34),w=Math.min(W,Math.max(320,Math.min(620,150+n*64))),spread=new Set(p.xy.map(q=>q[1])).size,mx=r+16,my=r+(W<500&&p.h<200&&!p.sub&&!(p.ptr||[]).length&&!p.e.some(e=>e[0]===e[1])?10:22),h=tall(p,r,w,mx,my,p.h||(spread<=1?120:spread<=3?230:300),W),x=i=>mx+p.xy[i][0]*(w-2*mx),y=i=>my-6+p.xy[i][1]*(h-2*my),ps=group(p.ptr),both=new Set(p.e.map(e=>e[0]+'-'+e[1]));let out='',lab='',top='';
 p.e.forEach(([a,b,wt,t])=>{const dx=x(b)-x(a),dy=y(b)-y(a),d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d,on=t!=='plain',c=on?t:'link',two=p.dir&&both.has(b+'-'+a);let mxx=(x(a)+x(b))/2,myy=(y(a)+y(b))/2,s;
  if(a===b){s=arrow(x(a)-8,y(a)-r,x(a)+9,y(a)-r-1,c,{q:[x(a),y(a)-r-44],head:!!p.dir})}
  else if(two){const cx=mxx-uy*26,cy=myy+ux*26,l1=Math.hypot(cx-x(a),cy-y(a)),l2=Math.hypot(x(b)-cx,y(b)-cy);s=arrow(x(a)+(cx-x(a))/l1*r,y(a)+(cy-y(a))/l1*r,x(b)-(x(b)-cx)/l2*(r+3),y(b)-(y(b)-cy)/l2*(r+3),c,{q:[cx,cy],w:on?3.4:2});mxx=(mxx+cx)/2;myy=(myy+cy)/2}
  else s=arrow(x(a)+ux*r,y(a)+uy*r,x(b)-ux*(r+(p.dir?3:0)),y(b)-uy*(r+(p.dir?3:0)),c,{w:on?3.6:2,head:!!p.dir});
  if(t==='dim')s='<g opacity=".35">'+s+'</g>';if(on)top+=s;else out+=s;if(wt!=='')lab+=T(mxx,myy+5,wt,{s:14,w:700,c:on&&t!=='dim'?K(t):'var(--muted)',halo:1})});
 out+=top;
 /* The note of a node goes where it covers no other node, and if possible no edge: below, above, right or left. */
 const placed=[],spots=p.sub?p.v.map((_,i)=>{const X=x(i),Y=y(i),B=Math.max(54,tw(String(p.sub[i]??''),13)),cand=[[0,r+15,'middle',X-B/2,Y+r+3],[0,-r-7-(p.ptr?16:0),'middle',X-B/2,Y-r-19-(p.ptr?16:0)],[r+6,5,'start',X+r+4,Y-8],[-r-6,5,'end',X-r-4-B,Y-8]];
  let best=cand[0],low=1e9;cand.forEach((c,k)=>{const L=c[3],U=c[4],hit=(a,b,m)=>a>L-m&&a<L+B+m&&b>U-m&&b<U+15+m;let cost=k*.6+(L<0||L+B>w||U<0||U+15>h?40:0);
   p.v.forEach((_,o)=>{if(o!==i){const nx=clamp(L,x(o),L+B),ny=clamp(U,y(o),U+15);if(Math.hypot(nx-x(o),ny-y(o))<r+2)cost+=30}});
   p.e.forEach(([a,b])=>{for(let f=.1;f<.95;f+=.05)if(hit(x(a)+(x(b)-x(a))*f,y(a)+(y(b)-y(a))*f,0)){cost+=3;break}});placed.forEach(q=>{if(L<q[0]+B+6&&L+B+6>q[0]&&U<q[1]+17&&U+17>q[1])cost+=20});if(cost<low){low=cost;best=c}});placed.push([best[3],best[4]]);return best}):[];
 p.v.forEach((v,i)=>{const t=(p.mark||{})[i]||ps[i]?.[0]?.[2],X=x(i),Y=y(i);out+='<circle cx="'+X+'" cy="'+Y+'" r="'+r+'" fill="var(--panel)"/><g'+(t==='dim'?' opacity=".4"':'')+'><circle cx="'+X+'" cy="'+Y+'" r="'+r+'" fill="'+tokFill(t)+'" stroke="'+(t&&t!=='dim'?K(t):'var(--line)')+'" stroke-width="'+(t&&t!=='dim'?3.2:1.8)+'"/>'+T(X,Y+5.5,v,{s:String(v).length>4?13:16,w:700})+'</g>';if(ps[i]){const nm=ps[i].map(q=>q[0]).join(' · '),hw=tw(nm,13)/2+3,fit=v=>clamp(hw,v,Math.max(hw,w-hw)),hits=([q,b])=>p.v.some((_,o)=>o!==i&&Math.hypot(clamp(q-hw,x(o),q+hw)-x(o),clamp(b-11,y(o),b+3)-y(o))<r+2)||p.e.some(e=>{const u=(x(e[0])+x(e[1]))/2,v=(y(e[0])+y(e[1]))/2;return e[2]!==''&&Math.abs(u-q)<hw+tw(e[2],14)/2+1&&v+8>b-12&&v-8<b+4}),tries=[[fit(X),Y-r-6],...(p.sub||Y+r+18>h?[]:[[fit(X),Y+r+16]]),...[14,-14,26,-26,38,-38].map(d=>[fit(X+d),Y-r-6]),...(Y-r>26?[[fit(X),Y-r-18]]:[]),...[50,-50].map(d=>[fit(X+d),Y-r-2])],[lx,ly]=tries.find(q=>!hits(q))||tries[0];lab+=T(lx,ly,nm,{s:13,w:700,c:K(ps[i][0][2]),halo:1})}if((p.sub||{})[i]!==undefined){const q=spots[i];lab+=T(X+q[0],Y+q[1],p.sub[i],{s:13,w:700,a:q[2],c:K('alt'),halo:1})}});
 return svg(w,h,out+lab,p.label);
},
map(p,W,old){
 if(!p.v||!p.v.length)return '<div class="empty">empty</div>';const o=old&&Object.fromEntries(old.v||[]);
 return '<div class="map">'+p.v.map(([k,v])=>'<div class="kv'+(o&&o[k]!==v?' chg':'')+'" '+tone((p.mark||{})[k])+'><b>'+esc(k)+'</b><i>'+p.arrow+'</i><span>'+esc(v)+'</span></div>').join('')+'</div>';
},
chips(p,W,old){return !p.v||!p.v.length?'<div class="empty">'+esc(p.empty||'empty')+'</div>':'<div class="chips">'+p.v.map((v,i)=>'<span class="chip'+(old&&(old.v||[])[i]!==v?' chg':'')+'" '+tone((p.mark||{})[i])+'>'+esc(v===' '?'␣':v)+'</span>').join('')+'</div>'},
stack(p,W,old,side){
 const a=p.v||[],items=a.map((v,i)=>'<span class="chip'+(old&&(old.v||[])[i]!==v?' chg':'')+'" '+tone((p.mark||{})[i]||(i===a.length-1&&!p.calm?'active':''))+'>'+esc(v)+'</span>');
 return side?'<div class="pile"><small>top</small>'+(items.reverse().join('')||'<div class="empty">empty</div>')+'<div class="floor"></div></div>':'<div class="lane"><small>bottom</small>'+(items.join('')||'<div class="empty">empty</div>')+'<small>top</small></div>';
},
queue(p,W,old){const a=p.v||[];return '<div class="lane"><small>front</small>'+(a.map((v,i)=>'<span class="chip" '+tone((p.mark||{})[i])+'>'+esc(v)+'</span>').join('')||'<div class="empty">empty</div>')+'<small>back</small></div>'},
ops(p,W){return '<div class="lane scroll" data-op="1">'+p.v.map((v,i)=>'<span class="op'+(i===p.cur?' now':i<p.cur?' past':'')+'"><b>'+esc(v)+'</b>'+(p.res&&p.res[i]!==undefined&&p.res[i]!==null?'<small>→ '+esc(p.res[i])+'</small>':'')+'</span>').join('')+'</div>'},
table(p){return '<div class="scroll"><table><thead><tr>'+p.head.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+(p.v||[]).map((r,i)=>'<tr '+tone((p.mark||{})[i])+'>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'},
intervals(p,W){
 const all=p.rows.flatMap(r=>r[1]);if(!all.length)return '<div class="empty">empty</div>';
 const vals=[...new Set(all.flatMap(a=>[a[0],a[1]]))].sort((a,b)=>a-b),[lo,hi]=p.range||[vals[0],vals.at(-1)],w=clamp(300,W,760),L=14,x=v=>L+8+(v-lo)*(w-2*L-16)/Math.max(1,hi-lo);let y=6,out='';
 p.rows.forEach(([name,items])=>{
  out+=T(L,y+12,name,{s:13,a:'start',c:'var(--muted)'});y+=20;
  const lanes=[];
  items.forEach(([a,b,t,label])=>{
   const left=x(a),width=Math.max(8,x(b)-left),right=left+width,text=label||a+'–'+b;
   const inside=tw(text,13)<width-6,labelWidth=tw(text,12)+6;
   const useLeft=right+5+labelWidth>w&&left-5-labelWidth>=0;
   const start=inside||!useLeft?left:left-5-labelWidth;
   const stop=inside||useLeft?right:Math.min(w,right+5+labelWidth);
   let lane=lanes.findIndex(ranges=>ranges.every(([from,to])=>stop+5<=from||to+5<=start));
   if(lane<0){lane=lanes.length;lanes.push([])}
   lanes[lane].push([start,stop]);
   const Y=y+lane*30,c=t==='plain'||t==='dim'?'var(--bar)':K(t);
   const labelX=inside?left+width/2:useLeft?left-5:Math.min(right+5,w-labelWidth);
   out+='<g'+(t==='dim'?' opacity=".35"':'')+'><rect x="'+left+'" y="'+Y+'" width="'+width+'" height="22" rx="6" fill="color-mix(in srgb,'+c+' 30%,var(--cell))" stroke="'+c+'" stroke-width="2"/>'
       +T(labelX,Y+16,text,{s:inside?13:12,w:700,a:inside?'middle':useLeft?'end':'start',halo:!inside})+'</g>';
  });
  y+=Math.max(1,lanes.length)*30+8;
 });
 out='<path d="M'+L+' '+y+' H'+(w-L)+'" stroke="var(--muted)"/>'+out;let last=-99;vals.forEach(v=>{out+='<path d="M'+x(v)+' '+y+' v5" stroke="var(--muted)"/>';if(x(v)-last>20){out+=T(x(v),y+18,v,{s:12,w:500,c:'var(--muted)'});last=x(v)}});
 if(p.at)out+='<path d="M'+x(p.at[0])+' 4 V'+y+'" stroke="'+K('active')+'" stroke-width="2.5" stroke-dasharray="6 4"/>'+T(x(p.at[0]),y+34,p.at[1]??p.at[0],{s:13,c:K('active'),w:700});
 return svg(w,y+(p.at?40:24),out,p.label);
},
numline(p,W){
 const w=clamp(300,W,760),span=Math.max(1,p.hi-p.lo),x=v=>26+(v-p.lo)*(w-52)/span,by=group(p.ptr),y=30;let out='<path d="M26 '+y+' H'+(w-26)+'" stroke="var(--line)" stroke-width="9" stroke-linecap="round"/>';
 if(p.win)out+='<path d="M'+x(p.win[0])+' '+y+' H'+(x(p.win[1])+.01)+'" stroke="'+K('info')+'" stroke-width="9" stroke-linecap="round"/>';
 const want=[],shown=[],every=Math.ceil(span/Math.floor((w-52)/30)); /* labels: pointed at first, then marked, then the ends; none may touch */
 for(let v=p.lo;v<=p.hi;v++){const t=(p.mark||{})[v];if(t)out+='<circle cx="'+x(v)+'" cy="'+y+'" r="8" fill="'+K(t)+'"/>';else if(span<=60)out+='<circle cx="'+x(v)+'" cy="'+y+'" r="2.5" fill="var(--muted)"/>';if((v-p.lo)%every===0||t||by[v])want.push([by[v]?0:t?1:v===p.lo||v===p.hi?2:3,v])}
 want.sort((a,b)=>a[0]-b[0]).forEach(([k,v])=>{const h=tw(String(v),12.5)/2+3;if(shown.some(q=>Math.abs(q[0]-x(v))<q[1]+h))return;shown.push([x(v),h]);out+=T(x(v),y-15,v,{s:12.5,w:k<2?700:500,c:k<2?'var(--text)':'var(--muted)'})});
 const [lab,rows]=pointers(Object.entries(by).filter(([v])=>+v>=p.lo&&+v<=p.hi).map(([v,ps])=>[x(+v),ps.map(q=>[q[0]+' '+v,0,q[2]])]),y+9,w);out+=lab;
 return svg(w,y+26+rows*17+4,out,p.label);
},
/* Originals above their copies. Nodes never move: weaving and separating only change the arrows. */
pairs(p,W){
 const n=p.rows[0].length,sm=W<500,NB=sm?38:50,nw=sm?38:62,ad=p.rows[0].some(q=>q.a),nh=(sm?42:52)+(ad?13:0),fs=sm?16:21,left=6,ga=clamp(12,(W-left*2-NB-n*nw)/n,sm?26:74),rise=52,mid=sm?58:62,ys=[rise+nh/2+4,rise+nh*1.5+mid+4],w=left*2+n*(nw+ga)+NB,h=ys[1]+nh/2+rise+6;
 const pos={},by=group(p.ptr),mark=p.mark||{},hot=p.hot||{};p.rows.forEach((r,j)=>r.forEach((q,i)=>pos[q.id]=[left+i*(nw+ga)+nw/2,ys[j],j,i]));
 const low=id=>pos[id][1]+nh/2+(by[id]?12:2),nx=left+n*(nw+ga)+NB/2;let back='',front='',nodes='';
 for(let i=p.rows[1].length;i<n;i++)back+='<rect x="'+(left+i*(nw+ga))+'" y="'+(ys[1]-nh/2)+'" width="'+nw+'" height="'+nh+'" rx="11" fill="none" stroke="var(--line)" stroke-width="1.3" stroke-dasharray="4 5" opacity=".5"/>';
 if(p.link)p.rows[1].forEach((q,i)=>{const [x]=pos[q.id];back+='<path d="M'+x+' '+(low(p.rows[0][i].id)+4)+' V'+(ys[1]-nh/2-6)+'" stroke="var(--muted)" stroke-width="1.6" stroke-dasharray="2 6" stroke-linecap="round"/>'});
 p.rows.flat().forEach(q=>{const [x,y,j,i]=pos[q.id];Object.keys(q.l).forEach(f=>{
  const to=q.l[f],on=hot[q.id+'.'+f],rnd=f==='random',t=on||(rnd?(j?'good':'alt'):j?'good':'link'),o={w:on?3.6:2.2,dash:rnd};let a='';
  if(rnd){const up=j?1:-1,edge=id=>j?low(id):y-nh/2-2;
   if(to===null){const e=edge(q.id);a=arrow(x,e,x,e+up*14,t,{...o,hl:7})+T(x,e+up*(j?28:19),'None',{s:12,c:on?K(on):'var(--muted)',halo:1})}
   else if(to===q.id){const e=edge(q.id);a=arrow(x-10,e,x+10,e,t,{...o,q:[x,e+up*44]})}
   else{const [u,,,k]=pos[to],s=Math.sign(x-u)*(sm?9:15),d=Math.abs(k-i);a=arrow(x,edge(q.id),u+s,edge(to)+up,t,{...o,q:[(x+u)/2,(edge(q.id)+edge(to))/2+up*(26+d*13)]})}
  }else if(to===null){a=arrow(x+nw/2+3,y,nx-NB/2-4,y,t,o)+'<rect x="'+(nx-NB/2)+'" y="'+(y-14)+'" width="'+NB+'" height="28" rx="7" fill="none" stroke="var(--line)" stroke-width="1.4" stroke-dasharray="4 3"/>'+T(nx,y+5,'None',{s:sm?13:14,c:'var(--muted)'})}
  else{const [u,v,k]=pos[to];a=k===j?arrow(x+nw/2+3,y,u-nw/2-4,v,t,o):k>j?arrow(x,low(q.id),u,v-nh/2-4,t,o):arrow(x+nw/2-7,y-nh/2-3,u-nw/2+(by[to]&&sm?0:7),low(to)+3,t,o)}
  if(on)front+=a;else back+=rnd&&p.quiet?'<g opacity=".38">'+a+'</g>':a})});
 p.rows.flat().forEach(q=>{const [x,y,j]=pos[q.id],b=by[q.id],t=b?.[0]?.[2]||mark[q.id]||(j?'good':null);
  nodes+='<rect x="'+(x-nw/2)+'" y="'+(y-nh/2)+'" width="'+nw+'" height="'+nh+'" rx="11" fill="'+tokFill(t)+'" stroke="'+(t?K(t):'var(--line)')+'" stroke-width="'+(b||mark[q.id]?3:1.8)+'"/>'+(q.a?T(x,y-nh/2+fs+(sm?2:3),q.v,{s:fs,w:700})+T(x,y-nh/2+fs+(sm?17:20),q.a,{s:sm?12:13.5,w:700,c:K('info')}):T(x,y+fs*.36-(b?3:0),q.v,{s:fs,w:700}));
  if(b){const s=b.map(z=>z[0]).join(', '),z=sm?11.5:13,pw=tw(s,z)+12,px=Math.max(pw/2+1,x);nodes+='<rect x="'+(px-pw/2)+'" y="'+(y+nh/2-8)+'" width="'+pw+'" height="18" rx="9" fill="'+K(t)+'"/>'+T(px,y+nh/2+5,s,{s:z,w:700,c:'var(--bg)'})}});
 const key=(c,d,s)=>'<span style="display:inline-flex;align-items:center;gap:6px"><i style="width:'+(d?20:12)+'px;height:'+(d?0:12)+'px;'+(d?'border-top:2px dashed '+c:'border:2px solid '+c+';border-radius:4px')+'"></i>'+s+'</span>';
 return svg(w,h,back+front+nodes,p.label,null)+'<div style="display:flex;flex-wrap:wrap;gap:2px 14px;font-size:.8rem;color:var(--muted)">'+key('var(--line)',0,'original')+key(K('good'),0,'copy ′')+key(K('alt'),1,'original random')+key(K('good'),1,'copied random')+(ad?'<span><b style="color:'+K('info')+'">A1, B1</b> address of the node</span>':'')+'</div>';
},
plane(p,W){
 const X=p.v.map(q=>q[0]),Y=p.v.map(q=>q[1]),x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y),w=clamp(300,W,560),h=300,x=v=>38+(v-x0)*(w-76)/Math.max(1,x1-x0),y=v=>h-34-(v-y0)*(h-74)/Math.max(1,y1-y0);let out='<path d="M14 '+(h-10)+' H'+(w-10)+' M14 '+(h-10)+' V10" stroke="var(--line)" fill="none"/>';
 (p.lines||[]).forEach(([a,b,t,s])=>{const A=p.v[a],B=p.v[b];out+=arrow(x(A[0]),y(A[1]),x(B[0]),y(B[1]),t,{head:false,w:3});if(s)out+=T((x(A[0])+x(B[0]))/2,(y(A[1])+y(B[1]))/2-5,s,{s:13,c:K(t),halo:1,w:700})});
 p.v.forEach((q,i)=>{const t=(p.mark||{})[i],low=(p.lines||[]).some(([a,b])=>(a===i||b===i)&&p.v[a===i?b:a][1]>q[1]&&Math.abs(p.v[a][0]-p.v[b][0])<.5);out+='<circle cx="'+x(q[0])+'" cy="'+y(q[1])+'" r="10" fill="'+(t&&t!=='dim'?K(t):'var(--bar)')+'"'+(t==='dim'?' opacity=".35"':'')+'/>'+T(x(q[0])+(low?17:0),y(q[1])+(low?5:-16),p.names?p.names[i]:'('+q[0]+', '+q[1]+')',{s:13,halo:1,a:low?'start':'middle'})});
 return svg(w,h,out,p.label);
},
bits(p,W){
 const L=Math.min(120,Math.max(...p.v.map(r=>tw(r[0],14)))+14),V=54,g=3,c=clamp(20,(W-L-V)/p.w-g,38),fs=clamp(13,c*.48,18);let out='';
 for(let b=0;b<p.w;b++)out+=T(L+b*(c+g)+c/2,12,p.w-1-b,{s:11,w:500,c:'var(--muted)'});
 p.v.forEach(([n,s,d],r)=>{const y=20+r*(c+10);out+=T(L-10,y+c/2+5,n,{s:14,a:'end'});if(s===null)return;[...s].forEach((ch,b)=>{const t=(p.mark||{})[r+','+(p.w-1-b)];out+='<rect x="'+(L+b*(c+g))+'" y="'+y+'" width="'+c+'" height="'+c+'" rx="5" fill="'+(t?tokFill(t):ch==='1'?'color-mix(in srgb,'+K('info')+' 22%,var(--cell))':'var(--cell)')+'" stroke="'+(t&&t!=='dim'?K(t):'var(--line)')+'" stroke-width="'+(t?2.5:1.2)+'"/>'+T(L+b*(c+g)+c/2,y+c/2+fs*.35,ch,{s:fs,w:700,o:ch==='0'&&!t?.5:0})});out+=T(L+p.w*(c+g)+6,y+c/2+5,'= '+d,{s:14,a:'start'})});
 return svg(L+p.w*(c+g)+V,20+p.v.length*(c+10),out,p.label);
}};
const tone=t=>t?'data-k="'+t+'" style="--k:'+K(t)+'"':'';

/* At the end, a helper with nothing in it ("none yet") only distracts from the answer. */
const blank=p=>['array','chips','map','grid','table'].includes(p.t)?!(p.v||[]).flat().some(v=>v!==''&&v!==null):p.t==='nary'&&!p.nodes.length;
function stage(frame,W,prev){
 const used=frame.title==='Done'?frame.view.filter(p=>!blank(p)):frame.view,view=used.length?used:frame.view;
 const wide=W>=820,side=view.filter(p=>p.side),main=view.filter(p=>!p.side),split=wide&&side.length&&main.length,mw=split?W-268:W,sw=split?240:W;
 const old=p=>prev&&prev.view.find(q=>q.t===p.t&&q.label===p.label);
 const one=(p,w,s)=>'<div class="panel panel-'+p.t+'"><div class="cap">'+esc(p.label)+'</div>'+draw[p.t](p,w,old(p),s)+'</div>';
 return '<div class="cols'+(split?' split':'')+'"><div class="main">'+main.map(p=>one(p,mw,false)).join('')+'</div>'+(side.length?'<div class="side">'+side.map(p=>one(p,sw,split)).join('')+'</div>':'')+'</div>';
}
function story(f,data,i){
 const n=data.plan.length,facts=f.facts||[];
 return (facts.length?'<div class="facts">'+facts.map(([k,v,t])=>'<div class="fact" '+tone(t)+'><small>'+esc(k)+'</small><b>'+esc(v)+'</b></div>').join('')+'</div>':'')
 +'<div class="say'+(f.tone?' t-'+f.tone:'')+'"><div class="now">'+(f.skipped?'<span class="skip">'+f.skipped+' similar steps skipped</span>':'')+(f.gap?'<div class="gap"><b>In between, not drawn:</b> '+esc(f.gap)+'</div>':'')+'<b>'+esc(f.title)+'</b>'+(f.calc?'<div class="calc">'+esc(f.calc)+'</div>':'')+'<p>'+esc(f.say)+'</p></div>'
 +'<ol class="plan" aria-label="Algorithm outline">'+data.plan.map((t,k)=>'<li value="'+(k+1)+'"'+(k===f.plan?' class="on" aria-current="step"':'')+'>'+esc(t)+'</li>').join('')+'</ol></div>';
}
function lesson(data){
 let mode='brute',pos=0,width=0;for(const m of ['brute','fast'])data[m].frames.at(-1).view.forEach(p=>{if(p.t==='stack')p.calm=1});const now=()=>data[mode].frames;
 const W=()=>Math.max(260,Math.floor(($('visual').clientWidth||900)));
 function aim(){for(const s of $('visual').querySelectorAll('.scroll')){if(s.dataset.fx!==undefined)s.scrollLeft=+s.dataset.fx-s.clientWidth/2;const o=s.dataset.op&&s.querySelector('.now');if(o){const first=[...s.querySelectorAll('.op')].find(q=>o.offsetLeft+o.offsetWidth-q.offsetLeft<=s.clientWidth);if(first)s.scrollLeft=first.offsetLeft-s.offsetLeft}}}
 /* One node size per panel for the whole walkthrough: the largest that fits every frame. */
 function fit(fs,w){
  const L={};fs.forEach(f=>f.view.forEach(p=>{if(p.t==='linked'&&p.ring===undefined)(L[p.label]??=[]).push(p)}));
  for(const ps of Object.values(L)){const top=[];ps.forEach(p=>draw.linked({...p,probe:1},w).forEach((o,j)=>{top[j]??=[0,0,0];o.forEach((v,k)=>top[j][k]=Math.max(top[j][k],v))}));ps.forEach(p=>p.rise=top)}
  const by={};fs.forEach(f=>f.view.forEach(p=>{if((p.t==='nary')&&p.nodes.length)(by[p.label]??=[]).push(p)}));
  for(const ps of Object.values(by)){const inner=ps[0].side&&w>=820?240:w>=820&&fs.some(f=>f.view.some(p=>p.side))?w-268:w;let k=0;while(k<NARY.length-1&&!ps.every(p=>draw.nary({...p,size:k,probe:1},inner)))k++;ps.forEach(p=>p.size=k)}
 }
 /* Reserve the tallest frame's height once, so stepping never moves the page or the buttons. */
 function reserve(){
  const w=W(),fs=now(),gap=Math.ceil(fs.length/70);width=w;fit(fs,w);$('visual').style.minHeight=$('story').style.minHeight='';
  const m=$('measure');m.style.width=$('visual').clientWidth+'px';let a=0,b=0;
  const each=(make)=>{let h=0;for(let i=0;i<fs.length;i+=gap){m.innerHTML=make(fs[i],i);h=Math.max(h,m.offsetHeight)}m.innerHTML=make(fs.at(-1),fs.length-1);h=Math.max(h,m.offsetHeight);m.innerHTML='';return h};
  a=each((f,i)=>stage(f,w));b=each((f,i)=>story(f,data[mode],i));$('visual').style.minHeight=a+'px';$('story').style.minHeight=b+'px';
 }
 function render(){
  const fs=now(),f=fs[pos],last=fs.length-1;
  $('brute').setAttribute('aria-pressed',mode==='brute');$('fast').setAttribute('aria-pressed',mode==='fast');
  $('visual').innerHTML=stage(f,width,fs[pos-1]);$('story').innerHTML=story(f,data[mode],pos);aim();
  $('step').textContent='Step '+(pos+1)+' of '+fs.length;$('progress').max=last;$('progress').value=pos;$('progress').style.setProperty('--at',last?pos/last*100+'%':'100%');
  $('prev').disabled=pos===0;$('next').disabled=pos===last;$('reset').disabled=pos===0;
  if($('historyBox').open)history();
 }
 function history(){$('history').innerHTML=now().slice(0,pos+1).map((f,i)=>'<li><button type="button" data-go="'+i+'"'+(i===pos?' aria-current="step"':'')+'><span>'+(i+1)+'</span><b>'+esc(f.title)+'</b>'+(f.calc?'<small>'+esc(f.calc)+'</small>':'')+'</button></li>').join('')}
 const go=i=>{pos=clamp(0,i,now().length-1);render()},pick=m=>{mode=m;pos=0;reserve();render()};
 $('brute').onclick=()=>pick('brute');$('fast').onclick=()=>pick('fast');
 $('prev').onclick=()=>go(pos-1);$('next').onclick=()=>go(pos+1);$('reset').onclick=()=>go(0);$('progress').oninput=()=>go(+$('progress').value);
 $('historyBox').ontoggle=()=>{if($('historyBox').open)history()};
 $('history').onclick=e=>{const b=e.target.closest('[data-go]');if(b)go(+b.dataset.go)};
 $('walk').onkeydown=e=>{if(e.target.id==='progress'||e.altKey||e.ctrlKey||e.metaKey)return;if(e.key==='ArrowRight'){e.preventDefault();go(pos+1)}else if(e.key==='ArrowLeft'){e.preventDefault();go(pos-1)}};
 let t;window.addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(()=>{if(W()!==width){reserve();render()}},120)});
 pick('brute');
}
