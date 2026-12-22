// Builds the panorama: node scene.js -> build/ (art.svg plus the HTML pages build.sh prints)
process.chdir(__dirname);require('fs').mkdirSync('build',{recursive:true});
const L=require('./lib'),C=require('./cast'),fs=require('fs');const {rr,INK,mix,dark,lite,cr,tube,blob,el,pg,spikes,Fig,eye,grin,box,star,cute}=L;const PI=Math.PI;const f=n=>Math.round(n*10)/10;
let o='';const F=(o)=>new Fig({hw:0,...o});
const defs=`<defs><linearGradient id="sky" x1="0" x2="1"><stop offset="0" stop-color="#4a1f9e"/><stop offset=".2" stop-color="#2f58d8"/><stop offset=".38" stop-color="#2cb4f0"/><stop offset=".5" stop-color="#8ff0ff"/><stop offset=".63" stop-color="#ffd95a"/><stop offset=".8" stop-color="#ff7a2a"/><stop offset="1" stop-color="#b81448"/></linearGradient>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="2000" cy="420" r="900"><stop offset="0" stop-color="#fffbe0"/><stop offset=".3" stop-color="#fff2a0" stop-opacity=".8"/><stop offset="1" stop-color="#fff2a0" stop-opacity="0"/></radialGradient>
<clipPath id="page"><rect width="4000" height="1000"/></clipPath></defs>`;
o+='<rect width="4000" height="1000" fill="url(#sky)"/>';
let rays='';for(let i=0;i<72;i+=1){const a=i/72*2*PI+rr(-.02,.02),w=rr(.012,.03);rays+=pg([[2000,420],[2000+2300*Math.cos(a-w),420+2300*Math.sin(a-w)],[2000+2300*Math.cos(a+w),420+2300*Math.sin(a+w)]])}
o+=`<path d="${rays}" fill="#fff" opacity=".2"/><rect width="4000" height="1000" fill="url(#glow)"/>`;
// halftone at both ends
let dots='';for(let x=0;x<4000;x+=22)for(let y=0;y<700;y+=22){const e=Math.max(0,Math.abs(x-2000)/2000-.42),r=e*11*(1-y/900);if(r>1)dots+=el(x+(y/22%2)*11,y,r)}o+=`<path d="${dots}" fill="#1a1230" opacity=".2"/>`;
let st='';for(let i=0;i<70;i++)st+=star(rr(0,1000),rr(0,420),rr(4,13),.3,4);o+=`<path d="${st}" fill="#fff"/>`;
function cloud(x,y,s,col='#fff',sh='#bfe0ff'){const b=[[-150,20,46],[-90,-14,60],[-20,-46,74],[60,-20,64],[125,16,50],[0,24,60],[-60,34,46],[70,34,46]];const p=b.map(q=>el(...q)).join('');
 return `<g transform="translate(${x} ${y}) scale(${s})"><path d="${p}" fill="${INK}" stroke="${INK}" stroke-width="11"/><path d="${p}" fill="${sh}"/><path d="${b.map(q=>el(q[0]-6,q[1]-10,q[2]-8)).join('')}" fill="${col}"/><path d="M-48 -52a30 30 0 1 1 34 34a17 17 0 1 1 -10 -26M52 -18a24 24 0 1 1 28 26M-112 -6a22 22 0 1 0 26 24" fill="none" stroke="${INK}" stroke-width="4.5" stroke-linecap="round"/></g>`}
[[1330,70,.6,'#d8f0ff','#8ac0f0'],[1720,70,.6],[1300,360,.9],[2300,90,.75],[2520,330,.9,'#fff6d8','#ffc27a'],[3010,330,.8,'#ffe6b0','#ff9a5a'],[3330,60,.7,'#ffc890','#e85a4a'],[1010,400,.8,'#e0e6ff','#8aa0f0']].forEach(a=>o+=cloud(...a));
// sparks, speed drops, coins in air
{const c=F({sw:3.5});for(let i=0;i<60;i++){const x=rr(60,3940),y=rr(40,760);if(i%3==0)c.a(star(x,y,rr(9,20),.28,4),'#fff',{sw:0,flat:1});else if(i%3==1&&Math.abs(x-2000)<1100)c.a(el(x,y,rr(9,14),rr(6,14)),'#ffd23a',{dx:-3,dy:-3})}
 o+=c.out(0,0)}
// ---- giants
function kraken(){const c=F({sw:8}),B='#9a3ae0',P='#ffb0e8';
 const ten=(p,t)=>{c.a(tube(p),B,{dx:-12,dy:-12});const s=cr(p,6);for(let i=2;i<s.length-3;i+=2){const a=s[i-1],b=s[i+1],l=Math.hypot(b[0]-a[0],b[1]-a[1]),w=s[i][2];if(w<9)continue;const k=t||1;c.a(el(s[i][0]-k*(b[1]-a[1])/l*w*.55,s[i][1]+k*(b[0]-a[0])/l*w*.55,w*.3),P,{sw:3.5})}};
 ten([[120,640,70],[20,480,62],[-10,300,50],[60,170,36],[140,190,24],[120,250,8]],-1);ten([[520,640,72],[660,540,60],[700,380,50],[640,250,38],[560,250,26],[570,310,8]],1);
 c.a(tube([[330,560,140],[330,880,200]]),B,{dx:-20,dy:0});c.a(blob([[130,420],[90,240],[170,80],[330,20],[490,80],[570,240],[530,420],[470,620],[190,620]]),B,{dx:-20,dy:-18});
 [[200,130,26],[250,84,17],[440,110,30],[494,180,18],[160,200,15]].forEach(q=>c.a(el(...q),'#c878ff',{sw:4}));
 c.a('M150 400Q330 560 510 400Q520 610 330 620Q140 610 150 400Z','#7a1038',{sw:7,flat:1});c.a(blob([[230,585],[330,530],[430,585],[330,630]]),'#ff7a8a',{sw:5});let t='M152 404Q330 562 508 404L500 440';for(let i=0;i<8;i++){const x=480-i*43,y=452+Math.sin((i+1)/8.5*PI)*52;t+=`L${x} ${y+34}L${x-20} ${y+4}`}c.a(t+'Z','#fff',{sw:5});
 eye(c,240,290,56,66,'#ffc81e',{lx:12});eye(c,424,290,56,66,'#ffc81e',{lx:12});c.l('M160 196Q230 180 296 232M506 196Q436 180 370 232',22);
 ten([[-40,980,96],[60,800,82],[210,720,64],[330,770,44],[320,850,28],[270,840,8]],1);ten([[640,960,90],[560,800,76],[470,700,50],[520,640,30],[570,670,8]],-1);return c}
o+=kraken().out(20,40,1);
{const c=F();box(c,120,205,80,80,60,'#38d080');cute(c,160,240,16,12,'#1a1230');c.l('M150 262q10 8 20 0',5);o+=c.out(-62,0)}
function whale(){const c=F({sw:7}),B='#2a48b8';
 c.a(tube([[250,30,70],[400,-20,44],[480,-90,20]]),B).a(blob([[470,-80],[420,-170],[350,-190],[400,-110]]),B).a(blob([[480,-90],[540,-160],[620,-150],[560,-80]]),B);
 let s='';for(let i=0;i<46;i++)s+=star(rr(-110,270),rr(-130,30),rr(3,11),.3,4);
 c.a(blob([[-330,40],[-300,-80],[-150,-150],[60,-130],[230,-50],[310,40],[200,120],[0,160],[-220,140]]),B,{dx:-10,dy:-16,in:`<path d="${blob([[-200,-60],[0,-130],[200,-20],[60,0]])}" fill="#7a3ae0" opacity=".7"/><path d="${s}" fill="#fff"/>`});
 c.a('M-330 40Q-180 80 -60 60Q120 40 250 90Q120 170 0 160Q-280 170 -330 40Z','#e6f2ff',{dx:0,dy:-14});for(let i=0;i<6;i++)c.l(`M${-270+i*50} ${84+i*2}Q${-220+i*50} ${130} ${-130+i*50} ${146-i*2}`,4,'#7a96d8');
 c.a(blob([[-60,90],[20,80],[60,190],[20,230],[-40,170]]),B);eye(c,-190,6,24,28,'#28c8e8');c.l('M-226 -36q30 -18 60 0',8);c.l('M-318 48Q-240 82 -150 66',6);
 c.a('M-120 -146Q-150 -230 -220 -220Q-190 -270 -120 -230Q-60 -290 -10 -240Q-80 -230 -100 -146Z','#9af0ff');return c}
o+=whale().out(1010,165,.9,-4);
function dragon(){const c=F({sw:8}),B='#d82a3a',Y='#ffc84a';// faces left
 c.a('M330 120Q300 -160 80 -330L60 -230L-60 -300L-40 -190L-150 -200Q20 -100 120 120Z','#7a1a5a',{dx:-12,dy:-14});c.l('M300 90Q200 -120 70 -300M260 90Q120 -100 -50 -270M200 90Q60 -70 -130 -190',6);
 c.a(tube([[330,620,190],[330,380,150],[240,200,120]]),B,{dx:-24,dy:-10});for(let i=0;i<7;i++)c.a(tube([[150-i*-6,300+i*62,24],[230-i*-4,322+i*62,28],[300,306+i*62,14]]),Y,{sw:5});
 c.a('M170 40Q240 -80 360 -100Q290 -40 270 60Z','#fff2c8').a('M90 0Q130 -110 240 -160Q180 -70 180 30Z','#fff2c8');
 // lower jaw
 c.a(blob([[-190,300],[-120,250],[80,220],[170,180],[190,280],[60,350],[-110,360]]),B,{dx:-6,dy:-12});c.f('M-222 180L100 130L200 190L130 262L-165 312Z','#7a1038').a('M-120 300Q-40 230 80 235Q40 290 -90 312Z','#ff7a8a',{sw:5});
 for(let i=0;i<5;i++)c.a(pg([[-160+i*46,300-i*13],[-142+i*46,244-i*11],[-120+i*46,292-i*13]]),'#fff',{sw:5});
 c.a(blob([[-250,130],[-220,70],[-120,60],[-20,10],[80,-30],[200,10],[260,110],[220,220],[120,210],[60,170],[-80,190],[-200,200]]),B,{dx:-8,dy:-20});for(let i=0;i<6;i++)c.a(pg([[-206+i*48,194-i*3],[-184+i*48,248-i*6],[-160+i*48,190-i*3]]),'#fff',{sw:5});
 c.a(blob([[-216,96],[-190,76],[-170,100],[-196,114]]),INK,{flat:1,sw:0});eye(c,42,74,38,38,'#38d080',{lx:-9});c.a('M-30 20Q50 -10 110 60L100 24Q40 -46 -36 -8Z',Y,{sw:6});
 for(let i=0;i<3;i++)c.a(spikes(210+i*30,60+i*70,30,90,-.5,.9,2),Y,{sw:6});c.l('M130 130q20 14 40 0M150 160q20 14 40 0M120 100q-6 40 20 70',5,dark(B));
 return c}
o+=dragon().out(3690,130,1.02);
// block sky islands
function island(x,y,s,n,g='#4ad06a'){const c=F();for(let r=2;r>=0;r--){const m=n-(2-r)*0;}
 for(let r=0;r<3;r++)for(let i=r;i<n-r;i++)box(c,i*60+ (r?6:0),60+r*60*.9,60,60,60,r==0?'#a8673a':r==1?'#8a4e34':'#6a3a3a');for(let i=0;i<n;i++)box(c,i*60,30,60,34,60,g);return c.out(x,y,s)}
o+=island(2560,150,.8,6);{const c=F();box(c,20,-30,26,60,24,'#8a4e2a');box(c,-20,-110,100,80,70,'#ff7ab0');box(c,6,-160,54,50,40,'#ff9ac8');box(c,150,-60,120,90,70,'#e8ecf8');box(c,150,-100,30,40,24,'#e8ecf8');box(c,196,-100,30,40,24,'#e8ecf8');box(c,240,-100,30,40,24,'#e8ecf8');c.f('M192 -14h34v44h-34Z',INK);c.l('M280 -120v-90',7);c.a('M282 -210L350 -186L282 -160Z','#ff4d5e');o+=c.out(2570,150,.8)}
o+=island(2960,250,.5,3,'#ffd23a')+island(1590,240,.5,3,'#ff7ab0');for(let i=0;i<5;i++){const c=F();box(c,0,0,60,60,50,['#ff4d5e','#ffd23a','#38d080','#28c8e8','#b04be8'][i]);o+=c.out(2420-i*14+rr(-10,10)+(i*46),420-i*52,.55,rr(-14,14))}
// ---- ship behind hero
{const c=F({sw:7}),W='#b5652f';
 c.a(tube([[1760,60,13],[1760,700,17]]),'#8a4e2a',{dx:-6,dy:0}).a(tube([[2290,110,12],[2290,700,16]]),'#8a4e2a',{dx:-6,dy:0});
 const sail=(x,y,w,h,k)=>{c.a(`M${x-w} ${y}Q${x} ${y+26} ${x+w} ${y}Q${x+w*1.22} ${y+h*.55} ${x+w*1.02} ${y+h}Q${x} ${y+h*.8} ${x-w*1.02} ${y+h}Q${x-w*.76} ${y+h*.5} ${x-w} ${y}Z`,k,{dx:-14,dy:-10});c.l(`M${x-w*.5} ${y+20}Q${x-w*.3} ${y+h*.5} ${x-w*.5} ${y+h*.82}M${x+w*.55} ${y+20}Q${x+w*.74} ${y+h*.5} ${x+w*.56} ${y+h*.82}`,4,dark(k));c.a(tube([[x-w-16,y,10],[x+w+16,y,10]]),'#8a4e2a')};
 sail(1760,130,150,170,'#fff4dc');sail(1760,330,185,220,'#fff4dc');sail(2290,170,130,150,'#fff4dc');sail(2290,350,170,210,'#fff4dc');
 c.a(star(2296,440,74,.62,8),'#ff7a1a').f(el(2274,432,9,13),INK).f(el(2316,432,9,13),INK).l('M2264 458Q2296 492 2328 458',8);
 c.a(star(1766,430,74,.62,8),'#1fb5a8').f(el(1744,422,9,13),INK).f(el(1786,422,9,13),INK).l('M1734 448Q1766 482 1798 448',8);
 c.a('M1760 60L1900 84L1840 104L1890 134L1760 122Z','#ff4d5e');c.a('M2290 100L2400 120L2350 138L2390 160L2290 152Z','#28c8e8');
 c.a('M1330 700Q1500 760 2000 760Q2500 760 2720 670L2620 960H1440Z',W,{dx:0,dy:-22});for(let i=1;i<6;i++)c.l(`M${1350+i*18} ${724+i*36}Q2000 ${800+i*32} ${2700-i*18} ${700+i*40}`,4,dark(W));c.a('M1310 676Q1500 736 2000 736Q2500 736 2745 640L2736 684Q2500 776 2000 776Q1500 776 1324 716Z','#ffd23a',{dx:0,dy:-14});o+=c.out(0,0)}
// ---- waves
function wave(y,amp,n,col,foam,ph){const w=4300/n;let d=`M-150 1100V${y}`,fm='',ln='';for(let i=0;i<n;i++){const x=-150+i*w+ph,a=amp*rr(.75,1.25);
  d+=`Q${f(x+w*.42)} ${f(y+6)} ${f(x+w*.6)} ${f(y-a*.8)}Q${f(x+w*.68)} ${f(y-a*1.3)} ${f(x+w*.98)} ${f(y-a*.95)}Q${f(x+w*.78)} ${f(y-a*.9)} ${f(x+w*.8)} ${f(y-a*.45)}Q${f(x+w*.83)} ${f(y)} ${f(x+w)} ${y}`;
  for(let k=0;k<8;k++){const t=k/7;fm+=el(x+w*(.56+.44*t),y-a*(.78+.42*Math.sin(t*PI*.8))+4,w*.034*(1+.7*Math.sin(t*9)))}
  for(let k=1;k<4;k++)ln+=`M${f(x+w*(.2+k*.09))} ${f(y+22*k)}Q${f(x+w*(.5+k*.05))} ${f(y+10*k)} ${f(x+w*(.6+k*.045))} ${f(y-a*.62+k*10)}`}
 d+='V1100Z';const c=F({sw:6});c.a(d,col,{dx:0,dy:16,shade:lite(col)});c.l(ln,4,foam,'opacity=".8"');c.raw(`<path d="${fm}" fill="${INK}" stroke="${INK}" stroke-width="9"/><path d="${fm}" fill="#fff"/>`);return c.out(0,0)}
o+=wave(800,90,11,'#1f6fd8','#a8ecff',40);
const P=(k,x,y,s,r=0,fl=1)=>o+=C[k]().out(x,y,s,r,fl);
// mid cast
P('owl',3160,165,.82,8);P('axo',1560,455,.62,-10);
P('walrus',2585,650,.92,3);P('painter',890,615,1,-4);P('navigator',1440,590,1,-3);P('rival',3375,575,1,3);P('knight',2935,530,.9,8);
o+=wave(905,70,14,'#18a4e0','#d8fbff',-60);
// treasure mound
{const c=F({sw:4});c.a(blob([[1560,1020],[1700,930],[1880,880],[2060,870],[2240,900],[2400,950],[2500,1020],[2000,1060]]),'#ffb81e',{dx:0,dy:-14});
 for(let i=0;i<150;i++){const t=rr(-1,1),x=2010+t*440,top=868+Math.abs(t)**1.6*120,y=top+Math.sqrt(i/150)*(1000-top);const a=rr(15,21),b=a*rr(.45,1);c.a(el(x,y,a,b),i%3?'#ffd23a':'#ffe67a',{sw:3.5,dx:-3,dy:-3}).l(el(x,y,a*.6,b*.6),2.2,'#b06a10')}
 [[1700,950,'#28c8e8'],[1860,905,'#ff4d7a'],[2300,930,'#38d080'],[2170,960,'#b04be8'],[1940,970,'#38d080']].forEach(([x,y,k])=>{c.a(pg([[x-24,y-6],[x-12,y-22],[x+12,y-22],[x+24,y-6],[x,y+24]]),k,{dx:-5,dy:-4}).l(`M${x-24} ${y-6}h48M${x-8} ${y-6}l8 30l8 -30`,2.5)});o+=c.out(0,0)}
P('hero',2010,560,1.22,-4);
P('ember',1745,815,.8,-6);P('zotter',1185,800,.78,-4);P('snail',620,850,.82);P('builder',3110,840,.8,-3);P('bcat',2770,865,.9);P('frog',3640,770,.95,4);P('axo',2330,800,.6,8,-1);
for(const [x,y,s,r,k] of[[120,900,.9,-14,'#ff4d5e'],[330,935,.7,10,'#28c8e8'],[3880,890,1,-10,'#38d080'],[1010,930,.6,18,'#ffd23a'],[3290,915,.7,14,'#ff7ab0'],[3440,935,.55,-8,'#28c8e8']]){const c=new Fig({hw:14});box(c,-40,-40,80,80,60,k);cute(c,0,-2,16,13,'#1a1230');c.l('M-10 20q10 9 20 0',5);o+=c.out(x,y,s,r)}
o+=wave(1000,46,20,'#0e7cc8','#d8fbff',20);
const inner=`${defs}<g clip-path="url(#page)">${o}</g><rect x="5" y="5" width="3990" height="990" fill="none" stroke="${INK}" stroke-width="10"/>`;
fs.writeFileSync('build/art.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="4000" height="1000" viewBox="0 0 4000 1000">${inner}</svg>`);
const pageHTML=(w,vb)=>`<!DOCTYPE html><body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" style="display:block" width="${w}" viewBox="${vb}">${inner}</svg>`;
fs.writeFileSync('build/full.html',pageHTML(2000,'0 0 4000 1000'));for(let i=0;i<4;i++)fs.writeFileSync(`build/q${i}.html`,pageHTML(1400,`${i*1000} 0 1000 1000`));

const pdf=(name,pages)=>fs.writeFileSync('build/'+name,`<!DOCTYPE html><style>@page{size:${pages.w}mm 300mm;margin:0}body{margin:0}svg{display:block;width:${pages.w}mm;height:299.9mm;break-after:page}svg:last-child{break-after:auto}</style>`+pages.v.map(v=>`<svg xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none" viewBox="${v}">${inner}</svg>`).join(''));
pdf('pdf1.html',{w:1200,v:['0 0 4000 1000']});pdf('pdf3.html',{w:400,v:[0,1,2].map(i=>`${i*4000/3} 0 ${4000/3} 1000`)});
fs.writeFileSync('build/big.html',pageHTML(7088,'0 0 4000 1000'));
