# Paints the view at every destination on the star chart. az -115..115, el -62..62, 3072 x 1656.
import numpy as np, cv2, math
from PIL import Image
src=open('/home/claude/cabin/src/tex.py').read(); exec(src[src.index('def noise('):src.index('LAYERS=[]')].replace('N=512',''),globals())
T='/home/claude/cabin/tex/'; W,H=3072,1656; w,h=W//2,H//2; pi=math.pi
def grid(w,h): y,x=np.mgrid[0:h,0:w].astype(np.float32); return (x/w-.5)*230,(.5-y/h)*124
u,v=grid(w,h); UF,VF=grid(W,H); A_,E_=np.radians(UF),np.radians(VF); DIR=np.stack([np.sin(A_)*np.cos(E_),np.sin(E_),-np.cos(A_)*np.cos(E_)],-1)
nz=lambda f,s,o=7,g=.52,ar=2:fbm(w,h,f,s,o,ar,g)
yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
def warp(f,s,k,o=7,g=.55): a,b=(nz(3,s+900)-.5)*2,(nz(3,s+950)-.5)*2; return cv2.remap(nz(f,s,o,g),xx+a*k*w/20,yy+b*k*w/20,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def band(cx,cy,ang,L,Wd): c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); p=(u-cx)*c+(v-cy)*s; q=-(u-cx)*s+(v-cy)*c; return np.exp(-(p/L)**2-(q/Wd)**2)
up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
col=lambda k,c:k[...,None]*np.array(c,np.float32)
def frame(az,el): a,e=math.radians(az),math.radians(el); c=np.array([math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e)]); r=np.cross(c,[0,1,0]); r/=np.linalg.norm(r); return c,r,np.cross(r,c)
def local(az,el,rad): c,r,t=frame(az,el); s=math.sin(math.radians(rad)); front=(DIR@c)>0; X,Y=(DIR@r)/s,(DIR@t)/s; return np.where(front,X,99.).astype(np.float32),np.where(front,Y,99.).astype(np.float32)
def stars(img,seed,n=1.,warm=.2,dens=None):
    r=np.random.default_rng(seed)
    for k,a,s in((14000,.45,.55),(3600,1.2,.75),(700,2.6,1.05),(90,7,1.5)):
        k=int(k*n); x,y=r.integers(0,W,k),r.integers(0,H,k)
        if dens is not None: keep=r.random(k)<dens[y,x]; x,y=x[keep],y[keep]
        st=np.zeros((H,W,3),np.float32); t=r.random(len(x))[:,None]; c=np.where(t<warm,np.array([1,.74,.5]),np.where(t<.75,np.array([.9,.94,1.]),np.array([.65,.78,1.]))); np.add.at(st,(y,x),(c*(r.random(len(x))**2*a*(2*pi*s*s))[:,None]).astype(np.float32)); img+=cv2.GaussianBlur(st,(0,0),s)
    return img
def sample(tex,X,Y): hh,ww=tex.shape[:2]; return cv2.remap(tex,(X%1*ww).astype(np.float32),(np.clip(Y,0,1)*(hh-1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def planet(img,az,el,rad,tex,sun,atm=(.3,.5,1.),glow=.5,roll=0.,spin=0.,amb=.012,term=.10):   # tex(lon 0..1, lat 0..1) -> rgb image
    X,Y=local(az,el,rad); c,s=math.cos(roll),math.sin(roll); R2=X*X+Y*Y; px=rad/230*W/57.3*57.3; edge=np.clip((1-np.sqrt(R2))*px+.5,0,1); Z=np.sqrt(np.clip(1-R2,0,1)); sun=np.array(sun,float); sun/=np.linalg.norm(sun)
    L=X*sun[0]+Y*sun[1]+Z*sun[2]; x2,y2=X*c+Y*s,-X*s+Y*c; lon=np.arctan2(x2,Z)/(2*pi)+.5+spin; lat=.5-np.arcsin(np.clip(y2,-1,1))/pi; t=sample(tex,lon,lat); d=ss(-term,term*2.2,L)*np.clip(L*.85+.15,0,1); body=t*(d+amb)[...,None]; rim=(1-Z)**2.6*np.clip(L+.35,0,1); body+=col(rim*1.1,atm)
    out=img*(1-edge)[...,None]+body*edge[...,None]; hz=np.clip(np.sqrt(R2)-1,0,9); side=np.clip((X*sun[0]+Y*sun[1])/np.maximum(np.sqrt(R2),1e-3)*.6+.5,0,1); return out+col(np.exp(-hz*22)*(1-edge)*side*glow,atm)
fade=lambda X,Y,rad:1-ss(.55,.95,np.hypot(X,Y)*math.sin(math.radians(rad)))
def save(n,img,ex=1.1):
    o=1-np.exp(-np.clip(img,0,None)*ex); o=o**(1/2.2)+(np.random.default_rng(1).random((H,W,1))-.5)/255*1.6; im=Image.fromarray((np.clip(o,0,1)*255).astype('u1')); im.save(f'{T}sky_{n}.webp',quality=88,method=5); im.resize((960,518)).save(f'/home/claude/t/sky_{n}.png'); print(n,img.mean((0,1)).round(3),flush=True)
blank=lambda c=(.002,.003,.008):np.ones((H,W,3),np.float32)*np.array(c,np.float32)
TW,TH=2048,1024; f2=lambda f,s,o=6,ar=2,g=.5:fbm(TW,TH,f,s,o,ar,g); ty=np.linspace(0,1,TH)[:,None]
# 1 ringed giant
img=blank()+up(col(ss(.5,.85,warp(3,11,2)),(.02,.03,.09))); img=stars(img,1,1.1)
wob=(f2(6,21,5,3)-.5)*.05+(f2(24,22,4,3)-.5)*.014; lat=ty+wob; b=.5+.5*np.sin(lat*58+2*np.sin(lat*23)); b2=.5+.5*np.sin(lat*141+3*np.sin(lat*31)); tx=col(.55+.45*b,(.62,.70,.86))*.75+col(b2*.22,(.9,.62,.42)); tx*=(.82+.36*f2(12,24,5,4))[...,None]
AZ,EL,RD=2,-4,7.5; X,Y=local(AZ,EL,RD); ca,sa=math.cos(-.34),math.sin(-.34); xr,yr=X*ca+Y*sa,-X*sa+Y*ca; tilt=.24; q=np.sqrt(xr**2+(yr/tilt)**2); prof=np.interp(q,np.linspace(1.25,2.35,240),np.clip(.55+.45*np.sin(np.linspace(0,70,240)+2*np.sin(np.linspace(0,13,240))),0,1)*np.where(np.abs(np.linspace(1.25,2.35,240)-1.93)<.035,.05,1)*ss(1.25,1.33,np.linspace(1.25,2.35,240))*(1-ss(2.2,2.35,np.linspace(1.25,2.35,240))),0,0); sh=1-.93*((xr*.80-yr*.2)>-.0)*(np.abs(yr+.10*xr)<.62*1)*(xr>.2)*0
ring=col(prof*.85,(.86,.80,.72)); front=yr<0; img=img*(1-(prof*.7*(~front))[...,None])+ring*(~front)[...,None]; img=planet(img,AZ,EL,RD,tx.astype(np.float32),(-.75,.35,.55),(.40,.60,1.),.35,-.34); R2=X*X+Y*Y; shadow=np.where(R2<1.,1.,1.); img=img*(1-(prof*.80*front)[...,None])+ring*front[...,None]
X2,_=0,0; rk=np.clip(.35+.9*f2(20,31),0,1); img=planet(img,-11,0,1.2,col(rk,(.75,.70,.66)).astype(np.float32),(-.75,.35,.55),(.2,.2,.25),.05); save(1,img)
# 2 twin suns
img=blank((.006,.003,.004))+up(col(ss(.45,.85,warp(3,41,2.5))*band(0,0,12,90,26),(.16,.045,.02))+col(ss(.55,.85,warp(6,43,2)),(.05,.015,.02))); img=stars(img,2,.9,.5)
for az,el,rd,c,k in((-5,-5,2.7,(1.,.52,.20),9),(8,-1,1.15,(.62,.78,1.),12)):
    X,Y=local(az,el,rd); r=np.hypot(X,Y); gr=.8+.5*up(nz(60,int(44+az),4)); disc=np.clip((1-r)*40,0,1); img+=col(disc*k*gr*(.45+.55*np.sqrt(np.clip(1-r*r,0,1))),c)+col(np.exp(-np.clip(r-1,0,99)*2.4)*.9+np.exp(-np.clip(r-1,0,99)*.42)*.18+.035/(1+.03*r*r),c)*((r<90)*fade(X,Y,rd))[...,None]
# a thread of gas pulled from one to the other
t=np.linspace(0,1,260); px,py=-5+13*t,-5+4*t+2.0*np.sin(t*pi); gas=np.zeros((h,w),np.float32); [cv2.circle(gas,(int((a/230+.5)*w),int((.5-b/124)*h)),max(1,int(8*(1-.8*q))),.6,-1) for a,b,q in zip(px,py,t)]; gas=cv2.GaussianBlur(gas,(0,0),4)*(.4+1.2*nz(20,47,5)); img+=up(col(gas*.9,(1.,.42,.16)))
save(2,img,1.)
# 3 the green veil: pillars of gas
B=warp(4,61,3); C=warp(9,63,2); D=warp(3,65,3.5); m=band(4,0,-12,60,30); img=up(col(ss(.35,.8,D)*m,(.02,.20,.20))+col(ss(.42,.78,B)*m,(.05,.42,.34))+col(ss(.55,.8,C)*m**2,(.55,.62,.22))+col(ss(.5,.85,B*.5+C*.5)*band(30,18,20,30,16),(.10,.25,.60))+col(ss(.3,.9,D),(.004,.016,.03)))
pv=.55*warp(3,67,1.2,7,.5)+.45*nz(3,69,7,.55,7)+.10*(nz(20,70,5)-.5); thr=.47+.0042*(v+6)+.0016*np.abs(u-4); pil=ss(0,.055,pv-thr)*ss(-62,-30,-v-20+0*u) ; pil=pil*ss(.0,.5,band(6,-30,0,62,46)); rim=ss(-.028,0,pv-thr)*(1-ss(0,.03,pv-thr)); pu=up(pil); img=img*(1-.90*pu)[...,None]+up(col(rim*band(6,-10,0,50,30)*.55,(.50,.62,.30)))+up(col(pil*ss(.40,.8,C)*.07,(.55,.34,.16)))
img=stars(img,3,1.,.25,1-.9*np.clip(pu,0,1)); save(3,img,1.25)
# 4 globular cluster
img=blank()+up(col(ss(.5,.9,warp(3,81,2)),(.02,.014,.05))); img=stars(img,4,.7,.4); r=np.random.default_rng(14); c,rt,tp=frame(2,-4)
for k,a,s in((42000,.55,.55),(12000,1.3,.72),(2600,3.6,1.05),(260,10,1.7)):
    rr=np.radians(1.2)*(r.random(k)**-.62-1)*1.5; th=r.random(k)*2*pi; ok=rr<1.1; rr,th=rr[ok],th[ok]; d=c*np.cos(rr)[:,None]+(rt*np.cos(th)[:,None]+tp*np.sin(th)[:,None])*np.sin(rr)[:,None]; az=np.degrees(np.arctan2(d[:,0],-d[:,2])); el=np.degrees(np.arcsin(d[:,1])); x=((az/230+.5)*W).astype(int); y=((.5-el/124)*H).astype(int); ok=(x>=0)&(x<W)&(y>=0)&(y<H); n=ok.sum(); t=r.random(n)[:,None]; cl=np.where(t<.55,np.array([1,.80,.52]),np.where(t<.72,np.array([1,.52,.30]),np.array([.78,.88,1.]))); st=np.zeros((H,W,3),np.float32); np.add.at(st,(y[ok],x[ok]),(cl*(r.random(n)**2*a*2*pi*s*s)[:,None]).astype(np.float32)); img+=cv2.GaussianBlur(st,(0,0),s)
X,Y=local(2,-4,10); R_=np.hypot(X,Y); img+=col(np.exp(-R_*2.6)*.55+np.exp(-R_*.8)*.06*(1-ss(2,5,R_)),(1.,.78,.5)); save(4,img,1.)
# 5 a spiral galaxy
img=blank(); img=stars(img,5,.9,.3); X,Y=local(1,-4,13.5); a=-.5; xr,yr=X*math.cos(a)+Y*math.sin(a),(-X*math.sin(a)+Y*math.cos(a))/.50; r=np.hypot(xr,yr); th=np.arctan2(yr,xr); n1=up(nz(18,91,6)); n2=up(nz(50,92,5)); arm=np.zeros_like(r)
for k in(0,pi): ph=th-k-np.log(np.maximum(r,.02)+.02)*2.9+ (n1-.5)*1.3; arm=np.maximum(arm,(.5+.5*np.cos(ph))**4)
fall=np.exp(-r*2.5)*(r<3)*(1-ss(1.15,1.8,np.hypot(X,Y))); dustl=ss(.45,.62,n1)*(.5+.5*np.cos(th*2-np.log(np.maximum(r,.02)+.02)*5.8+.9))**3
img+=col(fall*(.20+arm*2.0*(.45+1.1*n2)),(.48,.60,1.))+col(np.exp(-r*8)*3.0,(1.,.80,.52))+col(np.exp(-r*3.2)*.35,(1.,.72,.55)); img*=(1-.72*dustl*np.exp(-r*1.0)*(r>.10))[...,None]; img+=col(ss(.60,.72,n2)*arm*fall*3.,(1.,.30,.50)); img=stars(img,55,1.3,.1,np.clip(arm*fall*2.5,0,1)); save(5,img,1.25)
# 6 black hole
img=blank((.002,.002,.004)); img=stars(img,6,1.,.35); X,Y=local(2,-4,4.6); a=.22; xr,yr=X*math.cos(a)+Y*math.sin(a),-X*math.sin(a)+Y*math.cos(a); r=np.hypot(xr,yr); th=np.arctan2(yr,xr); hot=lambda q,f:col(q*f,(1.,.55,.22))+col(q**2*f*.9,(.9,.75,.55))
dk=np.sqrt(xr**2+(yr/.13)**2); sw=.55+.9*up(nz(40,101,5)); streak=lambda q:np.interp(q,np.linspace(1,4,500),.45+.55*np.abs(np.sin(np.linspace(0,60,500)+3*np.sin(np.linspace(0,17,500)))))
dop=np.clip(1-.55*np.sin(0)*0-.50*np.clip(xr/2.5,-1,1),.25,1.7); disk=(1-ss(2.6,5.2,dk))*ss(1.45,1.75,dk)*np.exp(-np.clip(dk-1.7,0,9)*1.15)*streak(dk); halo=np.exp(-((r-1.42)/.16)**2)*(.55+.45*np.clip(yr/1.4,-.4,1))+np.exp(-((r-1.08)/.022)**2)*.9; lens=np.exp(-np.clip(r-1.5,0,9)*1.4)*(r>1.5)*.16
img+=hot((halo+lens)*dop*(.75+.4*sw),1.9); img*=ss(1.0,1.05,r)[...,None]; fr=disk*dop*((yr<.05)|(r>1.02)); img=img*(1-np.clip(disk*1.2*(yr<.13*1.3),0,.9))[...,None]+hot(fr*(.7+.5*sw),2.6); save(6,img,1.)
# 7 an ice world at dawn with two moons
img=blank()+up(col(ss(.5,.9,warp(3,111,2.5)),(.01,.035,.07))); img=stars(img,7,1.,.1); a1=f2(4,121,8,2,.56); a2=f2(14,123,7,2); cr=1-np.abs(f2(9,125,7,2,.55)-.5)*9; cr=np.clip(cr,0,1)**2; ice=col(.55+.6*(a1-.35),(.74,.88,1.))*.9; ice=ice*(1-col(cr*.5,(1,.7,.45)))+0; sea=ss(.55,.60,a1); ice=ice*(1-.72*sea[...,None])+col(sea*.10,(.1,.35,.6)); cld=ss(.52,.74,f2(6,127,7,2,.55)); ice=ice*(1-.8*cld[...,None])+col(cld*.85,(.95,.98,1.)); pole=ss(.30,.18,np.abs(0*ty+ty)+(a2-.5)*.1)+ss(.72,.84,ty+(a2-.5)*.1); ice=ice*(1-pole[...,None])+col(pole*.95,(.94,.98,1.))
img=planet(img,4,-36,31,ice.astype(np.float32),(.72,.62,.20),(.35,.68,1.),.75,.2,.1,.006,.08); img=planet(img,-10,0,1.5,col(np.clip(.3+.9*f2(16,131),0,1),(.80,.78,.76)).astype(np.float32),(.72,.62,.20),(.2,.2,.25),.04); img=planet(img,12,-1,.75,col(np.clip(.3+.9*f2(16,133),0,1),(.86,.66,.48)).astype(np.float32),(.72,.62,.20),(.2,.2,.25),.04); save(7,img,1.25)
# 8 the quiet: far between galaxies
img=blank((.001,.0013,.003)); img=stars(img,8,.16,.3); r=np.random.default_rng(88)
for i in range(70):
    az,el=r.uniform(-95,95),r.uniform(-45,45); rd=.18+r.random()**4*2.3; c_,rt,tp=frame(az,el); x0,y0=int((az/230+.5)*W),int((.5-el/124)*H); R_=int(rd/230*W*5); ys,xs=slice(max(0,y0-R_),min(H,y0+R_)),slice(max(0,x0-R_),min(W,x0+R_)); dx=(UF[ys,xs]-az)*math.cos(math.radians(el))/rd; dy=(VF[ys,xs]-el)/rd; a=r.uniform(0,pi); e=r.uniform(.18,.95); q=np.hypot(dx*math.cos(a)+dy*math.sin(a),(-dx*math.sin(a)+dy*math.cos(a))/e); cl=[(1,.78,.55),(.70,.80,1.),(1,.86,.72)][i%3]; img[ys,xs]+=col(np.exp(-q*2.2)*r.uniform(.05,.30)+np.exp(-q*9)*r.uniform(.2,.9),cl)
save(8,img,1.2)
