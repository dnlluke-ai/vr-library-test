# The Drifter, seen from outside. Built round the real rooms (nose = -z), with an engine room's space kept free on the port side of the galley.
# python3 hull.py [draft]   -> ship/hull.bin, ship/hull.json, ship/name.webp
import sys,os,json,math,numpy as np; from math import sin,cos,pi
src=open('/home/claude/cabin/src/galley.py').read(); exec(src[:src.index("room('g_floor'")].split("# ================================================================")[0] if 0 else open('/home/claude/cabin/src/rework.py').read().split("def write(")[0].replace("R=random.Random(12)","R=random.Random(12)"))
DRAFT='draft' in sys.argv; rs=np.random.default_rng(37)
OFF=(0,0,0); PIECES=[]   # triangles, colour, layer name, tile, rough, metal, emission id, edge distances (n,3) or None, smooth?
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def add(T,col,lay='rust',tile=1.1,rough=.7,metal=.15,em=0,edge=None,smooth=0,mir=False):
    T=np.asarray(T,float).reshape(-1,3,3)+np.array(OFF)
    if not len(T): return
    c=np.broadcast_to(hx(col) if isinstance(col,str) else np.asarray(col,float),(len(T),3,3)).copy(); e=np.full((len(T),3),.30) if edge is None else edge
    PIECES.append((T,c,lay,tile,rough,metal,em,e,smooth))
    if mir: M=(T*np.array([-1,1,1]))[:,::-1]; PIECES.append((M,c[:,::-1],lay,tile,rough,metal,em,e[:,::-1],smooth))
WH,WH2,OR,DK,DK2,GR,CU='#b3aba0','#a49b90','#b5561c','#34322f','#232220','#6b655e','#7a4a2c'
# ---------------------------------------------------------------- the shape: rings of seven points a side
ST=[(-6.05,[(.98,.60),(1.42,.595),(1.86,.57),(2.14,.50),(2.16,.20),(1.74,-.06),(1.05,-.12)]),
 (-5.00,[(1.04,1.00),(1.48,.98),(2.00,.92),(2.46,.76),(2.54,.14),(2.24,-.78),(1.4,-1.20)]),
 (-3.95,[(1.10,2.84),(1.50,2.80),(2.12,2.50),(2.98,.84),(3.06,.18),(2.66,-.86),(1.6,-1.25)]),
 (-2.60,[(1.20,3.38),(1.82,3.22),(2.50,2.64),(3.20,.88),(3.28,.20),(2.86,-.86),(1.7,-1.26)]),
 (.40,[(1.26,3.45),(1.96,3.26),(2.68,2.66),(3.38,.92),(3.46,.22),(2.95,-.87),(1.73,-1.28)]),
 (2.90,[(1.32,3.46),(2.08,3.27),(2.84,2.66),(3.54,.92),(3.60,.22),(3.0,-.90),(1.75,-1.30)])]
B0=[(1.70,3.18),(2.48,2.98),(3.22,2.40),(3.64,1.00),(3.64,.10),(2.98,-.98),(1.70,-1.36)]; RC=[(x*1.03+.02,(y-1)*(1.16 if y>1 else 1.06)+1.0) for x,y in B0]; RC2=[(x*1.02,(y-1)*1.02+1) for x,y in B0]
BODY=[(3.50,B0),(7.85,B0),(8.75,B0)]; T1=[(x*.955,(y-1)*.955+1) for x,y in B0]; T2=[(x*.97,(y-1)*.97+1) for x,y in B0]; T3=[(x*.86,(y-1)*.84+.95) for x,y in B0]; T4=[(x*.70,(y-1)*.68+.95) for x,y in B0]
lerp=lambda a,b,t:a+(b-a)*t
def patch(A,B,i,j,side=1):   # a flat-ish strip of hull: u runs aft, v runs from point i down to point j
    za,Pa=A; zb,Pb=B; a0,a1,b0,b1=[np.array([side*p[0],p[1],z]) for p,z in((Pa[i],za),(Pa[j],za),(Pb[i],zb),(Pb[j],zb))]
    f=lambda u,v:(a0*(1-v)+a1*v)*(1-u)+(b0*(1-v)+b1*v)*u; n=np.cross(b0-a0+b1-a1,a1-a0+b1-b0); n/=np.linalg.norm(n); c=(a0+a1+b0+b1)/4; n=n if np.dot(n,c-np.array([0,.35,c[2]]))>0 else -n
    return f,n,np.linalg.norm((b0+b1-a0-a1)/2),np.linalg.norm((a1+b1-a0-b0)/2)
def orient(T,n):
    T=np.asarray(T); c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=(c@n)<0; T=T.copy(); T[f]=T[f][:,::-1]; return T,f
def plate(P,u0,v0,u1,v1,h=.03,gap=.008,bev=.012,col=WH,lay='rust',cell=.34,lo=0,**k):   # one hull plate: bevelled edge, and a grid so light and wear can vary across it
    f,n,Lu,Lv=P; gu,gv=gap/Lu,gap/Lv; u0+=gu;u1-=gu;v0+=gv;v1-=gv; W,H=(u1-u0)*Lu,(v1-v0)*Lv
    if W<.04 or H<.04: return
    b=min(bev,W*.2,H*.2); nx,ny=max(1,round((W-.2)/cell)),max(1,round((H-.2)/cell)); ia,ib=min(.10,W*.3),min(.10,H*.3); us=np.r_[0,b,np.linspace(ia,W-ia,nx+1),W-b,W]; vs=np.r_[0,b,np.linspace(ib,H-ib,ny+1),H-b,H]; nx+=2;ny+=2; G=np.zeros((nx+3,ny+3,3)); E=np.zeros((nx+3,ny+3))
    for i,a in enumerate(us):
        for j,c in enumerate(vs): rim=i in(0,nx+2) or j in(0,ny+2); G[i,j]=f(u0+a/Lu,v0+c/Lv)+n*(lo if rim else lo+h); E[i,j]=0 if rim else min(.30,max(0,min(a,W-a,c,H-c)))
    T=[];e=[]
    for i in range(nx+2):
        for j in range(ny+2):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; corner=i in(0,nx+1) and j in(0,ny+1)
            if corner and (i==0)==(j==0): q=q[1:]+q[:1]
            T+=[[G[q[0]],G[q[1]],G[q[2]]],[G[q[0]],G[q[2]],G[q[3]]]]; e+=[[E[q[0]],E[q[1]],E[q[2]]],[E[q[0]],E[q[2]],E[q[3]]]]
    T,fl=orient(T,n); e=np.array(e); e[fl]=e[fl][:,::-1]; c=hx(col)*(1+rs.uniform(-.10,.07)); add(T,np.clip(c,0,1),lay,1.1,k.get('rough',.72),k.get('metal',.12),0,e)
def split(u0,v0,u1,v1,Lu,Lv,mx,out,seed):
    W,H=(u1-u0)*Lu,(v1-v0)*Lv
    if W<=mx and H<=mx*.8 or (W<mx*1.3 and H<mx and seed.random()<.25): out.append((u0,v0,u1,v1)); return
    t=seed.uniform(.34,.66)
    if W/mx>H/(mx*.8): m=u0+(u1-u0)*t; split(u0,v0,m,v1,Lu,Lv,mx,out,seed); split(m,v0,u1,v1,Lu,Lv,mx,out,seed)
    else: m=v0+(v1-v0)*t; split(u0,v0,u1,m,Lu,Lv,mx,out,seed); split(u0,m,u1,v1,Lu,Lv,mx,out,seed)
def skin(A,B,i,j,col=WH,mx=1.15,h=(.018,.045),holes=(),side=(1,-1),seed=0,cut_v=None,**k):   # cover a strip with plates, leaving holes (u0,v0,u1,v1) open
    for sd in side:
        P=patch(A,B,i,j,sd); g=np.random.default_rng(seed*31+i*7+int(A[0]*10)%97); L=[(0,0,1,1)]
        for a in holes:
            N=[]
            for r in L:
                x0,y0,x1,y1=max(r[0],a[0]),max(r[1],a[1]),min(r[2],a[2]),min(r[3],a[3])
                if x0>=x1 or y0>=y1: N.append(r); continue
                N+=[q for q in((r[0],r[1],x0,r[3]),(x1,r[1],r[2],r[3]),(x0,r[1],x1,y0),(x0,y1,x1,r[3])) if (q[2]-q[0])*P[2]>.03 and (q[3]-q[1])*P[3]>.03]
            L=N
        for r in L:
            o=[]; split(*r,P[2],P[3],mx,o,g)
            for q in o:
                c=col(q,P,sd) if callable(col) else col; plate(P,*q,h=g.uniform(*h),col=c,**k)
def under(A,B,i,j,d=-.05,col=DK2,holes=(),fl=1,side=(1,-1)):   # dark structure behind the plates
    for sd in side:
        f,n,Lu,Lv=patch(A,B,i,j,sd); cu=sorted({0.,1.,*[a for h in holes for a in(h[0],h[2])]}); cv=sorted({0.,1.,*[a for h in holes for a in(h[1],h[3])]}); T=[]
        for a,b in zip(cu[:-1],cu[1:]):
            for c,e in zip(cv[:-1],cv[1:]):
                if any(a>=h[0]-1e-6 and b<=h[2]+1e-6 and c>=h[1]-1e-6 and e<=h[3]+1e-6 for h in holes): continue
                q=[f(u,v)+n*d for u,v in((a,c),(b,c),(b,e),(a,e))]; T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
        if T: add(orient(T,n*fl)[0],col,'metal' if fl>0 else 'rust',.6,.9,.3 if fl>0 else 0)
def onp(P,T,u,v,flip=1):   # stand a small part (x along the hull, y up the hull, z out) on a strip at u,v
    f,n,_,_=P; o=f(u,v); ex=f(u+.01,v)-f(u-.01,v); ex/=np.linalg.norm(ex); ey=np.cross(n,ex); ey=ey if ey[1]>0 or abs(n[1])>.9 else -ey; T=np.asarray(T,float); W=o+T[...,:1]*ex+T[...,1:2]*ey+T[...,2:3]*n
    return W if np.linalg.det(np.stack([ex,ey,n]))>0 else W[:,::-1]
def lamp(P,u,v,w=.34,h=.10,d=.03,em=1,c='#ffb050'): add(onp(P,J(box(-w/2-.05,-h/2-.05,0,w/2+.05,h/2+.05,d+.02,.012)),u,v),DK,'metal',.6,.6,.3); add(onp(P,box(-w/2,-h/2,d,w/2,h/2,d+.035,.006),u,v),c,'plastic',1,.5,0,em)
def grille(P,u,v,w,h,n=7,d=.02): add(onp(P,box(-w/2,-h/2,0,w/2,h/2,d,.01),u,v),DK2,'metal',.5,.8,.4); add(onp(P,J(*[box(-w/2+.04,-h/2+.05+i*(h-.1)/n,d,w/2-.04,-h/2+.05+i*(h-.1)/n+(h-.1)/n*.55,d+.035,.006) for i in range(n)]),u,v),GR,'metal',.5,.7,.5)
def hatch(P,u,v,w,h,col=DK): add(onp(P,J(pz(cut(-w/2,-h/2,w/2,h/2,min(.05,h*.2)),0,.05,min(.014,h*.04)),pz(cut(-w/2+h*.18,-h/2+h*.18,w/2-h*.18,h/2-h*.18,h*.1),.05,.072,h*.03)),u,v),col,'rust',.8,.7,.3); add(onp(P,J(*[lathe([(.022,0),(.018,.018),(0,.018)],(x,y,.05),8,'z') for x in(-w/2+.035,w/2-.035) for y in(-h/2+.035,h/2-.035)]),u,v),GR,'metal',.4,.5,.6)
pz=lambda P,a,b,c=0,c0=0:prism(P,a,b,c,'z',c0)
def stripe(y0=.16,y1=.46):
    return lambda q,P,sd:OR
# ---------------------------------------------------------------- nose and cockpit
S=ST
def band(k,i,j,**kw): skin(S[k],S[k+1],i,j,seed=k,**kw); under(S[k],S[k+1],i,j,d=-.05 if k else -.15,holes=kw.get('holes',()))
for k in range(5):
    white=lambda q,P,sd:WH if rs.random()<.8 else WH2
    if k==0:   # the low prow in front of the glass
        for i,j in((0,1),(1,2),(2,3)): band(k,i,j,col=white,mx=.95)
    if k==1:   # the windscreen frame: glass goes in between
        pass
    if k>=2: 
        band(k,0,1,col=white,mx=1.3); band(k,1,2,col=white if k!=3 else lambda q,P,sd:WH if rs.random()<.75 else DK,mx=1.25)
    for sd in(1,-1):   # widest strip: painted stripe with pale edges
        P=patch(S[k],S[k+1],3,4,sd); N=max(1,round(P[2]/1.15)); 
        for a in range(N):
            u0,u1=a/N,(a+1)/N; plate(P,u0,0,u1,.30,col=WH); plate(P,u0,.30,u1,.70,col=OR if (k*3+a)%7!=5 else '#8f4a22',h=.034); plate(P,u0,.70,u1,1,col=WH2)
    under(S[k],S[k+1],3,4,d=-.05 if k else -.14); band(k,4,5,col=(lambda q,P,sd:WH if rs.random()<.86 else WH2) if k else white,mx=1.6,**({} if k else dict(cell=.09))); band(k,5,6,col=lambda q,P,sd:DK if rs.random()<.6 else GR,mx=1.0)
def flatcap(pts_a,pts_b,col,lay='rust',mx=1.0,h=.03,up=1):   # the middle strip across the top or the belly between two stations
    (za,a),(zb,b)=pts_a,pts_b; f=lambda u,v:np.array([lerp(-lerp(a[0],b[0],u),lerp(a[0],b[0],u),v),lerp(a[1],b[1],u),lerp(za,zb,u)]); n=np.cross(f(1,.5)-f(0,.5),f(.5,1)-f(.5,0)); n/=np.linalg.norm(n); n=n if n[1]*up>0 else -n; P=(f,n,np.linalg.norm(f(1,.5)-f(0,.5)),a[0]+b[0]); o=[]; split(0,0,1,1,P[2],P[3],mx,o,np.random.default_rng(int(za*13)%991)); [plate(P,*q,h=rs.uniform(.015,h+.015),col=col if isinstance(col,str) else col()) for q in o]; q=[f(u,v)-n*.05 for u,v in((0,0),(1,0),(1,1),(0,1))]; add(orient([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],n)[0],DK2,'metal',.6,.9,.3); return P
TOP={}
for k in(0,2,3,4): TOP[k]=flatcap((S[k][0],S[k][1][0]),(S[k+1][0],S[k+1][1][0]),lambda:WH if rs.random()<.78 else GR,mx=1.25)
CHIN={}
for k in range(5): CHIN[k]=flatcap((S[k][0],S[k][1][6]),(S[k+1][0],S[k+1][1][6]),lambda:DK if rs.random()<.7 else GR,mx=1.1,up=-1)
# prow end: a blunt chin with a dark intake and lamps
z0=S[0][0]; R0=S[0][1]; ring=[(x,y) for x,y in R0]+[(-x,y) for x,y in R0[::-1]]; cx_=lambda P,zz:np.array([(x,y,zz) for x,y in P]); ins=[(x*.95,(y-.28)*.66+.28) for x,y in ring]
T=[]; n=len(ring)
for i in range(n): a,b=ring[i],ring[(i+1)%n]; c,d=ins[i],ins[(i+1)%n]; A_,B_,C_,D_=(*a,z0),(*b,z0),(*c,z0-.10),(*d,z0-.10); T+=[[A_,B_,D_],[A_,D_,C_]]
T=np.array(T); c_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f_=c_[:,2]>0; T[f_]=T[f_][:,::-1]; add(T,WH,edge=np.full((len(T),3),.05)); ip=[(x,y) for x,y in ins]; ip=ip if sum(ip[i][0]*ip[(i+1)%n][1]-ip[(i+1)%n][0]*ip[i][1] for i in range(n))>0 else ip[::-1]; add(rotY(np.array([[(*ip[a],0),(*ip[b],0),(*ip[c],0)] for a,b,c in ear(np.array(ip))],float),pi)*1+np.array([0,0,z0-.10]),WH2)
P=CHIN[0]
add(onp(P,J(box(-.52,-.95,-.02,.34,.95,.05,.03)),.52,.5),DK,'metal',.6,.6,.3); add(onp(P,box(-.42,-.85,.05,.24,.85,.056,0),.52,.5),DK2,'metal',.5,.8,.3); add(onp(P,J(*[box(-.40,-.80+i*.145,.05,.22,-.80+i*.145+.035,.10,.008) for i in range(12)]),.52,.5),GR,'metal',.4,.6,.5)
for s in(1,-1): add(onp(P,box(-.30,s*.50-.16,.06,-.18,s*.50+.16,.12,.01),.52,.5),'#ffb050','plastic',1,.5,0,1); add(box(s*1.45-.10,.22,z0-.13,s*1.45+.10,.30,z0-.08,.01),'#ffb050','plastic',1,.5,0,1)
# windscreen: thick dark frames and the glass
GLASS=[]
def frame(pts,w=.085,d=.09,col=DK,inn=.02):   # a picture frame round a flat polygon; returns the glass
    P=np.array(pts,float); c=P.mean(0); n=np.cross(P[1]-P[0],P[2]-P[1]); n/=np.linalg.norm(n); n=n if np.dot(n,c-np.array([0,.9,c[2]+1.2]))>0 else -n; m=len(P); T=[]
    def off(k,inw,out):
        a=P[k]-P[k-1]; b=P[(k+1)%m]-P[k]; a/=np.linalg.norm(a); b/=np.linalg.norm(b); q=np.cross(n,a); r=np.cross(n,b); q=q if np.dot(q,c-P[k])>0 else -q; r=r if np.dot(r,c-P[k])>0 else -r; h=q+r; h/=max(.35,np.dot(h,h)/2); return P[k]+h*inw+n*out
    R_=[[off(k,i,o) for k in range(m)] for i,o in((-.05,-.03),(-.045,d*.7),(-.02,d),(w*.7,d),(w,d*.55),(w,-.06))]
    for A_,B_ in zip(R_[:-1],R_[1:]):
        for k in range(m): k2=(k+1)%m; T+=[[A_[k],A_[k2],B_[k2]],[A_[k],B_[k2],B_[k]]]
    T=np.array(T); cc=T.mean(1); nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); mid=np.array([min(((np.linalg.norm((P[k]*(1-t)+P[(k+1)%m]*t)-q),*(P[k]*(1-t)+P[(k+1)%m]*t)) for k in range(m) for t in np.linspace(0,1,9)))[1:] for q in cc])+n*0; inw=c-mid; inw/=np.linalg.norm(inw,axis=1,keepdims=True); ref=cc-(mid+inw*w*.45-n*.05); f=(nn*ref).sum(1)<0; T[f]=T[f][:,::-1]; add(T,col,'metal',.5,.55,.3,edge=np.full((len(T),3),.06))
    g=[off(k,w*.9,inn) for k in range(m)]; G=[[g[0],g[i],g[i+1]] for i in range(1,m-1)]; GLASS.append(orient(G,n)[0]); return n
pt=lambda k,i,s=1:np.array([s*S[k][1][i][0],S[k][1][i][1],S[k][0]])
mid_=lambda a,b,t:a*(1-t)+b*t
a0,a1=pt(1,0),pt(2,0); al,ar=pt(1,0,-1),pt(2,0,-1)
frame([mid_(al,a0,.5)+np.array([.03,0,0]),mid_(al,a0,1.),mid_(a0,a1,.97),mid_(ar,a1,.5)+np.array([.03,0,0])*1]); frame([mid_(al,a0,.5)-np.array([.03,0,0]),mid_(al,a0,0.),mid_(al,ar,.97),mid_(ar,a1,.5)-np.array([.03,0,0])])
for s in(1,-1):
    p=lambda k,i:pt(k,i,s); frame([p(1,0),p(1,2),p(2,2),p(2,0)],w=.10)      # slanted quarter pane
    up=np.array([0,.07,0]); q1,q2=p(1,2),p(1,3); frame([mid_(p(1,2),p(1,3),.25)+np.array([0,0,.06]),p(2,2),mid_(p(2,2),p(3,2),.60),mid_(p(2,3),p(3,3),.66)+up,p(2,3)+up,mid_(p(1,3),p(2,3),.12)+up],w=.105,d=.10)   # one big side pane
    P=patch(S[1],S[2],2,3,s); plate(P,0,.93,1,1,col=WH,h=.05)
# side windows in the sloped wall behind: (station, u0,v0,u1,v1)
GW=(.16,.19,.93,.93)   # the galley's own window, starboard side only
for k in(2,3,4):
    for sd in(1,-1):
        H_=[(0,0,.64,.965)] if k==2 else [GW] if k==4 and sd>0 else []
        skin(S[k],S[k+1],2,3,col=lambda q,P,sd:WH if rs.random()<.86 else WH2,mx=1.2,holes=H_,seed=k,side=(sd,)); under(S[k],S[k+1],2,3,holes=H_,side=(sd,)); under(S[k],S[k+1],2,3,d=-.10,col='#5a4232',holes=H_,fl=-1,side=(sd,))
    [under(S[k],S[k+1],i,i+1,d=-.10,col='#5a4232',fl=-1) for i in(0,1,3,4,5)]
[under(S[1],S[2],i,i+1,d=-.10,col='#4a382c',fl=-1) for i in(3,4,5)]
f,n,Lu,Lv=patch(S[4],S[5],2,3,1); c,e=.07/Lu,.07/Lv; u0,v0,u1,v1=GW; HO=[f(u,v) for u,v in((u0+c,v0),(u1-c,v0),(u1,v0+e),(u1,v1-e),(u1-c,v1),(u0+c,v1),(u0,v1-e),(u0,v0+e))]; frame(HO,w=.075,d=.10)
# closed shutters where there is no window inside
for k,u,w,sd in((3,.30,1.05,1),(3,.72,1.05,1),(3,.30,1.05,-1),(3,.72,1.05,-1),(4,.52,1.6,-1)):
    Q=patch(S[k],S[k+1],2,3,sd); h=1.25; add(onp(Q,J(pz(cut(-w/2,-h/2,w/2,h/2,.10),.0,.085,.02)),u,.48),DK,'metal',.5,.55,.3); add(onp(Q,J(*[box(-w/2+.09,-h/2+.10+i*.15,.08,w/2-.09,-h/2+.10+i*.15+.125,.115,.018) for i in range(7)]),u,.48),GR,'rust',.8,.6,.35)
quad=lambda a,b,c,d,col,n,lay='rust',em=0:add(orient([[a,b,c],[a,c,d]],np.array(n,float))[0],col,lay,.9,.8,0,em)
# the galley window sits deep in the hull: a lined well from the outer frame in to the glass
IN=[(1.53,1.94,.83),(1.53,1.94,2.62),(1.50,.92,2.62),(1.50,.92,.83)]; OU=[f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)]; IN=[np.array(q) for q in IN]
for a,n in((0,(0,-1,0)),(1,(0,0,-1)),(2,(0,1,0)),(3,(0,0,1))): b=(a+1)%4; quad(OU[a]-np.array([.05,0,0]),OU[b]-np.array([.05,0,0]),IN[b],IN[a],'#c09a78',n)
add(J(box(1.62,1.90,.90,1.68,1.93,2.55,.005),box(2.45,2.10,.86,2.53,2.14,2.62,.005),box(1.62,.96,.90,1.68,.985,2.55,.005),box(1.70,1.1,2.60,1.76,1.85,2.625,.005),box(1.70,1.1,.825,1.76,1.85,.85,.005)),'#ffb868','plastic',1,.5,0,3)
# the window bay: floor, header and the walls either side of the real cabin
quad((-2.45,.52,-5.0),(2.45,.52,-5.0),(2.98,.52,-3.05),(-2.98,.52,-3.05),'#4a3a2e',(0,1,0),'floor'); add(orient([[(-2.1,2.30,-3.86),(2.1,2.30,-3.86),(2.0,2.46,-3.9)],[(-2.1,2.30,-3.86),(2.0,2.46,-3.9),(1.4,2.72,-3.93)],[(-2.1,2.30,-3.86),(1.4,2.72,-3.93),(-1.4,2.72,-3.93)],[(-2.1,2.30,-3.86),(-1.4,2.72,-3.93),(-2.0,2.46,-3.9)]],np.array([0,0,-1.]))[0],'#4a3a2e','rust',.9,.8,0)
for s_ in(1,-1): quad((s_*2.13,-.2,-3.06),(s_*2.95,-.2,-3.06),(s_*3.0,.85,-3.06),(s_*2.13,.85,-3.06),'#4a3a2e',(0,0,-1)); quad((s_*2.13,.85,-3.06),(s_*3.0,.85,-3.06),(s_*2.30,2.50,-3.06),(s_*2.13,2.50,-3.06),'#4a3a2e',(0,0,-1)); add(box(min(s_*2.2,s_*2.24),.62,-3.12,max(s_*2.2,s_*2.24),2.2,-3.08,.005),'#ffb868','plastic',1,.5,0,3)
add(J(box(-1.9,2.34,-3.96,1.9,2.37,-3.92,.005)),'#ffb868','plastic',1,.5,0,3)
def slab(z,Pa,d,col):   # a solid wall right across the ship
    R=[(x,y) for x,y in Pa]+[(-x,y) for x,y in Pa[::-1]]; a=sum(R[i][0]*R[(i+1)%len(R)][1]-R[(i+1)%len(R)][0]*R[i][1] for i in range(len(R))); R=R if a>0 else R[::-1]; add(orient(np.array([[(*R[a],z),(*R[b],z),(*R[c],z)] for a,b,c in ear(np.array(R))],float),np.array([0,0,d]))[0],col,'rust',.9,.8,.1)
SL=[(x*.985,(y-1)*.985+1) for x,y in B0]; slab(3.86,SL,-1,'#4a3a2e'); slab(3.90,SL,1,DK2); slab(8.6,SL,1,DK2); slab(12.98,[(x*.99,(y-1)*.99+.95) for x,y in T4],1,DK2); slab(12.9,T4,-1,DK2)
# ---------------------------------------------------------------- collar, main body, tail
def ringsec(z0,z1,Pa,Pb,col,mx=1.1,h=(.02,.05),skip=(),seed=0,holes={}):
    A,B=(z0,Pa),(z1,Pb)
    for i in range(6):
        if i in skip: continue
        skin(A,B,i,i+1,col=(col[i] if isinstance(col,dict) else col),mx=mx,h=h,seed=seed,holes=holes.get(i,())); under(A,B,i,i+1,holes=())
    flatcap((z0,Pa[0]),(z1,Pb[0]),DK if seed in(9,) else (lambda:WH if rs.random()<.6 else GR),mx=mx); flatcap((z0,Pa[6]),(z1,Pb[6]),lambda:DK,mx=mx,up=-1)
def face(z,Pa,Pb,d,col=GR):   # the step where one ring of hull meets another; d=-1 looks forward
    L=[]
    for s in(1,-1):
        for i in range(6): a,b,c,e=[np.array([s*q[0],q[1],z]) for q in(Pa[i],Pa[i+1],Pb[i],Pb[i+1])]; L+=[[a,b,e],[a,e,c]]
    for i in(0,6):   # in short pieces, so a corner hidden inside an engine does not darken the whole step
        for k in range(8): t0,t1=1-k/4,1-(k+1)/4; a,b,c,e=[np.array([x,y,z]) for x,y in((Pa[i][0]*t0,Pa[i][1]),(Pa[i][0]*t1,Pa[i][1]),(Pb[i][0]*t0,Pb[i][1]),(Pb[i][0]*t1,Pb[i][1]))]; L+=[[a,b,e],[a,e,c]]
    add(orient(L,np.array([0,0,d]))[0],col,'rust',.9,.75,.2,edge=np.full((len(L),3),.07))
g_=lambda w,a=.8,b=WH2:(lambda q,P,sd:w if rs.random()<a else b); S5=S[5][1]; zero=[(x*.5,(y-1)*.5+1) for x,y in B0]
face(2.90,RC,S5,-1,DK); ringsec(2.90,3.50,RC,RC,{0:g_(WH),1:g_(WH),2:g_(WH),3:g_(OR,1),4:g_(WH2),5:g_(DK)},mx=.95,seed=6); face(3.50,RC,B0,1,DK2)
A_=BODY[0]; B_=BODY[1]
skin(A_,B_,0,1,col=g_(WH,.6,GR),mx=1.5,seed=7); skin(A_,B_,1,2,col=g_(WH,.5,DK),mx=1.5,seed=7,holes=[(.06,.16,.46,.86),(.52,.16,.72,.86)]); skin(A_,B_,2,3,col=g_(WH,.93,WH2),mx=1.55,seed=7,h=(.022,.034)); skin(A_,B_,4,5,col=g_(WH,.6,GR),mx=1.25,seed=7); skin(A_,B_,5,6,col=g_(DK,.7,GR),mx=1.2,seed=7)
for i in range(6): under(A_,B_,i,i+1)
flatcap((A_[0],B0[0]),(B_[0],B0[0]),lambda:GR if rs.random()<.6 else DK,mx=1.2); flatcap((A_[0],B0[6]),(B_[0],B0[6]),lambda:DK,mx=1.2,up=-1)
for s in(1,-1):
    P=patch(A_,B_,3,4,s)
    for a in range(5): plate(P,a/5,0,(a+1)/5,.34,col=WH); plate(P,a/5,.34,(a+1)/5,.74,col=OR if a!=3 else '#8f4a22',h=.036); plate(P,a/5,.74,(a+1)/5,1,col=WH2)
    Q=patch(A_,B_,1,2,s); grille(Q,.62,.5,.85,.62,6); add(onp(Q,J(box(-.92,-.34,-.02,.92,.34,.04,.03),box(-.84,-.27,.04,.84,.27,.055,.01)),.26,.5),DK,'metal',.6,.5,.35); add(onp(Q,J(*[box(-.80+i*.41,-.25,.055,-.80+i*.41+.37,.25,.065,.006) for i in range(4)]),.26,.5),'#23303c','metal',.5,.3,.4)
    Q=patch(A_,B_,2,3,s); [hatch(Q,u,v,w,h,c) for u,v,w,h,c in((.05,.80,.34,.24,WH2),(.90,.88,.44,.22,WH2))]
    Q=patch(A_,B_,4,5,s); lamp(Q,.83,.28,.46,.12); lamp(Q,.70,.20,.14,.14); hatch(Q,.12,.36,.5,.42,GR); hatch(Q,.45,.42,.8,.5,WH2)
    # the big round hatch
    f,n,_,_=patch(A_,B_,2,3,s); c=np.array([s*3.75,1.02,6.90]); nn=np.array([s*1.,.10,0]); nn/=np.linalg.norm(nn)
    ex=np.array([0,0,1.]); ey=np.cross(nn,ex); ey=ey if ey[1]>0 else -ey; wh=lambda T:(lambda W:W if np.linalg.det(np.stack([ex,ey,nn]))>0 else W[:,::-1])(c+np.asarray(T)[...,:1]*ex+np.asarray(T)[...,1:2]*ey+np.asarray(T)[...,2:3]*nn)
    add(wh(lathe([(1.16,-.45),(1.17,.10),(1.12,.17),(1.0,.19),(.95,.15),(.93,.06)],(0,0,0),48,'z')),WH2,smooth=1,edge=None); add(wh(lathe([(.93,.06),(.90,.05),(.89,.11),(.80,.12),(.78,.07),(.56,.07),(.55,.12),(.46,.13),(.45,.09),(.16,.09),(.15,.15),(.10,.17),(0,.17)],(0,0,0),48,'z')),DK,'metal',.6,.6,.35,smooth=1)
    add(wh(J(*[rotax(box(-.022,.50,.065,.022,.86,.125,.006),(0,0,1),a,(0,0,0)) for a in np.arange(12)*pi/6],*[rotax(box(-.10,.985,.17,.10,1.10,.215,.012),(0,0,1),a,(0,0,0)) for a in np.arange(8)*pi/4+.2])),GR,'metal',.5,.6,.4); add(wh(lathe([(.045,.16),(.04,.185),(0,.187)],(0,0,0),12,'z')),'#ffb050','plastic',1,.5,0,1)
# dark machinery ring, pale ring, then the tail
face(7.85,RC2,B0,-1,WH2); ringsec(7.85,8.75,RC2,RC2,{0:g_(WH),1:g_(WH),2:g_(WH,.8),3:g_(OR,.8),4:g_(WH2),5:g_(DK)},mx=.95,seed=8); face(8.75,RC2,T1,1)
ringsec(8.75,10.45,T1,T1,g_(DK,.75,GR),mx=.85,seed=9); face(10.45,RC2,T1,-1,WH2)
ringsec(10.45,11.9,RC2,T2,{0:g_(WH),1:g_(WH,.8),2:g_(WH),3:g_(OR,.9),4:g_(WH,.6),5:g_(DK)},mx=1.05,seed=10); face(11.9,T2,T3,1); ringsec(11.9,13.0,T3,T4,g_(DK,.6,GR),mx=.9,seed=11); face(13.0,T4,zero,1,DK2)
M_=(8.75,T1); N_=(10.45,T1)
for s in(1,-1):
    P=patch(M_,N_,2,3,s); grille(P,.5,.30,1.15,.62,8,.06); add(onp(P,J(*[box(-.62,-.62+i*.16,.03,.62,-.62+i*.16+.10,.10+.05*(i%2),.012) for i in range(4)],*[tube([(x,-.72,.08),(x,.05,.16),(x+.10,.55,.10)],.032,8,4) for x in(-.66,.60)]),.5,.60),GR,'metal',.5,.6,.45); lamp(P,.82,.92,.14,.12); lamp(P,.18,.90,.10,.10)
    P=patch(M_,N_,1,2,s); add(onp(P,J(box(-.62,-.38,.0,.62,.38,.07,.03),*[box(-.56+.285*i,-.32,.07,-.56+.285*i+.26,.32,.085,.005) for i in range(4)]),.5,.5),'#27333e','metal',.5,.35,.4); P=patch(M_,N_,3,4,s); add(onp(P,J(box(-.20,-.36,0,.20,.36,.26,.03)),.80,.5),CU,'rust',.6,.7,.4); hatch(P,.35,.5,.6,.6)
    P=patch((10.45,RC2),(11.9,T2),3,4,s); lamp(P,.40,.5,.36,.13); P=patch((10.45,RC2),(11.9,T2),2,3,s); hatch(P,.6,.4,.55,.42,WH2); P=patch((8.75,T1),(10.45,T1),4,5,s); lamp(P,.5,.75,.5,.11); P=patch((11.9,T3),(13.0,T4),4,5,s); lamp(P,.35,.3,.44,.12); P=patch((7.85,RC2),(8.75,RC2),4,5,s); lamp(P,.5,.55,.16,.16)
# the stern between the engines: a closed, plated wall with a cooling bank, two covers and work lamps
slab(13.02,T4,1,GR)
for i,nc in((0,3),(1,4),(2,5),(3,5),(4,5),(5,3)):
    (x0,y0),(x1,y1)=T4[i],T4[i+1]; f=lambda u,v,x0=x0,x1=x1,y0=y0,y1=y1:np.array([lerp(-lerp(x0,x1,v),lerp(x0,x1,v),u),lerp(y0,y1,v),13.03])
    P=(f,np.array([0,0,1.]),x0+x1,y0-y1)
    for a in range(nc): plate(P,a/nc,0,(a+1)/nc,1,col=OR if i==3 and a in(0,4) else WH if (a+i)%3 else WH2,h=.05 if (a+i)%2 else .03)
add(J(box(-.78,.02,13.0,.78,2.02,13.34,.05),box(-.92,-.10,13.0,.92,.04,13.20,.03),box(-.92,2.0,13.0,.92,2.14,13.20,.03)),GR,'rust',.8,.65,.3)
add(box(-.68,.14,13.34,.68,1.90,13.345,0),DK2,'metal',.5,.8,.3); add(J(*[box(-.66,.18+i*.19,13.34,.66,.18+i*.19+.125,13.42,.015) for i in range(9)]),WH2,'rust',.8,.6,.3)
for s in(1,-1):
    add(J(*[box(min(s*.84,s*.98),y,13.03,max(s*.84,s*.98),y+.10,13.22,.02) for y in(.35,.95,1.55)],*[tube([(s*(1.10+.13*j),-.35,13.10),(s*(1.10+.13*j),.5,13.16),(s*(1.10+.13*j),1.5,13.16),(s*(.98+.13*j),2.2,13.08)],.045,8,5) for j in range(2)]),CU,'metal',.5,.55,.5,smooth=1)
    add(lathe([(.34,13.02),(.34,13.14),(.29,13.17),(.26,13.13),(.10,13.13),(.08,13.19),(0,13.19)],(s*1.72,1.20,0),28,'z'),WH2,'rust',.8,.6,.3,smooth=1)
    for y in(2.24,-.30): add(box(s*.52-.22,y-.06,13.06,s*.52+.22,y+.06,13.13,.01),'#ffb050','plastic',1,.5,0,1)
# upper engine pods and four engines
def engine(x,y,r,z0,z1,pod):
    L=z1-z0; c=(x,y,0); add(lathe([(r*.80,z0),(r*.98,z0+.05),(r,z0+.16),(r,z0+L*.30),(r*.93,z0+L*.33),(r*.93,z0+L*.40),(r*1.03,z0+L*.43),(r*1.05,z0+L*.62),(r*.97,z0+L*.66),(r*.97,z0+L*.72),(r*1.04,z0+L*.75),(r*1.0,z0+L*.95),(r*.93,z1),(r*.86,z1),(r*.82,z1-.10),(r*.66,z1-.62),(r*.5,z1-.70)],c,40,'z'),DK,'metal',.7,.55,.45,smooth=1)
    add(J(*[rotax(box(-.045,r*1.0,z0+L*.44,.045,r*1.09,z0+L*.61,.01),(0,0,1),a,c)*1 if 0 else rotax(box(x-.05,y+r*1.0,z0+L*.44,x+.05,y+r*1.10,z0+L*.61,.01),(0,0,1),a,c) for a in np.arange(14)*2*pi/14],*[rotax(box(x-.10,y+r*.99,z0+L*.78,x+.10,y+r*1.055,z0+L*.93,.01),(0,0,1),a,c) for a in np.arange(10)*2*pi/10+.1]),GR,'metal',.5,.6,.5)
    add(lathe([(r*.90,z1-.005),(r*.895,z1+.02),(r*.85,z1+.02),(r*.84,z1-.005)],c,40,'z'),CU,'rust',.6,.6,.5,smooth=1)
    add(lathe([(r*.64,z1-.60),(r*.50,z1-.66),(r*.30,z1-.60),(r*.16,z1-.45),(0,z1-.40)],c,36,'z')[:,::1],'#7fc8ff','plastic',1,.5,0,2,smooth=1); add(J(*[rotax(box(x-.018,y+r*.18,z1-.64,x+.018,y+r*.80,z1-.50,.004),(0,0,1),a,c) for a in np.arange(8)*pi/4]),DK2,'metal',.5,.6,.4)
    add(lathe([(r*.795,z1-.16),(r*.77,z1-.22)],c,40,'z'),'#5ab4ff','plastic',1,.5,0,2,smooth=1)
for s in(1,-1): engine(s*1.72,2.55,.92,12.6,15.1,1); engine(s*1.78,.12,.84,12.7,15.0,0)
for s in(1,-1):   # long dark pods feeding the upper engines
    p=[(s*.72,3.05),(s*.95,3.72),(s*1.45,3.98),(s*2.15,3.94),(s*2.62,3.55),(s*2.72,2.9),(s*2.5,2.5),(s*.9,2.5)]; p=p if s<0 else p[::-1]
    a=sum(p[i][0]*p[(i+1)%8][1]-p[(i+1)%8][0]*p[i][1] for i in range(8)); p=p if a>0 else p[::-1]
    for z0,z1,g,c in((9.3,10.35,.0,DK),(10.38,11.5,-.05,DK),(11.53,12.3,.02,GR),(12.33,12.75,-.10,DK)): add(pz(inset(np.array(p),-g) if g else np.array(p),z0,z1,.06,.06),c,'rust',.9,.65,.3)
    for z in(9.75,10.9): 
        for d in(-.17,.17): add(box(min(s*2.70,s*2.79),3.02,z+d-.11,max(s*2.70,s*2.79),3.14,z+d+.11,.01),'#ffb050','plastic',1,.5,0,1)
    add(J(*[tube([(s*x,3.99+.03*i,9.0),(s*x,4.02,9.6),(s*(x+.05),4.03,11.2),(s*(x+.02),3.9,12.4)],.045,8,5) for i,x in enumerate((1.35,1.6,1.9))]),GR,'metal',.5,.55,.5,smooth=1)
# ---------------------------------------------------------------- the roof
yr=3.20; 
for s in(1,-1): add(J(*[tube([(s*(1.55-.16*i),yr+.06,2.6),(s*(1.55-.16*i),yr+.10,3.4),(s*(1.55-.16*i),yr+.10,6.9+.3*i),(s*(1.25-.16*i),yr+.05,7.7)],.055,8,4) for i in range(2)]),DK,'metal',.5,.6,.4,smooth=1); add(J(*[box(s*1.47-.16,yr-.02,z-.05,s*1.47+.16,yr+.18,z+.05,.01) for z in(3.3,4.4,5.5,6.6)]),GR,'metal',.5,.6,.4)
OFF=(0,.30,1.15)
# strapped cargo case
add(J(prism(cut(-.95,-5.05,.95,-2.0,.14),yr+.06,yr+.42,.03,'y',.02),prism(cut(-.93,-5.03,.93,-2.02,.14),yr+.44,yr+.80,.10,'y',.01))*np.array([1,1,1]),'#6a4426','leather',.9,.7,.05); add(J(prism(cut(-.97,-5.07,.97,-1.98,.14),yr+.405,yr+.455,.008,'y',.008)),GR,'metal',.5,.5,.6)
add(J(*[box(-1.0,yr+.02,z-.055,1.0,yr+.84,z+.055,.03) for z in(2.55,3.52,4.5)]),DK,'leather',.5,.7,.1); add(J(*[box(s*.99-.03,yr+.34,z-.09,s*.99+.03,yr+.54,z+.09,.01) for s in(1,-1) for z in(2.55,3.52,4.5)],*[box(s*.97-.03,yr+.20,z-.16,s*.97+.03,yr+.26,z+.16,.01) for s in(1,-1) for z in(3.05,4.0)]),GR,'metal',.4,.5,.6)
add(J(lathe([(0,-.45),(.22,-.45),(.26,-.40),(.26,.40),(.22,.45),(0,.45)],(.62,yr+.24,1.40),20,'z'),lathe([(0,-.45),(.20,-.45),(.24,-.40),(.24,.40),(.20,.45),(0,.45)],(-.62,yr+.22,1.35),20,'z')),CU,'rust',.7,.6,.4,smooth=1)
OFF=(0,0,0)
# forward lookout box
yf=3.44; OFF=(0,0,2.25); add(J(box(-1.0,yf-.05,-2.35,1.0,yf+.20,-.15,.04),box(-.72,yf+.20,-2.05,.72,yf+.34,-.45,.03),box(-.80,yf+.34,-2.12,.80,yf+.72,-.40,.05),box(-.66,yf+.72,-1.95,.66,yf+.82,-.58,.03)),DK,'rust',.8,.7,.3); add(J(*[box(s*.80-.02,yf+.42,z,s*.80+.02,yf+.64,z+.46,.01) for s in(1,-1) for z in(-2.0,-1.45,-.95)]),'#1a2228','metal',.5,.25,.4); add(box(-.5,yf+.44,-2.15,.5,yf+.62,-2.11,.008),'#ffb050','plastic',1,.5,0,1); add(J(*[tube([(s*.9,yf+.10,-.2),(s*.95,yf+.22,.3),(s*.8,yf+.25,.9)],.05,8,4) for s in(1,-1)]),CU,'metal',.5,.6,.5,smooth=1); OFF=(0,0,0)
for s in(1,-1): Q=patch(S[3],S[4],1,2,s); hatch(Q,.30,.5,.36,.28,DK); Q=patch(S[3],S[4],4,5,s); hatch(Q,.30,.38,.52,.52,DK); hatch(Q,.52,.38,.40,.48,GR); lamp(Q,.44,.82,.30,.10); Q=patch(S[4],S[5],4,5,s); lamp(Q,.35,.72,.30,.12); hatch(Q,.75,.40,.5,.46,GR); Q=patch(S[2],S[3],4,5,s); lamp(Q,.5,.85,.30,.08); Q=patch(S[0],S[1],3,4,s); lamp(Q,.35,.55,.22,.12)
for v in(.27,.73): hatch(TOP[2],.42,v,.72,.72,DK)
for s in(1,-1): Q=patch(S[4],S[5],3,4,s); hatch(Q,.24,.5,.62,.50,DK); hatch(Q,.52,.5,.46,.46,DK2)
# masts, dish, aerials
def mast(x,z,h,r,y=yr): add(J(lathe([(0,y),(r*3.4,y),(r*3.4,y+.14),(r*2.2,y+.2),(r*2.2,y+.55),(r*1.5,y+.6),(r*1.5,y+h*.42),(r*1.9,y+h*.43),(r*1.9,y+h*.50),(r,y+h*.51),(r,y+h*.86),(r*1.4,y+h*.865),(r*1.4,y+h*.90),(r*.45,y+h*.91),(r*.3,y+h*1.25),(0,y+h*1.25)],(x,0,z),12)),DK,'metal',.5,.55,.5,smooth=1)
add(box(-1.1,yr-.02,7.5,1.1,yr+.22,9.1,.05),DK,'rust',.8,.7,.3); mast(.35,8.75,3.4,.085,yr+.2); mast(-.10,8.45,3.7,.075,yr+.2); mast(.9,6.15,2.3,.04,yr)
add(box(.05,yr+.2,8.95,.55,yr+.95,9.25,.05),GR,'rust',.7,.7,.3); dc=v3(-.05,yr+.95,7.55); add(J(lathe([(0,yr+.2),(.16,yr+.2),(.14,yr+.4),(.07,yr+.5),(.06,yr+.9),(0,yr+.92)],(-.05,0,7.55),14)),GR,'metal',.5,.6,.5,smooth=1)
di=lathe([(0,0),(.22,.02),(.44,.09),(.60,.19),(.70,.30),(.715,.30),(.61,.17),(.45,.06),(.22,-.02),(0,-.04)],(0,0,0),36); di=rotax(di,(1,0,0),-.55,(0,0,0)); di=rotax(di,(0,0,1),-.35,(0,0,0))+dc; di=di[:,::-1]; add(di,'#c8c0b4','rust',1.2,.6,.1,smooth=1); ax=rotax(rotax(np.array([[[0,0,0],[0,.62,0],[0,0,0.]]]),(1,0,0),-.55,(0,0,0)),(0,0,1),-.35,(0,0,0))[0]; add(tube([dc+ax[0],dc+ax[1]],.02,6,1),DK,'metal',.5,.6,.5); add(lathe([(0,-.05),(.05,-.04),(.05,.04),(0,.05)],tuple(dc+ax[1]),10),DK,'metal',.5,.6,.5)
for x,z,h in((-.8,8.9,1.1),(.75,7.9,.8),(-.6,6.9,.55)): add(tube([(x,yr,z),(x,yr+h,z)],.018,6,1),GR,'metal',.5,.6,.5)
add(lathe([(0,0),(.05,.01),(.06,.06),(.04,.10),(0,.11)],(-.10,yr+.2+3.7*.905,8.45),10),'#ff4030','plastic',1,.5,0,4,smooth=1)
# ---------------------------------------------------------------- underneath: tank boxes, pipes, skids
yb_=-1.36
for s in(1,-1):
    OFF=(0,0,.50); add(J(prism(cut(min(s*1.55,s*3.15),-5.3,max(s*1.55,s*3.15),-3.25,.16),-2.10,-1.02,.06,'y',.06)),WH2,'rust',1,.7,.2,edge=None); add(J(box(min(s*3.10,s*3.19),-1.85,3.45,max(s*3.10,s*3.19),-1.25,5.1,.02)),WH,'rust',1,.7,.2); add(box(min(s*2.0,s*2.9),-1.88,3.17,max(s*2.0,s*2.9),-1.22,3.25,.02),CU,'rust',.6,.6,.4); add(box(s*3.0-.06,-1.9,3.16,s*3.0+.06,-1.2,3.24,.01),'#ffb050','plastic',1,.5,0,1)
    add(J(*[tube([(s*3.05,-.86-.14*i,2.2),(s*3.2,-.96-.14*i,3.0),(s*3.22,-.98-.14*i,5.2),(s*3.0,-.9-.1*i,6.0)],.06,8,5) for i in range(2)],tube([(s*2.4,-1.3,2.3),(s*2.6,-1.75,2.7),(s*2.6,-1.8,3.25)],.09,10,5)),CU,'metal',.5,.6,.5,smooth=1)
    OFF=(0,0,0)
    for z0,z1,w in((-3.6,-2.0,.8),(6.2,7.6,.9),(9.0,10.2,.8)): x=s*1.2; add(J(box(x-w/2,-1.68,z0,x+w/2,-1.15,z1,.08),lathe([(0,-.5),(.26,-.5),(.3,-.44),(.3,.44),(.26,.5),(0,.5)],(x,-1.72,(z0+z1)/2),16,'z')),DK,'rust',.8,.7,.3); add(box(x-.2,-1.62,z0-.03,x+.2,-1.50,z0+.02,.006),'#ffb050','plastic',1,.5,0,1)
add(J(box(-.7,-1.95,2.0,.7,-1.2,6.4,.10),box(-.5,-2.25,3.4,.5,-1.95,5.2,.08),*[box(-.85,-1.55,z,.85,-1.35,z+.16,.02) for z in np.arange(-3.6,8.5,.9) if not(-3.75<z<-1.95 or 6.05<z<7.65)]),DK,'rust',.8,.75,.3); add(J(*[tube([(x,-1.38,-4),(x,-1.45,0),(x,-1.45,8),(x*.8,-1.2,10.5)],.05,8,5) for x in(-.95,-.82,.95,.82)]),GR,'metal',.5,.6,.5,smooth=1)
# small fittings scattered over the hull
for A_,B_,bands in((S[2],S[3],(0,1)),(S[3],S[4],(0,1,4)),(S[4],S[5],(0,1,4)),(BODY[0],BODY[1],(0,2,4,4)),((7.85,RC2),(8.75,RC2),(1,2,4)),((10.45,RC2),(11.9,T2),(0,1,2,4)),((8.75,T1),(10.45,T1),(0,1,4))):
    for i in bands:
        for s in(1,-1):
            P=patch(A_,B_,i,i+1,s); q=np.random.default_rng(int(A_[0]*100)%977+i*13)
            for _ in range(4):
                u,v=q.uniform(.08,.92),q.uniform(.12,.88); t=q.random()
                if A_ is BODY[0] and i==2: continue
                if t<.4: w,h=q.uniform(.08,.26),q.uniform(.06,.18); add(onp(P,box(-w/2,-h/2,.02,w/2,h/2,.02+q.uniform(.04,.09),.012),u,v),q.choice([GR,DK,WH2]),'rust',.8,.7,.25)
                elif t<.7: add(onp(P,J(*[lathe([(.018,.03),(.015,.046),(0,.047)],(x,0,0),8,'z') for x in np.arange(5)*.10-.2]),u,v),GR,'metal',.4,.5,.6)
                else: L=q.uniform(.3,.7); add(onp(P,J(tube([(-L/2,0,.03),(-L/2,0,.085),(L/2,0,.085),(L/2,0,.03)],.014,6,2)),u,v),DK,'metal',.4,.5,.5)
# ---------------------------------------------------------------- put it together
V=np.concatenate([p[0] for p in PIECES]); C=np.concatenate([p[1] for p in PIECES]); E=np.concatenate([p[7] for p in PIECES]); cnt=[len(p[0]) for p in PIECES]; rep=lambda k:np.repeat([p[k] for p in PIECES],cnt); LAY,TIL,ROU,MET,EMI,SMO=rep(2),rep(3),rep(4),rep(5),rep(6),rep(8); pid=np.repeat(np.arange(len(PIECES)),cnt)
fn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-9; ok_=ok; V,C,E,LAY,TIL,ROU,MET,EMI,SMO,pid,fn,ar=[a[ok] for a in(V,C,E,LAY,TIL,ROU,MET,EMI,SMO,pid,fn,ar)]; fu=fn/ar[:,None]
# smooth shading only where asked, and only across gentle bends
N=np.repeat(fu[:,None],3,1).copy(); m=np.flatnonzero(SMO)
if len(m):
    key=np.unique(np.concatenate([np.round(V[m].reshape(-1,3),4),np.repeat(pid[m],3)[:,None]],1),axis=0,return_inverse=True)[1].reshape(-1); fi=np.repeat(m,3); o=np.argsort(key,kind='stable'); st=np.r_[0,np.flatnonzero(np.diff(key[o]))+1,len(o)]; out=np.zeros((len(key),3))
    for a,b in zip(st[:-1],st[1:]): c=o[a:b]; f=fi[c]; out[c]=((fu[f]@fu[f].T)>.72)@fn[f]
    N[m]=(out/np.linalg.norm(out,axis=1,keepdims=True)).reshape(-1,3,3)
print('pieces',len(PIECES),'tris',len(V),'box',V.reshape(-1,3).min(0).round(2),V.reshape(-1,3).max(0).round(2),flush=True)
HAL=[]; LID=[]
for p in PIECES:
    LID.append(len(HAL)+1 if p[6] in(1,4) else 0)
    if p[6] in(1,4): c=p[0].reshape(-1,3).mean(0); d=np.array([c[0],c[1]-1,0]); d/=np.linalg.norm(d)+1e-9; d=np.array([0,0,-1.]) if c[2]<-5.95 else d; sz=p[0].reshape(-1,3); HAL.append([*(c+d*.05),float(np.linalg.norm(sz.max(0)-sz.min(0))),p[6]])
G=np.concatenate(GLASS); np.savez('/home/claude/hull/hull.npz',V=V,C=C,E=E,N=N,LAY=LAY,TIL=TIL,ROU=ROU,MET=MET,EMI=EMI,G=G,HAL=np.array(HAL),LID=np.repeat(LID,cnt)[ok_])
