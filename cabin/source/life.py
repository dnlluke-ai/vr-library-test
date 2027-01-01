# The sixteen creatures: modelled here as solids, painted corner by corner, then photographed in Blender and packed for the hologram.
# python3 life.py [names...]   PREVIEW=1 for a quick look
import numpy as np, sys, os, math
from math import sin,cos,pi
from skimage.measure import marching_cubes
v3=lambda *a:np.array(a,float); hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
mixc=lambda a,b,t:np.asarray(a)*(1-np.asarray(t)[...,None])+np.asarray(b)*np.asarray(t)[...,None]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a+1e-9),0,1))
_g=np.random.default_rng(4).random((32,32,32)).astype(np.float32)
def noise(P,f=1,o=0):
    q=P*f+o+100; i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1): r=r+_g[(i[...,0]+dx)%32,(i[...,1]+dy)%32,(i[...,2]+dz)%32]*np.abs(1-dx-t[...,0])*np.abs(1-dy-t[...,1])*np.abs(1-dz-t[...,2])
    return r
fbm=lambda P,f=1,o=0:noise(P,f,o)*.55+noise(P,f*2.1,o+7)*.3+noise(P,f*4.3,o+13)*.15
def rot(ax,a): c,s=cos(a),sin(a); return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
def spline(pts,n):
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); t=np.linspace(0,len(P)-3-1e-6,n); i=t.astype(int); f=(t-i)[:,None]; a,b,c,d=P[i],P[i+1],P[i+2],P[i+3]
    return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
class Body:   # smooth-joined solids with their own colours
    def __init__(s): s.p=[]
    def add(s,d,col,k=.06,glow=0,mir=False,cut=False): s.p.append((d,col if callable(col) else (lambda P,c=hexc(col):np.broadcast_to(c,P.shape)),k,glow,mir,cut)); return s
    def ell(s,c,r,col,k=.06,R=None,**kw):
        c=np.array(c,np.float32); r=np.array(r,np.float32)
        def d(P):
            q=(P-c)@R.astype(np.float32) if R is not None else P-c; a=np.sqrt(((q/r)**2).sum(-1)); b=np.sqrt(((q/r**2)**2).sum(-1)); return a*(a-1)/(b+1e-6)
        return s.add(d,col,k,**kw)
    def tube(s,pts,rad,col,k=.04,**kw):
        A=np.array(pts,np.float32); r=np.interp(np.linspace(0,1,len(A)),np.linspace(0,1,len(rad)),rad)
        def d(P):
            m=None
            for a,b,ra,rb in zip(A[:-1],A[1:],r[:-1],r[1:]):
                e=b-a; t=np.clip(((P-a)@e)/(e@e),0,1); q=np.sqrt(((P-a-t[...,None]*e)**2).sum(-1))-(ra+(rb-ra)*t); m=q if m is None else np.minimum(m,q)
            return m
        return s.add(d,col,k,**kw)
    def field(s,P,disp=None):
        D=None
        for d,c,k,g,mir,cut in s.p:
            Q=P*np.array([1,1,1]) if not mir else np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); e=d(Q.astype(np.float32))
            if D is None: D=e; continue
            if cut: h=np.clip(.5-.5*(D+e)/k,0,1); D=D*(1-h)-e*h+k*h*(1-h)
            else: h=np.clip(.5+.5*(D-e)/k,0,1); D=D*(1-h)+e*h-k*h*(1-h)
        return D+disp(P) if disp else D
    def mesh(s,lo,hi,h,disp=None,paint=None,rough=.45):
        ax=[np.arange(a,b,h,dtype=np.float32) for a,b in zip(lo,hi)]; out=np.empty([len(a) for a in ax],np.float32)
        for i in range(0,len(ax[0]),24): X=np.stack(np.meshgrid(ax[0][i:i+24],ax[1],ax[2],indexing='ij'),-1); out[i:i+24]=s.field(X,disp)
        V,F,_,_=marching_cubes(out,0,spacing=(h,)*3); V=V+np.array(lo); w=0;C=0;G=0
        for d,c,k,g,mir,cut in s.p:
            Q=V if not mir else np.stack([np.abs(V[:,0]),V[:,1],V[:,2]],-1); e=d(Q.astype(np.float32)); a=np.exp(-np.maximum(-e if cut else e,0)/.014)+1e-9; w=w+a; C=C+a[:,None]*c(V); G=G+a*g
        C=C/w[:,None]; G=G/w
        if paint: C,G=paint(V,C,G)
        t=V[F]; vol=(np.cross(t[:,0],t[:,1])*t[:,2]).sum(); F=F if vol>0 else F[:,::-1]
        return dict(V=V,F=F,C=np.clip(C,0,4),G=G,r=rough)
def sweep(pts,rad,col,glow=0,n=10,m=None,rough=.45,flat=1,seg=None):   # a tapering tube through points; flat squashes it sideways
    P=spline(pts,seg or max(6,len(pts)*6)); k=len(P); r=np.interp(np.linspace(0,1,k),np.linspace(0,1,len(rad)),rad); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; u=np.cross(T[0],(0,1,0) if abs(T[0][1])<.9 else (1,0,0)); V=[]
    for i in range(k):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(T[i],u); a=np.arange(n)/n*2*pi; V.append(P[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w*flat))
    V=np.vstack(V+[P[:1],P[-1:]]); F=[]
    for i in range(k-1):
        for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    for j in range(n): F+=[(k*n,(j+1)%n,j),(k*n+1,(k-1)*n+j,(k-1)*n+(j+1)%n)]
    t=np.r_[np.repeat(np.linspace(0,1,k),n),0,1]; C=col(t,V) if callable(col) else np.broadcast_to(hexc(col),V.shape).copy(); G=np.broadcast_to(glow(t),len(V)).copy() if callable(glow) else np.full(len(V),float(glow)); return dict(V=V,F=np.array(F),C=C,G=G,r=rough)
def ball(c,r,col,glow=0,n=14,rough=.06): 
    c=np.array(c,float); r=np.broadcast_to(r,3); V=[];F=[]
    for i in range(n+1):
        for j in range(n): a,b=i/n*pi,j/n*2*pi; V.append((sin(a)*cos(b),cos(a),sin(a)*sin(b)))
    for i in range(n):
        for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    V=np.array(V); return dict(V=V*r+c,F=np.array(F),C=np.broadcast_to(hexc(col),V.shape).copy(),G=np.full(len(V),float(glow)),r=rough)
def sheet(f,nu,nv,col,glow=None,rough=.5,al=0):   # a thin skin: f(u,v)->point
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); V=f(u.ravel(),v.ravel()); F=[]
    for i in range(nu-1):
        for j in range(nv-1): a=i*nv+j; F+=[(a,a+1,a+nv+1),(a,a+nv+1,a+nv)]
    return dict(V=V,F=np.array(F),C=col(u.ravel(),v.ravel()),G=glow(u.ravel(),v.ravel()) if glow else np.zeros(len(V)),r=rough,sheet=1)
def crystal(b,d,r,h,col,glow=0,n=5,seed=0,rough=.12):
    rs=np.random.default_rng(seed); d=np.array(d,float); d/=np.linalg.norm(d); u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(d,u); V=[];b=np.array(b,float)
    for y,k in((0,.55),(.25,1),(.72,.8)):
        for j in range(n): a=j/n*2*pi+.3*rs.random(); V.append(b+d*y*h+(u*cos(a)+w*sin(a))*r*k*(.85+.3*rs.random()))
    V+=[b,b+d*h]; F=[]
    for i in range(2):
        for j in range(n): a,c=i*n+j,i*n+(j+1)%n; F+=[(a,c,c+n),(a,c+n,a+n)]
    for j in range(n): F+=[(3*n,(j+1)%n,j),(3*n+1,2*n+j,2*n+(j+1)%n)]
    V=np.array(V); F=np.array(F); V=V[F].reshape(-1,3); c=np.broadcast_to(hexc(col),V.shape)*np.repeat(.75+.5*rs.random(len(F)),3)[:,None]; return dict(V=V,F=np.arange(len(V)).reshape(-1,3),C=c,G=np.full(len(V),float(glow)),r=rough,flat=1)
def mir(m): q=dict(m); q['V']=m['V']*np.array([-1,1,1]); q['F']=m['F'][:,::-1]; return q
both=lambda m:[m,mir(m)]
def eye(c,r,col='#120c10',ring=None):
    o=[ball(c,r,col)]
    if ring: d=np.array(c,float); o.append(ball(c-v3(0,0,r*.25),r*1.16,ring,0,14,.4))
    return o
# ------------------------------------------------------------------ the creatures
def slagback():
    rs=np.random.default_rng(3); c=[]; 
    while len(c)<46:
        p=rs.normal(size=3); p/=np.linalg.norm(p)
        if p[1]>-.15 and all(np.linalg.norm(p-q)>.34 for q in c): c.append(p)
        elif rs.random()<.002: break
    c=np.array(c); SH=v3(.78,.60,.92); O=v3(0,.02,-.05)
    def cell(P): q=(P-O)/SH; q=q/(np.linalg.norm(q,axis=-1,keepdims=True)+1e-9); q=q+.05*(noise(P,5)[...,None]-.5); d=np.sort(np.stack([((q-a)**2).sum(-1)**.5 for a in c],-1),-1); return d[...,1]-d[...,0]
    b=Body().ell(O,SH,'#2b2523',k=.02)
    def disp(P): e=cell(P); return np.where(P[...,1]>-.06,.075*(1-ss(0,.10,e))-.05*ss(.1,.5,e),0)+.022*(fbm(P,6)-.5)
    def paint(V,C,G): e=cell(V); k=(1-ss(.015,.11,e))*(V[:,1]>-.10); C=mixc(C*(.7+.9*fbm(V,9))[:,None],hexc('#ff6a14'),k); h=ss(.2,.55,V[:,1])*.0; return C,k*2.6
    M=[b.mesh((-.95,-.72,-1.1),(.95,.78,1.0),.018,disp,paint,.75)]
    a=Body().ell((0,-.20,-.02),(.68,.24,.82),'#4a322a',k=.05).tube([(0,-.18,.70),(0,-.10,.98),(0,.02,1.16)],(.24,.17,.13),'#5a3d31',k=.1).ell((0,.07,1.24),(.185,.155,.22),'#6a4838',k=.07).ell((0,-.01,1.44),(.085,.075,.13),'#3a2a26',k=.05)
    a.ell((.11,.15,1.24),(.085,.045,.11),'#2e2422',k=.03,mir=True)
    for z,o in((.52,.16),(-.05,.05),(-.60,-.12)): a.tube([(.45,-.20,z),(.80,-.30,z+o),(.86,-.66,z+o*1.4)],(.17,.13,.115),'#4f362c',k=.07,mir=True).ell((.87,-.70,z+o*1.4+.03),(.15,.07,.17),'#332725',k=.05,mir=True)
    def dsp(P): return .016*(noise(P,13)-.5)+.02*(fbm(P,7)-.5)
    def pa(V,C,G): k=ss(.60,.72,noise(V,11,3))*ss(-.75,-.2,V[:,1]); return mixc(C*(.6+.9*fbm(V,8))[:,None],hexc('#ff7a20'),k*.7),k*.7
    M+= [a.mesh((-1.12,-.82,-1.0),(1.12,.36,1.62),.0175,dsp,pa,.7)]
    for m in both(ball((.125,.115,1.36),.040,'#ffb020',1.6)): M.append(m)
    for m in both(ball((.131,.117,1.386),.019,'#140805')): M.append(m)
    return M
def tidechoir():
    rs=np.random.default_rng(8); M=[]; b=Body().ell((0,-.80,0),(.55,.16,.50),'#215a5c',k=.1); tops=[]
    for i in range(13):
        a=i*2.39996; r=.085*math.sqrt(i)*1.25; h=1.50-.34*math.sqrt(i)*.72+.16*rs.random(); x,z=r*cos(a),r*sin(a); w=.088+.022*rs.random(); lean=v3(x*.9,0,z*.9)
        P=[v3(x,-.80,z),v3(x,-.45,z)+lean*.15,v3(x,-.80+h*.6,z)+lean*.4,v3(x,-.80+h,z)+lean*.75]; n=34; c0,c1=hexc('#123f52'),hexc('#3fd0b8'); 
        Q=spline(P,n); tt=np.linspace(0,1,n); rr=w*(1.15-.35*ss(0,.5,tt)+.05*np.sin(tt*46))*(1+1.05*ss(.80,1,tt)**1.6); k=18; V=[];F=[];C=[];G=[]
        for j in range(n):
            for s in range(k): q=s/k*2*pi; ru=1+.07*np.sin(q*5+i)*ss(.82,1,tt[j]); V.append(Q[j]+v3(cos(q),0,sin(q))*rr[j]*ru); g=ss(.9,1,tt[j]); C.append(mixc(c0,c1,ss(.05,.9,tt[j]+.12*math.sin(tt[j]*46)))*(1-g)+hexc('#ffd79a')*g); G.append(1.5*ss(.93,1,tt[j])+.16*ss(.5,1,tt[j]))
        for j in range(7):   # the dark throat
            t=j/6
            for s in range(k): q=s/k*2*pi; V.append(Q[-1]-v3(0,.20*t,0)+v3(cos(q),0,sin(q))*rr[-1]*(1-.62*t**.5)); C.append(mixc(hexc('#ffb86a'),hexc('#3a0f2c'),ss(0,.5,t))); G.append(1.2*(1-t)**3)
        for j in range(n+6):
            for s in range(k): a_,b_=j*k+s,j*k+(s+1)%k; F+=[(a_,b_+k,b_),(a_,a_+k,b_+k)]
        M.append(dict(V=np.array(V),F=np.array(F),C=np.array(C),G=np.array(G),r=.22)); tops.append(Q[-1])
    for i in range(22): a=i/22*2*pi+rs.random()*.2; r=.50; M.append(sweep([(r*.7*cos(a),-.80,r*.7*sin(a)),(r*1.1*cos(a),-.72,r*1.1*sin(a)),(r*1.55*cos(a+.1),-.86,r*1.55*sin(a+.1)),(r*1.9*cos(a+.25),-.90,r*1.9*sin(a+.25))],(.06,.045,.028,.008),lambda t,V:mixc(hexc('#1d5558'),hexc('#ff9a6a'),ss(.5,1,t)),lambda t:.35*ss(.7,1,t),8,rough=.3))
    for i in range(16): a=rs.random()*6.28; r=.30+.22*rs.random(); M.append(ball((r*cos(a),-.70+.05*rs.random(),r*sin(a)),.035+.025*rs.random(),'#e8c890',0.05,10,.35))
    M.append(b.mesh((-.8,-1.02,-.8),(.8,-.5,.8),.02,lambda P:.05*(fbm(P,7)-.5),lambda V,C,G:(C*(.6+.9*fbm(V,9))[:,None],G),.4)); return M
def wing(side,f,col,glow,nu=46,nv=26): m=sheet(f,nu,nv,col,glow,.25); return m if side>0 else mir(m)
def glider():
    M=[]; b=Body().ell((0,0,.05),(.30,.15,.72),'#9fc8dc',k=.1).ell((0,.02,.62),(.20,.11,.24),'#b8dcea',k=.08).tube([(0,0,-.5),(0,.03,-.95),(.02,.06,-1.25)],(.13,.06,.03),'#7fb0cc',k=.08)
    def paint(V,C,G):
        k=ss(.02,-.10,V[:,1]); C=mixc(C,hexc('#e9f6ff'),k*.8); st=ss(.55,.8,np.sin(V[:,2]*26)*.5+.5)*ss(.03,.12,V[:,1]); C=mixc(C,hexc('#3f6f9a'),st*.6); s=ss(.66,.76,noise(V,16))*ss(.0,.1,V[:,1]); return mixc(C,hexc('#8ff0ff'),s),s*.9
    M.append(b.mesh((-.5,-.3,-1.35),(.5,.3,1.0),.014,None,paint,.18))
    def mk(z0,L,ch,dr,up):
        def f(u,v): x=.14+u*L; c=ch*(1-u**1.7)**.8*(1+.10*np.sin(u*9)); z=z0+.10*np.sin(u*2.5)-u**1.5*dr+(v-.42)*c; y=.05+up*np.sin(u*2.2)*.9-u**3*.42*up*1.6+.035*np.sin(v*pi)*(1-u)+.02*np.sin(u*26)*(v); return np.stack([x,y,z],-1)
        return f
    for z0,L,ch,dr,up in((.28,1.42,.74,.35,.34),(-.18,1.10,.56,.52,.20),(-.56,.70,.38,.42,.10)):
        col=lambda u,v:mixc(mixc(hexc('#5f9fc8'),hexc('#dff6ff'),ss(.1,1,u)),hexc('#2f5f94'),(ss(.35,.0,np.abs(np.sin(v*pi*7)))*.55)*(1-.5*u)); gl=lambda u,v:.15+1.6*ss(.90,1,np.sin(v*pi*7+pi/2)**2)*ss(.25,.9,u)+1.0*ss(.95,1,u)
        for s in(1,-1): M.append(wing(s,mk(z0,L,ch,dr,up),col,gl))
    for s in(-1,1): M.append(sweep([(s*.05,.05,-1.1),(s*.16,.12,-1.5),(s*.10,.02,-1.9),(s*.30,.10,-2.35)],(.035,.022,.014,.004),lambda t,V:mixc(hexc('#7fb0cc'),hexc('#c8fbff'),t),lambda t:1.4*ss(.85,1,t)))
    for s in(-1,1):
        for z,r in((.74,.030),(.62,.022)): M.append(ball((s*.165 if z>.7 else s*.185,.075,z),r,'#0a1420'))
        M.append(sweep([(s*.10,0,.80),(s*.16,-.02,.95),(s*.10,-.06,1.08)],(.045,.03,.01),'#cfeaf6',0,8))
    return M
def squallkite():
    M=[]; b=Body().ell((0,.45,0),(.60,.48,.66),'#d8a05a',k=.1).ell((0,.05,0),(.30,.30,.32),'#a8683a',k=.18)
    def dsp(P): a=np.arctan2(P[...,0],P[...,2]); return .045*np.abs(np.sin(a*7))*ss(-.1,.3,P[...,1])-.02
    def paint(V,C,G): a=np.arctan2(V[:,0],V[:,2]); k=np.abs(np.sin(a*7)); y=ss(0,.9,V[:,1]); C=mixc(mixc(hexc('#7a3f2e'),hexc('#ffe0a8'),y),hexc('#5a2a30'),ss(.35,0,k)*.0+ss(.82,1,k)*.75); s=ss(.70,.78,noise(V,9)); return mixc(C,hexc('#fff0c0'),s*.5*y),.10+.35*y*(1-ss(.8,1,k))*.5
    M.append(b.mesh((-.8,-.4,-.85),(.8,1.1,.85),.018,dsp,paint,.3))
    for i in range(5):
        a=i/5*2*pi+.3; d=v3(sin(a),0,cos(a)); t=v3(cos(a),0,-sin(a))
        f=lambda u,v,d=d,t=t,a=a:(d*(.50+.0*u[:,None])+d*(u*.62*(1-.35*(v-.5)**2))[:,None]+v3(0,1,0)*((.72-.95*v)*(1-.35*u)+.18*u+.06*np.sin(u*7+a))[:,None]+t*(.16*np.sin(u*3+v*3+a)*u)[:,None])
        M.append(sheet(f,26,22,lambda u,v:mixc(mixc(hexc('#a04a34'),hexc('#ffc46a'),u),hexc('#4a1f2c'),ss(.86,1,np.cos(v*pi*6)**2)*.8),lambda u,v:.15+.5*ss(.9,1,u),.35))
    rs=np.random.default_rng(2)
    for i in range(15):
        a=i/15*2*pi; r=.20 if i%3 else .10; L=1.1+.55*rs.random(); ph=rs.random()*6; P=[v3(r*cos(a),-.12,r*sin(a))+v3(.10*sin(ph+k*1.3)*k/3,-L*k/4,.10*cos(ph+k*1.1)*k/3)+v3(cos(a),0,sin(a))*.10*k for k in range(5)]
        M.append(sweep(P,(.030,.018,.012,.009,.006),lambda t,V:mixc(hexc('#8a4a3a'),hexc('#bfe8ff'),ss(.4,1,t)),lambda t:1.8*ss(.55,1,t),7)); M.append(ball(P[-1],.030,'#dff4ff',3.2,10))
    for a in np.linspace(-.8,.8,5): M.append(ball((.30*sin(a),.02,.30*cos(a)),.036,'#1a0c10'))
    return M
def ringshepherd():
    M=[]; n=120; t=np.linspace(0,1,n); A=t*3.35*pi; R=.92-.38*t; P=np.stack([R*np.cos(A),-.55+1.25*t+.10*np.sin(A*1.5),R*np.sin(A)*.9],-1); P[-14:]+=np.linspace(0,1,14)[:,None]**2*v3(.1,.10,.40)
    def col(tt,V): s=ss(.3,.7,np.sin(tt*190)*.5+.5); return mixc(mixc(hexc('#2c3f86'),hexc('#c8b8ff'),s*.55),hexc('#f0dcb0'),ss(.93,1,tt)*.6)
    m=sweep(P,(.008,.05,.085,.105,.11,.10,.085),col,0,16,rough=.2,seg=360); M.append(m); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    for i in range(8,104,4):
        c=P[i]; f0=T[i]; o=c*v3(1,0,1); o/=np.linalg.norm(o); up=np.cross(f0,o); r=np.interp(t[i],np.linspace(0,1,7),(.008,.05,.085,.105,.11,.10,.085)); L=.10+.26*sin(pi*min(1,t[i]*1.05))
        for s in(1,-1):
            f=lambda u,v,s=s,c=c,o=o,up=up,f0=f0,L=L,r=r:(c+(o*.35+up*s)*(r*.8+u*L)[:,None]-f0*((v-.5)*.12*(1-u*.75)+u*u*.14)[:,None]+o*(.03*np.sin(v*pi)*u)[:,None])
            M.append(sheet(f,9,6,lambda u,v:mixc(mixc(hexc('#3a4fa8'),hexc('#ffb45a'),ss(.2,1,u)),hexc('#151a40'),ss(.75,1,np.cos(v*pi*3)**2)*.6),lambda u,v:.10+.75*ss(.6,1,u),.18))
    h=P[-1]; d=T[-1]; b=Body().ell(h+d*.06,(.13,.115,.19),'#d8c8f0',k=.06).ell(h+d*.22+v3(0,-.02,0),(.07,.055,.10),'#a898d8',k=.06); M.append(b.mesh(h-.35,h+.45,.011,None,lambda V,C,G:(C*(.8+.4*noise(V,20))[:,None],G),.25))
    for i in range(7): a=(i-3)*.42; M.append(ball(h+d*.14+v3(.118*sin(a),.085*cos(a)+.015,.02-abs(a)*.03),.020,'#0c0a1c',0,10)); M.append(ball(h+d*.155+v3(.122*sin(a),.090*cos(a)+.018,.028-abs(a)*.03),.007,'#9fe0ff',2.5,8))
    for s in(1,-1): M.append(sweep([h+d*.02+v3(s*.06,.09,0),h+v3(s*.16,.26,-.05),h+v3(s*.20,.40,-.22)],(.022,.014,.005),'#ffcf8a',lambda q:1.2*ss(.7,1,q),8))
    return M
def gardenstrider():
    rs=np.random.default_rng(5); M=[]; b=Body().ell((0,.42,0),(.62,.34,.56),'#4f6a32',k=.1).ell((0,.20,0),(.40,.22,.38),'#5a4a34',k=.12).ell((.0,.16,.42),(.17,.15,.22),'#6a5a40',k=.10)
    def paint(V,C,G): n=fbm(V,6); t=ss(.22,.40,V[:,1]+.25*(n-.5)); C=mixc(C*(.6+.9*n)[:,None],mixc(hexc('#2f5a28'),hexc('#a8c850'),n*1.1),t); s=ss(.80,.86,noise(V,24))*t; return mixc(C,hexc('#9fffd0'),s),s*1.1
    M.append(b.mesh((-.82,-.2,-.8),(.82,1.0,.85),.016,lambda P:-.10*(fbm(P,5)-.45)*ss(.2,.45,P[...,1])-.035*noise(P,20)*ss(.25,.45,P[...,1]),paint,.85))
    for i,a in enumerate((.5,2.6,4.7)):
        d=v3(sin(a),0,cos(a)); P=[d*.28+v3(0,.20,0),d*.78+v3(0,.52,0),d*.92+v3(0,-.20,0),d*.86+v3(0,-.78,0),d*1.02+v3(0,-1.10,0)]
        M.append(sweep(P,(.13,.075,.055,.042,.05),lambda t,V:mixc(hexc('#6a5238'),hexc('#3f5a34'),ss(.3,.6,noise(V,9)))*(.7+.6*noise(V,24))[:,None],0,12,rough=.8,seg=50))
        for k in range(4): e=k/4*2*pi+a; M.append(sweep([P[-1],P[-1]+v3(.12*sin(e),-.01,.12*cos(e)),P[-1]+v3(.24*sin(e),-.07,.24*cos(e))],(.045,.032,.012),'#4a3c2a',0,8,rough=.8))
    for i in range(30): a=rs.random()*6.28; r=.36+.20*rs.random(); L=.25+.45*rs.random(); x,z=r*cos(a),r*.9*sin(a); M.append(sweep([(x,.24,z),(x*1.08,.24-L*.5,z*1.08),(x*1.04+.03,.24-L,z*1.04)],(.012,.010,.006),lambda t,V:mixc(hexc('#3f6a30'),hexc('#c8e060'),t),lambda t:.9*ss(.9,1,t),6,rough=.6)); 
    for i in range(17):
        a=rs.random()*6.28; r=.46*math.sqrt(rs.random()); x,z=r*cos(a),r*sin(a); y=.42+.34*math.sqrt(max(0,1-(x/.62)**2-(z/.56)**2)); h=.07+.16*rs.random(); w=.035+.05*rs.random(); c=('#ff8a5a','#ffd070','#8ff0d0','#e070a0')[i%4]
        M.append(sweep([(x,y-.03,z),(x+.01,y+h,z)],(.014,.010),'#e8dcb8',0,7)); M.append(ball((x+.01,y+h,z),(w,w*.55,w),c,.55 if i%2 else .12,12,.4))
    for s in(1,-1): M+= [ball((s*.085,.20,.60),.034,'#140f0a'),ball((s*.085,.20,.592),.042,'#e8b050',.2)]
    return M
def skitter():
    rs=np.random.default_rng(12); M=[]; pal=('#ffe2b0','#ffc890','#f8f0ff','#ffd8e8','#fff4d8')
    for i in range(26): a=rs.random()*6.28; e=rs.uniform(.05,1.3); d=v3(cos(a)*cos(e),sin(e),sin(a)*cos(e)); M.append(crystal(d*.08+v3(0,-.05,0),d,.10+.06*rs.random(),.36+.34*rs.random()*(.6+.6*d[1]),pal[i%5],.10 if i%4 else .9,5+i%2,i))
    for i in range(10): a=i/10*6.28; M.append(crystal((0,-.06,0),(cos(a),-.25,sin(a)),.11,.34,'#c89a70',.05,5,50+i))
    for i in range(8):
        a=(i+.5)/8*2*pi+.1*(i%2); d=v3(cos(a),0,sin(a)); k=d*.66+v3(0,.34+.06*(i%3),0); f=d*1.12+v3(0,-.62,0); s=d*.22+v3(0,-.05,0)
        M.append(crystal(s,k-s,.060,np.linalg.norm(k-s)*1.04,'#ffd8a8',.08,5,70+i)); M.append(crystal(k+v3(0,.05,0),f-k,.070,np.linalg.norm(f-k)*1.02,'#fff0dc',.14,5,90+i)); M.append(ball(k,.050,'#ff9a60',1.4,9,.2))
    for s in(1,-1): M.append(ball((s*.075,.06,.42),.042,'#22100c')); M.append(sweep([(s*.04,.08,.34),(s*.10,.28,.48),(s*.22,.38,.60)],(.014,.010,.005),'#ffd090',lambda t:1.8*ss(.8,1,t),7))
    M.append(crystal((0,-.02,.20),(0,.1,1),.13,.32,'#ffe8c8',.15,6,7)); return M
def bellmoth():
    M=[]; b=Body().ell((0,.0,.16),(.15,.15,.20),'#f4d8c0',k=.07).tube([(0,-.02,.02),(0,-.10,-.30),(0,-.06,-.62),(0,.02,-.80)],(.14,.125,.09,.03),'#d88a90',k=.07).ell((0,.04,.40),(.105,.10,.11),'#fbe8d4',k=.05)
    def paint(V,C,G): s=ss(.4,.7,np.sin(V[:,2]*42)*.5+.5)*ss(.0,-.15,V[:,2]); C=mixc(C,hexc('#7a2f58'),s*.8); return C*(.8+.4*noise(V,40))[:,None],s*0
    M.append(b.mesh((-.3,-.35,-.92),(.3,.3,.62),.0095,lambda P:.016*(noise(P,46)-.5)+.012*(noise(P,80)-.5),paint,.9))
    for k,(a0,L,W,z0,lift) in enumerate(((.55,1.12,.74,.14,.42),(-.02,1.0,.66,.0,.22),(-.62,.86,.56,-.14,.02))):
        def f(u,v,a0=a0,L=L,W=W,z0=z0,lift=lift): w=(v-.5)*W*np.sin(np.clip(u,0,1)**.75*pi*.93+.12)**.8*(1+.05*np.sin(u*20)); r=.08+u*L; x=r*cos(a0)-w*sin(a0); z=z0+r*sin(a0)+w*cos(a0); y=.05+lift*u+.10*np.sin(u*3)-.35*(v-.5)**2*u*1.3+.012*np.sin(v*40)*u; return np.stack([x,y,z],-1)
        def c(u,v): 
            e=np.hypot((u-.62)/.16,(v-.5)/.20); base=mixc(mixc(hexc('#ff8f6a'),hexc('#f0507a'),ss(.1,.6,u)),hexc('#5a2a90'),ss(.62,1,u+.35*np.abs(v-.5))); vein=ss(.90,1,np.cos((v-.5)*pi*9)**2)*(1-ss(.8,1,u)); base=mixc(base,hexc('#fff0c8'),vein*.55); base=mixc(base,hexc('#fff3c0'),ss(1,.82,e)); base=mixc(base,hexc('#2a1050'),ss(.72,.6,e)); return mixc(base,hexc('#6fe8ff'),ss(.36,.24,e))
        g=lambda u,v:1.6*ss(.36,.24,np.hypot((u-.62)/.16,(v-.5)/.20))+.5*ss(1,.82,np.hypot((u-.62)/.16,(v-.5)/.20))*.5+.08
        for s in(1,-1): M.append(wing(s,f,c,g,54,40))
    for s in(1,-1):
        P=spline([(s*.05,.11,.45),(s*.16,.30,.62),(s*.34,.40,.72)],14); M.append(sweep(P,(.012,.005),'#ffe0b0',0,6)); 
        for i in range(2,14):
            for q in(1,-1): M.append(sweep([P[i],P[i]+v3(s*.02,.02*q,.09*(1-i/18)*q)],(.005,.002),'#ffcf90',.3,5,seg=3))
        M.append(ball((s*.075,.065,.455),.046,'#1c0a22')); 
        for z in(.20,.08,-.02): M.append(sweep([(s*.08,-.10,z),(s*.22,-.22,z+.05),(s*.26,-.42,z+.02)],(.018,.012,.007),'#c87890',0,6))
    return M
def driftlantern():
    M=[]; b=Body().ell((0,.10,0),(.52,.50,.52),'#e070c8',k=.1).ell((0,-.42,-.02),(.24,.30,.24),'#9a48c0',k=.28)
    def paint(V,C,G): y=ss(-.6,.6,V[:,1]); C=mixc(hexc('#5a2aa8'),hexc('#ff9ad8'),y); s=ss(.74,.82,noise(V,13)); C=mixc(C,hexc('#ffc0ec'),s*.7); r=ss(.3,.05,np.abs(np.sin(np.arctan2(V[:,0],V[:,2])*6)))*ss(.1,-.4,V[:,1]); return mixc(C,hexc('#3a1670'),r*.6),.16+.55*s+.10*y
    M.append(b.mesh((-.7,-.95,-.7),(.7,.8,.7),.016,lambda P:.02*(fbm(P,4)-.5),paint,.12))
    for q,(a,y,r) in enumerate(((-.42,.16,.062),(0,.20,.080),(.42,.16,.062))): u=v3(.50*sin(a),y,.50*cos(a)); M+= [ball(u,r*1.18,'#7a2a9a',.1,14,.2),ball(u+v3(.022*sin(a),0,.022*cos(a)),r,'#12061e'),ball(u+v3(.066*sin(a)-.012,.024,.066*cos(a)+.008),r*.16,'#ffe0ff',2,8)]
    for a in np.linspace(-.5,.5,7): M.append(sweep([(.47*sin(a),-.14,.47*cos(a)),(.50*sin(a),-.26,.51*cos(a)),(.44*sin(a),-.40,.46*cos(a))],(.020,.016,.005),'#c060d0',.15,7))
    for i,(x,z,h,c) in enumerate(((0,.05,.62,'#ffd070'),(.22,-.08,.46,'#8ff0ff'),(-.22,-.06,.48,'#ff90e0'))): P=[(x*.6,.52,z*.6),(x*1.1,.52+h*.7,z),(x*1.5,.52+h,z+.22),(x*1.7,.52+h*.86,z+.36)]; M.append(sweep(P,(.030,.018,.012,.010),lambda t,V:mixc(hexc('#d070c8'),hexc('#ffe8c0'),t),lambda t:.8*ss(.8,1,t),8)); M.append(ball(P[-1],.066,c,2.8,14))
    for i in range(4):
        a=i/4*2*pi+pi/4; d=v3(sin(a),0,cos(a)); t=v3(cos(a),0,-sin(a)); f=lambda u,v,d=d,t=t,i=i:(d*(.34+u*.52)[:,None]+v3(0,1,0)*(-.18+(v-.5)*.46*np.sin(np.minimum(1,u+.2)*pi*.72)-.18*u)[:,None]+t*(.07*np.sin(v*9+u*5+i)*u)[:,None]); M.append(sheet(f,18,16,lambda u,v:mixc(hexc('#a050d0'),hexc('#ffb0e8'),u),lambda u,v:.12+.9*ss(.88,1,u),.2))
    for i in range(9): a=i/9*2*pi; M.append(sweep([(.13*cos(a),-.62,.13*sin(a)),(.17*cos(a+.3),-.95,.17*sin(a+.3)),(.11*cos(a+.9),-1.22,.11*sin(a+.9)),(.18*cos(a+1.4),-1.45,.18*sin(a+1.4))],(.034,.022,.014,.005),lambda t,V:mixc(hexc('#7a38b8'),hexc('#ffc0f0'),t),lambda t:.9*ss(.6,1,t),8,rough=.2))
    return M
def twinfox():
    M=[]; b=Body().ell((0,.10,.10),(.19,.22,.40),'#ffffff',k=.08).ell((0,.12,-.38),(.17,.20,.27),'#ffffff',k=.12).tube([(0,.22,.38),(0,.46,.56),(0,.60,.64)],(.15,.115,.11),'#ffffff',k=.09).ell((0,.68,.72),(.135,.125,.16),'#ffffff',k=.06).tube([(0,.645,.84),(0,.62,1.02)],(.075,.032),'#ffffff',k=.05)
    for z,zz in((.36,.04),(-.46,-.06)): b.tube([(.11,.05,z),(.135,-.30,z+(.03 if z>0 else .10)),(.125,-.58,z-(.02 if z>0 else .07)),(.125,-.90,z+zz*.4)],(.11,.058,.036,.034),'#ffffff',k=.05,mir=True).ell((.125,-.91,z+zz*.4+.04),(.048,.032,.075),'#ffffff',k=.03,mir=True)
    for a,L in((.30,.44),(.85,.34)): d=v3(sin(a),cos(a),-.35); d/=np.linalg.norm(d); R=np.stack([np.cross(d,(0,0,1))/np.linalg.norm(np.cross(d,(0,0,1))),d,np.cross(np.cross(d,(0,0,1))/np.linalg.norm(np.cross(d,(0,0,1))),d)],1); b.ell(v3(.07,.77,.66)+d*L*.5,(.058,L*.56,.022),'#ffffff',k=.03,R=R,mir=True)
    def paint(V,C,G):
        s=V[:,0]+.05*np.sin(V[:,2]*11)+.06*(noise(V,7)-.5); t=ss(-.018,.018,s); A=mixc(hexc('#ffb25a'),hexc('#c8481c'),ss(.35,-.8,V[:,1])); B=mixc(hexc('#8fc8ff'),hexc('#20429a'),ss(.35,-.8,V[:,1])); C=mixc(B,A,t); w=ss(.06,-.08,V[:,1]-.02)*ss(.2,.0,np.abs(V[:,0]))*(V[:,1]>-.2); C=mixc(C,hexc('#fff0e0'),w*.7); e=np.exp(-(s/.022)**2); return mixc(C*(.8+.4*noise(V,36))[:,None],hexc('#fff6e0'),e*.9),e*1.3
    M.append(b.mesh((-.50,-.98,-.75),(.50,1.32,1.12),.0125,lambda P:.010*(noise(P,40)-.5),paint,.75))
    for s,ca,cb in((1,'#c8481c','#ffe0a0'),(-1,'#20429a','#d8f4ff')): M.append(sweep([(s*.06,.16,-.58),(s*.22,.30,-.88),(s*.34,.66,-1.02),(s*.30,1.02,-.90),(s*.44,1.26,-.74)],(.05,.095,.125,.10,.008),lambda t,V,ca=ca,cb=cb:mixc(hexc(ca),hexc(cb),ss(.3,1,t))*(.8+.4*noise(V,36))[:,None],lambda t:.7*ss(.75,1,t),14,rough=.8))
    for s,c in((1,'#8fe0ff'),(-1,'#ffc060')): M+= [ball((s*.088,.715,.825),.030,c,1.0),ball((s*.094,.716,.843),.016,'#0a0610')]
    M.append(ball((0,.632,1.05),.026,'#1a0c10')); return M
def wheelnautilus():
    M=[]; n=230; k=26; V=[];C=[];G=[]; tw=3.1*2*pi; b_=.168
    for i in range(n):
        t=i/(n-1); th=t*tw; r=.92*math.exp(b_*(th-tw)); c=v3(0,r*cos(th-tw+2.2)*.78,r*sin(th-tw+2.2)*.78); d=v3(0,cos(th-tw+2.2),sin(th-tw+2.2)); rr=r*.44*(1+.03*sin(th*9))
        for j in range(k): a=j/k*2*pi; V.append(c+d*rr*cos(a)+v3(1,0,0)*rr*.86*sin(a)); q=.5+.5*math.sin(th*5.2+2.0*cos(a)); s=float(ss(.55,.75,q)); nac=mixc(hexc('#f4ecff'),hexc('#ffd8c8'),.5+.5*math.sin(a*2+th)); C.append(mixc(nac,hexc('#3a3f9a'),s*(.35+.6*max(0,cos(a))))); G.append(.5*s*float(ss(.9,1,q)))
    F=[]
    for i in range(n-1):
        for j in range(k): a,b=i*k+j,i*k+(j+1)%k; F+=[(a,b+k,b),(a,a+k,b+k)]
    M.append(dict(V=np.array(V),F=np.array(F),C=np.array(C),G=np.array(G),r=.12)); E=.92; d=v3(0,cos(2.2),sin(2.2)); c=d*E*.78; out=v3(0,-sin(2.2),cos(2.2))
    b=Body().ell(c+out*.05,(.30,.30,.26),'#e89a8a',k=.1).ell(c+out*.26,(.22,.22,.20),'#f0b098',k=.1); M.append(b.mesh(c-.6,c+.7,.016,lambda P:.016*(noise(P,14)-.5),lambda V,C,G:(mixc(C*(.8+.4*noise(V,12))[:,None],hexc('#7a3f8a'),ss(.60,.72,noise(V,15))*.7),G),.25))
    for s in(1,-1): M+= [ball(c+out*.20+v3(s*.235,0,0)+d*.05,.078,'#fff0c8',.1),ball(c+out*.215+v3(s*.285,0,0)+d*.05,(.036,.062,.030),'#140a24')]
    for i in range(14):
        a=i/14*2*pi; u=v3(cos(a),0,0)+d*sin(a); e=.5+.5*((i*7)%5)/5; P=[c+out*.34+u*.13,c+out*(.34+.28*e)+u*.20,c+out*(.34+.56*e)+u*(.30)+v3(0,-.08,0),c+out*(.34+.74*e)+u*.24+v3(.05*sin(i),-.22,0)]; M.append(sweep(P,(.045,.032,.020,.007),lambda t,V:mixc(hexc('#f0a890'),hexc('#8a60d8'),t),lambda t:.8*ss(.85,1,t),8,rough=.25))
    return M
def hush():
    M=[]; 
    def f(P): x,y,z=P[...,0],P[...,1],P[...,2]; r=np.sqrt(x*x+z*z); return np.sqrt((r-.52)**2+((y-.05)*1.25)**2)-(.235+.03*np.sin(np.arctan2(z,x)*3+1))
    b=Body().add(f,'#0c0a12',k=.1).ell((0,-.12,0),(.50,.12,.50),'#1a1020',k=.16)
    def paint(V,C,G): r=np.hypot(V[:,0],V[:,2]); k=ss(.42,.26,r)*ss(-.25,.1,V[:,1]); e=ss(.60,.72,noise(V,13))*ss(.1,.28,V[:,1]); C=mixc(hexc('#0b0910'),hexc('#2c1c3c'),ss(.3,.75,fbm(V,4))); C=mixc(C,hexc('#ff8a30'),k); return mixc(C,hexc('#ffb060'),e*.35),k*1.2+e*.15
    M.append(b.mesh((-.9,-.4,-.9),(.9,.45,.9),.016,lambda P:.02*(fbm(P,5)-.5),paint,.10))
    for i in range(9): a=i/9*2*pi+.17; u=v3(sin(a),0,cos(a)); M.append(ball(u*.700+v3(0,.15,0),.056,'#ff8a1c',.75,14)); M.append(ball(u*.742+v3(0,.158,0),(.012,.040,.026),'#0a0406'))
    for i in range(34):
        a=i/34*2*pi; u=v3(sin(a),0,cos(a)); w=v3(cos(a),0,-sin(a)); L=.42+.30*((i*13)%7)/7; s=.10*sin(i*2.1); M.append(sweep([u*.62+v3(0,-.10,0),u*.74+v3(0,-.10-L*.4,0)+w*s,u*.64+v3(0,-.10-L*.8,0)+w*s*1.6,u*.70+v3(0,-.10-L*1.1,0)+w*s],(.050,.034,.020,.005),lambda t,V:mixc(hexc('#100c18'),hexc('#ff9a48'),ss(.72,1,t)),lambda t:1.5*ss(.8,1,t),8,rough=.15))
    M.append(ball((0,.06,0),.105,'#fff0d0',3.0,18)); 
    for q in range(3): a=np.linspace(0,2*pi,40); M.append(sweep([(.25*cos(x+q)*(1-.1*q),.06+.07*sin(x*2+q*2),.25*sin(x+q)*(1-.1*q)) for x in a],(.006,.006),'#ffb870',2.0,5))
    return M
def patience():
    M=[]; b=Body().ell((0,-.25,0),(.34,.26,.34),'#b8b0a8',k=.1); tips=[]
    for i in range(7):
        a=i/7*2*pi+.2; d=v3(sin(a),0,cos(a)); h=(.95,.55,1.2,.40,.85,.62,1.05)[i]; P=spline([d*.15+v3(0,-.28,0),d*.55+v3(0,-.34+.10*h,0),d*.88+v3(0,-.18+.45*h,0),d*.96+v3(0,.05+.85*h,0),d*.74+v3(0,.18+1.05*h,0)],16); b.tube(P,(.20,.15,.10,.065,.030),'#c4bcb2',k=.10); tips.append(P[-1])
    def paint(V,C,G): n=fbm(V,5); C=mixc(hexc('#6f7490'),hexc('#d8d0c4'),ss(.25,.7,n+V[:,1]*.12)); s=ss(.755,.80,noise(V,17)); l=ss(.05,.0,np.abs(noise(V,4,9)-.5))*.35; s=s*ss(.1,.5,noise(V,3,2)); C=mixc(C,hexc('#7fa8ff'),np.maximum(s,l)); return C,s*1.8+l*.3
    M.append(b.mesh((-1.15,-.62,-1.15),(1.15,1.7,1.15),.021,lambda P:.035*(fbm(P,6)-.5)+.012*(noise(P,26)-.5),paint,.6))
    for t in tips: M.append(ball(t+v3(0,.02,0),.050,'#dfe8ff',2.6,12))
    for i in range(5): a=i/5*2*pi; M.append(sweep([(.05*cos(a),-.05,.05*sin(a)),(.12*cos(a+.3),.16,.12*sin(a+.3)),(.24*cos(a+.5),.25,.24*sin(a+.5))],(.05,.034,.012),lambda t,V:mixc(hexc('#a08a98'),hexc('#ffd0b0'),t),lambda t:.6*ss(.7,1,t),9))
    M.append(ball((0,.0,0),(.13,.09,.13),'#ffcf9a',1.0,16)); return M
def threadneedle():
    rs=np.random.default_rng(6); M=[]; b=Body().ell((0,.50,0),(.16,.26,.16),'#6a1f2c',k=.06).ell((0,.72,.10),(.12,.11,.13),'#8a2f3a',k=.06)
    def paint(V,C,G): s=ss(.5,.75,np.sin(V[:,1]*48)*.5+.5); return mixc(C,hexc('#4fa8d8'),s*.75),s*.35
    M.append(b.mesh((-.35,.15,-.35),(.35,.95,.4),.0115,None,paint,.22)); K=[];T=[]
    for i in range(7):
        a=i/7*2*pi+.22; d=v3(sin(a),0,cos(a)); k=d*(.62+.1*rs.random())+v3(0,1.10+.16*rs.random(),0); f=d*(1.08+.14*rs.random())+v3(0,-.95,0); m=(k+f)/2+d*.13; K.append(k);T.append(m)
        M.append(sweep([d*.10+v3(0,.50,0),d*.36+v3(0,.86,0),k,m,f],(.030,.024,.020,.014,.005),lambda t,V:mixc(mixc(hexc('#7a2430'),hexc('#1c1420'),ss(.2,.5,t)),hexc('#ff6a5a'),ss(.95,1,t)),lambda t:1.2*ss(.96,1,t),8,rough=.2)); M.append(ball(k,.032,'#ff7a60',1.3,10))
    for i in range(7):
        for h,(A,B) in enumerate(((K[i],K[(i+1)%7]),(T[i],T[(i+1)%7]),(K[i],T[(i+1)%7]),(K[i],K[(i+2)%7]))): c=('#ff5a50','#5ac8ff')[(i+h)%2]; mid=(A+B)/2-v3(0,.10+.05*h,0); M.append(sweep([A,mid,B],(.0045,.0045),c,1.8,5,seg=14))
    for i in range(18): j=rs.integers(7); t=rs.random(); p=K[j]*(1-t)+T[(j+1)%7]*t-v3(0,.10*4*t*(1-t)*1.5,0); M.append(ball(p,.016+.012*rs.random(),('#ffb0a0','#b0e8ff')[i%2],2.4,8))
    for i in range(6): a=(i-2.5)*.36; M.append(ball((.105*sin(a),.755+.02*cos(i*2),.10+.118*cos(a)),.022,'#dff4ff',1.2,9))
    for s in(1,-1): M.append(sweep([(s*.03,.66,.20),(s*.07,.56,.28),(s*.03,.48,.26)],(.020,.014,.005),'#2a141c',0,7))
    return M
def waltzeels():
    M=[]
    for q,(ca,cb,cf,ce) in enumerate((('#f4f0ff','#a8b8e8','#ffd0e8','#3a6aff'),('#4a2a98','#14103c','#70e0ff','#ffd060'))):
        n=80; t=np.linspace(0,1,n); a=t*2.35*2*pi+q*pi; r=.30+.10*np.sin(t*pi); P=np.stack([r*np.cos(a),-1.05+2.0*t,r*np.sin(a)],-1); P[-10:]+=np.linspace(0,1,10)[:,None]**2*v3(.24*(1-2*q),.02,.24)
        M.append(sweep(P,(.006,.050,.085,.105,.110,.105,.092,.085),lambda tt,V,ca=ca,cb=cb:mixc(hexc(ca),hexc(cb),ss(.3,.75,np.sin(tt*120)*.25+.5+.35*(noise(V,7)-.5))),lambda tt:.05,16,rough=.10,seg=230)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
        o=P*v3(1,0,1); o/=np.linalg.norm(o,axis=1,keepdims=True); i=np.arange(4,72); rr=np.interp(t,np.linspace(0,1,8),(.006,.050,.085,.105,.110,.105,.092,.085))
        def f(u,v,P=P,o=o,rr=rr): x=4+u*68; j=np.minimum(x.astype(int),70); w=(x-j)[:,None]; p=P[j]*(1-w)+P[j+1]*w; d=o[j]*(1-w)+o[j+1]*w; R_=rr[j]; return p+d*(R_*.8+v*(.17*np.sin(u*pi)**.5)*(1+.18*np.sin(u*90)))[:,None]
        M.append(sheet(f,150,5,lambda u,v,cf=cf,ca=ca:mixc(hexc(ca),hexc(cf),v),lambda u,v:.10+1.0*ss(.7,1,v),.15))
        h=P[-1]; d=T[-1]; b=Body().ell(h+d*.03,(.105,.095,.115),ca,k=.05).ell(h+d*.14,(.066,.050,.075),ca,k=.05); M.append(b.mesh(h-.24,h+.36,.011,None,lambda V,C,G,cb=cb:(mixc(C,hexc(cb),ss(.58,.7,noise(V,13))*.6),G),.12)); s_=np.cross(d,(0,1,0)); s_/=np.linalg.norm(s_); u_=np.cross(s_,d)
        for s in(1,-1): M+= [ball(h+d*.07+s_*s*.088+u_*.03,.036,ce,1.0),ball(h+d*.082+s_*s*.106+u_*.033,.020,'#08060e')]; M.append(sweep([h+d*.15+s_*s*.04,h+d*.30+s_*s*.16+u_*.04,h+d*.34+s_*s*.34+u_*.14],(.013,.008,.003),cf,lambda q:1.0*ss(.7,1,q),6))
    return M
def newt():
    M=[]; S=spline([(.10,-.10,-1.25),(-.16,-.06,-.95),(.04,-.02,-.55),(.04,.0,-.12),(-.03,.02,.26),(0,.06,.52)],26); b=Body().tube(S,(.016,.07,.125,.195,.215,.185,.14),'#3a6ad8',k=.03).ell((0,.12,.72),(.255,.155,.25),'#4f86f0',k=.12).ell((0,.06,.84),(.20,.10,.18),'#7fb0ff',k=.07)
    for z,o,x in((.34,.16,.0),(-.34,-.16,.04)): b.tube([(.10,-.02,z),(.34,-.02,z+o*.5),(.44,-.24,z+o)],(.085,.06,.045),'#3f70dc',k=.06,mir=True)
    def paint(V,C,G): k=ss(.02,-.12,V[:,1]); C=mixc(C,hexc('#dfeaff'),k*.75); n=noise(V,10,2); s=ss(.70,.76,noise(V,19))*ss(-.02,.06,V[:,1]); C=mixc(C*(.72+.55*n)[:,None],hexc('#1c2c80'),ss(.56,.66,noise(V,6,5))*ss(0,.08,V[:,1])*.7); return mixc(C,hexc('#d8f4ff'),s),s*2.0
    M.append(b.mesh((-.66,-.34,-1.32),(.66,.36,1.08),.0125,lambda P:.006*(noise(P,40)-.5),paint,.13))
    f=lambda u,v:(lambda j,w:S[j]*(1-w)+S[j+1]*w)(np.minimum((u*20).astype(int),24),(u*20-np.minimum((u*20).astype(int),24))[:,None])+v3(0,1,0)*(np.interp(u*20/25,np.linspace(0,1,7),(.016,.07,.125,.195,.215,.185,.14))*.85+v*(.19*np.sin(np.clip(u*1.02,0,1)*pi)**.6)*(1+.16*np.sin(u*70)))[:,None]
    M.append(sheet(f,90,6,lambda u,v:mixc(hexc('#3f6ae0'),hexc('#c8a0ff'),v),lambda u,v:.10+.9*ss(.75,1,v),.2))
    for s in(1,-1):
        for i,(a,L) in enumerate(((.15,.44),(.55,.50),(.95,.42))):
            d=v3(s*cos(a*.8),.45*sin(a*1.4)+.15,-.75+.2*i); d/=np.linalg.norm(d); B0=v3(s*.20,.13+.02*i,.56-.03*i); P=spline([B0,B0+d*L*.55+v3(0,.05,0),B0+d*L+v3(0,-.02,0)],12); M.append(sweep(P,(.030,.016,.006),'#ff7ab8',.2,7))
            for j in range(2,12):
                for q in(1,-1): M.append(sweep([P[j],P[j]+v3(s*.02,.075*q*(1-j/16),.03)],(.009,.003),'#ffa8d8',.7,5,seg=3))
        for z,o,x in((.34,.16,.0),(-.34,-.16,.04)):
            for t in(-.5,0,.5): p=v3(s*.44,-.26,z+o); e=p+v3(s*.13*cos(t),-.045,.13*sin(t)+.03); M.append(sweep([p,e],(.026,.014),'#6fa0ff',0,7,seg=4)); M.append(ball(e,.022,'#bfe0ff',.5,9))
    for i in range(7): a=(i-3)*.36; M.append(ball((.245*sin(a),.235-.035*abs(i-3)*.5,.72+.165*cos(a)),.044-.004*abs(i-3),'#10122c')); M.append(ball((.245*sin(a)*1.03,.258-.035*abs(i-3)*.5,.735+.175*cos(a)),.011,'#ffffff',2.0,7))
    M.append(sweep([(-.13,.045,.985),(0,.02,1.035),(.13,.045,.985)],(.007,.009,.007),'#1c2c70',0,6)); return M
# name, place, camera turn, lift, zoom, ground kind, sky colours (low, high), key light, rim light
ALL=dict(slagback=(slagback,9,-.62,.16,1.0,('rock','#1c1310','#ff5a14'),('#ff6a20','#1a0a0c'),'#ffb884','#ff5a20'),
 tidechoir=(tidechoir,10,.3,.10,1.0,('sand','#8a7a58','#3fb0a8'),('#7fc8d8','#1f4a8a'),'#fff0d8','#8fe0ff'),
 glider=(glider,7,-.55,.34,1.0,('ice','#a8c8dc','#dff0ff'),('#a8c8e8','#27447a'),'#fff0e4','#9fd8ff'),
 squallkite=(squallkite,12,.25,-.04,1.0,None,('#e0a060','#5a2c34'),'#ffe8c0','#ffb060'),
 ringshepherd=(ringshepherd,1,.15,.16,1.0,None,('#26356a','#060814'),'#fff0dc','#7f9cff'),
 gardenstrider=(gardenstrider,3,-.35,.04,1.0,('moss','#33452a','#7fd8a0'),('#4fb898','#0e3034'),'#f4ffd8','#5fe8c0'),
 skitter=(skitter,4,.35,.16,1.0,('salt','#d8b890','#fff0d8'),('#ffd8a0','#4a2c3c'),'#fff0d8','#ffc080'),
 bellmoth=(bellmoth,11,.42,.86,1.0,None,('#8a4a80','#1c1028'),'#fff0e0','#ff9a8a'),
 driftlantern=(driftlantern,0,.28,.02,1.0,None,('#8a3aa8','#1a0a34'),'#ffe0f8','#b060ff'),
 twinfox=(twinfox,2,-.80,.08,1.0,('dust','#7a5238','#8fb0ff'),('#ff9a4a','#1c2450'),'#ffd098','#6f9cff'),
 wheelnautilus=(wheelnautilus,5,.95,.10,1.0,None,('#5a4a90','#0c0c24'),'#fff4e8','#a890ff'),
 hush=(hush,6,.25,.30,1.0,None,('#8a3c14','#0a0406'),'#ffd8a8','#ff7a20'),
 patience=(patience,8,.2,.20,1.0,('dust','#3a3c4c','#8f9cc8'),('#2c3050','#06070f'),'#f0f0ff','#8fa8ff'),
 threadneedle=(threadneedle,13,.3,.06,1.0,('ash','#2c2226','#c04a50'),('#7a2c38','#120c1c'),'#ffe0d8','#5ab8ff'),
 waltzeels=(waltzeels,14,.3,.06,1.0,None,('#3c4490','#0a0a20'),'#fff0f8','#8f9cff'),
 newt=(newt,15,-.75,.34,1.0,('wet','#1a2444','#6fa8ff'),('#3a5ab8','#0a1030'),'#f0f4ff','#7fa8ff'))
ORDER=['slagback','tidechoir','glider','squallkite','ringshepherd','gardenstrider','skitter','bellmoth','driftlantern','twinfox','wheelnautilus','hush','patience','threadneedle','waltzeels','newt']
OUT='/home/claude/life/'
def photograph(name,M):
    import bpy
    from mathutils import Vector
    _,place,az,el,zm,gr,sk,key,rim=ALL[name]; PV=os.environ.get('PREVIEW'); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=12 if PV else 56; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.resolution_x,S.render.resolution_y=(420,300) if PV else (980,700); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Punchy'
    Z=lambda V:np.stack([V[:,0],-V[:,2],V[:,1]],-1); lin=lambda c:np.clip(c,0,None)**2.2
    allV=np.vstack([m['V'] for m in M]); lo,hi=allV.min(0),allV.max(0); c=(lo+hi)/2; R_=np.percentile(np.linalg.norm(allV-c,axis=1),99.5)
    def obj(m,i):
        me=bpy.data.meshes.new(f'm{i}'); V=Z(m['V']-c); me.from_pydata(V.tolist(),[],m['F'].tolist()); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[lin(m['C']),np.ones(len(V))].astype(np.float32).ravel()); g=me.attributes.new('Glow','FLOAT','POINT'); g.data.foreach_set('value',m['G'].astype(np.float32)); o=bpy.data.objects.new(f'm{i}',me); S.collection.objects.link(o)
        if not m.get('flat'): me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        mt=bpy.data.materials.new(f'm{i}'); mt.use_nodes=True; n=mt.node_tree; B=n.nodes['Principled BSDF']; A=n.nodes.new('ShaderNodeVertexColor'); A.layer_name='Col'; n.links.new(A.outputs[0],B.inputs['Base Color']); E=n.nodes.new('ShaderNodeAttribute'); E.attribute_name='Glow'; n.links.new(A.outputs[0],B.inputs['Emission Color']); mu=n.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.95; n.links.new(E.outputs['Fac'],mu.inputs[0]); n.links.new(mu.outputs[0],B.inputs['Emission Strength']); B.inputs['Roughness'].default_value=m['r']
        if m['r']<.5 and not m.get('flat'): B.inputs['Subsurface Weight'].default_value=.22; B.inputs['Subsurface Radius'].default_value=(.12,.08,.06); B.inputs['Coat Weight'].default_value=.35; B.inputs['Coat Roughness'].default_value=.12
        if m.get('flat'): B.inputs['Transmission Weight'].default_value=.45; B.inputs['IOR'].default_value=1.4
        if m.get('sheet'):   # thin skins let some light through
            T=n.nodes.new('ShaderNodeBsdfTranslucent'); X=n.nodes.new('ShaderNodeMixShader'); X.inputs[0].default_value=.38; n.links.new(A.outputs[0],T.inputs[0]); O=n.nodes['Material Output']; n.links.new(B.outputs[0],X.inputs[1]); n.links.new(T.outputs[0],X.inputs[2]); n.links.new(X.outputs[0],O.inputs[0])
        elif m['r']>=.1 and not m.get('flat') and len(V)>3000:
            no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=34; no.inputs['Detail'].default_value=5; bu=n.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.22 if m['r']<.5 else .5; bu.inputs['Distance'].default_value=.02; tc=n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'],no.inputs[0]); n.links.new(no.outputs[0],bu.inputs['Height']); n.links.new(bu.outputs[0],B.inputs['Normal'])
        me.materials.append(mt)
    for i,m in enumerate(M): obj(m,i)
    rgb=lambda h:(*lin(hexc(h)),1)
    f=Vector((0,0,0)); D=R_*3.15*zm; cam=bpy.data.cameras.new('c'); cam.lens=52; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=(D*sin(az)*cos(el),-D*cos(az)*cos(el),D*sin(el)+.02); co.rotation_euler=(f-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=D-R_*.35; cam.dof.aperture_fstop=.9/R_ if R_<1 else .9
    bpy.context.view_layer.update(); X=np.array(co.matrix_world.inverted()); q=Z(allV-c); q=q@X[:3,:3].T+X[:3,3]; sx=q[:,0]/-q[:,2]; sy=q[:,1]/-q[:,2]; x0,x1,y0,y1=sx.min(),sx.max(),sy.min(),sy.max(); hw_=36/2/52; fx=max((x1-x0)/2/hw_/.86,(y1-y0)/2/(hw_*.7143)/.86); cam.lens=52/fx; cam.shift_x=(x0+x1)/2/hw_/fx/2; cam.shift_y=(y0+y1)/2/hw_/fx/2
    # sky: a soft two-colour wash on the world, with the real view hung far behind when floating
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; n=W.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); cr=n.nodes.new('ShaderNodeValToRGB'); mp=n.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-.25; mp.inputs[2].default_value=.45; n.links.new(tc.outputs['Generated'],sp.inputs[0]); n.links.new(sp.outputs[2],mp.inputs[0]); n.links.new(mp.outputs[0],cr.inputs[0]); cr.color_ramp.elements[0].color=rgb(sk[0]); cr.color_ramp.elements[1].color=rgb(sk[1]); n.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
    p='/home/claude/cabin/sky/%d.webp'%place
    if os.path.exists(p) and (not gr or name in('patience','threadneedle','newt','twinfox')):
        from PIL import Image; im=Image.open(p).convert('RGB'); q=OUT+'bg.png'; w,h=im.size; A=np.asarray(im.crop((int(w*.28),int(h*.22),int(w*.72),int(h*.78))).resize((1200,860)),float)/255; Y,X_=np.mgrid[0:860,0:1200]; t=ss(.1,.95,Y/860)[...,None]; H=hexc(sk[1])*(1-t)+hexc(sk[0])*t; g=np.exp(-(((X_-600)/430)**2+((Y-400)/330)**2))[...,None]; H=H*(.34+.75*g)*(.75+.5*fbm(np.stack([X_/260.,Y/190.,np.zeros_like(X_)],-1),1))[...,None]; A=np.clip(1-(1-np.clip(A*1.25,0,1))*(1-H),0,1); Image.fromarray((A*255).astype(np.uint8)).save(q); me=bpy.data.meshes.new('bg'); d=(f-co.location).normalized(); r=d.cross(Vector((0,0,1))).normalized(); u=r.cross(d); C=co.location+d*(D+R_*7); hw=(D+R_*7)*.66*52/cam.lens; hh=hw*.72; C+=r*cam.shift_x*36/cam.lens*(D+R_*7)+u*cam.shift_y*36/cam.lens*(D+R_*7); me.from_pydata([C+r*x*hw+u*y*hh for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',t) for i,t in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o=bpy.data.objects.new('bg',me); S.collection.objects.link(o); mt=bpy.data.materials.new('bg'); mt.use_nodes=True; t=mt.node_tree; t.nodes.clear(); I=t.nodes.new('ShaderNodeTexImage'); I.image=bpy.data.images.load(q); E=t.nodes.new('ShaderNodeEmission'); E.inputs[1].default_value=1.0; t.links.new(I.outputs[0],E.inputs[0]); O=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(E.outputs[0],O.inputs[0]); me.materials.append(mt); o.visible_diffuse=o.visible_glossy=False
    if gr:
        g=np.linspace(-1,1,150); X,Y=np.meshgrid(np.sign(g)*np.abs(g)**1.6*16*R_,np.sign(g)*np.abs(g)**1.6*16*R_,indexing='ij'); P=np.stack([X,Y,np.zeros_like(X)],-1).reshape(-1,3); rr=np.hypot(P[:,0],P[:,1])/R_; amp=dict(rock=.34,sand=.10,ice=.16,moss=.24,salt=.14,dust=.16,ash=.20,wet=.06)[gr[0]]; drop={'glider':1.15}.get(name,0)*R_; P[:,2]=lo[1]-c[1]+.03-drop+amp*R_*(fbm(P/R_,1.5)-.62)*ss(.2,1.6,rr)*(1+.5*ss(3,9,rr)*4)-amp*.06; F=[]; n_=150
        for i in range(n_-1):
            for j in range(n_-1): a=i*n_+j; F.append((a,a+n_,a+n_+1,a+1))
        me=bpy.data.meshes.new('g'); me.from_pydata(P.tolist(),[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('g',me); S.collection.objects.link(o); mt=bpy.data.materials.new('g'); mt.use_nodes=True; t=mt.node_tree; B=t.nodes['Principled BSDF']; no=t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.2/R_; no.inputs['Detail'].default_value=9; cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[0].color=rgb(gr[1]); cr.color_ramp.elements[1].color=tuple(.35*a+.65*b for a,b in zip(rgb(gr[2]),rgb(gr[1]))); tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],no.inputs[0]); t.links.new(no.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],B.inputs[0]); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.7; bu.inputs['Distance'].default_value=.06*R_; t.links.new(no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],B.inputs['Normal']); B.inputs['Roughness'].default_value={'wet':.12,'ice':.18,'salt':.4}.get(gr[0],.85); me.materials.append(mt)
        if gr[0]=='rock': cr.color_ramp.elements.new(.80).color=rgb('#ff5a10'); E=t.nodes.new('ShaderNodeValToRGB'); E.color_ramp.elements[0].position=.69; E.color_ramp.elements[1].position=.76; E.color_ramp.elements[1].color=(1,.16,.02,1); t.links.new(no.outputs[0],E.inputs[0]); t.links.new(E.outputs[0],B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value=5
    rs=np.random.default_rng(abs(hash(name))%999 if 0 else len(name)*7)
    for i in range(40):   # drifting motes
        p=Vector(rs.uniform(-1,1,3)*R_*v3(2.2,2.0,1.3)); 
        if p.length<R_*.9: continue
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=R_*(.003+.006*rs.random()**2),location=p); o=bpy.context.object; mt=bpy.data.materials.new('p'); mt.use_nodes=True; B=mt.node_tree.nodes['Principled BSDF']; B.inputs['Emission Color'].default_value=rgb(rim); B.inputs['Emission Strength'].default_value=3+5*rs.random(); o.data.materials.append(mt)
    def area(loc,size,e,col): L=bpy.data.lights.new('a','AREA'); L.size=size*R_; L.energy=e*R_*R_; L.color=rgb(col)[:3]; o=bpy.data.objects.new('a',L); S.collection.objects.link(o); o.location=Vector(loc)*R_; o.rotation_euler=(f-o.location).to_track_quat('-Z','Y').to_euler()
    ca,sa=cos(az),sin(az); w=lambda x,y,z:(x*ca-y*sa*-1 if 0 else x*ca+(-y)*sa*-1,x*sa+y*ca,z)
    area(w(-2.4,-2.4,2.8),1.6,125,key); area(w(2.8,2.2,1.6),1.5,210,rim); area(w(-2.6,2.4,.6),1.4,90,rim); area(w(2.2,-3,.2),2.2,26,key)
    S.render.image_settings.file_format='PNG'; S.render.filepath=OUT+('pv_' if PV else 'im_')+name+'.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    import pickle,time
    for nme in(sys.argv[1:] or ORDER):
        t=time.time(); M=ALL[nme][0](); pickle.dump(M,open(OUT+nme+'.pkl','wb')); a=time.time()-t; photograph(nme,M); print(nme,len(M),'pieces',sum(len(m['F']) for m in M),'tris',round(a),'s model',round(time.time()-t),'s all',flush=True)
