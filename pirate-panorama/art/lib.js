let seed=7; const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647}; const rr=(a,b)=>a+(b-a)*R();
const INK='#1a1230'; let uid=0; const f=n=>Math.round(n*10)/10;
const mix=(a,b,t)=>{const p=h=>(h=h.length==4?'#'+[...h.slice(1)].map(c=>c+c).join(''):h)&&[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=p(a),y=p(b);return '#'+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')).join('')};
const dark=c=>mix(c,'#2a1060',.36), lite=c=>mix(c,'#ffffff',.45);
function cr(pts,n=12){const o=[];for(let i=0;i<pts.length-1;i++){const a=pts[Math.max(0,i-1)],b=pts[i],c=pts[i+1],d=pts[Math.min(pts.length-1,i+2)];
 for(let k=0;k<n;k++){const t=k/n,t2=t*t,t3=t2*t;o.push(b.map((_,j)=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t2+(3*b[j]-a[j]-3*c[j]+d[j])*t3)))}}o.push(pts.at(-1));return o}
// tapered tube: pts [x,y,halfwidth]
function tube(pts,cap=true){const s=cr(pts),L=[],Q=[];s.forEach((p,i)=>{const a=s[Math.max(0,i-1)],b=s[Math.min(s.length-1,i+1)];let dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;const w=Math.max(p[2],.3);L.push([p[0]-dy/l*w,p[1]+dx/l*w]);Q.push([p[0]+dy/l*w,p[1]-dx/l*w])});
 const e=s.at(-1)[2],b=s[0][2];Q.reverse();const j=a=>a.map(p=>f(p[0])+' '+f(p[1])).join('L');
 return `M${j(L)}`+(cap&&e>1?`A${f(e)} ${f(e)} 0 0 0 ${f(Q[0][0])} ${f(Q[0][1])}`:'')+`L${j(Q)}`+(cap&&b>1?`A${f(b)} ${f(b)} 0 0 0 ${f(L[0][0])} ${f(L[0][1])}`:'')+'Z'}
function blob(p){const n=p.length;let d=`M${f(p[0][0])} ${f(p[0][1])}`;for(let i=0;i<n;i++){const a=p[(i-1+n)%n],b=p[i],c=p[(i+1)%n],e=p[(i+2)%n];d+=`C${f(b[0]+(c[0]-a[0])/6)} ${f(b[1]+(c[1]-a[1])/6)} ${f(c[0]-(e[0]-b[0])/6)} ${f(c[1]-(e[1]-b[1])/6)} ${f(c[0])} ${f(c[1])}`}return d+'Z'}
const el=(x,y,a,b=a)=>`M${f(x-a)} ${f(y)}A${f(a)} ${f(b)} 0 1 1 ${f(x+a)} ${f(y)}A${f(a)} ${f(b)} 0 1 1 ${f(x-a)} ${f(y)}Z`;
const pg=p=>'M'+p.map(q=>f(q[0])+' '+f(q[1])).join('L')+'Z';
// pointed star/spike ring
function spikes(cx,cy,r,len,a0,a1,n,{jit=.25,sweep=.25,sq=1}={}){let d='';const st=(a1-a0)/n;const at=(a,q)=>[cx+Math.cos(a)*q,cy+Math.sin(a)*q*sq];
 let p=at(a0,r);d=`M${f(p[0])} ${f(p[1])}`;for(let i=0;i<n;i++){const a=a0+st*i,m=a+st*(.5+sweep),e=a+st,l=r+len*(1+rr(-jit,jit));const c1=at(a+st*.22,r+len*.55),t=at(m,l),c2=at(m+st*.05,r+len*.3),q=at(e,r);d+=`Q${f(c1[0])} ${f(c1[1])} ${f(t[0])} ${f(t[1])}Q${f(c2[0])} ${f(c2[1])} ${f(q[0])} ${f(q[1])}`}return d+'Z'}
class Fig{constructor(o={}){this.p=[];this.s=[];this.sw=o.sw??5;this.halo=o.halo??'#fff8e0';this.hw=o.hw??20}
 a(d,fill,o={}){const sw=o.sw??this.sw,sh=o.shade??(fill[0]=='#'?dark(fill):null),B=(d.match(/-?\d+\.?\d*/g)||[]).map(Number),k=/[hvaHV]/.test(d)?1:Math.min(1,(d.includes('A')&&d.length<120?2*Math.abs(B[2]):Math.max(...B.filter((_,i)=>i%2==0))-Math.min(...B.filter((_,i)=>i%2==0)))/110),dx=o.dx??-9*k,dy=o.dy??-8*k;
  if(!o.nh)this.s.push(d);
  if(sw)this.p.push(`<path d="${d}" fill="none" stroke="${o.ink||INK}" stroke-width="${sw*1.8}" stroke-linejoin="round"/>`);
  if(sh&&o.flat!==1){const id='c'+(++uid);this.p.push(`<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${sh}"/><path d="${d}" fill="${fill}" transform="translate(${dx} ${dy})"/>${o.in||''}</g>`)}
  else this.p.push(`<path d="${d}" fill="${fill}"/>`);
  return this}
 l(d,w=4,c=INK,o=''){this.p.push(`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${o}/>`);return this}
 f(d,c,op=1){this.p.push(`<path d="${d}" fill="${c}" opacity="${op}"/>`);return this}
 raw(s){this.p.push(s);return this}
 out(x,y,s=1,rot=0,flip=1){return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s*flip} ${s})">`+(this.hw?`<path d="${this.s.join('')}" fill="${this.halo}" stroke="${this.halo}" stroke-width="${this.hw}" stroke-linejoin="round"/>`:'')+this.p.join('')+'</g>\n'}}
// ---- faces
function eye(c,x,y,w,h,col,o={}){const k=o.side||1;
 if(o.wink){c.l(`M${x-w} ${y+4}Q${x} ${y-h*.7} ${x+w} ${y+4}`,7);return}
 c.f(el(x,y,w,h),'#fff');const id='e'+(++uid),lx=o.lx||0,ly=o.ly||0;
 c.raw(`<clipPath id="${id}"><path d="${el(x,y,w,h)}"/></clipPath><g clip-path="url(#${id})"><path d="${el(x+lx,y+ly+2,w*.8,h*.86)}" fill="${dark(col)}"/><path d="${el(x+lx,y+ly+h*.35,w*.66,h*.55)}" fill="${col}"/><path d="${el(x+lx,y+ly+h*.62,w*.4,h*.22)}" fill="${lite(col)}"/><path d="${el(x+lx,y+ly,w*.38,h*.42)}" fill="${INK}"/><path d="M${x-w} ${y-h}h${2*w}v${h*.42}q${-w} ${-h*.22} ${-2*w} 0Z" fill="#2a1060" opacity=".35"/></g>`);
 c.f(el(x+lx-w*.3,y+ly-h*.38,w*.32,h*.26),'#fff').f(el(x+lx+w*.32,y+ly+h*.36,w*.15,h*.12),'#fff');
 c.f(`M${x-w*1.15} ${y-h*.25}Q${x-w*.6} ${y-h*1.28} ${x+w*.2} ${y-h*1.12}Q${x+w*1.05} ${y-h} ${x+w*1.15} ${y-h*.2}Q${x+w*.6} ${y-h*.86} ${x} ${y-h*.88}Q${x-w*.7} ${y-h*.86} ${x-w*1.15} ${y-h*.25}Z`,INK);
 c.l(`M${x-w*.6} ${y+h}Q${x} ${y+h*1.12} ${x+w*.6} ${y+h}`,2.5)}
function grin(c,x,y,w,h,o={}){const d=`M${x-w} ${y-h*.15}Q${x} ${y+h*.18} ${x+w} ${y-h*.2}Q${x+w*.85} ${y+h} ${x} ${y+h}Q${x-w*.85} ${y+h} ${x-w} ${y-h*.15}Z`;const id='m'+(++uid);
 c.raw(`<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="#7a1038"/><path d="${el(x,y+h,w*.6,h*.42)}" fill="#ff7a8a"/><path d="M${x-w} ${y-h*.3}h${2*w}v${h*.42}q${-w} ${h*.3} ${-2*w} 0Z" fill="#fff"/>${o.fang?`<path d="M${x-w*.6} ${y+h*.1}l${w*.12} ${h*.35}l${w*.12} ${-h*.3}ZM${x+w*.36} ${y+h*.12}l${w*.12} ${h*.35}l${w*.12} ${-h*.35}Z" fill="#fff"/>`:''}</g>`);
 c.l(d,4).l(`M${x-w-5} ${y-h*.3}q4 2 5 7M${x+w+5} ${y-h*.35}q-4 2 -5 7`,3.5)}
function face(c,x,y,r,o){const s=o.skin,q=r/80;const p=(a,b)=>[x+a*q,y+b*q];
 c.a(el(x-78*q,y+12*q,13*q,18*q),s,{sw:4}).a(el(x+78*q,y+12*q,13*q,18*q),s,{sw:4});
 c.a(blob([p(-76,-30),p(-40,-80),p(40,-80),p(76,-30),p(72,22),p(46,62),p(8,86),p(-8,86),p(-46,62),p(-72,22)]),s,{dx:-7,dy:-9});
 const ex=o.look||0,g=new Fig();
 eye(c,x+(-33+ex)*q,y+14*q,17*q,24*q,o.eye,{lx:(o.lx||0)*q,ly:o.ly||0});eye(c,x+(35+ex)*q,y+14*q,17*q,24*q,o.eye,{lx:(o.lx||0)*q,ly:o.ly||0,wink:o.wink});
 const b=o.brow??8;c.l(`M${x+(-54+ex)*q} ${y+(-20-b*.4)*q}Q${x+(-34+ex)*q} ${y+(-28-b*.2)*q} ${x+(-14+ex)*q} ${y+(-20+b*.7)*q}M${x+(56+ex)*q} ${y+(-20-b*.4)*q}Q${x+(36+ex)*q} ${y+(-28-b*.2)*q} ${x+(16+ex)*q} ${y+(-20+b*.7)*q}`,6.5*q,o.browc||INK);
 c.l(`M${x+(1+ex)*q} ${y+34*q}l${4*q} ${5*q}l${-5*q} ${1*q}`,3);
 c.raw(`<g stroke="#ff6a5a" stroke-width="3" stroke-linecap="round" opacity=".75">${[-58,-51,-44,46,53,60].map(k=>`<path d="M${x+k*q} ${y+46*q}l${-4*q} ${8*q}"/>`).join('')}</g>`);
 if(o.mouth=='smirk')c.l(`M${x+(-12+ex)*q} ${y+58*q}Q${x+(10+ex)*q} ${y+66*q} ${x+(27+ex)*q} ${y+50*q}`,4.5);else grin(c,x+(1+ex)*q,y+51*q,(o.mw||27)*q,(o.mh||23)*q,o)}
function bangs(c,x,y,r,col,tips,o={}){const q=r/80;let d=`M${x-84*q} ${y+22*q}Q${x-104*q} ${y-60*q} ${x-50*q} ${y-98*q}Q${x} ${y-124*q} ${x+50*q} ${y-98*q}Q${x+104*q} ${y-60*q} ${x+84*q} ${y+22*q}`;
 let px=70,py=-30;d+=`Q${x+80*q} ${y-10*q} ${x+px*q} ${y+py*q}`;tips.forEach(([tx,ty,bx,by])=>{d+=`Q${x+(px+tx)/2*q+4*q} ${y+(ty*.35+py*.65)*q} ${x+tx*q} ${y+ty*q}Q${x+(tx*.5+bx*.5)*q-3*q} ${y+(ty*.4+by*.6)*q} ${x+bx*q} ${y+by*q}`;px=bx;py=by});
 d+=`Q${x-80*q} ${y-10*q} ${x-84*q} ${y+22*q}Z`;
 c.a(d,col,{dx:-4,dy:-10,in:`<path d="M${x-62*q} ${y-62*q}Q${x-10*q} ${y-98*q} ${x+56*q} ${y-66*q}L${x+44*q} ${y-56*q}L${x+30*q} ${y-66*q}L${x+12*q} ${y-60*q}L${x-6*q} ${y-74*q}L${x-22*q} ${y-60*q}L${x-40*q} ${y-66*q}Z" fill="${o.hl||lite(col)}" opacity=".85"/>`})}
function fist(c,x,y,r,s,a=0){const ca=Math.cos(a),sa=Math.sin(a),t=(u,v)=>[x+(u*ca-v*sa)*r,y+(u*sa+v*ca)*r],m=p=>p.map(n=>f(n)).join(' ');
 c.a(blob([t(-.9,-.6),t(-.3,-1),t(.5,-.95),t(1,-.5),t(1,.4),t(.5,.9),t(-.4,.9),t(-.95,.4)]),s,{dx:-5,dy:-5});
 for(const v of[-.45,0,.45])c.l(`M${m(t(1,v))}Q${m(t(.6,v-.08))} ${m(t(.25,v))}`,3.5);c.a(tube([[...t(-.5,.5),r*.24],[...t(0,.62),r*.26],[...t(.45,.3),r*.22]]),s,{sw:3.5,dx:-3,dy:-3})}
function palm(c,x,y,r,s,a=0){const t=(u,v)=>[x+(u*Math.cos(a)-v*Math.sin(a))*r,y+(u*Math.sin(a)+v*Math.cos(a))*r];
 [[-.72,-.55,-1.15,-1.45],[-.28,-.8,-.42,-1.85],[.2,-.8,.35,-1.85],[.65,-.55,1.08,-1.5]].forEach(q=>c.a(tube([[...t(q[0],q[1]),r*.27],[...t((q[0]+q[2])/2,(q[1]+q[3])/2),r*.27],[...t(q[2],q[3]),r*.23]]),s,{dx:-4,dy:-4}));
 c.a(tube([[...t(-.6,.4),r*.32],[...t(-1.2,.15),r*.3],[...t(-1.65,-.3),r*.24]]),s,{dx:-4,dy:-4});
 c.a(blob([t(-.95,-.5),t(-.3,-.85),t(.35,-.85),t(.95,-.5),t(.85,.5),t(.3,.98),t(-.35,.98),t(-.9,.5)]),s,{dx:-6,dy:-6});
 const m=p=>p.map(f).join(' ');c.l(`M${m(t(-.6,.1))}Q${m(t(-.2,-.35))} ${m(t(.6,-.3))}M${m(t(-.45,-.35))}Q${m(t(.05,.05))} ${m(t(-.1,.65))}`,3.5,dark(s))}
function boot(c,x,y,a,s,col,sole='#fff3d0'){const t=(u,v)=>[x+(u*Math.cos(a)-v*Math.sin(a))*s,y+(u*Math.sin(a)+v*Math.cos(a))*s];
 c.a(blob([t(-.75,-.7),t(.35,-.7),t(.75,-.25),t(1.7,.05),t(1.9,.65),t(1.2,.85),t(-.7,.85),t(-.95,.3)]),col,{dx:-6,dy:-7});
 c.a(pg([t(-.95,.65),t(1.95,.65),t(1.85,1.02),t(-.88,1.02)]),sole,{sw:4,dx:0,dy:-4});c.a(tube([[...t(-.8,-.75),s*.24],[...t(.5,-.75),s*.24]]),sole,{sw:4,dx:0,dy:-4})}
// blocks: oblique cuboid, front face at x,y
function box(c,x,y,w,h,d,col,o={}){const e=d*.55,g=d*.42;c.a(pg([[x,y],[x+e,y-g],[x+w+e,y-g],[x+w,y]]),lite(col),{flat:1,sw:o.sw});c.a(pg([[x+w,y],[x+w+e,y-g],[x+w+e,y+h-g],[x+w,y+h]]),dark(col),{flat:1,sw:o.sw});c.a(pg([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]),col,{sw:o.sw,shade:mix(col,'#2a1060',.16),dx:-w*.12,dy:-h*.12})}
const star=(x,y,r,k=.45,n=5,a=-Math.PI/2)=>pg([...Array(n*2)].map((_,i)=>{const q=i%2?r*k:r,t=a+i*Math.PI/n;return[x+Math.cos(t)*q,y+Math.sin(t)*q]}));
function cute(c,x,y,g,h,col,o={}){eye(c,x-g,y,h*.72,h,col,o);eye(c,x+g,y,h*.72,h,col,{...o,wink:o.wink})}
module.exports={R,rr,INK,f,mix,dark,lite,cr,tube,blob,el,pg,spikes,Fig,eye,grin,face,bangs,fist,palm,boot,box,star,cute,id:()=>'u'+(++uid)};
