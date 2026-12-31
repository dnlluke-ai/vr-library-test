import * as T from 'three'
import RAPIER from '@dimforge/rapier3d-compat'
const $=i=>document.getElementById(i), V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), clamp=(v,a,b)=>Math.min(b,Math.max(a,v)), F=window.FILES
const q0=new T.Quaternion(), tv=V(), tv2=V(), tq=new T.Quaternion(), tm=new T.Matrix4()
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
const bar=p=>$('pb').style.width=p*100+'%', tick=()=>new Promise(r=>setTimeout(r,0))
const canvas=$('c'), R=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'}); R.xr.enabled=true; R.setPixelRatio(Math.min(devicePixelRatio,1.75)); R.outputColorSpace=T.LinearSRGBColorSpace; R.autoClear=true; R.setClearColor(0)
R.xr.setFoveation(1)
const S=new T.Scene(), rig=new T.Group(), cam=new T.PerspectiveCamera(66,1,.03,200); rig.add(cam); S.add(rig); rig.position.set(.05,0,-.42); cam.position.y=1.55
// ------------------------------------------------------------------ files
const man=JSON.parse(F['man.json']), geo=JSON.parse(F['geo.json']), meta=JSON.parse(F['light.json'])
const img=async n=>createImageBitmap(new Blob([bytes(F[n])]),{colorSpaceConversion:'none',premultiplyAlpha:'none'})
function flat(b,o={}){const t=new T.Texture(b);t.flipY=false;t.colorSpace=T.NoColorSpace;t.generateMipmaps=o.mip!==false;t.minFilter=o.mip===false?T.LinearFilter:T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=o.an||1;t.wrapS=t.wrapT=o.wrap||T.ClampToEdgeWrapping;t.needsUpdate=true;return t}
async function array(pre,n){const N=512,D=new Uint8Array(N*N*4*n),c=new OffscreenCanvas(N,N),x=c.getContext('2d',{willReadFrequently:true});for(let i=0;i<n;i++){x.drawImage(await img(`${pre}_${String(i).padStart(2,'0')}.webp`),0,0);D.set(x.getImageData(0,0,N,N).data,i*N*N*4)}
 const t=new T.DataArrayTexture(D,N,N,n);t.format=T.RGBAFormat;t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.colorSpace=T.NoColorSpace;t.needsUpdate=true;t.onUpdate=()=>{t.image.data=null;t.onUpdate=null};return t}
async function cube(n){const b=await img(n),f=[];for(let i=0;i<6;i++){const c=new OffscreenCanvas(128,128);c.getContext('2d').drawImage(b,0,i*128,128,128,0,0,128,128);f.push(c)}const t=new T.CubeTexture(f);t.colorSpace=T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true;return t}
// ------------------------------------------------------------------ lights: 0-5 fixed groups, 6-12 lamps you can carry
const LIT=[
 {n:'Ceiling lights',c:[1,.50,.20],g:.80},{n:'Shelf lights',c:[1,.48,.17],g:5},{n:'Floor and counter glow',c:[1,.45,.14],g:5.4},
 {n:'Nebula',c:[.62,.30,1],g:.40,fixed:1},{n:'Neon sign',c:[1,.24,.70],g:1.7},{n:'Screens',c:[.20,.72,1],g:1.2},
 {n:'Crystal lamp',c:[1,.50,.17],g:.58},{n:'Lantern',c:[1,.46,.15],g:.34},{n:'Globe lamp',c:[1,.48,.16],g:.32},{n:'Desk lamp',c:[1,.46,.15],g:.34},{n:'Tube lamp',c:[.12,.62,1],g:.17},{n:'Ringed orb',c:[.42,.36,1],g:.15},{n:'Plasma globe',c:[.70,.22,1],g:.17}]
for(const l of LIT){l.on=l.v=1;l.c=V(...l.c)}
const nL=7
const U={time:{value:0},tC:{value:null},tN:{value:null},L1:{value:null},L2:{value:null},E1:{value:null},E2:{value:null},tP:{value:null},tB:{value:null},tS:{value:null},tD:{value:null},
 K1:{value:new T.Matrix3()},K2:{value:new T.Matrix3()},Q1:{value:new T.Matrix3()},Q2:{value:new T.Matrix3()},st:{value:new Float32Array(16).fill(1)},Lp:{value:LIT.slice(6).map(()=>V(0,-9,0))},Lc:{value:LIT.slice(6).map(()=>V())},
 H:{value:[new T.Vector4(0,-9,0,0),new T.Vector4(0,-9,0,0)]},sw:{value:[0,1,2,3,4].map(()=>V())},expo:{value:1.25},veil:{value:null},neb:{value:null}}
// ------------------------------------------------------------------ shaders
const HEAD=`precision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler3D;precision highp samplerCube;
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec3 cameraPosition;uniform float time,st[16];`
const PROBE=`uniform sampler3D tP;const vec3 PL=vec3(${meta.lo}),PH=vec3(${meta.hi});
vec3 pr(vec3 p,float f){vec3 g=(p-PL)/(PH-PL)*vec3(8.,5.,8.);g=clamp(g,0.,8.);g.y=min(g.y,5.);return texture(tP,vec3((g.x+.5)/9.,(g.y+.5)/6.,(f*9.+g.z+.5)/54.)).rgb;}`
const LAMPS=`uniform vec3 Lp[${nL}],Lc[${nL}];vec3 lamps(vec3 p,vec3 n){vec3 s=vec3(0.);for(int i=0;i<${nL};i++){vec3 d=Lp[i]-p;float q=dot(d,d);float w=max(0.,1.-q*.16);s+=Lc[i]*max(0.,dot(n,d)*inversesqrt(q+1e-4)*.82+.18)*w*w/(q+.03);}return s;}`
const TONE=`uniform float expo;vec3 tone(vec3 c){c*=expo;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}`
const NOISE=`float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`
const vert=`${HEAD}
in vec4 pk;in vec4 nr;in vec4 co;in vec4 mt;in vec2 uv;in vec2 ex;uniform float q;
#ifdef CLOTH
uniform sampler2D tG;uniform ivec2 gs;
#endif
#ifdef PLANT
uniform vec4 H[2];uniform vec3 sw[5];
#endif
${PROBE}
#if !defined(ROOM) || defined(LITE)
${LAMPS}
out vec3 vLa;
#endif
out vec3 vP,vN,vT,vX,vY,vZ;out vec4 vC;flat out vec4 vM;out vec2 vU,vE;out float vA,vS;
void main(){vec3 p=pk.xyz*q,n=normalize(nr.xyz);vA=nr.w/127.;vC=co/255.;vM=mt;vU=uv/1024.;vE=ex/65535.;vS=0.;
#ifdef CLOTH
 vec2 g=clamp(vE*vec2(gs),vec2(0.),vec2(gs)-.001);ivec2 i=ivec2(g);vec2 f=g-vec2(i);int W=gs.x+1;ivec2 a=i,b=i+ivec2(1,0),c=i+ivec2(0,1),d=i+1;
 #define B(k) mix(mix(texelFetch(tG,a+ivec2(W*k,0),0),texelFetch(tG,b+ivec2(W*k,0),0),f.x),mix(texelFetch(tG,c+ivec2(W*k,0),0),texelFetch(tG,d+ivec2(W*k,0),0),f.x),f.y).xyz
 vec3 o=B(0),N=normalize(B(1)),t=B(2);t=normalize(t-N*dot(t,N));vec3 bi=cross(N,t);
 #ifdef FUR
 vS=(float(gl_InstanceID)+.4)/14.;p+=n*vS*.026;p.x+=vS*vS*.012;p.y-=vS*vS*.004;
 #endif
 p=o+t*p.x+N*p.y+bi*p.z;n=normalize(t*n.x+N*n.y+bi*n.z);
#else
 p=(modelMatrix*vec4(p,1.)).xyz;n=normalize(mat3(modelMatrix)*n);
#endif
#ifdef PLANT
 int id=int(vE.y*8.+.5);float w=vE.x;vec3 o=sw[id]*w*(id==4?.6:w);o+=vec3(sin(time*.9+p.y*5.+float(id)*2.),0.,cos(time*.7+p.y*4.+float(id)))*.006*w;
 for(int k=0;k<2;k++){vec3 d=p-H[k].xyz;float l=length(d);o+=d/max(l,.01)*max(0.,H[k].w-l)*.75*min(1.,w*3.);}p+=o;p.y-=dot(o,o)*.9;
 if(dot(n,cameraPosition-p)<0.)n=-n;
#endif
 vP=p;vN=n;vec3 an=abs(n);vT=an.x>max(an.y,an.z)?vec3(0.,0.,1.):vec3(1.,0.,0.);vec3 pp=p+n*.05;
 vX=pr(pp,n.x>0.?0.:1.);vY=pr(pp,n.y>0.?2.:3.);vZ=pr(pp,n.z>0.?4.:5.);
#if !defined(ROOM) || defined(LITE)
 vLa=lamps(p,n);
#endif
 gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`
const frag=`${HEAD}
uniform sampler2DArray tC,tN;uniform sampler2D L1,L2,tB;uniform mat3 K1,K2,Q1,Q2;uniform samplerCube E1,E2;${TONE}
#if defined(ROOM) && !defined(LITE)
${LAMPS}
#else
in vec3 vLa;
#endif
in vec3 vP,vN,vT,vX,vY,vZ;in vec4 vC;flat in vec4 vM;in vec2 vU,vE;in float vA,vS;out vec4 O;
void main(){float ly=vM.x+.1;
#ifdef BADGE
 vec3 t=sqrt(pow(texture(tB,vU).rgb,vec3(1.9)))*.5;vec3 nt=vec3(0.,0.,.75);
#else
 vec3 t=texture(tC,vec3(vU,ly)).rgb;vec3 nt=texture(tN,vec3(vU,ly)).xyz;nt.xy=nt.xy*2.-1.;
#endif
#ifdef FUR
 if(t.r<vS*.98)discard;t=vec3(.30+.34*t.g+.10*t.r)*(.35+.75*vS);
#endif
 vec3 N=normalize(vN),Tn=normalize(vT-N*dot(vT,N)),n=normalize(N+(Tn*nt.x+cross(N,Tn)*nt.y)),Vw=normalize(cameraPosition-vP);
 vec3 x=vC.rgb*t*2.;vec3 al=x*x;float me=vC.a,ro=clamp(nt.z*vM.y/255.,me>.6?.22:.08,1.);
 vec3 n2=n*n,Ec=vX*n2.x+vY*n2.y+vZ*n2.z;
#ifdef ROOM
 vec3 a=texture(L1,vE).rgb,b=texture(L2,vE).rgb;vec3 E=K1*(a*a)+K2*(b*b);vec3 N2=N*N;E*=clamp(dot(Ec,vec3(1.))/max(dot(vX*N2.x+vY*N2.y+vZ*N2.z,vec3(1.)),1e-3),.45,1.7);
#ifdef LITE
 E+=vLa;
#else
 E+=lamps(vP,n);
#endif

#else
 vec3 E=Ec*(vA*vA*.55+vA*.45)+vLa*(.35+.65*vA);
#endif
 float lE=dot(E,vec3(.35,.45,.2));E*=.16+.84*smoothstep(0.,.30,lE);
 vec3 r=reflect(-Vw,n);float nv=max(dot(n,Vw),0.),ld=1.2+ro*5.2;vec3 e1=textureLod(E1,r,ld).rgb,e2=textureLod(E2,r,ld).rgb;vec3 sp=Q1*(e1*e1)+Q2*(e2*e2);
 float oc=clamp(dot(E,vec3(1.6)),.12,1.);vec3 f0=mix(vec3(.04),al,me);vec3 Fr=f0+(1.-f0)*pow(1.-nv,5.)*(1.-ro)*(1.-ro);
 vec3 c=al*(1.-me*.85)*E+sp*Fr*oc*(.4+.6*vA)*1.15;
 #ifdef CLOTH
 c+=al*E*pow(1.-nv,3.)*.5;
 #endif
 int li=int(vM.w+.5);float em=vM.z/255.;if(em>0.)c=mix(c,vC.rgb*vC.rgb*em*(li==15?2.:li==4?1.5:li==5?.9:1.35)*(li==3||li==4||li==5?vec3(1.):vec3(.95,.60,.45))*st[li],min(1.,em*4.)*(li==15?1.:.25+.75*st[li]));
 O=vec4(tone(c),1.);}`
const mk=(d,extra={},o={})=>new T.RawShaderMaterial({glslVersion:T.GLSL3,vertexShader:d.vs||vert,fragmentShader:d.fs||frag,defines:d.def||{},uniforms:{...U,...extra},...o})
const qv=`${HEAD}in vec4 pk;in vec4 nr;in vec4 co;in vec4 mt;in vec2 uv;uniform float q;out vec3 vP,vN,vL;out vec4 vC;out vec2 vU;flat out float li;void main(){vL=pk.xyz*q;vec4 w=modelMatrix*vec4(vL,1.);vP=w.xyz;vN=mat3(modelMatrix)*nr.xyz;vC=co/255.;vU=uv/1024.;li=mt.w;gl_Position=projectionMatrix*viewMatrix*w;}`
const glassF=`${HEAD}${TONE}uniform samplerCube E1,E2;uniform mat3 Q1,Q2;in vec3 vP,vN,vL;in vec4 vC;in vec2 vU;out vec4 O;void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vP);if(dot(n,v)<0.)n=-n;vec3 r=reflect(-v,n);vec3 a=textureLod(E1,r,1.).rgb,b=textureLod(E2,r,1.).rgb;float f=.035+.96*pow(1.-max(dot(n,v),0.),5.);vec3 c=(Q1*(a*a)+Q2*(b*b)*vec3(.4))*f*vC.rgb;O=vec4(c*1.2,1.);}`
const screenF=`${HEAD}${TONE}uniform sampler2D tS;in vec3 vP,vN;in vec2 vU;out vec4 O;void main(){vec2 u=vU;vec3 c=texture(tS,u).rgb;c*=c;vec2 p=u*vec2(2048.,1024.);if(p.x<1366.){vec2 d=(p-vec2(660.,520.))/vec2(425.,395.);float r=length(d),a=atan(d.y,d.x)/6.2832;float s=fract(a-time*.09);c*=1.+(r<1.05?1.8*pow(s,9.):0.);if(r<1.04)c+=vec3(.01,.10,.13)*pow(s,7.);}else if(p.y>520.){float s=fract((p.x-1376.)/672.-time*.16);c*=.45+1.6*s*s*s;}else{float s=fract((p.y)/505.-time*.12);c+=vec3(.02,.16,.2)*smoothstep(.985,1.,s);c*=1.+.5*smoothstep(.9,1.,s);}
 c*=2.6;c+=vec3(.004,.022,.032);c*=.94+.06*sin(p.y*1.6-time*9.);vec3 v=normalize(cameraPosition-vP);c+=vec3(.05,.03,.08)*pow(1.-abs(dot(normalize(vN),v)),4.);c*=st[5];O=vec4(tone(c+.002),1.);}`
const gemF=`${HEAD}${TONE}${NOISE}uniform float gem;in vec3 vP,vN,vL;in vec4 vC;flat in float li;out vec4 O;void main(){vec3 v=normalize(cameraPosition-vP),n=normalize(vN);float nv=abs(dot(n,v)),s=st[int(li+.5)];vec3 b=vC.rgb*vC.rgb,c;
 if(gem<.5){vec3 r=refract(-v,n,.75);vec3 k=vL*15.+r*1.1;float a=n3(k*1.3+vec3(0.,time*.10,0.)),d=n3(k*2.9-vec3(time*.07,0.,time*.05));float w=smoothstep(.35,.85,a*.65+d*.45);c=mix(vec3(.05,.035,.42),vec3(.55,.42,1.6),w)+vec3(1.3,1.2,2.)*smoothstep(.80,.92,n3(k*9.))*.8;c+=vec3(.55,.5,1.6)*pow(1.-nv,2.2);c*=.10+.78*s;}
 else if(gem<1.5){vec3 r=refract(-v,n,.8);vec3 k=vL*20.+r*1.4;float a=0.;for(int i=0;i<2;i++){float f=n3(k*(1.5+float(i))+vec3(time*.7,time*.4,-time*.5)*(1.+float(i)));a+=pow(1.-abs(f*2.-1.),14.);}c=vec3(.16,.02,.36)*(.4+n3(k*2.))+vec3(1.7,.55,2.4)*a+vec3(.7,.25,1.5)*pow(1.-nv,2.);c*=.12+1.1*s;}
 else if(gem<2.5){float f=n3(vL*60.);c=b*vec3(1.,.55,1.25)*(.30+1.0*pow(1.-nv,1.5)+.9*f*f)+vec3(.35,.12,.8)*pow(nv,8.)*.5;}
 else if(gem<3.5){float f=n3(vL*42.+n*1.5);c=mix(vec3(1.2,.34,.06),vec3(2.6,1.45,.62),smoothstep(.2,.9,nv*.7+f*.5));c+=vec3(.9,.5,.2)*pow(1.-nv,3.);c*=.10+1.0*s;}
 else{float y=vL.y*30.;float f=smoothstep(.70,.80,n3(vec3(vL.xz*110.,vL.y*70.-time*1.1)));c=vec3(.03,.55,1.25)*(.5+.6*n3(vec3(vL.xz*40.,y-time*.25)))+vec3(.5,1.3,1.6)*f*.8+vec3(.1,.8,1.4)*pow(1.-nv,2.)*.5;c*=.10+1.3*s;}
 O=vec4(tone(c),1.);}`
// ------------------------------------------------------------------ world state
const NM={},shape=h=>h.length===5?RAPIER.ColliderDesc.cylinder((h[3]-h[2])/2,h[4]).setTranslation(h[0],(h[2]+h[3])/2,h[1]):h.length===6?RAPIER.ColliderDesc.cuboid((h[3]-h[0])/2,(h[4]-h[1])/2,(h[5]-h[2])/2).setTranslation((h[0]+h[3])/2,(h[1]+h[4])/2,(h[2]+h[5])/2):RAPIER.ColliderDesc.convexHull(new Float32Array(h));let world,items=[],byH=new Map(),cloths=[],item={},door,gravity=true,ready=false
const ROOMBOX={x0:-2.08,x1:2.08,y0:0,y1:2.25,z0:-3.75,z1:-.04}
const isXR=()=>R.xr.isPresenting
function geom(m){const g=new T.BufferGeometry(),ib=new T.InterleavedBuffer(new Int16Array(BIN,m.v[0]*28,m.v[1]*14),14),u8=new T.InterleavedBuffer(new Uint8Array(BIN,m.v[0]*28,m.v[1]*28),28),i8=new T.InterleavedBuffer(new Int8Array(BIN,m.v[0]*28,m.v[1]*28),28),u16=new T.InterleavedBuffer(new Uint16Array(BIN,m.v[0]*28,m.v[1]*14),14)
 return {g,ib,u8,i8,u16}}
let BIN
function geometry(m,inst){ // one interleaved buffer, copied out per attribute so three can share plain attributes
 const n=m.v[1],o=m.v[0]*28,g=inst?new T.InstancedBufferGeometry():new T.BufferGeometry(),a16=new Int16Array(BIN,o,n*14),b8=new Uint8Array(BIN,o,n*28),s8=new Int8Array(BIN,o,n*28),w16=new Uint16Array(BIN,o,n*14)
 const pk=new Int16Array(n*4),nr=new Int8Array(n*4),co=new Uint8Array(n*4),mt=new Uint8Array(n*4),uv=new Int16Array(n*2),ex=new Uint16Array(n*2)
 for(let i=0;i<n;i++){const k=i*14,b=i*28;for(let j=0;j<4;j++){pk[i*4+j]=a16[k+j];nr[i*4+j]=s8[b+8+j];co[i*4+j]=b8[b+12+j];mt[i*4+j]=b8[b+16+j]}uv[i*2]=a16[k+10];uv[i*2+1]=a16[k+11];ex[i*2]=w16[k+12];ex[i*2+1]=w16[k+13]}
 g.setAttribute('pk',new T.BufferAttribute(pk,4));g.setAttribute('nr',new T.BufferAttribute(nr,4));g.setAttribute('co',new T.BufferAttribute(co,4));g.setAttribute('mt',new T.BufferAttribute(mt,4));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setAttribute('ex',new T.BufferAttribute(ex,2))
 g.setIndex(new T.BufferAttribute(new Uint16Array(BIN,geo.v*28+m.i[0]*2,m.i[1]),1));let r=0;for(let i=0;i<n;i++)r=Math.max(r,Math.hypot(pk[i*4],pk[i*4+1],pk[i*4+2]));g.boundingSphere=new T.Sphere(V(),r*m.q+.02);if(inst)g.instanceCount=inst;return g}
// ------------------------------------------------------------------ cloth: a small sheet of points that the knitted mesh rides on
class Cloth{constructor(g){Object.assign(this,{n:g.n,ns:g.ns,nw:g.nw,round:g.round});const N=this.N=(g.ns+1)*(g.nw+1);this.P=Float32Array.from(g.grid);this.home=Float32Array.from(g.grid);this.Q=Float32Array.from(g.grid);this.pin=new Map();this.awake=false;this.rest=0;this.w=new Float32Array(N).fill(1)
 const W=(g.ns+1)*3;this.D=new Float32Array(W*(g.nw+1)*4);this.tex=new T.DataTexture(this.D,W,g.nw+1,T.RGBAFormat,T.FloatType);this.tex.minFilter=this.tex.magFilter=T.NearestFilter;const id=(i,j)=>i*(g.nw+1)+j;this.id=id;const C=[];const P=this.P,dist=(a,b)=>Math.hypot(P[a*3]-P[b*3],P[a*3+1]-P[b*3+1],P[a*3+2]-P[b*3+2])
 if(g.round)for(let i=0;i<=g.ns;i++)for(let j=0;j<=g.nw;j++)if(Math.hypot(i/g.ns-.5,j/g.nw-.5)>.56)this.w[id(i,j)]=0
 let ls=0,lw=0,k=0;for(let i=0;i<g.ns;i++)for(let j=0;j<g.nw;j++){ls+=dist(id(i,j),id(i+1,j));lw+=dist(id(i,j),id(i,j+1));k++}ls/=k;lw/=k;this.ls=ls;this.lw=lw
 const add=(a,b,l,s)=>{if(this.w[a]&&this.w[b])C.push(a,b,l,s)}
 for(let i=0;i<=g.ns;i++)for(let j=0;j<=g.nw;j++){if(i<g.ns)add(id(i,j),id(i+1,j),ls,1);if(j<g.nw)add(id(i,j),id(i,j+1),lw*.98,1);if(i<g.ns&&j<g.nw){const d=Math.hypot(ls,lw);add(id(i,j),id(i+1,j+1),d,.35);add(id(i+1,j),id(i,j+1),d,.35)}if(i<g.ns-1)add(id(i,j),id(i+2,j),ls*2,g.round?.25:.10);if(j<g.nw-1)add(id(i,j),id(i,j+2),lw*2,g.round?.25:.10)}
 this.C=new Float32Array(C);this.write()}
 write(){const{ns,nw,P,D,id}=this,W=(ns+1)*3,g=(a,b,o)=>{o[0]=P[b*3]-P[a*3];o[1]=P[b*3+1]-P[a*3+1];o[2]=P[b*3+2]-P[a*3+2]},s=[0,0,0],w=[0,0,0]
  for(let i=0;i<=ns;i++)for(let j=0;j<=nw;j++){const k=id(i,j),r=j*W;g(id(Math.max(0,i-1),j),id(Math.min(ns,i+1),j),s);g(id(i,Math.max(0,j-1)),id(i,Math.min(nw,j+1)),w);let x=s[1]*w[2]-s[2]*w[1],y=s[2]*w[0]-s[0]*w[2],z=s[0]*w[1]-s[1]*w[0];const l=1/(Math.hypot(x,y,z)||1),m=1/(Math.hypot(...s)||1);D.set([P[k*3],P[k*3+1],P[k*3+2],1],(r+i)*4);D.set([x*l,y*l,z*l,0],(r+ns+1+i)*4);D.set([s[0]*m,s[1]*m,s[2]*m,0],(r+2*(ns+1)+i)*4)}this.tex.needsUpdate=true}
 near(p){let b=1e9,k=-1;for(let i=0;i<this.N;i++){if(!this.w[i])continue;const d=Math.hypot(this.P[i*3]-p.x,this.P[i*3+1]-p.y,this.P[i*3+2]-p.z);if(d<b){b=d;k=i}}return[b,k]}
 hold(h,p){if(this.att){this.att=null;this.Q.set(this.P)}const[,c]=this.near(p),L=[];const cx=this.P[c*3],cy=this.P[c*3+1],cz=this.P[c*3+2];for(let i=0;i<this.N;i++){if(!this.w[i])continue;const d=Math.hypot(this.P[i*3]-cx,this.P[i*3+1]-cy,this.P[i*3+2]-cz);if(d<(this.round?.13:.10))L.push([i,(this.P[i*3]-cx)*.7,(this.P[i*3+1]-cy)*.7,(this.P[i*3+2]-cz)*.7])}this.pin.set(h,{L,at:V(cx,cy,cz),to:p.clone(),q:h.quat().clone()});this.awake=true;this.rest=0;this.age=0}
 free(h){this.pin.delete(h);this.age=0}
 reset(){this.P.set(this.home);this.Q.set(this.home);this.pin.clear();this.awake=false;this.att=this.att0||null;this.write()}
 step(dt){if(this.att){this.follow();return}if(!this.awake)return;const{P,Q,C,w,N}=this,sub=3,h=dt/sub,gy=gravity?-9.8*h*h:0,box=solids(),pins=[];for(const[hd,p]of this.pin){p.to.copy(hd.pos());p.at.lerp(p.to,1-Math.exp(-dt*22));tq.copy(hd.quat()).multiply(p.q.clone().invert());for(const l of p.L){tv.set(l[1],l[2],l[3]).applyQuaternion(tq);pins.push(l[0],p.at.x+tv.x,p.at.y+tv.y,p.at.z+tv.z)}}
  let mv=0;for(let s=0;s<sub;s++){const damp=gravity?.992:.996;for(let i=0;i<N*3;i+=3){if(!w[i/3])continue;for(let k=0;k<3;k++){const v=clamp((P[i+k]-Q[i+k])*damp,-.03,.03);Q[i+k]=P[i+k];P[i+k]+=v+(k===1?gy:0);if(s===2)mv=Math.max(mv,Math.abs(v)/h)}}
   for(let it=0;it<5;it++){for(let c=0;c<C.length;c+=4){const a=C[c]*3,b=C[c+1]*3,x=P[b]-P[a],y=P[b+1]-P[a+1],z=P[b+2]-P[a+2],d=Math.hypot(x,y,z)||1e-6,e=(d-C[c+2])/d*.5*C[c+3];P[a]+=x*e;P[a+1]+=y*e;P[a+2]+=z*e;P[b]-=x*e;P[b+1]-=y*e;P[b+2]-=z*e}for(let k=0;k<pins.length;k+=4){const i=pins[k]*3;P[i]=pins[k+1];P[i+1]=pins[k+2];P[i+2]=pins[k+3]}}
   const m=.016;for(let i=0;i<N*3;i+=3){if(!w[i/3])continue;let hit=false;const fl=m*.6;if(P[i+1]<fl){P[i+1]=fl;hit=true}P[i]=clamp(P[i],ROOMBOX.x0,ROOMBOX.x1);P[i+2]=clamp(P[i+2],ROOMBOX.z0,ROOMBOX.z1);if(P[i+1]>ROOMBOX.y1)P[i+1]=ROOMBOX.y1
    for(const b of box){tv.set(P[i],P[i+1],P[i+2]);if(b.i)tv.applyMatrix4(b.i);const x0=tv.x-b.lo.x+m,x1=b.hi.x+m-tv.x,y0=tv.y-b.lo.y+m,y1=b.hi.y+m-tv.y,z0=tv.z-b.lo.z+m,z1=b.hi.z+m-tv.z;if(x0<=0||x1<=0||y0<=0||y1<=0||z0<=0||z1<=0)continue;const mn=Math.min(x0,x1,y1,z0,z1,b.i?y0:9);if(mn===y1)tv.y+=y1;else if(mn===x0)tv.x-=x0;else if(mn===x1)tv.x+=x1;else if(mn===z0)tv.z-=z0;else if(mn===z1)tv.z+=z1;else tv.y-=y0;if(b.i)tv.applyMatrix4(b.m);P[i]=tv.x;P[i+1]=tv.y;P[i+2]=tv.z;hit=true}
    if(hit)for(let k=0;k<3;k++)Q[i+k]+=(P[i+k]-Q[i+k])*.45}}
  this.write();this.age+=dt;if(this.pin.size)this.rest=0;else{this.rest=mv<.06?this.rest+dt:0;if(this.rest>.7||(gravity&&this.age>9)){this.awake=false;this.Q.set(this.P)}}}
 attach(it){const inv=it.o.matrixWorld.clone().invert(),L=new Float32Array(this.N*3);for(let i=0;i<this.N;i++){tv.fromArray(this.P,i*3).applyMatrix4(inv).toArray(L,i*3)}this.att=this.att0={it,L};this.am=it.o.matrixWorld.clone()}
 follow(){const m=this.att.it.o.matrixWorld;if(m.equals(this.am))return;this.am.copy(m);for(let i=0;i<this.N;i++)tv.fromArray(this.att.L,i*3).applyMatrix4(m).toArray(this.P,i*3);this.Q.set(this.P);this.write()}}
const FIXBOX=[[-2.1,.0,-3.09,-.675,.644,-1.33],[-2.1,0,-3.8,2.1,.762,-3.12],[1.20,.60,-3.1,2.1,.762,-.87],[1.36,0,-1.5,2.1,.6,-.92],[-2.1,0,-.63,-1.47,.70,-.05],[1.68,.76,-2.62,2.1,1.36,-1.57],[-2.11,1.25,-2.39,-1.83,1.30,-1.37],[-2.11,1.655,-2.39,-1.83,1.70,-1.37],[1.84,1.46,-2.62,2.11,1.50,-1.42]].map(b=>({lo:V(b[0],b[1],b[2]),hi:V(b[3],b[4],b[5])}))
let boxT=-1,boxC;function solids(){if(boxT===frameN)return boxC;boxT=frameN;boxC=[...FIXBOX];for(const n of['trunk','crate','pillow_cream','pillow_oat','pillow_rust','pillow_slate','pillow_kilim','pillow_olive']){const it=item[n];boxC.push({lo:it.lo,hi:it.hi,m:it.o.matrixWorld,i:it.o.matrixWorld.clone().invert()})}const c=item.chair;if(c){const m=c.o.matrixWorld,i=m.clone().invert();boxC.push({lo:V(-.26,.36,-.26),hi:V(.26,.52,.26),m,i})}return boxC}
let frameN=0
// ------------------------------------------------------------------ build
async function build(){
 bar(.05);await tick();await RAPIER.init();bar(.15);BIN=bytes(F['geo.bin']).buffer;F['geo.bin']=null
 U.tC.value=await array('c',meta.layers);bar(.35);U.tN.value=await array('n',meta.layers);bar(.5)
 U.L1.value=flat(await img('lm1.webp'),{mip:false});U.L2.value=flat(await img('lm2.webp'),{mip:false});U.E1.value=await cube('env1.webp');U.E2.value=await cube('env2.webp');U.tB.value=flat(await img('badges.webp'),{an:4});U.tS.value=flat(await img('screens.webp'),{an:4});U.tD.value=flat(await img('decals.png'),{mip:false});bar(.62)
 U.neb.value=flat(await img('nebula.webp'),{an:4});U.veil.value=flat(await img('veil.webp'),{wrap:T.RepeatWrapping});bar(.7);await tick()
 probe.init();lights(true)
 world=new RAPIER.World({x:0,y:-9.81,z:0})
 const fixed=world.createRigidBody(RAPIER.RigidBodyDesc.fixed()),cub=(x0,y0,z0,x1,y1,z1)=>world.createCollider(RAPIER.ColliderDesc.cuboid((x1-x0)/2,(y1-y0)/2,(z1-z0)/2).setTranslation((x0+x1)/2,(y0+y1)/2,(z0+z1)/2).setFriction(.8),fixed)
 cub(-3,-1,-5,3,0,2);cub(-3,2.285,-5,3,3,2);cub(-3.2,-1,-5,-2.125,3,2);cub(2.125,-1,-5,3.2,3,2);cub(-3,-1,-4.8,3,3,-3.80);cub(-3,-1,0,-.5,3,.12);cub(.5,-1,0,3,3,.12);cub(-.5,2.2,0,.5,3,.12);cub(-1,-1,1,1,3,1.4)
 for(const s of[-1,1]){const d=RAPIER.ColliderDesc.cuboid(.75,1.5,.1).setTranslation(s*1.66,1.2,-3.62);d.setRotation(new T.Quaternion().setFromAxisAngle(V(0,1,0),-s*.519));world.createCollider(d,fixed)}
 for(const[n,h]of man.stat){const d=shape(h);if(d)NM[world.createCollider(d.setFriction(.8),fixed).handle]=n}
 for(const[v,i]of man.tri)world.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array(v),new Uint32Array(i)).setFriction(.8),fixed)
 rugC=world.createCollider(RAPIER.ColliderDesc.cylinder(.012,1.0).setTranslation(.1,.012,-2.07).setFriction(.8),fixed)
 // materials
 const M={room:mk({def:{ROOM:1}}),lite:mk({def:{ROOM:1,LITE:1}}),obj:mk({}),badge:mk({def:{BADGE:1}},{},{polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}),plant:mk({def:{PLANT:1}},{},{side:T.DoubleSide}),screen:mk({vs:qv,fs:screenF}),glass:mk({vs:qv,fs:glassF},{},{transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide})},QN={value:4.5/32767}
 for(const k in M)M[k].uniforms.q=QN;const gem=[0,1,2,3,4].map(i=>mk({vs:qv,fs:gemF},{gem:{value:i},q:QN}))
 for(const g of man.groups){if(g.k==='cloth'){const c=new Cloth(g);cloths.push(c);item[g.n]=c;c.gs={value:new T.Vector2(g.ns,g.nw)};c.tg={value:c.tex};continue}
  const o=new T.Group(),m=tm.fromArray(g.m).clone();m.decompose(o.position,o.quaternion,o.scale);o.scale.set(1,1,1);S.add(o);const it={n:g.n,k:g.k,o,lo:V(...g.lo),hi:V(...g.hi),hung:g.hung,dec:g.dec,hp:o.position.clone(),hq:o.quaternion.clone(),spin:0,lv:V()};it.c=it.lo.clone().add(it.hi).multiplyScalar(.5);it.r=it.hi.clone().sub(it.lo).length()/2;it.vol=it.hi.clone().sub(it.lo);it.vol=it.vol.x*it.vol.y*it.vol.z;items.push(it);item[g.n]=it
  const d=(g.n==='door'?RAPIER.RigidBodyDesc.kinematicPositionBased():g.hung?RAPIER.RigidBodyDesc.fixed():RAPIER.RigidBodyDesc.dynamic()).setTranslation(o.position.x,o.position.y,o.position.z).setRotation(o.quaternion).setCcdEnabled(it.r<.12).setLinearDamping(.15).setAngularDamping(.5);it.b=world.createRigidBody(d);it.type=it.b.bodyType()
  const soft=g.n.startsWith('pillow');for(const h of g.hull){const c=shape(h);if(!c)continue;c.setDensity(soft?60:g.n==='chair'?120:g.n==='trunk'||g.n==='crate'?90:420).setFriction(g.n==='chair'?.12:soft?1:.7).setRestitution(soft?.02:.12);const k=world.createCollider(c,it.b);byH.set(k.handle,it)}
  it.soft=soft||g.k==='book'||g.k==='picture';if(g.n==='chair')it.b.setEnabledRotations(false,true,false,false);if(!g.hung&&g.n!=='door')it.b.sleep()}
 door=item.door;for(const l of man.lamps){l.it=item[l.g];l.at=V(...l.at)}
 let shells;for(const m of man.meshes){const cl=m.k==='cloth'||m.k==='fur',G=geometry(m,m.k==='fur'?14:0);let mat;if(cl){const c=item[m.g];mat=mk({def:m.k==='fur'?{CLOTH:1,FUR:1}:{CLOTH:1}},{tG:c.tg,gs:c.gs,q:{value:m.q}},{side:T.DoubleSide})}else mat=m.k==='gem'?gem[m.gem]:M[m.k];const me=new T.Mesh(G,mat);if(cl||m.k==='plant')me.frustumCulled=false;me.matrixAutoUpdate=!0;me.renderOrder=m.k==='glass'?6:m.k==='room'?1:m.k==='fur'?3:2;(m.g&&item[m.g]&&item[m.g].o||S).add(me);if(m.k==='room'){me.frustumCulled=false;roomMesh=me;liteMat=M.lite}}
 bar(.85);await tick();decals();halos();space();dust();S.updateMatrixWorld(true);item.chair_throw.attach(item.chair);for(const it of items)it.hm=it.o.matrixWorld.clone()
 world.timestep=1/72;world.step();for(const it of items)if(it.b.isDynamic())it.b.sleep()
 bar(.95);await tick();resize();R.compile(S,cam);{const m=roomMesh.material;roomMesh.material=liteMat;R.compile(S,cam);roomMesh.material=m}ready=true}
let rugC,roomMesh,liteMat,tidyT=0
// ------------------------------------------------------------------ light mixing
const probe={init(){this.b=bytes(F['probe.bin']);this.H=new Uint16Array(9*6*54*4);this.t=new T.Data3DTexture(this.H,9,6,54);this.t.format=T.RGBAFormat;this.t.type=T.HalfFloatType;this.t.minFilter=this.t.magFilter=T.LinearFilter;this.t.needsUpdate=true;U.tP.value=this.t},
 mix(k){const b=this.b,H=this.H,n=9*6*54,R=meta.pr;for(let i=0;i<n;i++){let r=0,g=0,l=0;for(let j=0;j<6;j++){const v=b[i*6+j]/255,e=v*v*R[j]*k[j].w;r+=e*k[j].x;g+=e*k[j].y;l+=e*k[j].z}H[i*4]=T.DataUtils.toHalfFloat(r);H[i*4+1]=T.DataUtils.toHalfFloat(g);H[i*4+2]=T.DataUtils.toHalfFloat(l);H[i*4+3]=15360}this.t.needsUpdate=true}}
let mixed='';function lights(snap,dt=0,t=0){const k=[];for(let i=0;i<LIT.length;i++){const l=LIT[i];l.v=snap||Math.abs(l.v-l.on)<.004?l.on:l.v+(l.on-l.v)*(1-Math.exp(-dt*(l.on?11:7)));let f=l.v;if(i===4)f*=1-.55*Math.max(0,Math.sin(t*.7)*Math.sin(t*31)-.96)*20;if(i===7||i===8)f*=1+.03*Math.sin(t*9.1+i)*Math.sin(t*3.3);if(i===12)f*=1+.10*Math.sin(t*7.7)*Math.sin(t*2.9);U.st.value[i]=f;if(i<6)k.push(new T.Vector4(l.c.x,l.c.y,l.c.z,l.g*f));else U.Lc.value[i-6].copy(l.c).multiplyScalar(l.g*f)}
 const s=k.map(v=>v.w.toFixed(3)).join();if(s!==mixed){mixed=s;probe.mix(k);const set=(m,a,R)=>m.value.set(...[0,1,2].flatMap(r=>[0,1,2].map(c=>k[a+c].getComponent(r)*k[a+c].w*R[a+c])));set(U.K1,0,meta.lm);set(U.K2,3,meta.lm);const e=meta.env.map((v,i)=>v*[.5,1,1,1,1,.22][i]);set(U.Q1,0,e);set(U.Q2,3,e)}}
const MOODS=[[1,1,1,1,1,1,1,1,1,1,1,1,1],[0,0,1,1,1,1,1,1,1,1,1,1,1],[0,0,0,1,1,1,1,0,0,0,1,1,1],[0,0,0,1,0,0,0,0,0,0,0,0,0]],MN=['Everything on','Evening','Night watch','Nebula only'];let mood=0
function nextMood(){mood=(mood+1)%4;MOODS[mood].forEach((v,i)=>{if(!LIT[i].fixed)LIT[i].on=v});labels();click(1);return MN[mood]}
function toggle(i){if(LIT[i].fixed)return;LIT[i].on=LIT[i].on?0:1;labels();click(LIT[i].on)}
// ------------------------------------------------------------------ soft shadows under things
let DC;const DECV=`${HEAD}in vec3 position;in vec4 a,b;in vec4 clipR;in float k;out vec2 vU,vW;out vec4 vR;out float vK;void main(){float c=cos(b.x),s=sin(b.x);vec2 l=position.xz*vec2(a.w,b.y);vec3 p=a.xyz+vec3(l.x*c+l.y*s,.0035,-l.x*s+l.y*c);vec2 u=position.xz*.5+.5;vU=(vec2(mod(b.z,10.),floor(b.z/10.+.001))*64.+8.+u*48.)/vec2(640.,960.);vW=p.xz;vR=clipR;vK=k;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`
const DECF=`${HEAD}uniform sampler2D tD;in vec2 vU,vW;in vec4 vR;in float vK;out vec4 O;void main(){if(vW.x<vR.x||vW.x>vR.z||vW.y<vR.y||vW.y>vR.w)discard;O=vec4(0.,0.,0.,(1.-texture(tD,vU).r)*vK*.92);}`
function decals(){const L=items.filter(i=>i.dec),g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,0,-1,-1,0,1,1,0,1,1,0,-1]),3));g.setIndex([0,1,2,0,2,3]);const at=(n,s)=>{const a=new T.InstancedBufferAttribute(new Float32Array(L.length*s),s);a.setUsage(T.DynamicDrawUsage);g.setAttribute(n,a);return a};DC={L,a:at('a',4),b:at('b',4),c:at('clipR',4),k:at('k',1)};g.instanceCount=L.length;const m=new T.Mesh(g,mk({vs:DECV,fs:DECF},{},{transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6}));m.frustumCulled=false;m.renderOrder=4;S.add(m);L.forEach((it,i)=>{it.di=i;shade(it)})}
const eul=new T.Euler();function shade(it){if(!it.dec)return;const[cell,hx,hz,cx,cz,yaw0]=it.dec,p=it.o.position,i=it.di;tq.copy(it.o.quaternion).multiply(tq2.copy(it.hq).invert());eul.setFromQuaternion(tq,'YXZ');const yaw=eul.y;let low=1e9;for(let k=0;k<8;k++){tv.set(k&1?it.lo.x:it.hi.x,k&2?it.lo.y:it.hi.y,k&4?it.lo.z:it.hi.z).applyQuaternion(it.o.quaternion);low=Math.min(low,tv.y)}low+=p.y
 const c=Math.cos(yaw),s=Math.sin(yaw),X=p.x+cx*c+cz*s,Z=p.z-cx*s+cz*c;let y=0,R=[-9,-9,9,9];const hit=world.castRay(new RAPIER.Ray({x:X,y:Math.max(low,.0)+.03,z:Z},{x:0,y:-1,z:0}),2.5,true,undefined,undefined,undefined,it.b);if(hit){y=Math.max(0,Math.max(low,0)+.03-hit.timeOfImpact);for(const b of FIXBOX)if(Math.abs(b.hi.y-y)<.03&&X>b.lo.x&&X<b.hi.x&&Z>b.lo.z&&Z<b.hi.z){R=[b.lo.x,b.lo.z,b.hi.x,b.hi.z];y=Math.max(y,b.hi.y);break}if(y<.05&&Math.hypot(X-.1,Z+2.07)<1.0&&!rugMoved)y=Math.max(y,.018)}
 const tilt=1-2*(it.o.quaternion.x*0+tq.x*tq.x+tq.z*tq.z);DC.a.setXYZW(i,X,y,Z,hx);DC.b.setXYZW(i,yaw,hz,cell,0);DC.c.setXYZW(i,...R);DC.k.setX(i,Math.max(0,1-(low-y)*3.2)*clamp(tilt*1.5-.3,.25,1));DC.a.needsUpdate=DC.b.needsUpdate=DC.c.needsUpdate=DC.k.needsUpdate=true}
const tq2=new T.Quaternion();let rugMoved=false
// ------------------------------------------------------------------ halos, dust, space
let HA;function halos(){const L=[];for(const[g,x,y,z,a,b,c]of man.halo){const l=Math.max(a,b,c),n=Math.max(1,Math.round(l/.22));for(let i=0;i<n;i++){const f=n>1?(i+.5)/n-.5:0;L.push([x+(a===l?f*l:0),y+(b===l?f*l:0),z+(c===l?f*l:0),Math.min(.55,.16+l*.35),g,g===4?.10:.085])}}HA=L.length;man.lamps.forEach((l,i)=>L.push([0,-9,0,[.75,.6,.6,.55,.55,.8,.62][i],6+i,.30]));L.push([-.02,2.02,-3.62,1.5,4,.10],[1.80,1.13,-2.0,1.3,5,.07])
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);const a=new Float32Array(L.length*4),b=new Float32Array(L.length*4);L.forEach((l,i)=>{a.set([l[0],l[1],l[2],l[3]],i*4);const c=LIT[l[4]].c;b.set([c.x*l[5],c.y*l[5],c.z*l[5],l[4]],i*4)});halos.a=new T.InstancedBufferAttribute(a,4);halos.a.setUsage(T.DynamicDrawUsage);g.setAttribute('a',halos.a);g.setAttribute('b',new T.InstancedBufferAttribute(b,4));g.instanceCount=L.length
 const m=new T.Mesh(g,mk({vs:`${HEAD}in vec3 position;in vec4 a,b;out vec2 u;out vec3 c;void main(){u=position.xy;c=b.rgb*st[int(b.a+.5)];vec4 p=viewMatrix*vec4(a.xyz,1.);p.xyz-=normalize(p.xyz)*min(.10,-p.z*.4);p.xy+=u*a.w*.5;gl_Position=projectionMatrix*p;}`,fs:`${HEAD}in vec2 u;in vec3 c;out vec4 O;void main(){float d=max(0.,1.-length(u));O=vec4(c*(d*d*d+.9*pow(d,7.)),1.);}`},{},{transparent:true,depthWrite:false,blending:T.AdditiveBlending}));m.frustumCulled=false;m.renderOrder=7;S.add(m)}
function dust(){const n=150,p=new Float32Array(n*3);for(let i=0;i<n;i++)p.set([-2+Math.random()*4,.2+Math.random()*1.9,-.2-Math.random()*3.3],i*3);const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));const m=new T.Points(g,mk({vs:`${HEAD}${PROBE}${LAMPS}in vec3 position;out vec3 c;void main(){vec3 p=position;float h=fract(p.x*37.1+p.z*13.7);p+=vec3(sin(time*.09+h*40.),sin(time*.06+h*90.)*.6,cos(time*.08+h*60.))*.25;c=(pr(p,2.)+pr(p,4.)+lamps(p,vec3(0.))*3.)*(.3+.7*h)*.45;vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(5./-v.z,1.5,5.);}`,fs:`${HEAD}in vec3 c;out vec4 O;void main(){O=vec4(c*smoothstep(.5,.05,length(gl_PointCoord-.5))*.5,1.);}`},{},{transparent:true,depthWrite:false,blending:T.AdditiveBlending}));m.frustumCulled=false;m.renderOrder=8;S.add(m)}
const sky=new T.Group(),rocks=[];function space(){S.add(sky);sky.position.set(0,1.4,-2);const A=48,B=24,p=[],u=[],ix=[];for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const a=(i/A-.5)*230*Math.PI/180,e=(.5-j/B)*124*Math.PI/180;p.push(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e));u.push(i/A,j/B)}for(let j=0;j<B;j++)for(let i=0;i<A;i++){const k=j*(A+1)+i;ix.push(k,k+A+1,k+1,k+1,k+A+1,k+A+2)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setIndex(ix)
 const vs=`${HEAD}in vec3 position;in vec2 uv;out vec2 u;void main(){u=uv;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}`,a=new T.Mesh(g,mk({vs,fs:`${HEAD}uniform sampler2D neb,veil;in vec2 u;out vec4 O;void main(){vec3 c=texture(neb,u).rgb;float v=texture(veil,u*vec2(1.6,.8)+vec2(time*.0011,time*.0002)).r,w=texture(veil,u*vec2(2.6,1.3)+vec2(-time*.0007,.4)).r;c*=1.-.40*v*w*2.;c=c*c*(.62+.40*w)+c*.10;c+=c*c*.35;c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,1.18);O=vec4(max(c,0.),1.);}`},{},{side:T.DoubleSide,depthWrite:false}));a.scale.setScalar(90);a.renderOrder=0;a.frustumCulled=false;sky.add(a)
 const n=1500,sp=new Float32Array(n*3),ss=new Float32Array(n);for(let i=0;i<n;i++){const a=(Math.random()-.5)*3.8,e=(Math.random()-.5)*2;const d=26+Math.random()*40;sp.set([Math.sin(a)*Math.cos(e)*d,Math.sin(e)*d,-Math.cos(a)*Math.cos(e)*d],i*3);ss[i]=Math.random()**5*7+1.6}const sg=new T.BufferGeometry();sg.setAttribute('position',new T.BufferAttribute(sp,3));sg.setAttribute('s',new T.BufferAttribute(ss,1));const st=new T.Points(sg,mk({vs:`${HEAD}in vec3 position;in float s;out vec3 c;void main(){float h=fract(s*91.7);c=mix(vec3(.75,.85,1.),vec3(1.,.82,.7),step(.7,h))*(.55+.45*sin(time*(.6+h*1.7)+h*50.));gl_PointSize=s*1.5;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}`,fs:`${HEAD}in vec3 c;out vec4 O;void main(){float d=max(0.,1.-length(gl_PointCoord-.5)*2.);O=vec4(c*(d*d*d*d*1.6+d*d*.25),1.);}`},{},{transparent:true,depthWrite:false,blending:T.AdditiveBlending}));st.frustumCulled=false;st.renderOrder=.5;sky.add(st)
 const base=new T.IcosahedronGeometry(1,3),q=base.attributes.position,rm=mk({vs:`${HEAD}in vec3 position,normal;out vec3 n,l;void main(){n=mat3(modelMatrix)*normal;l=position;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}`,fs:`${HEAD}${NOISE}in vec3 n,l;out vec4 O;void main(){vec3 N=normalize(n);float k=n3(l*5.)*.6+n3(l*13.)*.4;vec3 c=vec3(1.,.42,.75)*max(0.,dot(N,normalize(vec3(.5,.35,-.55))))*1.1+vec3(.30,.40,1.)*max(0.,dot(N,normalize(vec3(-.8,.2,-.2))))*.5+vec3(.03,.02,.05);O=vec4(sqrt(c*(.12+.35*k*k)),1.);}`})
 for(let r=0;r<2;r++){const p2=q.clone();for(let i=0;i<p2.count;i++){tv.fromBufferAttribute(q,i);const s=.72+.22*Math.sin(tv.x*2.3+r*2)*Math.cos(tv.y*2.9+r)+.12*Math.sin(tv.z*6.1+r*5)*Math.sin(tv.x*5.3)+.05*Math.sin(tv.y*14+tv.z*11);p2.setXYZ(i,tv.x*s,tv.y*s*.8,tv.z*s)}const G=new T.BufferGeometry();G.setAttribute('position',p2);G.computeVertexNormals();for(let k=0;k<4;k++){const m=new T.Mesh(G,rm);const s=.05+Math.random()**2*.30,d=14+Math.random()*24;m.scale.setScalar(s*(d/16));m.userData={d,x:(Math.random()-.5)*2.6*d,y:(Math.random()-.42)*.9*d,v:.10+Math.random()*.16,a:V(Math.random()-.5,Math.random()-.5,Math.random()-.5).normalize(),w:.05+Math.random()*.12};m.renderOrder=.7;rocks.push(m);S.add(m)}}}
// ------------------------------------------------------------------ hands and grabbing
class Hand{constructor(i){this.i=i;this.it=null;this.cl=null;this.rel=new T.Matrix4();this._p=V();this._q=new T.Quaternion();this.v=V();this.lp=V();this.dist=null}pos(){return this._p}quat(){return this._q}
 set(p,q,dt){this._p.copy(p);this._q.copy(q);if(dt){tv.copy(p).sub(this.lp).divideScalar(Math.max(dt,.004));this.v.lerp(tv,.5)}this.lp.copy(p)}
 take(it){for(const h of HANDS)if(h!==this&&h.it===it)h.drop();this.it=it;it.held=this;if(it.hung)it.b.setBodyType(RAPIER.RigidBodyType.Dynamic,true);it.b.wakeUp();it.b.setGravityScale(0,true);it.o.updateMatrixWorld(true);this.m=new T.Matrix4().compose(this._p,this._q,V(1,1,1));this.rel.copy(this.m).invert().multiply(it.o.matrixWorld);this.y0=this._p.y;it.gy=it.o.position.y}
 cloth(c){this.cl=c;c.hold(this,this._p);if(c.n==='rug'&&!rugMoved){rugMoved=true;rugC.setEnabled(false);for(const it of items)if(it.b.isDynamic()&&it.o.position.y<.1)it.b.wakeUp()}}
 drop(throwIt=true){const it=this.it;if(it){it.held=null;it.b.setGravityScale(1,true);if(it.hung&&it.o.position.distanceTo(it.hp)<.22){home(it)}else if(!throwIt)it.b.setLinvel(V(),true);this.it=null}if(this.cl){this.cl.free(this);this.cl=null}}
 drive(dt){const it=this.it;if(!it)return;this.m.compose(this._p,this._q,V(1,1,1)).multiply(this.rel);this.m.decompose(tv,tq,tv2);const p=it.b.translation(),lv=V(tv.x-p.x,tv.y-p.y,tv.z-p.z).divideScalar(dt);if(lv.length()>14)lv.setLength(14);if(it.n==='chair'){const lift=this._p.y-this.y0-.28;lv.y=((lift>0?it.gy+lift:it.gy)-p.y)/dt;if(lift<=0)lv.y=clamp(lv.y,-3,.0);if(Math.abs(lv.y)>6)lv.y=6*Math.sign(lv.y)}it.b.setLinvel(lv,true);const r=it.b.rotation();tq2.set(-r.x,-r.y,-r.z,r.w);tq.multiply(tq2);if(tq.w<0)tq.set(-tq.x,-tq.y,-tq.z,-tq.w);const s=Math.sqrt(Math.max(0,1-tq.w*tq.w)),a=2*Math.acos(clamp(tq.w,-1,1))/dt;const w=s>1e-4?V(tq.x/s*a,tq.y/s*a,tq.z/s*a):V();if(w.length()>25)w.setLength(25);it.b.setAngvel(w,true)}}
const HANDS=[new Hand(0),new Hand(1),new Hand(2)]
function home(it){it.b.setBodyType(it.hung?RAPIER.RigidBodyType.Fixed:RAPIER.RigidBodyType.Dynamic,true);it.b.setTranslation(it.hp,true);it.b.setRotation(it.hq,true);it.o.position.copy(it.hp);it.o.quaternion.copy(it.hq);it.spin=0;it.sa=0;if(!it.hung){it.b.setLinvel(V(),true);it.b.setAngvel(V(),true);it.b.setGravityScale(1,true)}it.o.updateMatrixWorld(true);shade(it)}
function tidy(){for(const h of HANDS)h.drop();rugMoved=false;rugC.setEnabled(true);for(const it of items)if(it!==door)home(it);for(const c of cloths)c.reset();for(const it of items)if(it!==door&&!it.hung)it.b.sleep();tidyT=6;click(1)}
function obb(it,p){tv.copy(p).sub(it.o.position).applyQuaternion(tq.copy(it.o.quaternion).invert());return Math.hypot(Math.max(it.lo.x-tv.x,0,tv.x-it.hi.x),Math.max(it.lo.y-tv.y,0,tv.y-it.hi.y),Math.max(it.lo.z-tv.z,0,tv.z-it.hi.z))}
function reach(p,max=.10){let best=null,s=1e9;for(const it of items){if(it===door)continue;const d=obb(it,p);if(d<max){const k=d+Math.min(.09,Math.cbrt(Math.max(it.vol,1e-7))*.18);if(k<s){s=k;best={it}}}}for(const c of cloths){const[d]=c.near(p);if(d<.10&&d+.055<s){s=d+.055;best={cl:c}}}return best}
function point(o,d,far,noItems){let best=null,b=far;const hit=world.castRay(new RAPIER.Ray(o,d),far,true);if(hit){b=hit.timeOfImpact;best={d:b,p:V().copy(d).multiplyScalar(b).add(o),it:byH.get(hit.collider.handle)||null};if(best.it&&best.it.held)best.it=null}
 for(const c of cloths)for(let i=0;i<c.N;i++){if(!c.w[i])continue;tv.fromArray(c.P,i*3).sub(o);const t=tv.dot(d);if(t<.1||t>b+.05)continue;const r=Math.sqrt(Math.max(0,tv.lengthSq()-t*t));if(r<.075){b=t;best={d:t,p:V().copy(d).multiplyScalar(t).add(o),cl:c}}}
 for(const h of man.halo){if(h[0]>5)continue;tv.set(h[1],h[2],h[3]);tv2.set(Math.max(h[4]/2,.03),Math.max(h[5]/2,.03),Math.max(h[6]/2,.03));BX.setFromCenterAndSize(tv,tv2.multiplyScalar(2));RY.origin.copy(o);RY.direction.copy(d);if(RY.intersectBox(BX,tv)){const t=tv.distanceTo(o);if(t<b+.07)best={d:t,p:tv.clone(),lamp:h[0]}}}
 for(const[l,a,z]of SPOTS){BX.min.set(...a);BX.max.set(...z);RY.origin.copy(o);RY.direction.copy(d);if(RY.intersectBox(BX,tv)){const t=tv.distanceTo(o);if(t<b+.07)best={d:t,p:tv.clone(),...l}}}return best}
const BX=new T.Box3(),RY=new T.Ray(),SPOTS=[[{lamp:4},[-.86,1.86,-3.75],[.86,2.2,-3.6]],[{lamp:5},[1.75,.88,-2.6],[2.0,1.4,-1.6]],[{door:1},[-.76,1.05,-.09],[-.60,1.29,0]],[{grav:1},[-.05,.75,-3.75],[.41,.88,-3.55]]]
let dOpen=0,dX=0;function act(h){if(h.lamp!=null){toggle(h.lamp);return true}if(h.door||h.it===door){dOpen^=1;whoosh();return true}if(h.grav){setG(!gravity);return true}return false}
function setG(v){gravity=v;world.gravity={x:0,y:v?-9.81:0,z:0};for(const it of items)if(it.b.isDynamic()){it.b.wakeUp();it.b.setLinearDamping(v?.15:.25);if(!v&&!it.held&&it.r<.4){it.b.applyImpulse(V((Math.random()-.5)*.12,.10+Math.random()*.12,(Math.random()-.5)*.12).multiplyScalar(it.b.mass()),true);it.b.setAngvel(V(Math.random()-.5,Math.random()-.5,Math.random()-.5).multiplyScalar(.7),true)}}for(const c of cloths)if(c.n!=='rug'&&!c.att){c.awake=true;c.age=0;c.rest=0;if(!v)for(let i=0;i<c.N;i++)c.Q[i*3+1]-=.0006+.0006*Math.sin(i*.3)}$('grav').setAttribute('aria-pressed',!v);low(v?90:140);hint(v?'Gravity is back on.':'Gravity off. Things drift until you turn it back on.')}
// ------------------------------------------------------------------ walking and sitting
const ok=(x,z,a)=>x>a[0]&&x<a[2]&&z>a[1]&&z<a[3],SOL=[[-2.2,-3.2,-.54,-1.22],[-2.2,-3.9,2.2,-2.98],[1.14,-3.2,2.2,-.72],[-2.2,-.75,-1.35,0],[1.0,-.9,2.2,0]]
function inside(x,z){if(!ok(x,z,[-1.95,-3.0,1.95,-.22])||SOL.some(s=>ok(x,z,s)))return false;const t=item.trunk;if(t&&obb(t,tv2.set(x,.3,z))<.13)return false;return true}
const SEATS=[{n:'bed',b:[-2.0,-3.0,-.7,-1.4],h:.68,at:()=>[-1.05,-2.2],e:1.25},{n:'chair',h:.52,e:1.18,chair:1,at:()=>{const p=item.chair.o.position;return[p.x,p.z]}}]
let seat=null,yaw=0,pitch=-.06,walk=null;const head=V(),dir=V();const plan=()=>{cam.getWorldPosition(head);return[head.x,head.z]}
function goTo(x,z,s){const[a,b]=plan();rig.position.x+=x-a;rig.position.z+=z-b;rig.position.y=s?(isXR()?s.e-1.2:s.e-1.55):0;seat=s||null}
function glide(dx,dz){const[x,z]=plan(),st=!inside(x,z),t=(a,b)=>{if(st?!ok(x+a,z+b,[-1.95,-3.4,1.95,-.15]):!inside(x+a,z+b))return false;rig.position.x+=a;rig.position.z+=b;if(seat&&inside(x+a,z+b)){seat=null;rig.position.y=0}return true};if(!t(dx,dz))t(dx,0)||t(0,dz)}
function seatAt(p){for(const s of SEATS){if(s.chair){const c=item.chair.o.position;if(Math.hypot(p.x-c.x,p.z-c.z)<.34&&p.y>.3&&p.y<1.2)return s}else if(ok(p.x,p.z,s.b)&&p.y<s.h+.15&&p.y>.35)return s}return null}
const arc=[],lineG=new T.BufferGeometry();lineG.setAttribute('position',new T.BufferAttribute(new Float32Array(216),3));const line=new T.Line(lineG,new T.LineBasicMaterial({color:0xffb27a,transparent:true,opacity:.85}));line.frustumCulled=false;line.visible=false;line.renderOrder=9;S.add(line);const mark=new T.Mesh(new T.RingGeometry(.15,.19,40),new T.MeshBasicMaterial({color:0xffb27a,transparent:true,opacity:.85,side:T.DoubleSide,depthTest:false}));mark.rotation.x=-Math.PI/2;mark.visible=false;mark.renderOrder=9;S.add(mark);const dot=new T.Mesh(new T.SphereGeometry(.008,10,8),new T.MeshBasicMaterial({color:0xffd9b0,depthTest:false,transparent:true}));dot.renderOrder=10;dot.visible=false;S.add(dot)
function aim(o,d){arc.length=0;const p=o.clone(),v=d.clone().multiplyScalar(5.2);for(let i=0;i<70;i++){arc.push(p.clone());v.y-=.2156;p.addScaledVector(v,.022);const s=seatAt(p);if(s&&p.y<s.h+.15){const a=s.at();return{x:a[0],z:a[1],s,mark:V(a[0],s.h+.04,a[1])}}if(p.y<.02){arc.push(p.clone());return inside(p.x,p.z)?{x:p.x,z:p.z,mark:V(p.x,.045,p.z)}:null}}return null}
function showAim(t){const a=lineG.attributes.position;arc.forEach((p,i)=>i<72&&a.setXYZ(i,p.x,p.y,p.z));a.needsUpdate=true;lineG.setDrawRange(0,Math.min(72,arc.length));line.visible=true;line.material.color.set(t?0xffb27a:0xff5a3c);mark.visible=!!t;if(t)mark.position.copy(t.mark)}const hideAim=()=>{line.visible=mark.visible=false}
// ------------------------------------------------------------------ headset
const CT=[0,1].map(i=>{const c=R.xr.getController(i),H=HANDS[i],s=new T.Mesh(new T.CapsuleGeometry(.014,.075,4,10),new T.MeshBasicMaterial({color:0x2b2326})),t=new T.Mesh(new T.SphereGeometry(.0065,10,8),new T.MeshBasicMaterial({color:0xffb27a}));s.rotation.x=Math.PI/2;t.position.z=-.055;s.visible=t.visible=false;c.add(s,t);rig.add(c);const u=c.userData;const hd=R.xr.getHand(i);rig.add(hd);const jm=new T.MeshBasicMaterial({color:0x6a4a52}),jg=new T.SphereGeometry(1,8,6);hd.addEventListener('connected',e=>{if(e.data.hand&&!u.j){u.j=1;setTimeout(()=>{for(const n in hd.joints){const b=new T.Mesh(jg,jm);b.scale.setScalar(n.includes('tip')?.0065:n==='wrist'?.016:.0085);hd.joints[n].add(b)}},300)}})
 c.addEventListener('connected',e=>{u.src=e.data;s.visible=t.visible=!e.data.hand});c.addEventListener('disconnected',()=>{u.src=null;u.aim=false;H.drop();hideAim()})
 const ray=()=>{c.updateWorldMatrix(true,false);return[V().setFromMatrixPosition(c.matrixWorld),V(0,0,-1).transformDirection(c.matrixWorld)]};u.ray=ray;const buzz=(a,b)=>{try{u.src.gamepad.hapticActuators[0].pulse(a,b)}catch{}};u.buzz=buzz
 const sync=()=>{const[o]=ray();c.getWorldQuaternion(tq);H.set(o,tq)}
 const grab=far=>{if(H.it||H.cl)return true;sync();let h=reach(H._p);const[o,d]=ray();if(!h&&far){const k=point(o,d,2.8);if(k&&(k.it&&k.it!==door||k.cl)){h=k;if(k.it){const it=k.it;it.o.position.sub(tv.copy(k.p).sub(o)).addScaledVector(d,.07);it.b.setTranslation(it.o.position,true);it.o.updateMatrixWorld(true)}}}if(!h)return false;h.it?H.take(h.it):H.cloth(h.cl);buzz(.5,35);return true}
 c.addEventListener('squeezestart',()=>grab(true));c.addEventListener('squeezeend',()=>{if(!u.trig)H.drop()})
 c.addEventListener('selectstart',()=>{if(H.it){const k=man.lamps.findIndex(l=>l.it===H.it);if(k>=0){toggle(6+k);buzz(.4,20)}return}const[o,d]=ray(),h=point(o,d,3.4);if(h&&(h.lamp!=null||h.door||h.grav||h.it===door)&&h.d<3){act(h);buzz(.4,20);return}if(grab(false)){u.trig=true;return}u.aim=true})
 c.addEventListener('selectend',()=>{if(u.trig){u.trig=false;H.drop();return}if(!u.aim)return;u.aim=false;hideAim();const h=u.hit;if(h)goTo(h.x,h.z,h.s);u.hit=null});return c})
let turned=false,was={};function xrTick(dt){dot.visible=false;for(const c of CT){const u=c.userData,s=u.src,H=HANDS[CT.indexOf(c)];if(!s)continue;const[o,d]=u.ray();c.getWorldQuaternion(tq);H.set(o,tq,dt);if(u.aim){u.hit=aim(o,d);showAim(u.hit)}else if(!H.it&&!H.cl&&frameN%3===CT.indexOf(c)){const h=point(o,d,2.8);u.dot=h&&(h.it||h.cl||h.lamp!=null||h.door||h.grav)?h.p:null}if(u.dot&&!u.aim&&!H.it&&!H.cl){dot.visible=true;dot.position.copy(u.dot)}
  const g=s.gamepad;if(!g)continue;const ax=g.axes,x=ax[2]??0,y=ax[3]??0;if(s.handedness==='left'){if(Math.hypot(x,y)>.15){cam.getWorldDirection(dir);const a=Math.atan2(dir.x,-dir.z),v=1.5*dt;glide((x*Math.cos(a)-y*Math.sin(a))*v,(y*Math.cos(a)+x*Math.sin(a))*v)}}else if(Math.abs(x)>.6&&!turned){turned=true;const[hx,hz]=plan(),t=-Math.sign(x)*Math.PI/6,cx=hx-rig.position.x,cz=hz-rig.position.z;rig.rotation.y+=t;rig.position.x=hx-(cx*Math.cos(t)+cz*Math.sin(t));rig.position.z=hz-(-cx*Math.sin(t)+cz*Math.cos(t))}else if(Math.abs(x)<.3)turned=false
  const k=s.handedness,A=!!g.buttons[4]?.pressed,B=!!g.buttons[5]?.pressed;if(A&&!was[k+'a'])nextMood();if(B&&!was[k+'b'])k==='left'?tidy():setG(!gravity);was[k+'a']=A;was[k+'b']=B}}
const vr=$('vr');let session;async function checkXR(){let y=false;try{y=!!navigator.xr&&await navigator.xr.isSessionSupported('immersive-vr')}catch{}vr.disabled=!y;vr.textContent=y?'Enter VR':'No headset'}
vr.onclick=async()=>{if(session)return session.end();try{sound(true);const s=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor','bounded-floor','hand-tracking']});session=s;HANDS[2].drop();const[x,z]=plan();cam.position.set(0,0,0);rig.position.set(x,0,z);rig.rotation.y=yaw;seat=null;s.addEventListener('end',()=>{session=null;vr.textContent='Enter VR';HANDS.forEach(h=>h.drop());const[a,b]=plan();rig.rotation.y=0;rig.position.set(a,0,b);cam.position.set(0,1.55,0);hideAim();resize()});await R.xr.setSession(s);try{const f=s.supportedFrameRates;if(f&&s.updateTargetFrameRate&&f.includes(72))s.updateTargetFrameRate(72)}catch{}vr.textContent='Leave VR'}catch(e){session=null;vr.textContent='VR could not start';console.warn(e)}}
// ------------------------------------------------------------------ mouse, touch and keys
const VIEWS=[['By the door',.05,-.42,0,-.07],['At the window',.12,-2.86,0,.02],['Flight desk',.75,-2.1,-1.35,-.16],['On the bed',-1.05,-2.2,-1.25,-.05,'bed'],['Back at the door',.25,-2.75,2.95,-.10]]
function view(i){const v=VIEWS[i];walk=null;goTo(v[1],v[2],v[5]?SEATS[0]:null);yaw=v[3];pitch=v[4]}
const sheet=(b,s)=>{const o=$(s).hidden;for(const[c,d]of[['bv','views'],['bl','lamps']]){$(d).hidden=true;$(c).setAttribute('aria-expanded',false)}$(s).hidden=!o;$(b).setAttribute('aria-expanded',o)};$('bv').onclick=()=>sheet('bv','views');$('bl').onclick=()=>sheet('bl','lamps')
VIEWS.forEach((v,i)=>{const b=document.createElement('button');b.textContent=v[0];b.onclick=()=>{view(i);sheet('bv','views')};$('views').append(b)});LIT.forEach((l,i)=>{if(l.fixed)return;const b=document.createElement('button');b.dataset.l=i;b.onclick=()=>toggle(i);$('lamps').append(b)});for(const[t,v]of[['All on',1],['All off',0]]){const b=document.createElement('button');b.textContent=t;b.onclick=()=>{for(const l of LIT)if(!l.fixed)l.on=v;labels();click(v)};$('lamps').append(b)}
function labels(){document.querySelectorAll('#lamps button[data-l]').forEach(b=>{const l=LIT[b.dataset.l];b.setAttribute('aria-pressed',!!l.on);b.textContent=l.n+(l.on?' on':' off')})}labels();$('grav').onclick=()=>setG(!gravity);$('tidy').onclick=()=>{tidy();hint('Everything is back where it started.')}
const keys={};addEventListener('keydown',e=>{if(e.target.tagName!=='BUTTON'||!['Space','Enter'].includes(e.code))keys[e.code]=1;if(e.repeat)return;if(e.code==='KeyL')hint(nextMood());if(e.code==='KeyM')sound();if(e.code==='KeyG')setG(!gravity);if(e.code==='KeyE')HANDS[2].drop()});addEventListener('keyup',e=>keys[e.code]=0);addEventListener('blur',()=>{for(const k in keys)keys[k]=0})
let drag=null;const hint=(t,ms=5200)=>{const h=$('hint');h.textContent=t;h.style.opacity=1;clearTimeout(hint.t);hint.t=setTimeout(()=>h.style.opacity=0,ms)}
canvas.addEventListener('pointerdown',e=>{if(drag)return;drag={x:e.clientX,y:e.clientY,m:0,id:e.pointerId};try{canvas.setPointerCapture(e.pointerId)}catch{}});canvas.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.m+=Math.abs(dx)+Math.abs(dy);drag.x=e.clientX;drag.y=e.clientY;const k=cam.fov/innerHeight*Math.PI/180*1.3;yaw+=dx*k;pitch=clamp(pitch+dy*k,-1.45,1.45)});canvas.addEventListener('pointercancel',()=>drag=null);canvas.addEventListener('pointerup',e=>{if(drag&&drag.id!==e.pointerId)return;if(drag&&drag.m<9&&!isXR()&&ready)tap(e.clientX,e.clientY);drag=null})
const nice=n=>'the '+n.replace(/_(top|low)?_?\d+$/,'').replace(/_(left|right|main|nav)$/,'').replace(/_/g,' ')
function tap(px,py){cam.updateMatrixWorld(true);const o=cam.getWorldPosition(V()),d=V(px/innerWidth*2-1,1-py/innerHeight*2,.5).unproject(cam).sub(o).normalize(),H=HANDS[2]
 if(H.it||H.cl){const it=H.it,h=point(o,d,3.6);if(it){H.drop(false);if(it.held===null&&h&&!(it.hung&&it.b.isFixed())){const e=it.hi.clone().sub(it.lo).multiplyScalar(.5);const r=Math.max(e.x,e.z);const n=V().copy(o).sub(h.p).setY(0).normalize();const pp=h.p.clone().addScaledVector(n,Math.min(r,.25)*.6);it.b.setTranslation({x:clamp(pp.x,-2,2),y:pp.y+.03-it.lo.y,z:clamp(pp.z,-3.6,-.15)},true);eul.set(0,yaw+H.spin,0);it.b.setRotation(tq.setFromEuler(eul),true);it.b.setLinvel(V(),true);it.b.setAngvel(V(),true)}}else H.drop();return}
 const h=point(o,d,6);if(!h)return;if(act(h))return;if((h.it&&h.it.n!=='chair'||h.cl&&h.cl.n!=='rug')&&h.d<3.4){H.grabD=clamp(h.d,.45,1);if(h.it){H.set(h.p,cam.getWorldQuaternion(tq));H.take(h.it);H.y0=1e9;eul.setFromQuaternion(h.it.o.quaternion,'YXZ');H.spin=eul.y-yaw}else{H.set(h.p,cam.getWorldQuaternion(tq));H.cloth(h.cl)}hint(`You are holding ${nice((h.it||h.cl).n)}. Look around to move it, tap to put it down.`);return}
 const s=seatAt(h.p),g=s?{x:s.at()[0],z:s.at()[1],s}:h.p.y<.14&&inside(h.p.x,h.p.z)?{x:h.p.x,z:h.p.z}:null;if(!g)return;const[a,b]=plan();walk={g,a,b,y:rig.position.y,t:0,l:Math.max(.5,Math.hypot(g.x-a,g.z-b))};mark.position.set(g.x,(s?s.h:.045)+.01,g.z);mark.visible=true}
function flatTick(dt){const f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0),s=(keys.KeyD?1:0)-(keys.KeyA?1:0),t=(keys.ArrowLeft?1:0)-(keys.ArrowRight?1:0);yaw+=t*1.6*dt;if(f||s){walk=null;mark.visible=false;const v=1.7*dt/Math.hypot(f,s);glide((-Math.sin(yaw)*f+Math.cos(yaw)*s)*v,(-Math.cos(yaw)*f-Math.sin(yaw)*s)*v)}if(walk){walk.t=Math.min(1,walk.t+dt*1.7/walk.l);const e=walk.t*walk.t*(3-2*walk.t),g=walk.g;rig.position.x=walk.a+(g.x-walk.a)*e;rig.position.z=walk.b+(g.z-walk.b)*e;rig.position.y=walk.y+((g.s?g.s.e-1.55:0)-walk.y)*e;if(walk.t>=1){seat=g.s||null;walk=null;mark.visible=false}}cam.rotation.set(pitch,yaw,0,'YXZ');rig.updateMatrixWorld(true)
 const H=HANDS[2];cam.getWorldQuaternion(tq);if(H.it||H.cl){const r=H.it?H.it.r:.1;tv.set(.05,-.12,-clamp(r*1.5+.38,.5,1.1)).applyMatrix4(cam.matrixWorld);H.dp=(H.dp||H._p.clone()).lerp(tv,1-Math.exp(-dt*12));if(H.it){H.rel.copy(new T.Matrix4().makeTranslation(-H.it.c.x,-H.it.c.y,-H.it.c.z));eul.set(0,yaw+H.spin,0);tq2.setFromEuler(eul);H.set(H.dp.clone(),tq2.clone(),dt)}else H.set(H.dp.clone(),tq.clone(),dt)}else H.dp=null}
function resize(){if(isXR())return;R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.fov=cam.aspect<1?84:cam.aspect<1.5?72:66;cam.updateProjectionMatrix()}addEventListener('resize',resize)
// ------------------------------------------------------------------ sound: a ship at rest
let AC,mas,on=false;function sound(w=!on){if(!AC){AC=new(window.AudioContext||window.webkitAudioContext);mas=AC.createGain();mas.gain.value=0;mas.connect(AC.destination);const L=AC.sampleRate*8,X=12000,b=AC.createBuffer(2,L,AC.sampleRate);for(let c=0;c<2;c++){const d=b.getChannelData(c);let l=0;for(let i=0;i<L;i++){l=l*.985+(Math.random()*2-1)*.015;d[i]=l*5}for(let i=0;i<X;i++)d[i]=d[i]*i/X+d[L-X+i]*(1-i/X)}const pl=(f,g,q=.7)=>{const s=AC.createBufferSource();s.buffer=b;s.loop=true;s.loopEnd=(L-X)/AC.sampleRate;const B=AC.createBiquadFilter();B.type='lowpass';B.frequency.value=f;B.Q.value=q;const G=AC.createGain();G.gain.value=g;s.connect(B).connect(G).connect(mas);s.start();return G};pl(110,.75);pl(900,.05)
  for(const[f,g,r]of[[48,.09,.07],[72.3,.045,.11],[96.4,.02,.05]]){const o=AC.createOscillator(),G=AC.createGain(),l=AC.createOscillator(),lg=AC.createGain();o.frequency.value=f;G.gain.value=g;l.frequency.value=r;lg.gain.value=g*.45;l.connect(lg).connect(G.gain);o.connect(G).connect(mas);o.start();l.start()}}on=w;AC.resume();mas.gain.setTargetAtTime(on?.8:0,AC.currentTime,.5);$('snd').setAttribute('aria-pressed',on)}
function blip(f,t,g,type='sine',e=.45){if(!AC||!on)return;const o=AC.createOscillator(),G=AC.createGain(),n=AC.currentTime;o.type=type;o.frequency.setValueAtTime(f,n);o.frequency.exponentialRampToValueAtTime(f*e,n+t);G.gain.setValueAtTime(g,n);G.gain.exponentialRampToValueAtTime(1e-4,n+t);o.connect(G).connect(mas);o.start();o.stop(n+t+.02)}
const click=v=>blip(v?1700:1200,.035,.14),low=f=>blip(f,.9,.30,'sine',f>100?1.7:.5),whoosh=()=>{blip(210,.8,.16,'triangle',.5);blip(1500,.10,.05)};let lastT=0;function thud(it,k){const n=performance.now();if(n-lastT<45)return;lastT=n;it.soft?blip(120,.10,.35*k):(blip(170,.10,.35*k),blip(900+it.vol**-.18*120,.12,.06*k,'triangle',.9))}$('snd').onclick=()=>sound()
// ------------------------------------------------------------------ every frame
let last=0,acc=0,slow=0;const SWV=[0,1,2,3,4].map(()=>V());let nextPing=9
function frame(ms){const t=ms/1000,rawDt=t-last,dt=clamp(rawDt,.004,.045);last=t;if(!ready){return}frameN++;U.time.value=t%3600;isXR()?xrTick(dt):flatTick(dt);HANDS[2].i=2;for(const h of HANDS)h.drive(dt)
 world.timestep=dt;world.step();for(const it of items){const b=it.b;if(it===door){const g=dOpen*.94;dX+=clamp(g-dX,-1.1*dt,1.1*dt);if(Math.abs(dX-it.o.position.x)>1e-5){b.setNextKinematicTranslation({x:dX,y:0,z:0});it.o.position.x=dX}continue}
  if(it.hung&&b.isFixed()){if((it.k==='hang'||it.k==='picture')&&it.n[0]==='a'){for(const h of HANDS){tv.copy(it.c).applyQuaternion(it.o.quaternion).add(it.o.position);if(h._p.distanceTo(tv)<it.r*.85){tv2.copy(h._p).sub(tv);it.spin+=(tv2.z*h.v.x-tv2.x*h.v.z)*dt*60}}if(Math.abs(it.spin)>.002){it.spin=clamp(it.spin,-14,14)*Math.exp(-dt*.35);it.sa=(it.sa||0)+it.spin*dt;it.o.quaternion.setFromAxisAngle(tv2.set(0,1,0),it.sa).multiply(it.hq);tv.copy(it.c).applyQuaternion(it.hq);it.o.position.copy(it.hp).add(tv);tv.copy(it.c).applyQuaternion(it.o.quaternion);it.o.position.sub(tv);b.setRotation(it.o.quaternion,false);b.setTranslation(it.o.position,false)}}continue}
  if(b.isSleeping()&&!it.held)continue;const p=b.translation(),r=b.rotation();if(p.y<-.4||p.y>2.6||Math.abs(p.x)>2.5||p.z<-4.2||p.z>1.1||!isFinite(p.x)){if(!it.held)home(it);continue}it.o.position.set(p.x,p.y,p.z);it.o.quaternion.set(r.x,r.y,r.z,r.w);const v=b.linvel();const dv=Math.hypot(v.x-it.lv.x,v.y-it.lv.y,v.z-it.lv.z);if(!it.held&&dv>.9&&dv<20)thud(it,Math.min(1,dv/4));it.acc=it.held?dv:0;tv.set(v.x-it.lv.x,v.y-it.lv.y,v.z-it.lv.z);if(it.n==='vine'||it.n==='bonsai')for(let k=0;k<5;k++)if((k===4)===(it.n==='bonsai'))SWV[k].addScaledVector(tv,-.35);it.lv.set(v.x,v.y,v.z);it.o.updateMatrixWorld(true);shade(it)}
 for(const c of cloths)c.step(dt)
 man.lamps.forEach((l,i)=>{const p=U.Lp.value[i].copy(l.at).applyQuaternion(l.it.o.quaternion).add(l.it.o.position);halos.a.setXYZ(HA+i,p.x,p.y,p.z)});halos.a.needsUpdate=true;lights(false,dt,t)
 for(let i=0;i<2;i++){const h=HANDS[i],on=isXR()&&CT[i].userData.src&&!h.it;U.H.value[i].set(on?h._p.x:0,on?h._p.y:-9,on?h._p.z:0,.115)}
 for(let k=0;k<5;k++){const v=SWV[k],s=U.sw.value[k],it=k===4?item.bonsai:item.vine;if(isXR())for(let i=0;i<2;i++){const h=HANDS[i];if(h.it===it)continue;tv.copy(k===4?it.c:tv2.set((k-1.5)*.05,-.25,0)).applyQuaternion(it.o.quaternion).add(it.o.position);const near=k===4?tv.distanceTo(h._p)<.24:Math.hypot(tv.x-h._p.x,tv.z-h._p.z)<.17&&Math.abs(tv.y-h._p.y)<.5;if(near)v.addScaledVector(h.v,dt*7)}v.addScaledVector(s,-46*dt).multiplyScalar(Math.exp(-dt*1.9));if(v.length()>2.5)v.setLength(2.5);s.addScaledVector(v,dt);if(s.length()>.3)s.setLength(.3)}
 sky.rotation.y=Math.sin(t*.011)*.10;sky.rotation.x=Math.sin(t*.008)*.018;for(const m of rocks){const u=m.userData;u.x-=u.v*dt;const w=1.5*u.d;if(u.x<-w)u.x+=2*w;m.position.set(u.x,1.3+u.y,-4-u.d);m.rotateOnAxis(u.a,u.w*dt)}
 if(on&&t>nextPing){nextPing=t+11+Math.random()*22;const f=[523,659,784,880][Math.random()*4|0];blip(f,.5,.025,'sine',.99);setTimeout(()=>blip(f*1.5,.6,.018,'sine',.99),170)}
 if(tidyT>0&&--tidyT>=0)for(const it of items)if(it!==door&&!it.hung&&!it.held){it.b.setTranslation(it.hp,false);it.b.setRotation(it.hq,false);it.b.setLinvel(V(),false);it.b.setAngvel(V(),false);it.b.sleep();it.lv.set(0,0,0)}
 if(isXR()&&liteMat){slow=rawDt>1/62?slow+1:Math.max(0,slow-.5);if(slow>150){roomMesh.material=liteMat;liteMat=null}}
 R.render(S,cam)}
R.setAnimationLoop(frame)
build().then(async()=>{await checkXR();bar(1);requestAnimationFrame(()=>{$('load').style.opacity=0;setTimeout(()=>$('load').remove(),900)});hint(matchMedia('(pointer:coarse)').matches?'Drag to look. Tap the floor to walk, tap a thing to pick it up.':'Drag to look, W A S D to walk. Click a thing to pick it up, click a light to switch it.',8000)}).catch(e=>{$('msg').textContent='The cabin could not load: '+e.message;console.error(e)})
window.cabin={NM,byH,S,R,cam,rig,items,item,cloths,HANDS,LIT,U,view,tap,tidy,setG,man,get world(){return world},get ready(){return ready},look(y,p){yaw=y;pitch=p},goTo,nextMood,door(){dOpen^=1},CT}
