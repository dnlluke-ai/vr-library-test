import * as T from 'three';
const $=i=>document.getElementById(i), V=(x,y,z)=>new T.Vector3(x,y,z);
// Room coordinates in room.json are metres with Z up. Here Y is up and the bay window is toward -Z.
const canvas=$('c'),R=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.15;R.setPixelRatio(Math.min(devicePixelRatio,2));
R.xr.enabled=true;R.xr.setReferenceSpaceType('local-floor');R.xr.setFoveation(.5);R.xr.setFramebufferScaleFactor(/Quest 2/i.test(navigator.userAgent)?.9:1.1);
const S=new T.Scene();S.background=new T.Color(0x0b0a14);
const cam=new T.PerspectiveCamera(72,1,.04,600),rig=new T.Group();rig.add(cam);S.add(rig);
const U={time:{value:0},a:{value:1},b:{value:1}};

// ---------- loading ----------
let got=0;const TOTAL=[0];
async function get(u,kind){const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);if(kind==='json')return r.json();
  const rd=r.body.getReader(),ch=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);n+=value.length;got+=value.length;$('pb').style.width=Math.min(100,got/TOTAL[0]*100)+'%'}
  const o=new Uint8Array(n);let k=0;for(const c of ch){o.set(c,k);k+=c.length}return o.buffer}
const TL=new T.TextureLoader(),tex=(u,rep,o={})=>new Promise((ok,no)=>TL.load(u,t=>{t.flipY=false;t.colorSpace=T.NoColorSpace;if(rep){t.wrapS=t.wrapT=T.RepeatWrapping}t.anisotropy=o.an||4;ok(t)},undefined,no));

// ---------- the one lit shader: two baked light maps, fine surface texture, box-projected reflections ----------
const litV=`attribute vec2 lm;varying vec2 vUv,vL;varying vec3 vN,vP,vC;
void main(){vUv=uv;vL=lm;vC=color.rgb;vN=normal;vP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const envG=`uniform sampler2D env;uniform float a,b;
vec3 envAt(vec3 d,float lod){vec2 q=vec2(.5+atan(d.x,-d.z)/6.2831853,acos(clamp(d.y,-1.,1.))/3.14159265);vec3 c=textureLod(env,q,lod).rgb;return c*c*2.4*(.55*a+.45*b);}
vec3 boxDir(vec3 p,vec3 d){if(p.z>.05||p.z<-5.2||abs(p.x)>2.5)return d;vec3 lo=vec3(-2.46,0.,-4.4),hi=vec3(2.46,2.95,0.);
 vec3 m=max((lo-p)/d,(hi-p)/d);float t=min(min(m.x,m.y),m.z);return p+d*max(t,.01)-vec3(-.1,1.45,-1.9);}`;
const litF=`precision highp float;uniform sampler2D tex,la,lb;uniform float rough,metal,nrm,ra,rb;${envG}
varying vec2 vUv,vL;varying vec3 vN,vP,vC;
void main(){vec3 t=texture2D(tex,vUv).rgb;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 G=N;
 vec3 dx=dFdx(vP),dy=dFdy(vP);vec2 ux=dFdx(vUv),uy=dFdy(vUv);
 vec3 px=cross(dy,N),py=cross(N,dx);vec3 tt=px*ux.x+py*uy.x,bb=px*ux.y+py*uy.y;float im=inversesqrt(max(max(dot(tt,tt),dot(bb,bb)),1e-20));
 vec2 n=(t.xy*2.-1.)*nrm;N=normalize(N+(tt*n.x+bb*n.y)*im);
 vec3 A=texture2D(la,vL).rgb,B=texture2D(lb,vL).rgb;vec3 L=A*A*ra*a+B*B*rb*b;
 L+=vec3(.013,.011,.024)*b;vec3 base=vC*vC*(vC*.305306+.682171)+vC*.012522878;base*=t.z*2.;
 vec3 E=normalize(cameraPosition-vP);float nv=clamp(dot(N,E),0.,1.);
 L*=1.+.55*dot(N-G,normalize(vec3(.1,.9,.3)));
 vec3 f0=mix(vec3(.04),base,metal);float g=1.-rough;vec3 F=f0+(max(vec3(g*g),f0)-f0)*pow(1.-nv,5.);
 vec3 r=reflect(-E,N);vec3 sp=envAt(normalize(boxDir(vP,r)),rough*6.5+.3)*F;
 float o=clamp(dot(L,vec3(.6))*3.+.12,0.,1.);
 vec3 c=base*L*(1.-metal*.72)+sp*o;
 gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
const SURF={oak:['wood',.42,0,.7],walnut:['wood',.36,0,.6],fabric:['fabric',1,0,.8],leather:['leather',.5,0,.3],leaf:['stone',.55,0,.3],metal:['metal',.3,1,.5],paint:['paint',.48,0,.16],stone:['stone',.35,0,.25],plain:['paint',.5,0,.2],hall:['stone',.62,0,.5]};
const basic=(vs,fs,o={})=>new T.ShaderMaterial({vertexShader:vs,fragmentShader:fs,...o,uniforms:{...U,...(o.uniforms||{})}});
const OUT=`
#include <tonemapping_fragment>
#include <colorspace_fragment>
`;
const HASH=`float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}`;

function geo(bin,g,q){const G=new T.BufferGeometry(),at=(n,C,s,norm)=>g[n]&&new T.BufferAttribute(new C(bin,g[n][0],g[n][1]),s,norm);
  G.setAttribute('position',at('pos',Int16Array,4,true));G.setAttribute('normal',at('nor',Int8Array,4,true));G.setAttribute('color',at('col',Uint8Array,4,true));
  if(g.uv)G.setAttribute('uv',at('uv',Float32Array,2,false));if(g.lm)G.setAttribute('lm',at('lm',Uint16Array,2,true));
  G.setIndex(at('idx',Uint32Array,1));G.boundingSphere=new T.Sphere(V(0,0,0),20);return G}

const holo=new T.Group(),floaters=[];
async function build(){
  const man=await get('./room.json','json');TOTAL[0]=man.bytes;
  const names=['wood','metal','paint','fabric','stone','leather'];
  const [bin,...tx]=await Promise.all([get('./room.bin'),tex('./env.jpg'),tex('./roomA.jpg',0,{an:2}),tex('./roomB.jpg',0,{an:2}),tex('./hallA.jpg',0,{an:2}),tex('./hallB.jpg',0,{an:2}),...names.map(n=>tex(`./t_${n}.jpg`,1,{an:8}))]);
  const [env,rA,rB,hA,hB]=tx,st=Object.fromEntries(names.map((n,i)=>[n,tx[5+i]]));env.wrapS=T.RepeatWrapping;
  for(const g of man.groups){const G=geo(bin,g,man.q);let M;
    if(g.kind==='lit'){const [t,ro,me,nr]=SURF[g.name],h=g.map==='hall';
      M=basic(litV,litF,{vertexColors:true,side:g.name==='leaf'?T.DoubleSide:T.FrontSide,uniforms:{tex:{value:st[t]},la:{value:h?hA:rA},lb:{value:h?hB:rB},ra:{value:man.range[h?'hallA':'roomA']},rb:{value:man.range[h?'hallB':'roomB']*(h?2:1.5)},rough:{value:ro},metal:{value:me},nrm:{value:nr},env:{value:env}}})}
    else if(g.kind==='glass'){const rain=g.name==='glass';
      M=basic(litV,`precision highp float;uniform float time;${envG}${HASH}varying vec3 vN,vP;
      void main(){vec3 N=normalize(vN),E=normalize(cameraPosition-vP);if(dot(N,E)<0.)N=-N;float d=0.;
      ${rain?`vec2 q=vec2(vP.x-vP.z*.6,vP.y)*34.;vec2 cl=floor(q),f=fract(q)-.5;float h=h1(cl);vec2 o=vec2(h1(cl+3.)-.5,h1(cl+7.)-.5)*.5;float s=.08+.16*h*h;d=smoothstep(s,s*.4,length((f-o)*vec2(1.,.8)))*step(.8,h);
       vec2 q2=vec2(vP.x-vP.z*.6,vP.y*.35)*9.;float cx=floor(q2.x),sp=.12+.2*h1(vec2(cx,2.));float yy=q2.y+time*sp+h1(vec2(cx,9.))*9.;float w=.5+.22*sin(yy*2.+cx);float tr=smoothstep(.06,.0,abs(fract(q2.x)-w))*step(.55,h1(vec2(cx,floor(yy))))*smoothstep(0.,.9,fract(yy));d=max(d,tr*.7);N=normalize(N+vec3(f.x-o.x,f.y-o.y,0.)*d*1.5);`:''}
      float F=.04+.75*pow(1.-clamp(dot(N,E),0.,1.),5.);vec3 r=envAt(normalize(boxDir(vP,reflect(-E,N))),1.);
      vec3 c=r*F*.6+vec3(.25,.32,.5)*d*.13*b;gl_FragColor=vec4(c,F*.35+d*.14+${rain?'.0':'.1'});${OUT}}`,{transparent:true,depthWrite:false,vertexColors:true,premultipliedAlpha:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,side:T.DoubleSide,uniforms:{env:{value:env}}})}
    else if(g.name==='S')M=basic(litV,`precision highp float;uniform float time;${HASH}varying vec2 vUv;
      void main(){vec2 q=vUv;vec3 c=vec3(.004,.02,.035);float side=step(.72,q.x);
      if(side<.5){float x=q.x/.72;for(int i=0;i<4;i++){float f=float(i);float y=.52+.10*sin(x*(7.+f*3.)+time*(.5+f*.17))*sin(x*3.14)+.07*sin(x*(19.+f*5.)-time*(.8+f*.1))*sin(x*3.14);
        c+=mix(vec3(.05,.85,1.),vec3(1.,.2,.6),f/3.)*(.0045/(abs(q.y-y)+.004))*.5;}
        vec2 g=abs(fract(vec2(x*16.,q.y*8.))-.5);c+=vec3(.0,.09,.12)*smoothstep(.47,.5,max(g.x,g.y));
        float bx=floor(x*48.),bh=(.05+.2*vn(vec2(bx*.4,time*1.6)))*step(.18,fract(x*48.));c+=vec3(1.,.5,.12)*step(q.y,bh)*.55;}
      else{vec2 p=vec2((q.x-.74)/.24,q.y);float rw=floor(p.y*17.+floor(time*.8)),ln=h1(vec2(rw,1.));float on=step(.05+.25*step(.6,h1(vec2(rw,5.))),p.x)*step(p.x,.35+.55*ln)*step(.35,fract(p.y*17.+fract(floor(time*.8))));
        on*=step(.12,h1(vec2(floor(p.x*26.),rw)));c+=mix(vec3(.1,.8,.7),vec3(1.,.35,.65),step(.8,h1(vec2(rw,3.))))*on*.75;}
      gl_FragColor=vec4(c*1.7,1.);${OUT}}`,{side:T.DoubleSide,vertexColors:true});
    else M=basic(litV,`precision highp float;uniform float time,a,b,power;${HASH}varying vec3 vC,vP,vN;void main(){vec3 c=vC*vC*power;
      ${g.name==='A'?'c=c*a+vC*.03;':g.name==='B'?'c=c*b+vC*.03;':g.name==='L'?'float h=h1(floor(vP.xy*70.));c*=.25+step(.35,fract(time*(.4+h*1.7)+h*7.));':
      'float l=.6+.4*sin(vP.y*900.-time*5.);float f=1.-abs(dot(normalize(vN),normalize(cameraPosition-vP)));c*=l*(.25+1.2*f*f)*(.93+.07*sin(time*23.));'}
      gl_FragColor=vec4(c,1.);${OUT}}`,{vertexColors:true,uniforms:{power:{value:g.power}},...(g.name==='P'?{transparent:true,blending:T.AdditiveBlending,depthWrite:false}:{})});
    const m=new T.Mesh(G,M);m.scale.setScalar(man.q);m.frustumCulled=false;m.matrixAutoUpdate=true;
    if(g.kind==='glass')m.renderOrder=5;
    if(g.name==='P'){const c=V(-.508,.522,-2.413);m.position.copy(c).negate();holo.position.copy(c);holo.add(m)}else S.add(m)}
  S.add(holo);atmosphere(man);return man}

// ---------- atmosphere ----------
function rnd(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}
function atmosphere(man){
  // sky
  const sky=new T.Mesh(new T.SphereGeometry(420,32,20),basic(`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   `precision highp float;uniform float time;${HASH}varying vec3 d;void main(){vec3 n=normalize(d);float y=n.y;vec3 c=mix(vec3(.20,.05,.17),vec3(.012,.016,.05),smoothstep(-.06,.55,y));c+=vec3(.30,.11,.06)*exp(-abs(y)*9.);
   vec2 q=n.xz/(abs(y)+.22);float k=vn(q*1.6+time*.012)*.6+vn(q*3.7-time*.02)*.4;c+=mix(vec3(.10,.03,.12),vec3(.03,.05,.12),y)*smoothstep(.4,.8,k)*smoothstep(0.,.2,y);gl_FragColor=vec4(c*.9,1.);${OUT}}`,{side:T.BackSide,depthWrite:false}));sky.renderOrder=-2;S.add(sky);
  // towers
  const r=rnd(77),N=260,box=new T.BoxGeometry(1,1,1);box.translate(0,.5,0);
  const B=new T.InstancedMesh(box,basic(`attribute vec3 tint;varying vec3 p,n,w;flat varying vec3 t,sz;void main(){mat4 m=instanceMatrix;sz=vec3(length(m[0]),length(m[1]),length(m[2]));p=position*sz;n=normal;t=tint;vec4 q=modelMatrix*m*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,
   `precision highp float;uniform float time;${HASH}varying vec3 p,n,w;flat varying vec3 t,sz;void main(){vec3 c=vec3(.010,.011,.024);float dist=length(w-cameraPosition);
    if(abs(n.y)<.5){float u=(abs(n.x)>.5?p.z:p.x)+200.;vec2 q=vec2(u/1.9,p.y/2.7),i=floor(q),f=fract(q);float s=t.x*91.;float h=h1(i+s),fl=h1(vec2(i.y,s)),lit=step(.74-.25*step(.86,fl),h);
     vec2 fw=fwidth(q);float aa=clamp(1.4-max(fw.x,fw.y)*1.5,0.,1.);float win=smoothstep(.12,.12+fw.x+.02,f.x)*smoothstep(.88,.88-fw.x-.02,f.x)*smoothstep(.25,.25+fw.y+.02,f.y)*smoothstep(.85,.85-fw.y-.02,f.y);
     vec3 wc=mix(vec3(1.,.55,.2),vec3(.25,.65,1.),step(.62,h1(i.yx+s)));wc=mix(wc,vec3(1.,.2,.55),step(.93,h1(i*1.7+s)));
     c+=mix(vec3(.045,.032,.036),wc*lit*win*(.2+.8*h1(i+3.1))*.42,aa);
     float edge=(abs(n.x)>.5?abs(p.z)-sz.z*.5:abs(p.x)-sz.x*.5);float eg=smoothstep(-.35,-.1,edge)*step(.68,t.y);c+=mix(vec3(.05,.85,1.),vec3(1.,.12,.55),step(.5,t.z))*eg*.6*(.8+.2*sin(p.y*.2-time*2.));
     float bd=step(.97,fract(p.y/(sz.y*.31)+t.z))*step(.4,t.y);c+=vec3(1.,.45,.12)*bd*.22;}
    vec3 fog=mix(vec3(.22,.06,.16),vec3(.05,.045,.12),smoothstep(-40.,70.,w.y));float fa=1.-exp(-dist*.0062);fa=max(fa,smoothstep(-6.,-62.,w.y)*.94);
    gl_FragColor=vec4(mix(c,fog,fa),1.);${OUT}}`),N);
  const tint=new Float32Array(N*3),m=new T.Matrix4();let k=0,sg=[];
  while(k<N){const an=(r()*1.35-.42)*Math.PI,ds=34+Math.pow(r(),1.25)*250,x=Math.sin(an)*ds,z=-Math.cos(an)*ds-4;if(z>-15&&x<26)continue;const w=8+r()*13,d=8+r()*13;if(Math.abs(x)<16&&z>-85)continue;if(x<20&&z+d/2>-17)continue;if(x-w/2<17&&z>-10)continue;
   const base=-85,h=58+r()*(ds<80?38:64)+(r()>.86?55:0)+ds*.1;m.makeScale(w,h,d);m.setPosition(x,base,z);B.setMatrixAt(k,m);tint.set([r(),r(),r()],k*3);if(ds<120&&sg.length<26&&z<-14)sg.push([x,z,w,d,base+h,r(),r(),r()]);k++}
  box.setAttribute('tint',new T.InstancedBufferAttribute(tint,3));B.frustumCulled=false;S.add(B);
  // signs: abstract glyphs, no real lettering
  const pl=new T.PlaneGeometry(1,1),SG=new T.InstancedMesh(pl,basic(`attribute vec3 hue;varying vec2 q;flat varying vec3 h;varying vec3 w;void main(){q=uv;h=hue;vec4 p=instanceMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
   `precision highp float;uniform float time;${HASH}varying vec2 q;flat varying vec3 h;varying vec3 w;void main(){vec2 g=vec2(q.x*5.,q.y*5.*7.),gl=vec2(0.,floor(g.y/5.));vec2 e=mod(g,5.);vec2 s=vec2(min(e.x,5.-e.x),e.y);float on=step(.45,h1(floor(s*1.2)+gl*3.7+h.z*50.))*step(.35,e.y)*step(e.y,4.65)*step(.35,g.x)*step(g.x,4.65);
    float fr=step(.94,max(abs(q.x-.5)*2.,0.))+step(.99,abs(q.y-.5)*2.);vec3 c=mix(vec3(1.,.12,.5),mix(vec3(.08,.8,1.),vec3(1.,.5,.1),step(.72,h.x)),step(.42,h.x));float fk=step(.04,h1(vec2(floor(time*9.),h.y)));
    vec3 o=c*(on*.62+fr*.42+.04)*mix(.55,1.,fk);float d=length(w-cameraPosition);gl_FragColor=vec4(mix(o,vec3(.16,.05,.14),1.-exp(-d*.0045)),1.);${OUT}}`),sg.length);
  const hue=new Float32Array(sg.length*3),q=new T.Quaternion();sg.forEach(([x,z,w,d,top,a,b,c],i)=>{const hh=12+a*14,y=Math.min(top-hh*.6,-6+b*26);m.compose(V(x+(c-.5)*w*.5,y,z+d/2+.35),q,V(hh/7*1.15,hh,1));SG.setMatrixAt(i,m);hue.set([a,b,c],i*3)});pl.setAttribute('hue',new T.InstancedBufferAttribute(hue,3));SG.frustumCulled=false;S.add(SG);
  // traffic
  const C=46,cg=new T.BoxGeometry(4.4,1.1,1.9),lane=new Float32Array(C*4);for(let i=0;i<C;i++){const l=i%6;lane.set([[-27,-34,-44,-58,-80,-30][l],[-5,3.5,9,-10,16,-14][l]+r()*1.2,r()*300,(l%2?1:-1)*(7+r()*5)],i*4)}
  cg.setAttribute('lane',new T.InstancedBufferAttribute(lane,4));const cars=new T.InstancedMesh(cg,basic(`uniform float time;attribute vec4 lane;varying vec3 l,w;void main(){l=position;float s=sign(lane.w);float x=mod(lane.z+time*lane.w,300.)-150.;vec3 p=position;p.y*=1.-.45*smoothstep(.4,2.2,abs(p.x));w=vec3(p.x*s+x,p.y+lane.y+.25*sin(time*.7+lane.z),p.z+lane.x);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
   `precision highp float;varying vec3 l,w;void main(){vec3 c=vec3(.02,.022,.04);c+=vec3(1.,.9,.7)*step(2.15,l.x)*1.6;c+=vec3(1.,.05,.08)*step(l.x,-2.15)*1.3;c+=vec3(.1,.7,1.)*step(l.y,-.5)*.35;c+=vec3(.12,.2,.3)*step(.3,l.y)*step(abs(l.x),1.1)*.5;float d=length(w-cameraPosition);gl_FragColor=vec4(mix(c,vec3(.12,.05,.13),1.-exp(-d*.006)),1.);${OUT}}`),C);cars.frustumCulled=false;S.add(cars);
  // rain, outside the bay and the factory windows
  const n=1500,rp=new Float32Array(n*6),re=new Float32Array(n*2);for(let i=0;i<n;i++){const far=i%4==3;const x=far?9.6+r()*7:-6+r()*12,z=far?-4+r()*14:-5.35-r()*9,y=r()*14;for(const j of[0,1]){rp.set([x,y,z],i*6+j*3);re[i*2+j]=j}}
  const rg=new T.BufferGeometry();rg.setAttribute('position',new T.BufferAttribute(rp,3));rg.setAttribute('e',new T.BufferAttribute(re,1));
  const rain=new T.LineSegments(rg,basic(`uniform float time;attribute float e;varying float f;void main(){vec3 p=position;p.y=mod(p.y-time*8.5,14.)-6.+e*.32;p.x+=e*.02;f=e;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,`precision mediump float;varying float f;void main(){gl_FragColor=vec4(vec3(.42,.5,.78)*.26*f,1.);}`,{transparent:true,blending:T.AdditiveBlending,depthWrite:false}));rain.frustumCulled=false;rain.renderOrder=2;S.add(rain);
  // glow round lamps and neon
  const glow=(p,s,c,k,face)=>{const o=new T.Mesh(pl.clone(),basic(face?`varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`:`varying vec2 q;void main(){q=uv;vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.);c.xy+=position.xy*${s.toFixed(2)};c.z+=.12;gl_Position=projectionMatrix*c;}`,
    `precision mediump float;uniform float a,b;varying vec2 q;void main(){float d=length(q-.5)*2.;float g=pow(max(0.,1.-d),2.6);gl_FragColor=vec4(vec3(${c})*g*${k==='a'?'a':'b'},1.);}`,{transparent:true,blending:T.AdditiveBlending,depthWrite:false}));o.position.copy(p);if(face){o.rotation.y=Math.PI/2;o.scale.setScalar(s)}o.renderOrder=6;o.frustumCulled=false;S.add(o)};
  for(const [x,y,z] of man.bulbs)glow(V(x,z,-y),.95,'.30,.17,.07','a');
  glow(V(-2.385,1.98,-2.69),1.5,'.20,.03,.10','b',1);glow(V(-.508,.52,-2.41),.4,'.04,.12,.16','b');
  for(const [x,y] of man.lamps){glow(V(x,4.27,-y),1.7,'.16,.11,.06','b');const d=new T.Mesh(new T.CircleGeometry(.26,24),basic(`void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,`precision mediump float;uniform float b;void main(){gl_FragColor=vec4(vec3(3.,2.1,1.2)*b,1.);${OUT}}`));d.rotation.x=Math.PI/2;d.position.set(x,4.295,-y);S.add(d)}
  // dust drifting in the lamplight
  const dn=170,dp=new Float32Array(dn*3);for(let i=0;i<dn;i++)dp.set([-2.2+r()*4.4,.2+r()*2.4,-.3-r()*4],i*3);const dg=new T.BufferGeometry();dg.setAttribute('position',new T.BufferAttribute(dp,3));
  const dust=new T.Points(dg,basic(`uniform float time;varying float k;void main(){vec3 p=position;float h=fract(p.x*37.1+p.z*13.7);p+=vec3(sin(time*.11+h*40.),sin(time*.07+h*90.)*.6,cos(time*.09+h*60.))*.22;k=(.35+.65*h)*smoothstep(1.9,.4,distance(p,vec3(-.55,1.75,-2.13)));vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(5./-v.z,1.,5.);}`,`precision mediump float;uniform float a;varying float k;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(.55,.40,.24)*k*a*smoothstep(.5,.1,d)*.6,1.);}`,{transparent:true,blending:T.AdditiveBlending,depthWrite:false}));dust.frustumCulled=false;dust.renderOrder=7;S.add(dust);
}

// ---------- where you can stand ----------
const HALL=-.533,ok=(x,y,x0,y0,x1,y1)=>x>x0&&x<x1&&y>y0&&y<y1; // plan view: y runs toward the bay
const solid=[[-2.6,.95,-1.32,3.3],[-2.3,3.5,-1.4,4.4],[1.5,1.3,2.6,3.2],[1.7,.2,2.6,1.4],[1.5,3.2,2.6,4.4],[-.95,1.8,-.17,2.6],[.85,1.75,1.55,2.5]];
function ground(x,y,strict=true){
  if(ok(x,y,-2.12,.05,2.12,3.86)){if(strict)for(const s of solid)if(ok(x,y,...s))return null;return 0}
  if(ok(x,y,-.62,-.62,.62,.0501))return HALL*Math.min(1,Math.max(0,-(y+.02)/.56));
  if(ok(x,y,-6,-10.3,8.2,-.62)||ok(x,y,2.95,-.621,5.9,3.9)||ok(x,y,-6,-.621,-3.1,3.9)){for(const c of[[6.5,-4,1.4],[-5,-5.6,1],[4.6,-7.6,.9],[-4.2,-7.2,.5]])if(Math.hypot(x-c[0],y-c[1])<c[2])return null;return HALL}
  return null}
const SEATS=[{b:[-1.36,3.95,1.36,5.0],h:.5,at:p=>[T.MathUtils.clamp(p[0],-1.0,1.0),4.3]},{b:[-2.42,1.1,-1.42,3.15],h:.42,at:p=>[-1.85,T.MathUtils.clamp(p[1],1.35,2.9)]},{b:[.93,1.84,1.51,2.42],h:.52,at:()=>[1.2,2.13]}];
let seated=false;const eye=()=>seated?1.17:1.62;

// ---------- moving ----------
let yaw=0,pitch=-.04;const pos={x:.35,y:.75};rig.position.set(pos.x,0,-pos.y);
const head=V(0,0,0),dir=V(0,0,0);
function headPlan(){cam.getWorldPosition(head);return[head.x,-head.z]}
function goTo(x,y,h,sit){const[hx,hy]=headPlan();rig.position.x+=x-hx;rig.position.z-=y-hy;rig.position.y=h;seated=!!sit}
function glide(dx,dy){const[x,y]=headPlan(),stuck=ground(x,y)===null;const tryTo=(a,b)=>{const g=ground(x+a,y+b,!stuck);if(g===null&&!stuck)return false;if(g===null&&!ok(x+a,y+b,-2.3,0,2.3,4.9))return false;rig.position.x+=a;rig.position.z-=b;const t=g??0;rig.position.y+=T.MathUtils.clamp(t-rig.position.y,-.06,.06);if(!stuck)seated=false;return true};
  if(!tryTo(dx,dy))tryTo(dx,0)||tryTo(0,dy)}
// follow an arc and say where it lands
const arc=[];function aim(o,d,speed=5.5,st=.022,n=70){arc.length=0;const p=o.clone(),v=d.clone().multiplyScalar(speed);for(let i=0;i<n;i++){arc.push(p.clone());v.y-=9.8*st;p.addScaledVector(v,st);const x=p.x,y=-p.z;
    for(const s of SEATS)if(ok(x,y,...s.b)&&p.y<s.h&&p.y>s.h-.3){arc.push(p.clone());const[a,b]=s.at([x,y]);return{x:a,y:b,h:0,sit:true,mark:V(a,s.h+.01,-b)}}
    if(ok(x,y,-2.5,-.1,2.5,4.3)&&p.y<.02&&p.y>-.35){arc.push(p.clone());const g=ground(x,y);return g===null?null:{x,y,h:g,mark:V(x,g+.02,-y)}}
    if(p.y<HALL+.02||(ground(x,y)!==null&&p.y<ground(x,y)+.02)){arc.push(p.clone());const g=ground(x,y);return g===null?null:{x,y,h:g,mark:V(x,g+.02,-y)}}}return null}
const lineG=new T.BufferGeometry();lineG.setAttribute('position',new T.BufferAttribute(new Float32Array(72*3),3));
const line=new T.Line(lineG,new T.LineBasicMaterial({color:0x41e6f0,transparent:true,opacity:.85,toneMapped:false}));line.frustumCulled=false;line.visible=false;line.renderOrder=9;S.add(line);
const mark=new T.Mesh(new T.RingGeometry(.17,.22,40),new T.MeshBasicMaterial({color:0x41e6f0,transparent:true,opacity:.9,side:T.DoubleSide,toneMapped:false,depthTest:false}));mark.rotation.x=-Math.PI/2;mark.visible=false;mark.renderOrder=9;S.add(mark);
function showAim(t){const a=lineG.attributes.position;arc.forEach((p,i)=>i<72&&a.setXYZ(i,p.x,p.y,p.z));a.needsUpdate=true;lineG.setDrawRange(0,Math.min(72,arc.length));line.visible=true;line.material.color.set(t?0x41e6f0:0xff5566);mark.visible=!!t;if(t)mark.position.copy(t.mark)}
const hideAim=()=>{line.visible=mark.visible=false};

// ---------- lights ----------
const MOODS=[['evening',1,1],['cozy',1,.28],['neon',.04,1.35]];let mood=0;
function nextMood(){mood=(mood+1)%3;$('mood').textContent='Lights: '+MOODS[mood][0]}
$('mood').onclick=nextMood;

// ---------- sound, all made on the spot ----------
let AC,master,on=false;
function sound(want=!on){if(!AC){AC=new(window.AudioContext||window.webkitAudioContext)();master=AC.createGain();master.gain.value=0;master.connect(AC.destination);
   const L=AC.sampleRate*6,bf=AC.createBuffer(2,L,AC.sampleRate);for(let c=0;c<2;c++){const d=bf.getChannelData(c);let l=0;for(let i=0;i<L;i++){const w=Math.random()*2-1;l=l*.86+w*.14;d[i]=l*.8+(Math.random()>.9994?w*.5:0)}for(let i=0;i<9000;i++)d[i]=d[i]*i/9000+d[L-9000+i]*(1-i/9000)}
   const n=AC.createBufferSource();n.buffer=bf;n.loop=true;n.loopEnd=(L-9000)/AC.sampleRate;const f=AC.createBiquadFilter();f.type='lowpass';f.frequency.value=2100;const g=AC.createGain();g.gain.value=.34;n.connect(f).connect(g).connect(master);n.start();
   const hum=AC.createGain();hum.gain.value=.02;hum.connect(master);for(const q of[55,110.3,165.2]){const o=AC.createOscillator();o.frequency.value=q;o.connect(hum);o.start()}
   const pad=AC.createBiquadFilter();pad.type='lowpass';pad.frequency.value=620;pad.connect(master);const CH=[[110,164.8,220,261.6],[87.3,130.8,220,329.6],[98,146.8,196,293.7],[82.4,123.5,196,246.9]];let i=0;
   const play=()=>{if(AC.state==='running')for(const q of CH[i++%4])for(const dt of[-4,4]){const o=AC.createOscillator(),e=AC.createGain(),t=AC.currentTime;o.type='sawtooth';o.frequency.value=q;o.detune.value=dt;e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(.014,t+4);e.gain.linearRampToValueAtTime(0,t+13);o.connect(e).connect(pad);o.start(t);o.stop(t+13.1)}};play();setInterval(play,10000)}
  on=want;AC.resume();master.gain.setTargetAtTime(on?.8:0,AC.currentTime,.4);$('snd').textContent='Sound: '+(on?'on':'off')}
$('snd').onclick=()=>sound();

// ---------- headset ----------
const hands=[0,1].map(i=>{const c=R.xr.getController(i);const s=new T.Mesh(new T.CapsuleGeometry(.016,.075,4,10),new T.MeshBasicMaterial({color:0x2c3444}));s.rotation.x=Math.PI/2;c.add(s);const t=new T.Mesh(new T.SphereGeometry(.007,10,8),new T.MeshBasicMaterial({color:0x41e6f0,toneMapped:false}));t.position.z=-.055;c.add(t);rig.add(c);
  c.addEventListener('connected',e=>{c.userData.src=e.data;s.visible=t.visible=!e.data.hand});c.addEventListener('disconnected',()=>{c.userData.src=null;c.userData.aim=false;hideAim()});
  c.addEventListener('selectstart',()=>c.userData.aim=true);c.addEventListener('selectend',()=>{c.userData.aim=false;hideAim();const h=c.userData.hit;if(h)goTo(h.x,h.y,h.h,h.sit);c.userData.hit=null});c.addEventListener('squeezestart',nextMood);return c});
let turned=false;const was={};
function xrInput(dt){for(const c of hands){const s=c.userData.src;if(c.userData.aim){c.updateWorldMatrix(true,false);const o=V(0,0,0).setFromMatrixPosition(c.matrixWorld),d=V(0,0,-1).transformDirection(c.matrixWorld);c.userData.hit=aim(o,d);showAim(c.userData.hit)}
   const g=s&&s.gamepad;if(!g)continue;const ax=g.axes,x=ax[2]??ax[0]??0,y=ax[3]??ax[1]??0;
   if(s.handedness==='left'){if(Math.hypot(x,y)>.15){cam.getWorldDirection(dir);const a=Math.atan2(dir.x,-dir.z),v=1.5*dt;glide((x*Math.cos(a)-y*Math.sin(a))*v,(-y*Math.cos(a)-x*Math.sin(a))*v)}}
   else{if(Math.abs(x)>.6&&!turned){turned=true;const[hx,hy]=headPlan();rig.rotation.y-=Math.sign(x)*Math.PI/6;rig.updateMatrixWorld(true);const cx=hx-rig.position.x,cz=-hy-rig.position.z,t=-Math.sign(x)*Math.PI/6;rig.position.x=hx-(cx*Math.cos(t)+cz*Math.sin(t));rig.position.z=-hy-(-cx*Math.sin(t)+cz*Math.cos(t))}else if(Math.abs(x)<.3)turned=false}
   const p=!!(g.buttons[4]&&g.buttons[4].pressed),k=s.handedness;if(p&&!was[k])nextMood();was[k]=p}}
const vr=$('vr');let session;
async function checkXR(){let y=false;try{y=!!navigator.xr&&await navigator.xr.isSessionSupported('immersive-vr')}catch{}
  if(y){vr.disabled=false;vr.textContent='Enter VR'}else{vr.disabled=true;vr.textContent='VR needs a headset browser'}}
vr.onclick=async()=>{if(session)return session.end();try{sound(true);const s=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor','bounded-floor','hand-tracking']});session=s;
   const[x,y]=headPlan();cam.position.set(0,0,0);rig.position.set(x,seated?0:rig.position.y,-y);rig.rotation.y=yaw;
   s.addEventListener('end',()=>{session=null;vr.textContent='Enter VR';const[a,b]=headPlan();rig.rotation.y=0;rig.position.x=a;rig.position.z=-b;hideAim();resize()});await R.xr.setSession(s);vr.textContent='Leave VR'}catch(e){vr.textContent='VR could not start here';console.warn(e)}};

// ---------- phone and computer ----------
const keys={};addEventListener('keydown',e=>{if(e.target.tagName!=='BUTTON'||!['Space','Enter'].includes(e.code))keys[e.code]=1;if(e.code==='KeyL')nextMood();if(e.code==='KeyM')sound()});addEventListener('keyup',e=>keys[e.code]=0);addEventListener('blur',()=>{for(const k in keys)keys[k]=0});
let drag;canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,m:0,id:e.pointerId};try{canvas.setPointerCapture(e.pointerId)}catch{}$('hint').style.opacity=0});
canvas.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.m+=Math.abs(dx)+Math.abs(dy);drag.x=e.clientX;drag.y=e.clientY;const k=cam.fov/innerHeight*Math.PI/180*1.3;yaw+=dx*k;pitch=T.MathUtils.clamp(pitch+dy*k,-1.45,1.45)});
let walk=null;canvas.addEventListener('pointerup',e=>{if(drag&&drag.m<8&&!R.xr.isPresenting){const d=V(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2,.5).unproject(cam);cam.getWorldPosition(head);d.sub(head).normalize();const h=aim(head.clone(),d,60,.0012,260);if(h)walk={h,from:[...headPlan(),rig.position.y,cam.position.y],t:0}}drag=null});
function resize(){if(R.xr.isPresenting)return;R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.fov=cam.aspect<1?84:68;cam.updateProjectionMatrix()}addEventListener('resize',resize);

// ---------- go ----------
const clock=new T.Clock();let fade=0;
function frame(){const dt=Math.min(clock.getDelta(),.05);U.time.value+=dt;const k=1-Math.exp(-dt*4);U.a.value+=(MOODS[mood][1]-U.a.value)*k;U.b.value+=(MOODS[mood][2]-U.b.value)*k;holo.rotation.y+=dt*.35;
  if(R.xr.isPresenting)xrInput(dt);else{
    if(walk){walk.t=Math.min(1,walk.t+dt*1.3);const e=walk.t*walk.t*(3-2*walk.t),f=walk.from,h=walk.h;seated=!!h.sit;rig.position.set(f[0]+(h.x-f[0])*e,f[2]+(h.h-f[2])*e,-(f[1]+(h.y-f[1])*e));if(walk.t>=1)walk=null}
    const fx=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0),fy=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0);
    if(fx||fy){walk=null;const v=1.9*dt;glide((fx*Math.cos(yaw)-fy*Math.sin(yaw))*v,(fy*Math.cos(yaw)+fx*Math.sin(yaw))*v)}
    cam.position.set(0,cam.position.y+(eye()-cam.position.y)*(1-Math.exp(-dt*6)),0);cam.rotation.set(pitch,yaw,0,'YXZ')}
  R.render(S,cam)}
cam.position.y=1.62;resize();
build().then(()=>{checkXR();navigator.xr?.addEventListener?.('devicechange',checkXR);$('hint').textContent=matchMedia('(pointer:coarse)').matches?'Drag to look. Tap the floor to walk, or a seat to sit.':'Drag to look. Click the floor to walk, or a seat to sit. W A S D works too.';setTimeout(()=>$('hint').style.opacity=0,9000);R.setAnimationLoop(frame);$('load').style.opacity=0;setTimeout(()=>$('load').remove(),1000);window.ready=true;
  window.loft={rig,cam,set(x,y,yw,p,h=0,sit=false){seated=sit;rig.position.set(x,h,-y);yaw=yw;pitch=p;cam.position.y=eye()},mood(i){mood=(i+2)%3;nextMood()},info:R.info,ground,aim,goTo}}).catch(e=>{$('msg').textContent='The loft could not load. Reload the page to try again.';console.error(e)});
