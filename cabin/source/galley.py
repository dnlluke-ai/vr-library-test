# The galley behind the cabin's back door, and the small blue lab past it.
# Drawn looking away from the cabin: x right, y up, -z ahead, the door at z=0. turn() then swings it half a turn into the ship.
import numpy as np, json, os, glob, random
from math import sin,cos,pi,hypot,atan2
B='/home/claude/vr-parts-g/'; CAB='/home/claude/vr-parts2/'; os.makedirs(B,exist_ok=True)
for f in glob.glob(B+'*'): os.remove(f)
src=open('/home/claude/cabin/src/rework.py').read().split('\n'); i0=next(i for i,l in enumerate(src) if l.startswith('def ear')); i1=next(i for i,l in enumerate(src) if l.startswith('def drop'))
OB={}; GR={'room':dict(movable=False,kind=None,moves_with=None,parts=[],matrix=np.eye(4).tolist()),'window_b':dict(movable=False,kind=None,moves_with=None,parts=[],matrix=np.eye(4).tolist())}; order=[]; IMG={}
v3=lambda *a:np.array(a,float); nrm=lambda v:v/(np.linalg.norm(v)+1e-12); R=random.Random(5)
exec('\n'.join(src[i0:i1])); k0=next(i for i,l in enumerate(src) if l.startswith('def smooth')); k1=next(i for i,l in enumerate(src) if l.startswith('xs=-1.52'))
exec('\n'.join(l for l in src[k0:k1])); write0=write
TURN=np.array([-1.,1.,-1.])
def room(n,T,skin,color,g='room',**k): write0(n,np.asarray(T)*TURN,g,skin,color,**k); GR[g]['parts'].append(n)
def grp(g,parts,kind=None,at=None,keep=None):
    al=np.concatenate([p[0].reshape(-1,3) for p in parts.values()]); lo,hi=al.min(0),al.max(0); c=np.array(at if at is not None else ((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2),float)
    M=np.eye(4); M[0,0]=M[2,2]=-1; M[:3,3]=c*TURN; GR[g]=dict(movable=True,kind=kind,moves_with=None,parts=list(parts),matrix=M.round(6).tolist())
    for n,p in parts.items(): write0(n,p[0]*TURN,g,p[1],p[2],uv=p[3] if len(p)>3 else None,crease=.6 if p[1] in('leather','ceramic') else .8)
def reuse(srcs,g,f,kind=None,at=None,skin={},color={}):   # borrow a cabin object: f maps its room position to a galley position (a rigid move)
    cab=json.load(open(CAB+'objects.json')); CO={o['name']:o for o in cab['objects']}; parts=[]; allp=[]
    o0=f(np.zeros((1,3)))[0]; A=np.stack([f(np.eye(3)[i:i+1])[0]-o0 for i in range(3)],1)
    for s,n in srcs.items():
        L=open(CAB+CO[s]['file']).read().split('\n'); out=[]; sc=np.linalg.norm(A[:,0])
        for l in L:
            if l[:2]=='v ': p=f(np.array([[float(q) for q in l.split()[1:4]]]))[0]; allp.append(p); p=p*TURN; out.append('v %.5f %.5f %.5f'%tuple(p))
            elif l[:2]=='vn': q=A@np.array([float(q) for q in l.split()[1:4]])/sc*TURN; out.append('vn %.4f %.4f %.4f'%tuple(q))
            else: out.append(l)
        open(B+n+'.obj','w').write('\n'.join(out)); OB[n]=dict(CO[s],name=n,file=n+'.obj',group=g,skin=skin.get(s,CO[s]['skin']),color=color.get(s,CO[s]['color'])); order.append(n); parts.append(n)
    P=np.array(allp); lo,hi=P.min(0),P.max(0); c=np.array(at if at is not None else ((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2)); M=np.eye(4); M[0,0]=M[2,2]=-1; M[:3,3]=c*TURN; GR[g]=dict(movable=True,kind=kind,moves_with=None,parts=parts,matrix=M.tolist())
STEEL='#7a7068'; PANEL='#5d5049'; EDGE='#8b8178'; BLK='#232225'; COP='#8f5f38'; AMB='#ffa445'; SKIN='#6c5b50'; INOX='#a8a099'; BLUE='#7fd4ff'
XL,XR,YC,ZF,ZL,ZE=-1.60,1.30,2.22,-3.62,-3.82,-6.05
# ---- faces: put an upright drawing (right, up, toward you) onto a wall
def on(T,o,e1,e2,e3): T=np.asarray(T); return np.array(o,float)+T[...,:1]*np.array(e1,float)+T[...,1:2]*np.array(e2,float)+T[...,2:3]*np.array(e3,float)
L_=lambda T,x=XL:on(T,(x,0,0),(0,0,-1),(0,1,0),(1,0,0))      # left wall: right = ahead, so u=-z
R_=lambda T,x=XR:on(T,(x,0,0),(0,0,1),(0,1,0),(-1,0,0))      # right wall: u=z
F_=lambda T,z=ZF:on(T,(0,0,z),(1,0,0),(0,1,0),(0,0,1))       # far wall: u=x
N_=lambda T,z=-.10:on(T,(0,0,z),(-1,0,0),(0,1,0),(0,0,-1))   # near wall, seen from inside: u=-x
pz=lambda P,a,b,c=0,c0=0:prism(P,a,b,c,'z',c0)
def rr(x0,y0,x1,y1,r,k=6,cs=None):   # rounded (k>1) or cut (k=1) rectangle, counter-clockwise, and a matching square loop
    P=[];Q=[]; rs_=cs or (r,)*4
    for (cx,cy,a0,r,X,Y) in((x0,y0,pi,rs_[0],1,1),(x1,y0,1.5*pi,rs_[1],-1,1),(x1,y1,0,rs_[2],-1,-1),(x0,y1,.5*pi,rs_[3],1,-1)):
        for i in range(k+1):
            a=a0+i/k*pi/2; P.append((cx+X*r+r*cos(a),cy+Y*r+r*sin(a))); Q.append(i/k)
    return np.array(P),np.array(Q)
def square(x0,y0,x1,y1,x0i,y0i,x1i,y1i,r,k=6,cs=None):   # the outer loop that pairs with rr()
    P,t=rr(x0i,y0i,x1i,y1i,r,k,cs); O=[]; n=k+1; C=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    for c in range(4):
        X,Y=C[c]
        for i in range(n):
            p=P[c*n+i]; s=i/k
            if s==.5 or k==1 and 0: O.append((X,Y)); continue
            vert=(c in(0,2))==(s<.5); O.append((X,p[1]) if vert else (p[0],Y))
    return np.array(O)
def loft(Ls):   # [(loop,height),..] joined ring by ring; the loops run counter-clockwise, outside first, heights toward you
    T=[]
    for (A,a),(C,c) in zip(Ls[:-1],Ls[1:]):
        n=len(A)
        for i in range(n):
            j=(i+1)%n; p,q,r,s=(*A[i],a),(*A[j],a),(*C[j],c),(*C[i],c); T+=[[p,q,r],[p,r,s]]
    return np.array(T,float)
def cap(P,h,up=True): return np.array([[(*P[a],h),(*P[b],h),(*P[c],h)] if up else [(*P[c],h),(*P[b],h),(*P[a],h)] for a,b,c in ear(P)],float)
def grow(P,d): return inset(P,-d)
def bolts(pts,r=.008,h=.005): return J(*[lathe([(r,0),(r*.8,h),(0,h)],(x,y,0),6,'z') for x,y in pts])
def plate(x0,y0,x1,y1,d0=0,d1=.014,c=.02,b=.005): return pz(cut(x0,y0,x1,y1,c),d0,d1,b)
def grid(x0,y0,x1,y1,nx,ny,seed,gap=.005,jit=.25,skip=None,c=.018,d=.014):   # a patchwork of hull plates with rivets
    r=random.Random(seed); xs=[x0]+[x0+(x1-x0)*(i+r.uniform(-jit,jit))/nx for i in range(1,nx)]+[x1]; P=[];Bo=[]
    for i in range(nx):
        ys=[y0]+[y0+(y1-y0)*(j+r.uniform(-jit,jit))/ny for j in range(1,ny)]+[y1]
        for j in range(ny):
            a=(xs[i]+gap,ys[j]+gap,xs[i+1]-gap,ys[j+1]-gap)
            if skip and skip(a): continue
            if a[2]-a[0]<.05 or a[3]-a[1]<.05: continue
            P.append(plate(*a,0,d+r.choice((0,0,.006)),min(c,.3*min(a[2]-a[0],a[3]-a[1])))); e=.022; Bo.append(bolts([(a[0]+e,a[1]+e),(a[2]-e,a[1]+e),(a[2]-e,a[3]-e),(a[0]+e,a[3]-e)])+v3(0,0,d))
    return J(*P),J(*Bo)
# ================================================================ shell
def slab(x0,y0,z0,x1,y1,z1): return box(x0,y0,z0,x1,y1,z1,0) if 0 else prism([(x0,-z1),(x1,-z1),(x1,-z0),(x0,-z0)],y0,y1,0,'y')
room('g_floor',J(slab(XL-.1,-.1,ZF,XR+.1,-.012,-.10),slab(-.44,-.1,ZL,.44,-.012,ZF)),'floor','#3c3632')
fp=[];r=random.Random(9)
for (x0,x1,z0,z1,nx,nz_) in((XL,XR,-.10,ZF,5,6),):
    for j in range(nz_):
        a,b=z0+(z1-z0)*j/nz_,z0+(z1-z0)*(j+1)/nz_; o=.5*(j%2)
        es=sorted({x0,x1,*[x0+(x1-x0)*(i+o)/nx for i in range(nx+1) if x0+.05<x0+(x1-x0)*(i+o)/nx<x1-.05]})
        for u,v in zip(es[:-1],es[1:]): fp.append(prism(cut(u+.004,-a+.004,v-.004,-b-.004,.014),-.012,0,.004,'y'))
room('g_floor_plates',J(*fp),'floor','#5a514b')
room('g_grate',J(*[box(-.42,-.012,ZF-.012-i*.019,.42,.004,ZF-.02-i*.019,.001) for i in range(10)],box(-.42,-.012,ZF-.002,.42,.006,ZF-.012,.002),box(-.42,-.012,ZL+.012,.42,.006,ZL+.002,.002)),'metal','#5a524c')
room('g_ceiling',J(slab(XL-.1,YC,ZF,XR+.1,YC+.1,-.10)),'wall','#3a332f')
cp,cb=grid(-XR,.12,-XL,-ZF,5,6,21,jit=.12); CE=lambda T,y=YC:on(T,(0,y,0),(-1,0,0),(0,0,-1),(0,-1,0)); room('g_ceiling_panels',CE(cp),'rust','#54463e')
room('g_ceiling_beams',J(*[box(XL,YC-.085,z-.05,XR,YC,z+.05,.014) for z in(-.62,-1.62,-2.62,-3.50)],box(-.12,YC-.05,-3.5,.10,YC,-.3,.01)),'rust','#4d4039')
# walls
room('g_left_low',slab(XL-.1,0,ZF,XL,.98,-.10),'wall','#3f3733')
t=.28; TL=lambda T:on(T,(XL,.98,0),(0,0,-1),(sin(t),cos(t),0),(cos(t),-sin(t),0)); VH=(1.95-.98)/cos(t); wx=XL+VH*sin(t)   # the window wall leans in
WU=(.78,2.72); WV=(.10,.80); Wr=(.13,.10,.20,.16); kw=6
W0,_=rr(WU[0],WV[0],WU[1],WV[1],0,kw,Wr); W0[:,0]+=(W0[:,1]-WV[0])*.16*np.interp(W0[:,0],WU,(1,-.25)); W1=grow(W0,.075); Wo=square(.10,0,-ZF,VH,WU[0]-.075,WV[0]-.075,WU[1]+.075,WV[1]+.075,0,kw,Wr)
room('g_window_wall',TL(loft([(Wo,0),(W1,0)])),'rust','#56483f','window_b')
room('g_window_frame',TL(loft([(W1,0),(grow(W0,.070),.050),(grow(W0,.055),.062),(grow(W0,.022),.062),(grow(W0,.012),.050),(grow(W0,.004),-.02)])),'rust','#7c6c60','window_b')
room('g_window_seal',TL(loft([(grow(W0,.004),-.02),(W0,-.03),(inset(W0,.018),-.045),(inset(W0,.022),-.10)])),'black',BLK,'window_b')
room('g_window_glass',TL(cap(inset(W0,.021),-.085)),'glass','#ffffff','window_b')
room('g_window_bolts',TL(bolts([tuple(p) for p in grow(W0,.038)[::3]],.010,.006)+v3(0,0,.062)),'metal','#8a8078','window_b')
room('g_left_top',J(slab(XL-.1,1.95,ZF,wx,YC,-.10),slab(XL-.25,.9,-.14,wx,YC,-.10)),'wall','#3f3733')
# near wall, seen when you look back at the cabin
OD=rr(-.56,-.01,.56,2.16,0,1,(.001,.001,.10,.10))[0]; room('g_near',N_(loft([(square(-XR,-.01,-XL,YC,-.56,-.01,.56,2.16,0,1,(.001,.001,.10,.10)),0),(OD,0)]),-.13),'wall','#423a35')
room('g_near_reveal',N_(loft([(OD,0),(inset(OD,.03),-.01),(inset(OD,.045),-.035)]),-.13),'rust','#6a5a50')
# far wall and its heavy doorway
DC=(.03,.03,.24,.24); D0=rr(-.43,.015,.43,1.98,0,4,DC)[0]; FW=square(XL,-.01,XR,YC,-.43,.015,.43,1.98,0,4,DC)
room('g_far',F_(loft([(FW,0),(grow(D0,.19),0)])),'rust','#54473f')
room('g_far_frame',F_(loft([(grow(D0,.19),0),(grow(D0,.178),.055),(grow(D0,.160),.070),(grow(D0,.095),.070),(grow(D0,.085),.058),(grow(D0,.075),.100),(grow(D0,.060),.115),(grow(D0,.022),.115),(grow(D0,.008),.100),(D0,.02)])),'rust','#76655a')
room('g_far_seal',F_(loft([(D0,.02),(inset(D0,.012),.005),(inset(D0,.012),-.05),(D0,-.065),(D0,-.20)])),'metal','#4a423d')
fb_=[(sx*(.43+.128),y) for sx in(-1,1) for y in np.linspace(.15,1.72,8)]+[(x,1.98+.128) for x in(-.15,0,.15)]; room('g_far_bolts',F_(bolts(fb_,.011,.007))+v3(0,0,.070),'metal','#8d8278')
room('g_far_latches',J(*[F_(pz(cut(s*.645-.045,y-.07,s*.645+.045,y+.07,.015),.0,.045,.008)) for s in(-1,1) for y in(.55,1.05,1.62)],*[F_(tube([(s*.62,y-.05,.05),(s*.62,y-.05,.085),(s*.62,y+.05,.085),(s*.62,y+.05,.05)],.009,6,3)) for s in(-1,1) for y in(.55,1.05,1.62)]),'rust','#62544a')
# the bulkhead you step through: a leaning steel arch with light strips
AR=[(.60,0),(.57,.40),(.72,.92),(.72,1.50),(.58,1.92),(.34,2.10),(0,2.12)]; out=[(0,YC),(XR,YC),(XR,0)]
def arch(s,a,b,c,g=0): P=[(x+g,y) if i<6 else (x,y-0) for i,(x,y) in enumerate(AR)]; P=[(x,y+(g*.6 if i>=4 else 0)) for i,(x,y) in enumerate(P)]; q=P+[(0,YC),(1.66,YC),(1.66,0)]; q=[(min(x,(XR if s>0 else -XL)-.001),y) for x,y in q]; return prism([(s*x,y) for x,y in q],a,b,c,'z',c)
room('g_arch',J(arch(1,-.46,-.24,.022),arch(-1,-.46,-.24,.022),arch(1,-.50,-.20,.012,.055),arch(-1,-.50,-.20,.012,.055)),'rust','#6b5b51')
def strip(s,x0,y0,x1,y1,w,z0,z1,b=.004): d=nrm(np.array([x1-x0,y1-y0])); n=np.array([-d[1],d[0]])*w/2; P=[np.array((x0,y0))-n,np.array((x0,y0))+n,np.array((x1,y1))+n,np.array((x1,y1))-n]; return prism([(s*p[0],p[1]) for p in P],z0,z1,b,'z',0)
room('g_arch_lights',J(strip(-1,.668,.22,.712,.50,.032,-.21,-.190),strip(1,.668,.22,.712,.50,.032,-.21,-.190),strip(-1,.668,.22,.712,.50,.032,-.512,-.49),strip(1,.668,.22,.712,.50,.032,-.512,-.49)),'light_amber',AMB)
room('g_arch_handles',J(*[tube([(s*.84,y0,z),(s*.84,y0,z+d),(s*.84,y1,z+d),(s*.84,y1,z)],.013,8,4) for s in(-1,1) for (y0,y1,z,d) in((.95,1.25,-.20,.05),(.95,1.25,-.50,-.05))]),'black',BLK)
ab=[(s*x,y) for s in(-1,1) for x,y in((.70,.12),(.80,.72),(.86,1.40),(.80,1.85),(.52,2.16))]; room('g_arch_bolts',J(bolts(ab,.012,.007)+v3(0,0,-.20),rotY(bolts(ab,.012,.007),pi)+v3(0,0,-.50)),'metal','#8d8278')
# left wall trim
pl,bo=grid(.52,.02,-ZF-.02,.93,5,1,31); room('g_left_panels',L_(pl),'rust','#55473f')
pl,bo2=grid(2.95,.03,-ZF-.02,VH-.02,1,2,35); room('g_left_plates',TL(pl),'rust','#5a4c43','window_b'); pl,bo3=grid(.52,.03,.66,VH-.02,1,3,36); room('g_left_plates2',TL(pl),'rust','#5a4c43','window_b')
fp1,fb1=grid(XL+.02,.95,-.66,YC-.1,2,3,41); fp2,fb2=grid(.66,.93,XR-.02,YC-.1,2,3,43); room('g_far_panels',J(F_(fp1),F_(fp2)),'rust','#55473f')
room('g_bolts',J(TL(bo2),TL(bo3),F_(fb1),F_(fb2),CE(cb)),'metal','#80756b')
# ================================================================ booth
cen=v3(-.87,0,-2.86); RB=.55
def path():
    P=[];N=[]; 
    for z in np.arange(-.70,-2.86,-.02): P.append((-1.42,z));N.append((1,0))
    for a in np.linspace(0,pi/2,44): P.append((cen[0]-RB*cos(a),cen[2]-RB*sin(a)));N.append((cos(a),sin(a)))
    for x in np.arange(-.865,-.715,.02): P.append((x,cen[2]-RB));N.append((0,1))
    return np.array(P),np.array(N)
PP,PN=path(); S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PP,axis=0),axis=1))]; LEN=S_[-1]
def sweep(prof,pinch=0,seams=6,round_=.05,off=0,mid=None):   # prof(s01)->[(inward,y)], closed loop; leather puckers in at each seam and rounds off at the ends
    pr=np.array(prof,float); c=pr.mean(0) if mid is None else np.array(mid); rg=[]; ss_=[]
    sm=np.linspace(0,LEN,seams+1)[1:-1]; extra=np.concatenate([s+np.array([-.010,-.004,0,.004,.010]) for s in sm]) if pinch else []; en=round_*(1-np.cos(np.linspace(0,pi/2,6))); ss_=np.unique(np.r_[S_[::2],extra,en,LEN-en].round(4)); ss_=ss_[(ss_>=0)&(ss_<=LEN)]
    for s in ss_:
        p=np.array([np.interp(s,S_,PP[:,k]) for k in(0,1)]); n=nrm(np.array([np.interp(s,S_,PN[:,k]) for k in(0,1)])); q=pr.copy(); d=min(abs(s-a) for a in sm) if len(sm) else 9
        e=min(s,LEN-s); f=1 if e>=round_ else .55+.45*np.sqrt(max(0,1-(1-e/round_)**2)); g=1-pinch*np.exp(-(d/.007)**2)-.35*pinch*np.exp(-(d/.05)**2); q=c+(q-c)*f; q=c+(q-c)*np.array([1-(1-g)*.5,g]) if pinch else q
        rg.append([(p[0]+n[0]*a,b,p[1]+n[1]*a) for a,b in q])
    T=[]; rg=np.array(rg); m=len(pr)
    for a,b in zip(rg[:-1],rg[1:]):
        for j in range(m): k=(j+1)%m; T+=[[a[j],a[k],b[k]],[a[j],b[k],b[j]]]
    T=np.array(T); 
    for r_,sg in((rg[0],1),(rg[-1],-1)):
        cc=r_.mean(0); T=np.concatenate([T,[[cc,r_[(j+1)%m],r_[j]] if sg>0 else [cc,r_[j],r_[(j+1)%m]] for j in range(m)]])
    v=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*(T.mean(1))).sum(); return T if v>0 else T[:,::-1]
def rloop(P,k=4,r=.05):   # soften a profile's corners
    P=[np.array(p,float) for p in P]; o=[]
    for i,p in enumerate(P):
        a,b=P[i-1],P[(i+1)%len(P)]; u,v=nrm(a-p),nrm(b-p); d=min(r,.45*np.linalg.norm(a-p),.45*np.linalg.norm(b-p)); s,e=p+u*d,p+v*d
        for j in range(k+1): w=j/k; o.append((1-w)**2*s+2*w*(1-w)*p+w*w*e)
    return np.array(o)
LEA='#5a2b1b'
seatp=rloop([(.00,.325),(.475,.325),(.490,.455),(.25,.492),(.00,.468)],4,.045); room('g_booth_seat',sweep(seatp,.10,7,.06,mid=(.25,.36)),'leather',LEA,crease=.35)
backp=rloop([(-.165,.36),(-.02,.36),(.060,.50),(.045,.66),(.015,.84),(-.045,.925),(-.15,.925)],4,.05); room('g_booth_back',sweep(backp,.12,7,.06,mid=(-.09,.62)),'leather',LEA,crease=.35)
room('g_booth_base',sweep([(-.16,.0),(.40,.0),(.40,.05),(.43,.06),(.43,.30),(.41,.33),(-.16,.33)],0,0,.001),'rust','#4c3f38',crease=.8)
ribs=[]
for s in np.arange(.15,LEN-.1,.30): p=[np.interp(s,S_,PP[:,k]) for k in(0,1)]; n=nrm(np.array([np.interp(s,S_,PN[:,k]) for k in(0,1)])); a=atan2(-n[1],n[0]); ribs.append(rotY(box(.425,.07,-.018,.442,.30,.018,.004),a)+v3(p[0],0,p[1]))
room('g_booth_ribs',J(*ribs),'metal','#4f443d')
# table
TX,TZ=-.60,-1.95
room('g_table_top',lathe([(.377,.742),(.372,.7385),(.20,.7385),(0,.7385)],(TX,0,TZ),56),'wood','#5d4334')
room('g_table_rim',lathe([(.376,.742),(.392,.744),(.402,.738),(.405,.726),(.402,.706),(.392,.700),(.10,.694),(0,.694)][::-1],(TX,0,TZ),56),'metal','#8b7b6c')
room('g_table_leg',lathe([(.20,0),(.205,.010),(.195,.020),(.12,.042),(.075,.070),(.066,.085),(.066,.40),(.072,.405),(.072,.425),(.058,.430),(.058,.66),(.11,.694)],(TX,0,TZ),40),'metal','#85766a')
# ================================================================ kitchen
CX,CY=.64,.905; zN,zE=-.66,ZF+.02
SK=(.72,2.28,1.12,2.86); sk0=rr(*SK,.05,5)[0]
top=square(CX,-zN,XR,-zE,*SK,.05,5); nc=.13
top=np.array([(x,y) for x,y in top]); top[(top[:,0]==CX)&(top[:,1]==-zN)]+=np.array([nc*.5,nc*.5]); 
Y_=lambda T:on(T,(0,0,0),(1,0,0),(0,0,-1),(0,1,0))
fr=[]; lo=[(top,CY-.045),(top,CY-.010),(inset(top,.007),CY),(grow(sk0,.022),CY),(grow(sk0,.018),CY+.004),(grow(sk0,.006),CY+.004),(sk0,CY-.004),(inset(sk0,.012),CY-.155),(inset(sk0,.035),CY-.165)]
room('g_counter_top',J(Y_(loft(lo[:4])),prism(top,CY-.05,CY-.045,0,'y')),'metal','#82766c')
room('g_sink',J(Y_(loft(lo[3:])),Y_(cap(inset(sk0,.035),CY-.165)),lathe([(.030,CY-.164),(.026,CY-.161),(0,CY-.163)],(.92,0,-2.57),16)),'metal',INOX)
room('g_counter_body',J(prism([(CX+.05,-zN+.06),(CX+.10,-zN+.02),(XR,-zN+.02),(XR,-zE),(CX+.05,-zE)],.085,CY-.17,0,'y'),prism([(CX+.05,-zN+.06),(CX+.10,-zN+.02),(XR,-zN+.02),(XR,2.2),(CX+.05,2.2)],CY-.17,CY-.05,0,'y'),box(CX+.05,CY-.17,-2.26,CX+.065,CY-.05,zE,.001),box(CX+.11,0,zE,XR,.085,zN-.06,.004)),'rust','#3f352f')
K=lambda T:R_(T,CX+.05); D=[];H_=[];LS=[];HB=[]
def door(z0,z1,y0,y1,c=.018): D.append(K(pz(cut(z0+.005,y0+.005,z1-.005,y1-.005,c),0,.026,.007))); D.append(K(pz(cut(z0+.035,y0+.035,z1-.035,y1-.035,.012),.026,.031,.004)))
def light(z,y,w,tilt=0,d=.031): H_.append(K(on(box(-w/2-.022,-.022,0,w/2+.022,.022,.016,.005),(z,y,d),(cos(tilt),sin(tilt),0),(-sin(tilt),cos(tilt),0),(0,0,1)))); LS.append(K(on(box(-w/2,-.010,0,w/2,.010,.010,.003),(z,y,d+.012),(cos(tilt),sin(tilt),0),(-sin(tilt),cos(tilt),0),(0,0,1))))
def pull(z,y,w=.15,h=.055): HB.append(K(loft([(rr(z-w/2,y-h/2,z+w/2,y+h/2,.012,2)[0],.031),(rr(z-w/2+.004,y-h/2+.004,z+w/2-.004,y+h/2-.004,.010,2)[0],.046),(rr(z-w/2+.012,y-h/2+.012,z+w/2-.012,y+h/2-.012,.008,2)[0],.046),(rr(z-w/2+.016,y-h/2+.016,z+w/2-.016,y+h/2-.016,.006,2)[0],.030)]))); HB.append(K(box(z-w/2+.02,y-.005,.034,z+w/2-.02,y+.009,.048,.003)))
door(-3.57,-3.02,.10,.735);door(-3.57,-3.02,.745,.85,.012);light(-3.295,.66,.20);light(-3.16,.15,.12)
door(-3.00,-2.56,.10,.85);door(-2.55,-2.11,.10,.85);light(-2.64,.60,.0001+.10,pi/2);light(-2.47,.60,.10,pi/2)
door(-2.09,-1.45,.60,.85);pull(-1.77,.725);door(-2.09,-1.45,.10,.59);light(-1.77,.50,.22)
door(-1.43,-.75,.60,.85);pull(-1.09,.725);door(-1.43,-.75,.10,.59);light(-1.09,.48,.26,-.0)
room('g_doors',J(*D),'rust','#5f5047'); room('g_strip_mounts',J(*H_),'black','#2c2724'); room('g_strips',J(*LS),'light_amber',AMB); room('g_pulls',J(*HB),'black','#1f1d1f')
NE=lambda T:on(T,(0,0,zN-.02),(1,0,0),(0,1,0),(0,0,1)); room('g_counter_end',J(NE(pz(cut(.76,.10,1.02,.84,.02),0,.018,.006)),NE(pz(cut(1.03,.10,1.285,.84,.02),0,.012,.006))),'rust','#574941')
# tap
tp=v3(1.20,CY,-2.57); room('g_tap',J(lathe([(.030,0),(.030,.012),(.020,.018),(.018,.10),(.013,.108)],tp,18),tube([tp+v3(0,.09,0),tp+v3(0,.24,0),tp+v3(-.03,.31,0),tp+v3(-.10,.335,0),tp+v3(-.17,.30,0),tp+v3(-.19,.24,0),tp+v3(-.192,.205,0)],.0115,12,5),lathe([(.0115,0),(.015,.002),(.015,.03),(.011,.034)],tp+v3(-.192,.178,0),14),tube([tp+v3(0,.055,.015),tp+v3(0,.058,.045),tp+v3(-.005,.072,.085)],.0065,8,3),lathe([(.018,0),(.018,.09),(.010,.10),(.008,.115),(0,.117)],tp+v3(.01,0,.16),14),tube([tp+v3(.01,.112,.16),tp+v3(-.04,.116,.16)],.005,6,1)),'metal',INOX,crease=.6)
# stove
SX0,SX1,SZ0,SZ1=.70,1.16,-1.50,-.92; stv=v3(.97,CY+.014,-1.15)
room('g_stove',J(box(SX0,CY-.01,SZ0,SX1,CY+.014,SZ1,.007)),'metal','#4a433f')
gr_=[]
for cz_,cx_ in((-1.15,.97),(-1.385,1.02)):
    rr_=.125 if cz_>-1.3 else .07
    for a in range(4 if rr_>.1 else 4): d=v3(cos(a*pi/2+pi/4),0,sin(a*pi/2+pi/4)); gr_.append(tube([v3(cx_,CY+.052,cz_)+d*.032,v3(cx_,CY+.052,cz_)+d*rr_,v3(cx_,CY+.014,cz_)+d*(rr_+.006)],.0055,6,2))
    gr_.append(torus((cx_,CY+.046,cz_),rr_,.0055,'y',28,6)); gr_.append(lathe([(.055 if rr_>.1 else .036,0),(.055 if rr_>.1 else .036,.014),(.040 if rr_>.1 else .026,.018),(.030 if rr_>.1 else .02,.026),(0,.027)],(cx_,CY+.014,cz_),24))
room('g_grate_irons',J(*gr_),'black','#1b1a1c')
kn=[lathe([(.016,0),(.018,.004),(.016,.020),(.012,.024),(0,.024)],(SX0+.045,CY+.014,z),16) for z in(-1.02,-1.10,-1.18,-1.26)]; room('g_knobs',J(*kn,*[box(SX0+.043,CY+.037,z-.014,SX0+.047,CY+.042,z+.014,.001) for z in(-1.02,-1.10,-1.18,-1.26)]),'black','#201e20')
room('g_flame_glow',lathe([(.045,0),(.075,.012)],(.97,CY+.034,-1.15),16),'light_blue','#3f8fff')   # bake only
# back wall: copper plates, rail, shelves
pl,bo=grid(zE+.03,CY+.02,-.55,1.66,6,1,51,jit=.2); room('g_splash',R_(pl),'rust','#80523a'); room('g_splash_bolts',R_(bo),'metal','#8a7a6c')
room('g_right_wall',J(slab(XR,0,ZF,XR+.1,YC,-.10)),'wall','#3f3733'); pl,bo=grid(zE+.03,1.67,-.52,YC-.09,5,1,53); room('g_right_panels',R_(pl),'rust','#55473f')
room('g_rail',J(tube([(1.215,1.60,-2.95),(1.215,1.60,-.62)],.0095,10,1),*[tube([(1.30,1.60,z),(1.215,1.60,z)],.008,8,1) for z in(-2.9,-2.2,-1.55,-.66)]),'metal','#8c7a69')
SH=(1.13,1.345); room('g_spice_shelf',J(box(SH[0],SH[1]-.030,-1.62,XR,SH[1],-.72,.007),box(SH[0]-.006,SH[1]-.036,-1.625,SH[0]+.012,SH[1]+.010,-.715,.004)),'metal','#6d5e53'); room('g_spice_light',box(SH[0]+.03,SH[1]-.046,-1.50,SH[0]+.075,SH[1]-.029,-.84,.004),'light_amber',AMB)
UX,UY0,UY1=.93,1.70,2.17
room('g_uppers',J(box(UX+.02,UY0,-2.90,XR,UY1,-1.50,.008),box(UX-.0,UY0-.035,-2.91,XR,UY0,-1.49,.010)),'rust','#4f423a')
UD=[];UH=[]
for a,b in((-2.885,-2.205),(-2.195,-1.515)): U=lambda T:R_(T,UX+.02); UD+= [U(pz(cut(a+.004,UY0+.01,b-.004,UY1-.01,.025),0,.024,.008)),U(pz(cut(a+.05,UY0+.055,b-.05,UY1-.055,.015),.024,.029,.005))]; h=(a+b)/2+(.18 if a<-2.3 else -.18); UH.append(U(tube([(h-.10,UY0+.075,.026),(h-.10,UY0+.075,.055),(h+.10,UY0+.075,.055),(h+.10,UY0+.075,.026)],.009,8,4)))
room('g_upper_doors',J(*UD),'rust','#65564b'); room('g_upper_handles',J(*UH),'black','#1f1d1f'); room('g_upper_light',J(box(UX+.03,UY0-.052,-2.70,UX+.085,UY0-.034,-1.62,.004)),'light_amber',AMB)
room('g_open_shelf',J(box(.94,1.80,-1.47,XR,1.835,-.52,.010),box(.93,1.79,-1.475,.952,1.852,-.515,.005),*[box(1.10,1.70,z-.012,XR,1.80,z+.012,.004) for z in(-1.3,-.7)]),'metal','#665a50')
room('g_oven_box',J(box(.96,1.60,-3.56,XR,1.98,-2.98,.022),R_(pz(cut(-3.53,1.64,-3.14,1.94,.02),0,.012,.005),.96),box(.90,1.565,-3.57,XR,1.60,-2.96,.008)),'rust','#6f6055'); room('g_oven_bits',J(R_(tube([(-3.10,1.68,.0),(-3.10,1.68,.035),(-3.10,1.90,.035),(-3.10,1.90,.0)],.008,8,3),.96),*[R_(lathe([(.014,0),(.012,.016),(0,.016)],(-3.04,y,0),14,'z'),.96) for y in(1.72,1.79,1.86)]),'black','#1f1d1f')
# monitor and a little rack right of the doorway
MX,MY=.80,1.33; m0=rr(MX-.155,MY-.135,MX+.155,MY+.135,.028,4)[0]; room('g_monitor',F_(loft([(grow(m0,.035),.014),(grow(m0,.032),.055),(grow(m0,.022),.066),(grow(m0,.004),.066),(m0,.058)])),'rust','#50453e'); room('g_monitor_screen',F_(cap(m0,.060)),'screen','#0a1a22')
# ================================================================ overhead
room('g_left_shelf',J(box(wx-.02,1.930,-3.55,-1.06,1.958,-.56,.007),box(-1.075,1.915,-3.55,-1.05,1.975,-.56,.005),*[box(wx-.01,1.87,z-.012,-1.16,1.93,z+.012,.003) for z in(-.8,-1.75,-2.7,-3.4)]),'metal','#62564d')
def soffit(x0,x1,z0,z1): return J(box(x0,YC-.13,z0,x1,YC-.02,z1,.020),box(x0+.03,YC-.155,z0+.05,x1-.03,YC-.13,z1-.05,.010)),box(x0+.055,YC-.168,z0+.08,x1-.055,YC-.153,z1-.08,.005)
a,al=soffit(-.98,-.64,-2.10,-.75); b_,bl=soffit(.52,.74,-3.35,-2.55); c_,cl=soffit(-.98,-.64,-3.35,-2.45); room('g_soffits',J(a,b_,c_),'rust','#5f5148'); room('g_soffit_lights',J(al,bl,cl),'light_amber','#ffcf98')
pp=[]
for (x,y,rad,col) in((-.50,2.12,.032,0),(-.42,2.15,.022,0),(.30,2.13,.030,0),(.40,2.16,.020,0),(.22,2.165,.016,0)): pp.append(tube([(x,y,-.52),(x,y-.01,-1.5),(x+.01,y,-2.4),(x,y,-3.3),(x+(.06 if x>0 else -.08),y-.03,-3.5),(x+(.30 if x>0 else -.34),y-.10,-3.56)],rad,10,4))
for x,rad in((-.50,.032),(.30,.030)):
    for z in(-1.05,-2.1,-3.05): pp.append(lathe([(rad,-.022),(rad+.010,-.020),(rad+.010,.020),(rad,.022)],(x,2.12 if x<0 else 2.13,z),14,'z'))
room('g_pipes',J(*pp),'copper','#7a5136',crease=.5)
pq=[tube([(-1.10,2.15,-.56),(-1.12,2.13,-2.0),(-1.10,2.14,-3.5)],.026,8,4),tube([(-1.20,2.17,-.56),(-1.20,2.17,-3.5)],.018,8,1),tube([(-.76,1.96,-3.56),(-.76,1.90,-3.52),(-.78,1.84,-3.50),(-1.0,1.84,-3.50),(-1.2,1.86,-3.48)],.016,8,4),tube([(1.24,2.10,-.56),(1.24,2.09,-3.5)],.024,8,1)]
ex_=1.20; pq+=[tube([(ex_,0,-.56),(ex_,.34,-.56),(ex_,.44,-.555),(ex_,.50,-.57),(ex_,.53,-.63)],.050,14,4),lathe([(.05,0),(.064,.004),(.064,.045),(.05,.05)],(ex_,.05,-.56),16),lathe([(.05,0),(.064,.004),(.064,.045),(.05,.05)],(ex_,.30,-.56),16),tube([(1.07,0,-.57),(1.07,.62,-.57),(1.07,.68,-.60),(1.07,.69,-.66)],.018,8,4)]
room('g_pipes2',J(*pq),'metal','#6d5846',crease=.5)
cabl=[tube([(x0,2.10,z),( (x0+x1)/2,2.02-dz,z-.15),(x1,2.12,z-.3)],.006,6,6) for x0,x1,z,dz in((-.98,-.55,-.66,0),(-.6,-.2,-2.3,.02),(.1,.5,-.7,.0),(.45,.9,-1.2,.03),(-1.05,-.6,-2.2,.03))]; room('g_cables',J(*cabl),'black','#18171a')
# lantern bracket
room('g_bracket',J(box(-1.47,1.235,-.66,-1.28,1.255,-.53,.004),box(-1.47,1.10,-.60,-1.455,1.24,-.585,.003),tube([(-1.46,1.11,-.593),(-1.36,1.16,-.593),(-1.31,1.235,-.593)],.006,6,3)),'metal','#4f453e')
# the door to the lab: a heavy leaf that slides into the wall, and the glow that comes through when it is open
dq=lambda d:rr(-.455+d,.0+d,.455-d,2.0-d,0,4,[max(.004,r-d*.6) for r in(.02,.02,.25,.25)])[0]; DF=lambda T:F_(T,-3.735)
lf=[loft([(dq(0),.0),(dq(.006),.026),(dq(.05),.026),(dq(.058),.018),(dq(.085),.018),(dq(.095),.030)]),cap(dq(.095),.030)]; lf=J(DF(J(*lf)),DF(rotY(J(*lf),pi)+v3(0,0,-.03)))
ribs_=J(*[box(-.33,y,.028,.33,y+.05,.040,.006) for y in(.30,.62,1.28,1.60)]); hd=J(*[tube([(.24,.92,.03),(.24,.92,.055),(.24,1.14,.055),(.24,1.14,.03)],.011,8,3)])
fx_=lambda T:J(DF(T),DF(rotY(T,pi)+v3(0,0,-.03)))
GR['galley_door']=dict(movable=False,kind='slider',moves_with=None,parts=['gd_leaf','gd_ribs','gd_handle','gd_light'],matrix=np.eye(4).tolist())
for n,T,sk,c in(('gd_leaf',lf,'rust','#67574c'),('gd_ribs',fx_(ribs_),'rust','#7c6b5e'),('gd_handle',fx_(hd),'black','#1f1d1f'),('gd_light',fx_(J(box(-.20,1.02,.028,.06,1.045,.036,.003))),'light_blue','#7fd8ff')): write0(n,T*TURN,'galley_door',sk,c)
room('g_lab_glow',F_(cap([(-.42,.02),(.42,.02),(.42,1.8),(-.42,1.8)],-.19)),'light_blue','#9fd8ff')
# ================================================================ things you can pick up
T1=.744
def jar(c,r,h,fill,lid,g=None):   # glass-look spice jar: dark wall, coloured contents, steel lid
    body=lathe([(0,0),(r*.94,0),(r,.006),(r,h*.70),(r*.99,h*.71)],c,20); gl=lathe([(r*.99,h*.71),(r,h*.72),(r,h*.84),(r*.86,h*.90)],c,20); ld=lathe([(r*.88,h*.88),(r*.96,h*.88),(r*.97,h*.90),(r*.97,h*.985),(r*.92,h),(0,h)],c,20); return body,gl,ld
def jarg(n,c,r,h,fill,lid='#8f8377'): a,b,d=jar(c,r,h,fill,lid); grp(n,{n+'_fill':(a,'ceramic',fill),n+'_neck':(b,'glass_brown','#3a2c24'),n+'_lid':(d,'metal',lid)})
for i,(z,f) in enumerate(((-1.52,'#7c4220'),(-1.36,'#62301c'),(-1.20,'#8a5c2e'),(-1.00,'#6c2c1a'))): jarg(f'spice_{i+1}',(1.215,SH[1],z),.045+.006*(i==3),.135+.02*(i==3),f)
jarg('pepper_jar',(1.10,CY,-1.66),.042,.165,'#6e2a1a'); jarg('chili_jar',(1.18,CY,-1.57),.040,.150,'#80421f')
for i,(z,r,h,c) in enumerate(((-1.34,.065,.22,'#4a3830'),(-1.12,.060,.20,'#6a4a30'),(-.90,.072,.24,'#3b3330'))): 
    a,b_,d=jar((1.10,1.835,z),r,h,c,''); grp(f'shelf_jar_{i+1}',{f'shelf_jar_{i+1}_body':(a,'glass_brown',c),f'shelf_jar_{i+1}_neck':(b_,'glass_brown','#2f2622'),f'shelf_jar_{i+1}_lid':(d,'metal','#7d7268')})
for i,(z,r,h,c,sk) in enumerate(((-1.34,.055,.17,'#6b4b34','copper'),(-1.02,.045,.14,'#40383a','ceramic'),(-1.9,.05,.16,'#8a5f3a','copper'),(-2.35,.055,.15,'#4a4240','ceramic'))): grp(f'high_tin_{i+1}',{f'high_tin_{i+1}':(lathe([(0,0),(r*.96,0),(r,.005),(r,h*.8),(r*.8,h*.9),(r*.55,h*.92),(r*.55,h),(0,h)],(-1.19,1.958,z),20),sk,c)})
# steel mugs on hooks
def mug(c,r=.042,h=.085,a=0): t_=J(lathe([(0,0),(r*.92,0),(r,.006),(r,h),(r-.003,h),(r-.004,.008),(0,.008)],(0,0,0),24),tube([(r-.002,h*.82,0),(r+.026,h*.80,0),(r+.030,h*.45,0),(r+.016,h*.22,0),(r-.002,h*.20,0)],.0050,7,4)); return rotY(t_,a)+np.array(c,float)
hk=[]
for i,(z,r,h) in enumerate(((-2.72,.046,.090),(-2.45,.050,.088),(-2.08,.046,.095))):
    hk.append(tube([(1.215,1.609,z),(1.206,1.614,z),(1.200,1.604,z),(1.202,1.575,z),(1.192,1.560,z),(1.180,1.566,z),(1.178,1.575,z)],.0028,6,3)); m=mug((0,-h*.5,0),r,h,0); m=rotax(m,(0,0,1),pi/2+.25,(0,0,0)); hi_=m[...,1].max(); m=m+v3(1.192-.0,1.570-hi_+.008,z); m=rotY(m,(.35,-.3,.2)[i],(1.192,0,z)); grp(f'steel_mug_{i+1}',{f'steel_mug_{i+1}':(m,'metal',('#9b9086','#8d8176','#a3978a')[i])},'hang')
room('g_hooks',J(*hk),'metal','#8c7a69')
# kettle: squat steel body, black lid knob, looped handle
kc=v3(stv[0],CY+.0585,stv[2]); kb=lathe([(0,0),(.098,0),(.106,.006),(.110,.025),(.106,.09),(.092,.135),(.070,.158),(.064,.160)],kc,36); kl=lathe([(.064,.160),(.066,.164),(.050,.174),(.018,.180),(.012,.182)],kc,28); kk=lathe([(.010,.180),(.012,.190),(.022,.198),(.023,.206),(.016,.214),(0,.215)],kc,18)
kh=tube([kc+v3(0,.120,.096),kc+v3(0,.20,.125),kc+v3(0,.262,.095),kc+v3(0,.268,.02),kc+v3(0,.245,-.035)],.0115,10,6); ks=tube([kc+v3(-.055,.075,-.075),kc+v3(-.075,.105,-.105),kc+v3(-.088,.150,-.125)],.015,10,4)
grp('kettle',{'kettle_body':(J(kb,ks,kl),'metal','#9a8d80'),'kettle_grip':(J(kk,kh),'black','#1b1a1c')})
# board, bowl, fruit, plant, canister
grp('cutting_board',{'cutting_board':(J(prism(rr(.70,1.64,.98,2.10,.02,3)[0],CY+.0005,CY+.0225,.003,'y',.002)),'wood','#a5713f')})
bc_=v3(.90,CY,-3.33); grp('fruit_bowl',{'fruit_bowl':(lathe([(0,.0),(.055,0),(.058,.008),(.060,.012),(.105,.045),(.135,.085),(.139,.092),(.134,.092),(.100,.052),(.055,.020),(0,.018)],bc_,36),'copper','#8a5c3a')})
def fruit(c,r,s): 
    T=lathe([(r*sin(a)*(1+.03*sin(3*a)),-r*.94*cos(a)) for a in np.linspace(0,pi,11)],(0,0,0),18); T=J(T,lathe([(r*.10,r*.90),(r*.16,r*1.12),(r*.06,r*1.0),(0,r*.95)],(0,0,0),8)); return rotax(rotY(T,s),(1,0,.3),.5*sin(s*3),(0,0,0))+np.array(c,float)
for i,(dx,dy,dz_,c) in enumerate(((-.052,.062,.030,'#9a1f12'),(.050,.064,.034,'#a8280f'),(.002,.062,-.054,'#8b1a14'),(.0,.118,.006,'#b0301a'))): grp(f'fruit_{i+1}',{f'fruit_{i+1}':(fruit(bc_+v3(dx,dy,dz_),.040,i*2.1),'paint_white',c)})
pcx=v3(1.08,CY,-3.10); grp_pot=lathe([(0,0),(.050,0),(.052,.004),(.066,.100),(.070,.102),(.070,.112),(.064,.112),(.060,.096),(0,.096)],pcx,28)
def bas(P): return (P-v3(.835,.85,-3.405))*np.array([1,1.05,1])*.68+pcx+v3(0,.085,0)
reuse({'bonsai_trunk':'basil_stem','bonsai_leaves':'basil_leaves'},'basil',bas,'plant',color={'bonsai_trunk':'#4b6a2c','bonsai_leaves':'#4f8a2c'}); write0('basil_pot',grp_pot*TURN,'basil','copper','#9a7350'); GR['basil']['parts'].append('basil_pot'); M=np.array(GR['basil']['matrix']); M[:3,3]=pcx*TURN; GR['basil']['matrix']=M.tolist()
grp('copper_caddy',{'copper_caddy':(lathe([(0,0),(.050,0),(.053,.005),(.053,.13),(.050,.135),(.056,.137),(.056,.155),(.030,.166),(.010,.168),(.012,.180),(0,.183)],(1.13,CY,-1.90+.0),24),'copper','#8c5733')})
# on the table
lc=v3(-.55,T1,-2.06); fr=[lathe([(0,0),(.072,0),(.075,.006),(.075,.020),(.066,.028),(.062,.030),(0,.030)],lc,28),lathe([(.064,.172),(.072,.176),(.072,.190),(.055,.202),(.036,.210),(.034,.236),(.040,.240),(.038,.252),(0,.262)],lc,28),torus(lc+v3(0,.272,0),.022,.0035,'z',18,6)]
for i in range(8):
    for s in(1,-1):
        pts=[]
        for q in np.linspace(0,1,5): a=i*pi/4+s*q*pi/2*1.0; rd_=.068+.010*sin(pi*q); pts.append(lc+v3(rd_*cos(a),.028+.146*q,rd_*sin(a)))
        fr.append(tube(pts,.0030,5,2))
grp('table_lantern',{'table_lantern_frame':(J(*fr),'copper','#6e5038'),'table_lantern_glow':(lathe([(0,.030),(.056,.030),(.064,.065),(.066,.10),(.064,.14),(.056,.172),(0,.172)],lc,24),'light_amber',AMB)})
grp('camp_mug',{'camp_mug':(mug((-.80,T1,-1.84),.045,.092,2.6),'metal','#5d5650')})
bk=v3(-.40,T1,-1.80); J1=lambda T:rotY(T,.28)+bk; grp('old_book',{'old_book':(J1(J(box(-.105,0,-.075,.105,.006,.075,.002),box(-.105,.046,-.075,.105,.052,.075,.002),box(-.110,0,-.075,-.100,.052,.075,.003))),'leather_dark','#3c2216'),'old_book_pages':(J1(box(-.101,.006,-.070,.099,.046,.070,.001)),'paper','#b89a6c')},'book')
# wall lantern on its bracket
wl=v3(-1.365,1.256,-.593); wf=[lathe([(0,0),(.046,0),(.046,.014),(.038,.018)],wl,16),lathe([(.050,.150),(.052,.156),(.030,.185),(.014,.190),(.012,.200),(0,.202)],wl,16),torus(wl+v3(0,.215,0),.018,.003,'z',14,5)]+[tube([wl+v3(.044*cos(a),.014,.044*sin(a)),wl+v3(.048*cos(a),.152,.048*sin(a))],.0035,5,1) for a in np.arange(4)*pi/2+pi/4]
grp('wall_lantern',{'wall_lantern_frame':(J(*wf),'copper','#7a5636'),'wall_lantern_glow':(lathe([(0,.016),(.026,.018),(.034,.05),(.034,.11),(.024,.148),(0,.15)],wl,16),'light_amber',AMB)})
# vines: borrowed from the cabin, trailing down either side of the window
def vf(dx,dy,dz_,a=0,s=1): c=v3(-1.966,1.7023,-2.225); return lambda P:rotY((P-c)*s,a)+c+v3(dx,dy,dz_)
V4={f'vine_strand_{i}':None for i in range(1,5)}
for nm,f in(('vine_near',vf(.80,.256,1.43,0,1.12)),('vine_far',vf(1.02,.256,-1.07,.5,.82))): reuse({'vine_pot':nm+'_pot',**{k:f'{nm}_strand_{k[-1]}' for k in V4}},nm,f,'hang',at=f(v3(-1.966,1.7023,-2.225)[None])[0])
# pillows
for s,n,dx,dy,dz_ in(('pillow_kilim','cushion_rust',.385,-.145,.02),('pillow_oat','cushion_sand',.600,-.130,.72)): reuse({s:n},n,lambda P,d=v3(dx,dy,dz_),c=v3(-1.99,.62,dict(pillow_kilim=-2.16,pillow_oat=-2.2)[s]):(P-c)*.80+c+d,None,color={'pillow_oat':'#a98258','pillow_kilim':'#a8583a'})
# pictures by the doorway
def picf(n,x,y,w,h,img,tilt=0,z=.0165):
    M=lambda T:rotax(T,(0,0,1),tilt,(x,y,0))+v3(0,0,ZF+z); q=w/2; g=h/2; grp(n,{n:(M(box(x-q,y-g,0,x+q,y+g,.0012,.0003)),'paper','#d8cbb4'),n+'_image':(M(cap([(x-q+.008,y-g+.008),(x+q-.008,y-g+.008),(x+q-.008,y+g-.008),(x-q+.008,y+g-.008)],.0016)),'photo','#6d6a7c')},'picture'); IMG[n+'_image']=img
picf('galley_picture_1',-.86,1.21,.26,.30,0,.02); picf('galley_picture_2',-.80,1.55,.20,.17,3,-.03); picf('galley_picture_3',-1.10,1.48,.18,.18,14,.05,.022)
# ================================================================ cloth
def savegrid(n,pts,W,cz,ns,nw,f): 
    C=np.array(spline([(a,b,0) for a,b in pts],10)); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; Lc=d[-1]; s=np.linspace(0,Lc,ns+1); g=np.zeros((ns+1,nw+1,3))
    for i in range(ns+1):
        for j in range(nw+1): w=(j/nw-.5); x,y=np.interp(s[i],d,C[:,0]),np.interp(s[i],d,C[:,1]); g[i,j]=f(s[i]/Lc,w,x,y,cz-w*W)
    g=g*TURN; up=np.cross(g[1,0]-g[0,0],g[0,1]-g[0,0]); return g,Lc
n1=nz(5,8,20); n2=nz(8,14,9)
def th(s,w,x,y,z):   # over the back, a loose heap on the seat, then down over the front edge to the floor
    sit=smooth(.20,.32,s)*(1-smooth(.50,.60,s)); hg=smooth(.58,.80,s); k=max(0,.5+n1(s*3,w*2)); z=z-.34*smooth(.15,.95,s)+w*-.10*hg; return (x+hg*(.030*(1+sin(w*22+1.5*n2(s*2,w*2)))+.05*s*hg),y+sit*.040*k+.006,z+.02*sin(s*13+w*5))
g,Lc=savegrid('throw',[(-1.50,.70),(-1.475,.90),(-1.445,.945),(-1.385,.90),(-1.350,.75),(-1.325,.60),(-1.27,.515),(-1.15,.510),(-1.03,.505),(-.945,.495),(-.885,.44),(-.870,.33),(-.865,.18),(-.85,.05),(-.78,.018)],.52,-.86,40,12,th)
if np.cross(g[20,0]-g[19,0],g[19,1]-g[19,0])[1]<0: g=g[:,::-1]
knit('throw',g,Lc,.52,.047,.040,91,'#c9a878',4,4,var=.13,fringe=.085,messy=.9); GR['throw']=dict(movable=True,kind='cloth',moves_with=None,parts=[],matrix=np.eye(4).tolist())
g,Lc=savegrid('towel',[(.90,CY+.006),(.80,CY+.007),(.70,CY+.008),(.645,CY+.004),(.622,CY-.035),(.618,CY-.15),(.620,CY-.30),(.616,CY-.44)],.27,-2.17,24,8,lambda s,w,x,y,z:(x-.014*smooth(.35,.7,s)*(1+sin(w*17+1)),y+.004*(1-smooth(.2,.4,s))*max(0,n1(s*4,w*3)),z+w*.05*smooth(.4,1,s)))
if np.cross(g[2,0]-g[1,0],g[1,1]-g[1,0])[1]<0: g=g[:,::-1]
knit('towel',g,Lc,.27,.019,.016,95,'#bda58a',3,3,var=.12,fringe=.02,messy=.6,skin='knit'); GR['towel']=dict(movable=True,kind='cloth',moves_with=None,parts=[],matrix=np.eye(4).tolist())
# the runner: one woven picture, 2.34 m long, in three stacked squares of skin; real fringe at both ends
RW,RL=.80,2.40; ns,nw=36,12; gz=np.linspace(-.98,-.98-RL,ns+1); gx=np.linspace(RW/2+.02,-RW/2+.02,nw+1); g=np.stack([np.repeat(gx[None],ns+1,0),np.full((ns+1,nw+1),.004),np.repeat(gz[:,None],nw+1,1)],-1)*TURN
if np.cross(g[1,0]-g[0,0],g[0,1]-g[0,0])[1]<0: g=g[:,::-1]
off=[];nn=[];uv=[];ex=[];F=[];lay=[];col=[];ao=[];b=0
for k in range(3):
    m=12; q=np.stack(np.meshgrid(np.linspace(0,1,m+1),np.linspace(0,1,nw+1),indexing='ij'),-1).reshape(-1,2); f=np.array([t for x in range(m) for y in range(nw) for t in((x*(nw+1)+y,x*(nw+1)+y+1,(x+1)*(nw+1)+y),(x*(nw+1)+y+1,(x+1)*(nw+1)+y+1,(x+1)*(nw+1)+y))]); e=np.stack([(k+q[:,0])/3,q[:,1]],1); nr_=np.repeat([[0,1.,0]],len(q),0); f=fixw((e[:,0],0*e[:,0],e[:,1]),nr_,f); off.append(np.repeat([[0,.007,0]],len(q),0)); nn.append(nr_); uv.append(np.stack([.5+(q[:,1]-.5)*.996,.5+(q[:,0]-.5)*.996],1)); ex.append(e); F.append(f+b); lay.append(np.full(len(q),3+k)); col.append(np.full((len(q),3),205.)); ao.append(np.ones(len(q))); b+=len(q)
rs=np.random.default_rng(4); nf=90
for e_ in(0,1):
    for q in range(nf):
        u=(q+.5)/nf; d=1 if e_ else -1; L0=.055*(1+.2*rs.normal()); vs=[(d*L0*t/2,.006-.002*t,o*.0035+rs.normal()*.002*t) for t in range(3) for o in(-1,1)]; f=np.array([(0,1,2),(1,3,2),(2,3,4),(3,5,4)]); nr_=np.repeat([[0,1.,0]],6,0); vs=np.array(vs); f=fixw((vs[:,0],vs[:,1],vs[:,2]),nr_,f); off.append(vs);nn.append(nr_);uv.append(vs[:,[2,0]]*6);ex.append(np.repeat([[float(e_),u]],6,0));F.append(f+b);lay.append(np.full(6,1));col.append(np.repeat([[196.,160,112]],6,0)*(1+.1*rs.normal()));ao.append(np.full(6,.9));b+=6
np.savez(B+'cloth_runner.npz',grid=g,off=np.concatenate(off),n=np.concatenate(nn),uv=np.concatenate(uv),ex=np.concatenate(ex),ao=np.concatenate(ao),col=np.concatenate(col),F=np.concatenate(F),back=np.concatenate(lay).astype('u1'),skin='yarn'); GR['runner']=dict(movable=True,kind='cloth',moves_with=None,parts=[],matrix=np.eye(4).tolist())
json.dump(dict(objects=[OB[n] for n in order],groups=GR,photo=IMG),open(B+'objects.json','w')); print(len(order),'parts',sum(o.get('tris',0) for o in OB.values()),'tris',len(GR),'groups'); print(sorted([(o.get('tris',0),o['name']) for o in OB.values()])[-12:])
