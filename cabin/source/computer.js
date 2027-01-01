// The flight computer: a small star chart, typed on a real keyboard, pointed at with a real mouse or a finger.
import SIGHTS from './sights.json'
import {scanPage} from './science.js'
export const DEST=[
 {n:'Amaranth Drift',k:'Pink nebula',x:.17,y:.60,t:['Where you started. Warm gas and slow rocks.','The best light for sleeping.'],c:[.62,.30,1],g:.40,rocks:1},
 {n:"Halden's Crown",k:'Ringed planet',x:.30,y:.30,t:['A banded blue giant with wide, bright rings.','Small moons keep it company.'],c:[.52,.66,1],g:.30},
 {n:'The Lanterns',k:'Twin suns',x:.25,y:.86,t:['An amber sun and a blue one, close enough','to share a bridge of burning gas.'],c:[1,.52,.22],g:.44},
 {n:'Verdigris Reach',k:'Green nebula',x:.44,y:.46,t:['Tall pillars of dust in glowing green gas.','New stars are forming along the edges.'],c:[.22,.95,.72],g:.36},
 {n:'Saltglass',k:'Star cluster',x:.42,y:.96,t:['Half a million old stars packed in a ball.','There is no true night anywhere inside.'],c:[1,.78,.48],g:.28},
 {n:'The Long Wheel',k:'Spiral galaxy',x:.92,y:.12,t:['A whole galaxy, seen from high above.','Pink clouds mark where stars are born.'],c:[.58,.62,1],g:.26},
 {n:'Quiet Mouth',k:'Black hole',x:.94,y:.68,t:['Light bends right around it. The chart','keeps you at a generous distance.'],c:[1,.62,.28],g:.36},
 {n:'Paleholm',k:'Ice planet',x:.32,y:.05,t:['Sunrise over frozen seas, with two moons up.','You hold just above the cloud tops.'],c:[.46,.78,1],g:.42},
 {n:'The Far Between',k:'Field of galaxies',x:.97,y:.34,t:['The dark between galaxies. Every smudge','out there is billions of stars.'],c:[.46,.54,.92],g:.11},
 {n:'Emberfall',k:'Lava planet',x:.03,y:.38,t:['Black rock split by rivers of fire. Its sun','pulls so hard that the ground never cools.'],c:[1,.40,.12],g:.34},
 {n:'Tidewater',k:'Ocean planet',x:.08,y:.12,t:['Blue seas, green islands and slow storms,','with northern lights over the pole.'],c:[.40,.66,1],g:.34},
 {n:'The Bellflower',k:'Dying star',x:.66,y:.24,t:['A star that gently blew itself apart. The','shells of gas are still opening.'],c:[1,.56,.44],g:.34},
 {n:'Old Thunder',k:'Storm planet',x:.31,y:.73,t:['A giant made of weather. The great storm','is older than most languages.'],c:[1,.78,.52],g:.36},
 {n:'Cinder Veil',k:'Exploded star',x:.62,y:.79,t:['What is left after a supernova: a tangle','of red and blue threads, still glowing.'],c:[.95,.42,.55],g:.34},
 {n:'The Long Dance',k:'Colliding galaxies',x:.98,y:.90,t:['Two galaxies passing through each other,','trailing long ribbons of stars.'],c:[.62,.66,1],g:.26},
 {n:'Larkspur',k:'Blue nebula',x:.76,y:.58,t:['Seven young stars in a drift of blue dust,','combed into threads by their light.'],c:[.32,.54,1],g:.40}]
DEST.forEach((d,i)=>{d.s=SIGHTS[i].map(([n,az,el,r,t])=>({n,az,el,r,t}))})
export const ZOOM=[1,1.6,2.5,3.8]
export const KEYS=['`','1','2','3','4','5','6','7','8','9','0','-','=','⌫','⇥','Q','W','E','R','T','Y','U','I','O','P','[',']','\\','CLR','A','S','D','F','G','H','J','K','L',';',"'",'↵','↵','⇧','Z','X','C','V','B','N','M',',','.','/','⇧','↑','⇧','ESC','','','','','','','','','','','←','↓','→']
const ACT={'⌫':'back','⇥':'tab','CLR':'clear','↵':'enter','ESC':'clear','↑':'up','↓':'down','←':'up','→':'down','⇧':'','':' '}
export const keyAct=i=>{const k=KEYS[i];return k in ACT?ACT[k]:k}
const W=1280,H=828,MONO='ui-monospace,"Roboto Mono",Menlo,Consolas,monospace',C={bg:'#04161e',line:'#1c5a6c',dim:'#4f9fb0',txt:'#9ff0ff',hot:'#ffb050',pane:'#082631',sel:'#0f4354',ink:'#1a0c04'}
const ly=(a,b)=>Math.round(Math.hypot((a.x-b.x)*1.6,a.y-b.y)*9400)
export class Chart{
 constructor(o){Object.assign(this,{o,here:0,sel:null,plot:false,q:'',hov:-1,hot:[],mins:5,trip:null,msg:'',dirty:true,mode:0,pg:0,sk:0,zi:0,px:.5,py:.5,live:false,cu:.62,cv:.45,t:0});this.cv2=document.createElement('canvas');this.cv2.width=W;this.cv2.height=H;this.g=this.cv2.getContext('2d');let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647;this.specks=Array.from({length:170},()=>[r(),r(),r()])}
 list(){const q=this.q.trim().toLowerCase();return DEST.map((d,i)=>i).filter(i=>!q||(DEST[i].n+' '+DEST[i].k).toLowerCase().includes(q))}
 pick(i){if(this.trip)return;this.sel=i===this.here?null:i;this.plot=false;this.msg=i===this.here?'You are already here.':'';this.dirty=true;this.o.beep(1)}
 key(k){if(!k)return;this.dirty=true;if(k==='tab')return this.tab((this.mode+1)%3);if(this.mode===2){const S=this.o.sci;if(k==='enter')S.main(this);else if(k==='up'||k==='down'){S.sel=1-S.sel;S.msg='';this.o.beep(1)}return}if(this.mode){if(k==='enter')return this.show();if(k==='='||k==='-')return this.zoom(k==='='?1:-1);if(k==='up'||k==='down'){const n=DEST[this.here].s.length;return this.sight((this.sk+(k==='down'?1:n-1))%n)}if(k==='clear'){if(this.live)this.o.look(-1);return}if(k==='back'||k===' ')return;this.mode=0}if(k==='enter')return this.go();if(k==='clear'){this.q='';this.msg='';return}if(k==='up'||k==='down'){const L=this.list().filter(i=>i!==this.here);if(!L.length)return;const j=L.indexOf(this.sel);const n=L[(j+(k==='down'?1:j<0?0:-1)+L.length)%L.length];this.pg=Math.floor(this.list().indexOf(n)/8);return this.pick(n)}
  if(this.trip)return;if(k==='back')this.q=this.q.slice(0,-1);else if(k.length===1&&this.q.length<16)this.q+=k.toUpperCase();this.pg=0;const L=this.list().filter(i=>i!==this.here);if(this.q&&L.length&&!L.includes(this.sel)){this.sel=L[0];this.plot=false}}
 tab(m){this.mode=m;this.dirty=true;this.o.beep(0)}
 sight(k){this.sk=k;this.zi=0;this.px=this.py=.5;this.dirty=true;this.o.beep(1);if(this.live)this.o.look(k)}
 zoom(d){const z=Math.min(ZOOM.length-1,Math.max(0,this.zi+d));if(z===this.zi)return this.o.beep(0);this.zi=z;if(!z)this.px=this.py=.5;this.dirty=true;this.o.beep(1)}
 show(){if(this.trip){this.o.beep(0);return}this.o.beep(2);this.o.look(this.live?-1:this.sk)}
 crop(){const h=.61/ZOOM[this.zi],w=h*800/472/1.5;this.px=Math.min(1-w/2,Math.max(w/2,this.px));this.py=Math.min(1-h/2,Math.max(h/2,this.py));return[this.px-w/2,this.py-h/2,w,h]}
 time(m){if(this.trip)return;this.mins=m;this.dirty=true;this.o.beep(0)}
 go(){this.dirty=true;if(this.trip){this.trip.dir*=-1;this.msg=this.trip.dir<0?'Turning back.':'Back on course.';this.o.beep(2);return}if(this.sel==null){this.msg='Pick a place on the chart first.';return}if(!this.plot){this.plot=true;this.msg='Course plotted. Ready to go.';this.o.beep(2);return}this.o.start(this.sel,this.mins)}
 move(u,v){this.cu=Math.min(.998,Math.max(0,u));this.cv=Math.min(.998,Math.max(0,v));const x=this.cu*W,y=this.cv*H;let h=-1;this.hot.forEach((b,i)=>{if(x>=b.x&&x<=b.x+b.w&&y>=b.y&&y<=b.y+b.h)h=i});const id=h<0?-1:this.hot[h].id;if(id!==this.hov){this.hov=id;this.dirty=true}}
 click(){const x=this.cu*W,y=this.cv*H;for(let i=this.hot.length-1;i>=0;i--){const b=this.hot[i];if(x>=b.x&&x<=b.x+b.w&&y>=b.y&&y<=b.y+b.h){b.f();return true}}this.o.beep(0);return false}
 left(){const t=this.trip,s=Math.max(0,Math.ceil((t.dir>0?1-t.p:t.p)*t.dur));return`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`}
 draw(){const{g,hot}=this,now=DEST[this.here],tr=this.trip,T=(s,x,y,f,c,a='left',w=400)=>{g.font=`${w} ${f}px ${MONO}`;g.fillStyle=c;g.textAlign=a;g.fillText(s,x,y)},R=(x,y,w,h,r,fill,st,lw=2)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(fill){g.fillStyle=fill;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}},B=(id,x,y,w,h,f)=>{hot.push({id,x,y,w,h,f});return this.hov===id}
  hot.length=0;g.textBaseline='middle';g.fillStyle=C.bg;g.fillRect(0,0,W,H);[['Star chart',20,222],['Telescope',254,206],['Scanner',472,186]].forEach(([n,x,w],m)=>{const h=B('t'+m,x,8,w,52,()=>this.tab(m)),on=this.mode===m;if(on||h)R(x,8,w,52,8,on?C.sel:C.pane,on?C.hot:C.line);T(n,x+w/2,35,29,on?C.hot:C.txt,'center',600)});T(tr?(tr.load?'Warming up the drive':`${tr.dir>0?'Bound for '+DEST[tr.b].n:'Returning to '+DEST[tr.a].n}, ${this.left()}`):`Holding at ${now.n}`,1254,38,27,tr?C.hot:C.dim,'right');g.fillStyle=C.line;g.fillRect(20,68,1240,2);if(this.mode===2)return scanPage(this,now,T,R,B);if(this.mode)return this.scope(now,T,R,B)
  // search and the list of places
  R(20,86,420,56,8,C.pane,this.q?C.hot:C.line);T(this.q||'Type to search',38,115,26,this.q?C.hot:C.dim);if(this.q)g.fillRect(44+g.measureText(this.q).width,98,3,32);if(this.q){const h=B('x',384,86,56,56,()=>{this.q='';this.dirty=true});T('×',412,115,34,h?C.hot:C.dim,'center')}
  const L=this.list(),PG=Math.max(1,Math.ceil(L.length/8));this.pg=Math.min(this.pg,PG-1);L.slice(this.pg*8,this.pg*8+8).forEach((i,j)=>{const d=DEST[i],y=150+j*57,h=B('d'+i,20,y,420,54,()=>this.pick(i)),s=i===this.sel;if(s||h)R(20,y,420,54,7,s?C.sel:C.pane,s?C.hot:C.line);T(d.n,38,y+18,27,i===this.here?C.dim:s?C.hot:C.txt,'left',s?600:400);T(d.k,38,y+42,20,C.dim);T(i===this.here?'here':ly(d,now).toLocaleString('en-US')+' ly',426,y+42,20,C.dim,'right')})
  if(PG>1){const f=d=>()=>{this.pg=(this.pg+d+PG)%PG;this.dirty=true;this.o.beep(0)},l=B('p0',20,612,130,48,f(-1)),r=B('p1',310,612,130,48,f(1));R(20,612,130,48,8,C.pane,l?C.hot:C.line);R(310,612,130,48,8,C.pane,r?C.hot:C.line);T('Back',85,637,23,l?C.hot:C.txt,'center');T('More',375,637,23,r?C.hot:C.txt,'center');T(`${this.pg+1} of ${PG}`,230,637,23,C.dim,'center')}
  if(!L.length){T('Nothing by that name.',38,182,24,C.txt);T('Try ring, sun, ice or galaxy.',38,218,20,C.dim)}
  T('Trip time',26,696,23,C.dim);[[5,'5 minutes',20],[1,'1 minute',234]].forEach(([m,s,x])=>{const h=B('m'+m,x,724,206,60,()=>this.time(m)),a=this.mins===m;R(x,724,206,60,8,a?C.sel:C.pane,a||h?C.hot:C.line);T(s,x+103,755,26,a?C.hot:C.txt,'center')})
  // the chart
  const X=460,Y=86,CW=800,CH=472,px=d=>X+40+d.x*(CW-110),py=d=>Y+36+d.y*(CH-72);g.save();g.beginPath();g.roundRect(X,Y,CW,CH,10);g.clip();g.fillStyle='#020c12';g.fillRect(X,Y,CW,CH);g.strokeStyle='#0c303c';g.lineWidth=1.5;for(let i=1;i<10;i++){g.beginPath();g.moveTo(X+i*80,Y);g.lineTo(X+i*80,Y+CH);g.stroke()}for(let i=1;i<6;i++){g.beginPath();g.moveTo(X,Y+i*80);g.lineTo(X+CW,Y+i*80);g.stroke()}for(const[a,b,c]of this.specks){g.globalAlpha=.25+c*.6;g.fillStyle='#7fb8c8';g.fillRect(X+a*CW,Y+b*CH,c>.85?3:2,c>.85?3:2)}g.globalAlpha=1
  const o=DEST[tr?tr.a:this.here],e=tr?DEST[tr.b]:this.sel!=null?DEST[this.sel]:null;g.strokeStyle=C.line;for(const r of[70,150,240,340]){g.beginPath();g.arc(px(o),py(o),r,0,7);g.stroke()}
  if(e){g.strokeStyle=C.hot;g.lineWidth=3;g.setLineDash(this.plot||tr?[]:[9,9]);g.beginPath();g.moveTo(px(o),py(o));g.lineTo(px(e),py(e));g.stroke();g.setLineDash([])}
  DEST.forEach((d,i)=>{const x=px(d),y=py(d),on=L.includes(i),h=B('d'+i,x-30,y-30,60,60,()=>this.pick(i)),s=e===d;g.globalAlpha=on||s?1:.25;if(h||s){g.beginPath();g.arc(x,y,20,0,7);g.strokeStyle=C.hot;g.lineWidth=2.5;g.stroke()}g.beginPath();g.arc(x,y,9,0,7);g.fillStyle=`rgb(${d.c.map(v=>Math.round(90+165*v)).join()})`;g.fill();const rt=x>X+CW-250;T(d.n,x+(rt?-26:26),y-1,23,s?C.hot:C.txt,rt?'right':'left',s?600:400);g.globalAlpha=1})
  const p=tr?tr.s:0,sx=px(o)+(e?(px(e)-px(o))*p:0),sy=py(o)+(e?(py(e)-py(o))*p:0);g.save();g.translate(sx,sy);g.rotate(e?Math.atan2(py(e)-py(o),px(e)-px(o))+(tr&&tr.dir<0?Math.PI:0):0);g.beginPath();g.moveTo(17,0);g.lineTo(-11,11);g.lineTo(-5,0);g.lineTo(-11,-11);g.closePath();g.fillStyle='#fff3dc';g.fill();g.strokeStyle=C.ink;g.lineWidth=2;g.stroke();g.restore();g.restore();R(X,Y,CW,CH,10,null,C.line)
  // what you picked, and the one button that matters
  const d=e||now;T(d.n,466,598,38,C.txt,'left',600);T(d.k+(e&&!tr?`, ${ly(d,now).toLocaleString('en-US')} light years away`:''),466,638,25,C.dim);d.t.forEach((s,i)=>T(s,466,676+i*31,25,C.txt));
  if(tr){R(466,742,480,18,9,C.pane,C.line);R(468,744,Math.max(14,476*tr.p),14,7,C.hot);T(this.msg||(tr.p<.12?'Easing out of orbit.':tr.p>.86?'Slowing down.':'Cruising. Go enjoy the window.'),466,792,24,C.dim)}else T(this.msg||(e?'':'Pick a place to go.'),466,764,24,C.hot)
  const lab=tr?(tr.load?'One moment':tr.dir>0?'Turn back':'Resume'):!e?'Plot course':this.plot?'Start drive':'Plot course',act=!!e&&!(tr&&tr.load),h=B('go',968,724,292,84,()=>act?this.go():this.o.beep(0));R(968,724,292,84,12,act?(tr?C.pane:h?'#ffc67c':C.hot):C.pane,act?C.hot:C.line,3);T(lab,1114,768,32,act?(tr?C.hot:C.ink):C.dim,'center',600);this.dirty=false}
 scope(now,T,R,B){const g=this.g,L=now.s,tr=this.trip,S=L[Math.min(this.sk,L.length-1)],X=460,Y=86,CW=800,CH=472
  T(`Sights at ${now.n}`,26,110,24,C.dim);L.forEach((d,k)=>{const y=138+k*70,h=B('s'+k,20,y,420,62,()=>this.sight(k)),s=d===S;R(20,y,420,62,8,s?C.sel:C.pane,s||h?C.hot:C.line);T(d.n,40,y+32,28,s?C.hot:C.txt,'left',s?600:400)})
  ;['You can also point at','something in the window','and click to magnify it.'].forEach((t,i)=>T(t,26,468+i*32,24,C.dim))
  T('Magnify',26,696,23,C.dim);[['−',20,-1],['+',334,1]].forEach(([c,x,d])=>{const h=B('z'+d,x,724,106,84,()=>this.zoom(d)),on=d<0?this.zi>0:this.zi<ZOOM.length-1;R(x,724,106,84,10,C.pane,h&&on?C.hot:C.line);T(c,x+53,767,50,on?C.hot:C.line,'center',600)});T(`${Math.round(14/S.r*ZOOM[this.zi])}×`,230,767,40,C.txt,'center',600)
  const pic=tr?null:this.o.pic(this.here,L.indexOf(S));g.save();g.beginPath();g.roundRect(X,Y,CW,CH,10);g.clip();g.fillStyle='#01060a';g.fillRect(X,Y,CW,CH)
  if(pic){const[a,b,w,h]=this.crop();g.imageSmoothingQuality='high';g.drawImage(pic,a*pic.width,b*pic.height,w*pic.width,h*pic.height,X,Y,CW,CH);g.fillStyle='rgba(0,8,14,.30)';g.fillRect(X,Y,CW,CH);if(B('pic',X,Y,CW,CH,()=>{this.px=a+w*(this.cu*W-X)/CW;this.py=b+h*(this.cv*H-Y)/CH;this.crop();this.dirty=true;this.o.beep(1)}))T('Click a spot to centre it',X+CW-20,Y+CH-24,21,'#d8f6ff','right')}
  else T(tr?'The telescope is folded away during the drive.':'Focusing',X+CW/2,Y+CH/2,28,C.dim,'center')
  g.restore();R(X,Y,CW,CH,10,null,C.line);g.strokeStyle=C.hot;g.lineWidth=3;for(const[x,y,a,b]of[[X+16,Y+16,1,1],[X+CW-16,Y+16,-1,1],[X+16,Y+CH-16,1,-1],[X+CW-16,Y+CH-16,-1,-1]]){g.beginPath();g.moveTo(x+a*34,y);g.lineTo(x,y);g.lineTo(x,y+b*34);g.stroke()}
  T(S.n,466,598,38,C.txt,'left',600);T(S.t,466,642,25,C.txt);T(this.live?'The window is magnified.':'',466,768,24,C.hot)
  const h=B('go',898,724,362,84,()=>this.show());R(898,724,362,84,12,tr?C.pane:this.live?C.pane:h?'#ffc67c':C.hot,tr?C.line:C.hot,3);T(this.live?'Back to full view':'Show in window',1079,768,31,tr?C.dim:this.live?C.hot:C.ink,'center',600);this.dirty=false}
}
