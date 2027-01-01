# Second pass on the cabin: rebuilds and adds parts so the room matches the reference picture more closely.
import numpy as np, json, math, random, shutil, os, glob
from math import sin,cos,pi
A='/home/claude/vr-parts/'; B='/home/claude/vr-parts2/'
for f in glob.glob(B+'*'): os.remove(f)
for f in glob.glob(A+'*'): shutil.copy(f,B)
man=json.load(open(A+'objects.json')); OB={o['name']:o for o in man['objects']}; GR=man['groups']; order=[o['name'] for o in man['objects']]
R=random.Random(12); v3=lambda *a:np.array(a,float); nrm=lambda v:v/(np.linalg.norm(v)+1e-12)
def rdobj(n):
    V=[];F=[]
    for l in open(B+OB[n]['file']):
        if l[:2]=='v ': V.append([float(q) for q in l.split()[1:4]])
        elif l[:2]=='f ': F.append([int(q.split('/')[0])-1 for q in l.split()[1:4]])
    return np.array(V),np.array(F)
# ---- shapes: each returns a list of triangles (n,3,3), outward facing
def ear(P):
    idx=list(range(len(P))); T=[]; cr=lambda a,b,c:(P[b][0]-P[a][0])*(P[c][1]-P[a][1])-(P[b][1]-P[a][1])*(P[c][0]-P[a][0]); g=0
    while len(idx)>3 and g<500:
        g+=1
        for k in range(len(idx)):
            a,b,c=idx[k-1],idx[k],idx[(k+1)%len(idx)]
            if cr(a,b,c)<=1e-12: continue
            if any(cr(a,b,q)>-1e-12 and cr(b,c,q)>-1e-12 and cr(c,a,q)>-1e-12 for q in idx if q not in(a,b,c)): continue
            T.append((a,b,c)); idx.pop(k); break
    T.append(tuple(idx)); return T
def inset(P,d):
    P=np.array(P,float); n=len(P); out=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; e,f=nrm(b-a),nrm(c-b); na,nb=np.array([-e[1],e[0]]),np.array([-f[1],f[0]]); m=na+nb; out.append(b+m*d/max(.3,(m@na)))
    return np.array(out)
AX={'y':lambda p,h:(p[0],h,-p[1]),'x':lambda p,h:(h,p[1],-p[0]),'z':lambda p,h:(p[0],p[1],h)}   # polygon plane -> room axes, all right-handed
def prism(P,h0,h1,b=0,ax='y',b0=0):
    P=np.array(P,float); 
    if ((P[:,0]*np.roll(P[:,1],-1))-(np.roll(P[:,0],-1)*P[:,1])).sum()<0: P=P[::-1]
    f=lambda p,h:AX[ax](p,h); L=[]
    if b0: L.append((inset(P,b0),h0)); L.append((P,h0+b0))
    else: L.append((P,h0))
    if b: L.append((P,h1-b)); L.append((inset(P,b),h1))
    else: L.append((P,h1))
    T=[]; n=len(P)
    for (Q,u),(S,w) in zip(L[:-1],L[1:]):
        for i in range(n): j=(i+1)%n; T+=[[f(Q[i],u),f(Q[j],u),f(S[j],w)],[f(Q[i],u),f(S[j],w),f(S[i],w)]]
    for a,b_,c in ear(L[-1][0]): T.append([f(L[-1][0][k],h1) for k in(a,b_,c)])
    for a,b_,c in ear(L[0][0]): T.append([f(L[0][0][k],h0) for k in(c,b_,a)])
    return np.array(T,float)
def cut(x0,y0,x1,y1,c=0,cs=None):   # rectangle with cut corners
    c0,c1,c2,c3=cs or (c,)*4; P=[]
    for (x,y,sx,sy,q,o) in((x0,y0,1,1,c0,0),(x1,y0,-1,1,c1,1),(x1,y1,-1,-1,c2,0),(x0,y1,1,-1,c3,1)):
        if q<=0: P.append((x,y)); continue
        a=(x,y+sy*q); b=(x+sx*q,y); P+= [a,b] if not o else [b,a]
    return P
def box(x0,y0,z0,x1,y1,z1,b=.004):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1)); b=min(b,.34*min(x1-x0,y1-y0,z1-z0)); return prism(cut(x0,-z1,x1,-z0,b),y0,y1,b,'y',b)
def lathe(prof,c=(0,0,0),n=20,ax='y'):
    T=[]; q=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n+1)]; mp=dict(y=lambda r,s,h:(r*s[0],h,-r*s[1]),x=lambda r,s,h:(h,r*s[1],-r*s[0]),z=lambda r,s,h:(r*s[0],r*s[1],h))[ax]
    for (r0,h0),(r1,h1) in zip(prof[:-1],prof[1:]):
        for i in range(n):
            a,b,c_,d=mp(r0,q[i],h0),mp(r0,q[i+1],h0),mp(r1,q[i+1],h1),mp(r1,q[i],h1)
            if r0>1e-6: T.append([a,b,c_])
            if r1>1e-6: T.append([a,c_,d])
    return np.array(T,float)+np.array(c,float)
def spline(P,k=5):
    P=[np.array(p,float) for p in P]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        for j in range(k): t=j/k; a,b,c,d=P[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-2]]
def tube(P,r,n=6,k=4,rib=0,closed=False):
    P=spline(P,k) if k>1 else [np.array(p,float) for p in P]; T=[]; rg=[]; u=None
    for i,p in enumerate(P):
        t=nrm(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); u=nrm(np.cross(t,[0,1,.13]) if u is None else u-t*(u@t)); w=np.cross(t,u); q=r*(1+(rib if i%2 else 0)); rg.append([p+q*(cos(2*pi*j/n)*u+sin(2*pi*j/n)*w) for j in range(n)])
    for a,b in zip(rg[:-1],rg[1:]):
        for j in range(n): m=(j+1)%n; T+=[[a[j],a[m],b[m]],[a[j],b[m],b[j]]]
    for g,s in((rg[0],-1),(rg[-1],1)):
        for j in range(1,n-1): T.append([g[0],g[j],g[j+1]] if s>0 else [g[0],g[j+1],g[j]])
    return np.array(T)
def torus(c,r,d,ax='z',n=22,m=7):
    q={'z':lambda a,b,h:(a,b,h),'x':lambda a,b,h:(h,b,-a),'y':lambda a,b,h:(a,h,-b)}[ax]; T=[]; P=[[np.array(c)+q((r+d*cos(2*pi*j/m))*cos(2*pi*i/n),(r+d*cos(2*pi*j/m))*sin(2*pi*i/n),d*sin(2*pi*j/m)) for j in range(m)] for i in range(n)]
    for i in range(n):
        for j in range(m): a,b,c_,e=P[i][j],P[(i+1)%n][j],P[(i+1)%n][(j+1)%m],P[i][(j+1)%m]; T+=[[a,b,c_],[a,c_,e]]
    return np.array(T)
J=lambda *a:np.concatenate([x for x in a if len(x)])
def rotY(T,a,c=(0,0,0)): c=np.array(c,float); M=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]]); return (T-c)@M.T+c
def rotax(T,ax,a,c): c=np.array(c,float); x,y,z=nrm(np.array(ax,float)); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); M=np.eye(3)+sin(a)*K+(1-cos(a))*K@K; return (T-c)@M.T+c
def write(name,T,group,skin,color,crease=.80,uv=None):
    T=np.asarray(T,float); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ln=np.linalg.norm(fn,axis=1); ok=ln>1e-11; T,fn,ln=T[ok],fn[ok],ln[ok]; 
    if uv is not None: uv=uv[ok]
    fu=fn/ln[:,None]; P=T.reshape(-1,3); key=np.unique(P.round(5),axis=0,return_inverse=True)[1].reshape(-1); N=np.repeat(fn,3,0)*0; o=np.argsort(key,kind='stable'); st=np.r_[0,np.flatnonzero(np.diff(key[o]))+1,len(o)]; cn=np.repeat(np.arange(len(T)),3)
    for a,b in zip(st[:-1],st[1:]): c=o[a:b]; f=cn[c]; N[c]=((fu[f]@fu[f].T)>crease)@fn[f]
    N/=np.linalg.norm(N,axis=1,keepdims=True); U=uv.reshape(-1,2) if uv is not None else np.zeros((len(P),2)); K,inv=np.unique(np.concatenate([P.round(5),N.round(4),U.round(4)],1),axis=0,return_inverse=True); inv=inv.reshape(-1)
    with open(B+name+'.obj','w') as f:
        f.write('\n'.join(f'v {k[0]} {k[1]} {k[2]}' for k in K)+'\n'); 
        if uv is not None: f.write('\n'.join(f'vt {k[6]} {k[7]}' for k in K)+'\n')
        f.write('\n'.join(f'vn {k[3]} {k[4]} {k[5]}' for k in K)+'\n'); g=(lambda i:f'{i+1}/{i+1}/{i+1}') if uv is not None else (lambda i:f'{i+1}//{i+1}'); f.write('\n'.join('f '+' '.join(g(i) for i in t) for t in inv.reshape(-1,3))+'\n')
    old=OB.get(name,{}); OB[name]=dict(old,name=name,file=name+'.obj',group=group,skin=skin,color=color,uv=uv is not None,double_sided=False,tris=len(T),min=P.min(0).round(4).tolist(),max=P.max(0).round(4).tolist(),glow=1 if skin.startswith('light') else 0)
    if name not in order: order.append(name)
def drop(*names):
    for n in names:
        OB.pop(n); order.remove(n)
        for g in GR.values():
            if n in g['parts']: g['parts'].remove(n)
def grp(g,parts,kind=None,at=None):   # parts: name -> (tris,skin,color)
    al=np.concatenate([p[0].reshape(-1,3) for p in parts.values()]); lo,hi=al.min(0),al.max(0); c=at if at is not None else ((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2)
    M=np.eye(4); M[:3,3]=c; GR[g]=dict(movable=True,kind=kind,moves_with=None,parts=list(parts),matrix=M.round(6).tolist())
    for n,p in parts.items(): write(n,p[0],g,p[1],p[2],uv=p[3] if len(p)>3 else None)
room=lambda n,T,skin,color,**k:(write(n,T,'room',skin,color,**k),GR['room']['parts'].append(n) if n not in GR['room']['parts'] else 0)
STEEL='#7a7068'; PANEL='#6a615a'; EDGE='#8b8178'; BLK='#2a292c'; COP='#9a6a3a'; GOLD='#c9983f'; AMB='#ffa445'
# ================================================================ bed: deeper and thicker
BX,BY=-.66,.64
room('bed_base',J(box(-2.07,.0,-3.07,BX-.03,.34,-1.33,.012),*[box(BX-.032,.07,z0,BX-.012,.30,z1,.006) for z0,z1 in((-2.40,-1.92),(-1.88,-1.40))]),'rust',PANEL)
room('bed_trim',J(box(-2.07,.335,-3.07,BX-.004,.372,-1.318,.008),*[box(BX-.014,.20,z-.06,BX+.004,.225,z+.06,.004) for z in(-2.16,-1.64)]),'metal','#4a4440')
room('bed_light',box(BX-.03,.03,-3.05,BX-.005,.065,-2.46,.004),'light_amber',AMB)
def soft(x0,y0,z0,x1,y1,z1,r=.05):
    c=cut(x0,-z1,x1,-z0,r*.9); return J(prism(c,y0+.0,y1-r,0,'y'),prism(c,y1-r,y1-r*.45,r*.25,'y'),prism(inset(c,r*.25),y1-r*.45,y1,r*.42,'y'))
room('mattress',soft(-2.07,.36,-3.07,BX-.02,BY,-1.34),'linen','#4b4a50',crease=.4)
for i,p in enumerate(('pillow_cream','pillow_oat','pillow_rust','pillow_slate','pillow_kilim','pillow_olive')):   # plumper, and piled in two loose rows
    M=np.array(GR[p]['matrix']); k=(1.20,1.26,1.20,1.16,1.12,1.14)[i]; d=v3(.02 if i<3 else .13,BY-.565,(.02,.0,-.0,.03,.05,-.03)[i]); V,F=rdobj(p); c=M[:3,3].copy(); L=open(B+p+'.obj').read().split('\n'); it=iter(((V-c)*k+c+d)); open(B+p+'.obj','w').write('\n'.join('v %.5f %.5f %.5f'%tuple(next(it)) if l[:2]=='v ' else l for l in L)); M[:3,3]=c+d; GR[p]['matrix']=M.tolist(); W=(V-c)*k+c+d; OB[p]['min'],OB[p]['max']=W.min(0).tolist(),W.max(0).tolist()
OB['pillow_rust']['color']='#7d2f1c'; OB['pillow_slate']['color']='#4a4c48'
# ================================================================ desk and counter: thick slabs, cut corners, worn chamfers
desk=[(1.40,3.06),(1.40,1.98),(1.18,1.70),(1.18,1.02),(1.33,.86),(2.09,.86),(2.09,3.06)]
def plates(poly_list,y,gap=.004): return J(*[prism(inset(p,gap) if True else p,y-.006,y,.0035,'y') for p in poly_list])
ccw=lambda P:P if sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))>0 else P[::-1]
di=[tuple(p) for p in inset(ccw(desk),.022)]
room('desk_top',J(prism(desk,.665,.757,.016,'y',.012),plates([ccw([(1.425,3.04),(1.425,2.32),(2.07,2.32),(2.07,3.04)]),ccw([(1.425,2.32),(1.425,1.972),(1.36,1.888),(2.07,1.888),(2.07,2.32)]),ccw([(1.36,1.888),(1.204,1.69),(1.204,1.40),(2.07,1.40),(2.07,1.888)]),ccw([(1.204,1.40),(1.204,1.032),(1.342,.884),(2.07,.884),(2.07,1.40)])],.7622)),'rust',EDGE)
room('desk_body',J(prism([(1.50,3.06),(1.50,2.0),(1.34,1.62),(1.34,1.06),(1.42,.93),(2.09,.93),(2.09,3.06)][3:6]+[(2.09,1.52),(1.34,1.52)],0,.665,.0,'y'),prism(cut(1.98,1.52,2.09,3.06),0,.665,0,'y')),'rust','#5d5550')
room('desk_doors',J(*[prism(cut(-z1,y0,-z0,y1,.018),1.3135,1.3405,0,'x') if 0 else rotY(prism(cut(z0,y0,z1,y1,.018),0,.024,.006,'z'),-pi/2,(0,0,0))+v3(1.34,0,0) for z0,z1,y0,y1 in((-1.49,-1.09,.47,.64),(-1.49,-1.09,.08,.45))],*[prism(cut(x0,y0,x1,y1,.018),-.93,-.906,.006,'z') for x0,x1,y0,y1 in((1.45,2.05,.47,.64),(1.45,1.74,.08,.45),(1.76,2.05,.08,.45))],box(1.395,.665,-1.95,1.402,.70,-3.04)),'rust',STEEL)
room('desk_handles',J(*[box(1.296,y-.018,-1.38,1.314,y+.018,-1.20,.005) for y in(.575,.38)],*[box(x-.08,y-.016,-.905,x+.08,y+.016,-.888,.005) for x,y in((1.75,.575),(1.595,.39),(1.905,.39))]),'copper',COP)
room('desk_studs',J(*[lathe([(.0,.004),(.006,.003),(.008,0)][::-1],(1.18,.711,z),8,'x')*v3(1,1,1) for z in()],*[box(1.174,.70,z-.02,1.181,.722,z+.02,.003) for z in(-1.62,-1.36,-1.10)],*[box(1.394,.70,z-.02,1.401,.722,z+.02,.003) for z in(-2.9,-2.55,-2.2)]),'black',BLK)
cn=[(-2.03,3.10),(2.03,3.10),(2.03,3.20),(1.10,3.74),(-1.10,3.74),(-2.03,3.20)]
room('counter_top',J(prism([(p[0],p[1]) for p in cn],.668,.757,.014,'y',.010),plates([ccw([(-2.0,3.118),(-.80,3.118),(-.80,3.70),(-1.09,3.70),(-2.0,3.19)]),ccw([(-.80,3.118),(.66,3.118),(.66,3.70),(-.80,3.70)]),ccw([(.66,3.118),(1.38,3.118),(1.38,3.55),(1.09,3.70),(.66,3.70)])],.7622)),'rust',EDGE)
fr=lambda x0,y0,x1,y1,c=.03,t=.028,b=.007:prism(cut(x0,y0,x1,y1,c),-3.15,-3.15+t,b,'z')
room('counter_doors',J(fr(-.80,.11,.60,.65,.055),prism(cut(-.70,.19,.50,.59,.05),-3.124,-3.115,.005,'z'),fr(.70,.08,1.32,.40,.03),fr(-1.0,.05,-.84,.65,.03),*[box(x-.035,.0,-3.16,x+.035,.668,-3.10,.010) for x in(-.82,.65,1.37)]),'rust',STEEL)
room('counter_grille',J(fr(.70,.43,1.32,.65,.02,.02,.004),*[box(.74,.455+i*.036,-3.134,1.28,.474+i*.036,-3.112,.003) for i in range(5)]),'black',BLK)
room('counter_cables',J(tube([(-.86,.75,-3.085),(-.87,.55,-3.07),(-.85,.30,-3.08),(-.88,.02,-3.09)],.011),tube([(-.90,.75,-3.085),(-.93,.5,-3.075),(-.91,.25,-3.085),(-.94,.02,-3.09)],.008),tube([(-.80,.72,-3.08),(-.60,.60,-3.095),(-.30,.655,-3.10)],.006)),'black','#1f1d20')
# ================================================================ crate and foreground lid
room_=None
GR['crate']['parts']=['crate','crate_trim']; write('crate',J(prism(cut(1.16,.25,2.07,.79,.06),.03,.66,.035,'y',.012),prism(cut(1.25,.33,1.98,.71,.05),.655,.686,.012,'y'),box(1.30,.0,-.72,1.40,.03,-.62),box(1.85,.0,-.72,1.95,.03,-.62),box(1.30,.0,-.40,1.40,.03,-.30),box(1.85,.0,-.40,1.95,.03,-.30)),'crate','rust',STEEL)
write('crate_trim',J(box(1.145,.33,-.60,1.17,.45,-.44,.006),*[box(x-.03,.42,-.806,x+.03,.56,-.786,.006) for x in(1.35,1.85)],box(1.15,.50,-.79,1.165,.515,-.25,.002)),'crate','black',BLK)
# trunk: corner guards and a chamfered lid lip
write('trunk_trim',J(*[box(x-.018,.0,z-.018,x+.018,.60,z+.018,.008) for x in(-1.445,-.70) for z in(-1.20,-.66)],box(-1.46,.425,-1.215,-.68,.445,-.64,.005),box(-1.46,.0,-1.215,-.68,.03,-.64,.006)),'trunk','metal','#5b5450')
# ================================================================ shelves, thicker with bevels, and rails behind them
room('left_shelves',J(box(-2.115,1.252,-2.42,-1.82,1.2995,-1.34,.008),box(-2.115,1.652,-2.42,-1.82,1.6995,-1.34,.008),box(-2.12,1.18,-1.36,-1.98,1.72,-1.335,.006),box(-2.12,1.18,-2.425,-1.98,1.72,-2.40,.006)),'rust','#8f857c')
room('right_shelves',J(box(1.83,1.452,-2.65,2.115,1.4995,-1.38,.008),box(1.98,1.38,-1.40,2.12,1.52,-1.375,.006)),'rust','#8f857c')
# ================================================================ walls: steel plates of mixed sizes, vents, boxes, pipes, cables
def panels(u0,u1,v0,v1,seed,skip=()):
    r=random.Random(seed); o=[]; 
    def sp(a,b,c,d,k):
        w,h=c-a,d-b
        if k==0 or (w<.42 and h<.42) or (k<3 and r.random()<.22): o.append((a,b,c,d)); return
        t=r.choice((.36,.5,.62))
        if w>h*.9: m=a+w*t; sp(a,b,m,d,k-1); sp(m,b,c,d,k-1)
        else: m=b+h*t; sp(a,b,c,m,k-1); sp(a,m,c,d,k-1)
    sp(u0,v0,u1,v1,5); return o
def wallset(P,mk,seed):   # plates, dark vents, bolts for one wall; mk maps (u,v,depth polygon)
    r=random.Random(seed); pl=[];vt=[];bo=[]
    for a,b,c,d in P:
        g=.006; t=r.choice((.006,.010,.014)); q=cut(a+g,b+g,c-g,d-g,r.choice((.012,.02,.035,.05)) if min(c-a,d-b)>.2 else .01); pl.append(mk(q,0,t,.004))
        w,h=c-a,d-b
        if r.random()<.26 and w>.22 and h>.18:
            x0,x1=a+w*.24,a+w*.76; y=b+h*.28; k=0
            while y<b+h*.72 and k<8: vt.append(mk(cut(x0,y,x1,y+.013,.004),t-.002,t+.004,.002)); y+=.027; k+=1
        elif r.random()<.35 and w>.25 and h>.25: pl.append(mk(cut(a+.045,b+.045,c-.045,d-.045,.03),t-.002,t+.006,.004))
        for x,y in((a+.028,b+.028),(c-.028,b+.028),(c-.028,d-.028),(a+.028,d-.028)):
            if min(w,h)>.2: bo.append(mk([(x+.006*cos(i*pi/3),y+.006*sin(i*pi/3)) for i in range(6)],t,t+.004,.002))
    return pl,vt,bo
def onL(q,a,b,c): return rotY(prism([(p[0],p[1]) for p in q],a,b,c,'z'),pi/2)+v3(-2.13,0,0)      # u=-z
def onR(q,a,b,c): return rotY(prism([(p[0],p[1]) for p in q],a,b,c,'z'),-pi/2)+v3(2.13,0,0)       # u=z
def onD(q,a,b,c): return rotY(prism([(p[0],p[1]) for p in q],a,b,c,'z'),pi)+v3(0,0,0)             # u=-x
for nm,mk,(u0,u1),sd in(('left',onL,(.06,3.08),5),('right',onR,(-3.08,-.06),9)):
    P=panels(u0,u1,.03,2.06,sd); pl,vt,bo=wallset(P,mk,sd); room(nm+'_panels',J(*pl),'rust',PANEL); room(nm+'_vents',J(*vt),'black',BLK); room(nm+'_bolts',J(*bo),'metal','#8a8078')
P=panels(-2.07,-.60,.03,2.16,21)+panels(.80,2.07,.03,2.16,23); pl,vt,bo=wallset(P,onD,4); room('door_wall_panels',J(*pl),'rust',PANEL); room('door_vents',J(*vt),'black',BLK); room('door_bolts',J(*bo),'metal','#8a8078')
LX=-2.085; RX=2.085
def run(x,pts,r,**k): return tube([(x+p[2] if len(p)>2 else x,p[1],p[0]) for p in pts],r,**k)
room('gx_hoses',J(run(LX,[(-1.24,.60),(-1.23,1.1),(-1.25,1.55),(-1.22,1.86,.03),(-1.16,2.05,.10)],.027,rib=.10,k=9),run(LX,[(-1.17,.60),(-1.165,1.0),(-1.18,1.5),(-1.14,1.82,.03),(-1.05,2.05,.12)],.021,rib=.10,k=9),run(LX,[(-1.115,.60),(-1.11,1.2),(-1.12,1.7),(-1.0,1.98,.05),(-.8,2.03,.06)],.013),
 run(RX,[(-1.24,.77),(-1.25,1.2),(-1.22,1.62),(-1.1,1.9,-.03),(-.8,2.02,-.05)],.022,rib=.10,k=9),run(RX,[(-1.17,.77),(-1.18,1.3),(-1.12,1.7),(-.9,1.86),(-.5,1.88),(-.2,1.96)],.012)),'black','#242225')
room('left_pipes',J(run(LX+.005,[(-3.06,1.98),(-.12,1.98)],.018,k=1),run(LX+.01,[(-3.06,1.925),(-.12,1.925)],.011,k=1),run(LX,[(-.98,.76),(-.98,1.92)],.015,k=1),run(LX,[(-.93,.76),(-.93,1.3),(-.80,1.42),(-.80,1.92)],.010),run(LX,[(-2.46,.70),(-2.46,1.92)],.012,k=1),*[lathe([(.0,.02),(.028,.02),(.028,-.02),(0,-.02)][::-1],(LX+.005,1.98,z),10,'z') for z in(-2.7,-1.9,-1.0,-.4)]),'copper',COP)
room('right_pipes',J(run(RX-.005,[(-3.06,1.98),(-.10,1.98)],.018,k=1),run(RX-.01,[(-3.06,1.925),(-.10,1.925)],.011,k=1),run(RX,[(-1.02,.77),(-1.02,1.92)],.015,k=1),run(RX,[(-.97,.77),(-.97,1.25),(-.86,1.36),(-.86,1.92)],.010),*[lathe([(.0,.02),(.028,.02),(.028,-.02),(0,-.02)][::-1],(RX-.005,1.98,z),10,'z') for z in(-2.8,-2.1,-1.3,-.5)]),'copper',COP)
def jb(side,z,y,w,h,d): return box(-2.125,y-h/2,z-w/2,-2.125+d,y+h/2,z+w/2,.008) if side<0 else box(2.125-d,y-h/2,z-w/2,2.125,y+h/2,z+w/2,.008)
room('gx_boxes',J(jb(-1,-.72,1.62,.16,.22,.07),jb(-1,-.52,1.60,.12,.14,.05),jb(-1,-1.06,1.72,.10,.16,.06),jb(-1,-2.68,1.02,.18,.12,.05),jb(1,-.66,1.66,.18,.24,.07),jb(1,-.42,1.70,.12,.15,.05),jb(1,-2.86,1.64,.16,.20,.06),jb(1,-.30,1.30,.14,.26,.06),jb(1,-2.88,1.28,.10,.14,.05),box(-1.02,1.30,-.075,-.84,1.56,-.01,.008),box(1.60,1.02,-.065,1.78,1.30,-.01,.008)),'rust',EDGE)
led=lambda s,z,y:box(-2.125+.05,y-.006,z-.006,-2.125+.075,y+.006,z+.006,.001) if s<0 else box(2.05,y-.006,z-.006,2.075,y+.006,z+.006,.001)
room('gx_leds',J(led(-1,-.68,1.70),led(-1,-.72,1.70),led(-1,-.76,1.70),led(1,-.62,1.74),led(1,-.66,1.74),led(1,-.70,1.74),*[box(-.98+i*.035,1.515,-.079,-.965+i*.035,1.53,-.073,.001) for i in range(3)]),'light_amber','#ff9c3a')
def gauge(c,ax,s,r): 
    p=[(r,0),(r,.028),(r*.93,.034),(r*.86,.030),(r*.86,.022),(0,.022)]; T=lathe([(a,b*s) for a,b in p],c,22,ax); return T if s>0 else T[:,::-1]
GA=[((-2.12,1.62,-.60+.0),'x',1,.0),((-2.115,1.80,-.62),'x',1,.055),((-2.115,1.79,-.46),'x',1,.042),((2.115,1.86,-.62),'x',-1,.0),((2.115,1.52,-.44),'x',-1,.055),((2.115,1.50,-.62),'x',-1,.040),((-.93,1.70,-.015),'z',-1,.055),((1.68,1.44,-.015),'z',-1,.05)]
room('gx_gauges',J(*[gauge(c,a,s,r) for c,a,s,r in GA if r]),'copper',COP)
room('gx_dials',J(*[lathe([(r*.84,.0235*s),(0,.0236*s)],c,20,a) if s>0 else lathe([(r*.84,.0235*s),(0,.0236*s)],c,20,a)[:,::-1] for c,a,s,r in GA if r]),'paper','#d9c9a6')
room('gx_needles',J(*[(box(c[0]+.0245*s-.0008,c[1]-.003,c[2]-.002,c[0]+.0245*s+.0008,c[1]+r*.7,c[2]+.002,.0005) if a=='x' else box(c[0]-.002,c[1]-.003,c[2]+.0245*s-.0008,c[0]+.002,c[1]+r*.7,c[2]+.0245*s+.0008,.0005)) for c,a,s,r in GA if r]),'black','#5a1c12')
room('gx_cables',J(run(LX,[(-.72,1.50),(-.70,1.25),(-.55,1.10),(-.42,1.25),(-.45,1.55)],.007),run(LX,[(-.52,1.52),(-.50,1.0),(-.62,.78)],.006),run(LX,[(-2.68,.96),(-2.80,.80),(-2.95,.72)],.006),run(LX,[(-3.05,1.90),(-2.9,1.83),(-2.7,1.90),(-2.5,1.84),(-2.45,1.9)],.006),run(RX,[(-.66,1.54),(-.60,1.2),(-.46,1.05),(-.34,1.14)],.007),run(RX,[(-2.86,1.54),(-2.88,1.42),(-2.88,1.36)],.006),run(RX,[(-.72,1.54),(-.80,1.15),(-.76,.79)],.006),run(RX,[(-2.95,1.9),(-2.75,1.82),(-2.5,1.88),(-2.2,1.80),(-1.9,1.9)],.006),
 tube([(-.93,1.30,-.03),(-.96,1.05,-.035),(-1.15,.9,-.03),(-1.3,1.0,-.03)],.007),tube([(1.69,1.02,-.03),(1.66,.85,-.03),(1.5,.74,-.03)],.007)),'black','#1c1a1d')
HK=[(-1,-2.98,1.86),(-1,-2.74,1.87),(-1,-2.54,1.86),(-1,-.88,1.58),(-1,-.36,1.66),(-1,-.24,1.66),(1,-1.12,1.60),(1,-.80,1.66),(1,-.22,1.72),(1,-.52,1.30)]
room('gx_hooks',J(*[run(LX-.03 if s<0 else RX+.03,[(z,y+.02),(z,y,.045*-s),(z,y+.018,.06*-s)],.0035,n=6) for s,z,y in HK],*[tube([(x,1.80,-.02),(x,1.775,-.06),(x,1.79,-.072)],.0035,6) for x in(-1.86,-1.62,-1.38,1.0,1.24,1.48)],box(-1.94,1.785,-.03,-1.30,1.825,-.012,.004),box(.92,1.785,-.03,1.56,1.825,-.012,.004)),'metal','#8a8078')
# ceiling: pipes stay, lamp glass gets ribs
for s,n in((-1,'left'),(1,'right')):
    x0,x1=(1.42,1.68); X=lambda a:s*a
    room(f'bulkhead_{n}_ribs',J(*[box(min(X(1.405),X(1.695)),2.060,z-.006,max(X(1.405),X(1.695)),2.086,z+.006,.002) for z in np.linspace(-2.40,-.54,9)],*[box(min(X(a-.006),X(a+.006)),2.060,-2.52,max(X(a-.006),X(a+.006)),2.086,-.42,.002) for a in(1.55,)]),'black','#3a2c22')
    OB[f'bulkhead_{n}_light']['color']=AMB
    room(f'gx_under_{n}',J(*[box(min(X(a),X(a+.05)),2.045,z0,max(X(a),X(a+.05)),2.085,z1,.006) for a,z0,z1 in((1.24,-2.9,-1.9),(1.24,-1.7,-.6),(1.88,-2.7,-1.5))],tube([(X(1.80),2.06,-3.0),(X(1.80),2.06,-.3)],.016,8,1),tube([(X(1.34),2.065,-3.0),(X(1.34),2.065,-.3)],.009,6,1)),'metal','#5a524c')
for n in('counter_lights','left_shelf_lights','right_shelf_lights','door_lamp','lantern_glow','console_front_keys','console_keys','light_bar_glow','tool_case_lights'): OB[n]['color']=AMB
# ================================================================ flight desk: two stacked monitors with cut corners
def monitor(name,screen,c,w,h,yaw,skin):
    T=J(prism(cut(-w/2,-h/2,w/2,h/2,.022),-.030,.004,.008,'z',.010),prism(cut(-w*.30,-h*.36,w*.30,h*.36,.02),-.052,-.028,.0,'z',.012)); 
    S=prism(cut(-w/2+.020,-h/2+.022,w/2-.020,h/2-.020,.012),.003,.0052,0,'z')
    tr=J(*[box(-w*.32+i*.03,-h/2+.007,.002,-w*.32+.018+i*.03,-h/2+.014,.0055,.001) for i in range(5)])
    f=lambda t:rotY(t,yaw)+np.array(c); return f(T),f(S),f(tr)
yw=-1.13; 
for nm,sc,y,foot in(('monitor_ship','screen_ship',.9195,1),('monitor_wave','screen_wave',1.218,0)):
    T,S,K=monitor(nm,sc,(1.715,y,-2.845),.375,.285,yw,sc)
    if foot: T=J(T,rotY(box(-.13,.7625-y,-.075,.13,.7625-y+.016,.045,.004),yw)+np.array((1.715,y,-2.845)))
    grp(nm,{nm:(T,'black','#262529'),nm+'_screen':(S,sc,'#23718c'),nm+'_keys':(K,'light_amber',AMB)},'screen' if foot else 'hang')
grp('brass_cup',{'brass_cup':(lathe([(0,0),(.034,0),(.037,.004),(.038,.09),(.034,.09),(.033,.008),(0,.008)],(1.50,.7625,-2.60),20),'gold',GOLD)})
room('gx_arm',J(tube([(1.775,.76,-2.865),(1.775,1.24,-2.865)],.014,8,1),box(1.735,.762,-2.91,1.815,.775,-2.82,.004),box(1.745,1.19,-2.885,1.79,1.25,-2.845,.005)),'metal','#5a524c')
# ================================================================ helmet
def helmet():
    na,ne=40,24; H={'s':[],'v':[],'b':[],'o':[]}; f=nrm(v3(.80,0,.60)); rt=np.cross([0,1,0],f); c0=v3(-1.235,.755,-.955)
    def reg(az,el):
        a=abs(az)
        if a<76 and -26-(8 if a<34 else 0)<el<24-(a/76)**2*9: return 'v'
        if a<83 and -33-(8 if a<38 else 0)<el<30-(a/83)**2*9: return 'b'
        if a<30 and el<=-34: return 'b' if a<15 and el>-50 else 's'
        if 84<a<108 and -20<el<10: return 'b'
        if 100<a<140 and 26<el<48: return 'b'
        if a<12 and 48<el<66: return 'b'
        if 118<a<150 and -30<el<-8: return 'b'
        if 90<a<101 and 14<el<21: return 'o'
        return 's'
    def P(az,el,k):
        A,E=math.radians(az),math.radians(el); r=v3(.128*cos(E)*sin(A),.148*sin(E),.158*cos(E)*cos(A)); 
        if el<-20 and abs(az)<60: r[2]+=.020*(1-(az/60)**2)*min(1,(-20-el)/14)
        if el<-30: r[0]*=1-.004*(-30-el); r[2]*=1-.003*(-30-el)
        d={'v':-.006,'b':.002,'s':0,'o':.002}[k]; r=r*(1+d/.14); return c0+rt*r[0]+v3(0,1,0)*r[1]+f*r[2]
    A=np.linspace(-180,180,na*2+1); E=np.linspace(-62,90,ne*2+1)
    A=A[::1];E=E[::1]
    for i in range(len(A)-1):
        for j in range(len(E)-1):
            k=reg((A[i]+A[i+1])/2,(E[j]+E[j+1])/2); q=[P(A[i],E[j],k),P(A[i+1],E[j],k),P(A[i+1],E[j+1],k),P(A[i],E[j+1],k)]; H[k]+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    for sd in(-1,1):   # ear pods
        c=c0+rt*.125*sd-f*.012; T=lathe([(0,.020),(.030,.018),(.036,.010),(.038,-.01)][::-1],(0,0,0),18,'z'); X=rt*sd; Y=v3(0,1,0); Z=np.cross(X,Y); H['b']+=[[c+Z*p[0]+Y*p[1]+X*p[2] for p in t] for t in T]
    base=torus(c0-v3(0,.135,0),.088,.014,'y',26,8); H['b']+=list(base); return {k:np.array(t) for k,t in H.items() if len(t)}
H=helmet()
for k in H:
    n=np.cross(H[k][:,1]-H[k][:,0],H[k][:,2]-H[k][:,0]); c=H[k].mean(1)-v3(-1.235,.755,-.955); fl=(n*c).sum(1)<0
    if k!='b': H[k][fl]=H[k][fl][:,::-1]
hb=H['b']; ctr=v3(-1.235,.755,-.955); n=np.cross(hb[:,1]-hb[:,0],hb[:,2]-hb[:,0]); k_=len(hb)-26*8*2; fl=((n*(hb.mean(1)-ctr)).sum(1)<0); fl[k_:]=False; hb[fl]=hb[fl][:,::-1]
lift=.6095-min(H[k].reshape(-1,3)[:,1].min() for k in H)
drop('helmet_trim'); grp('helmet',{'helmet_shell':(H['s']+v3(0,lift,0),'paint_white','#d8d2c8'),'helmet_visor':(H['v']+v3(0,lift,0),'visor','#15151b'),'helmet_trim':(H['b']+v3(0,lift,0),'black','#232226'),'helmet_marks':(H['o']+v3(0,lift,0),'paint_red','#b9552a')})
# ================================================================ things to collect: hung on the walls and set on the shelves
def pic(n,side,z,y,w,h,tilt,img,off=0,curl=0):   # a print with a white border, pinned up
    b=.013; g=lambda a,b_,c,d,t0,t1:prism([(a,b_),(c,b_),(c,d),(a,d)],t0,t1,0,'z')
    P=g(-w/2,-h/2,w/2,h/2,0,.0016); I=g(-w/2+b,-h/2+b*(2.2 if h>w*.9 else 1),w/2-b,h/2-b,.0014,.0022)
    a={-1:pi/2,1:-pi/2,0:pi}[side]; x={-1:(-2.1135+off,y,z),1:(2.1135-off,y,z),0:(z,y,-.0165-off)}[side]
    f=lambda T:rotY(rotax(T,(0,0,1),tilt,(0,0,0)),a)+np.array(x); grp(n,{n:(f(P),'paper','#d8cbb4'),n+'_image':(f(I),'photo','#6d6a7c')},'picture')
for k in range(1,6):
    for q in(f'picture_{k}',f'picture_{k}_image'): OB.pop(q); order.remove(q)
    GR.pop(f'picture_{k}')
PIC=[(1,-1,-2.80,1.58,.27,.34,.04,0,.003),(2,-1,-2.60,1.36,.24,.29,-.05,1,0),(3,-1,-2.84,1.20,.16,.18,.03,2,.003),(4,-1,-2.56,1.76,.25,.19,-.03,3,.003),(5,-1,-2.99,1.78,.15,.19,.06,4,0),(6,-1,-2.99,1.38,.13,.17,-.06,5,.003),(7,-1,-2.98,1.06,.12,.10,.05,6,0),(8,-1,-2.62,1.10,.14,.12,-.04,7,0),
 (9,-1,-.62,1.33,.28,.20,.03,8,0),(10,-1,-.38,1.36,.15,.20,-.05,9,.003),(11,1,-.98+.02,1.52,.13,.17,.05,10,.004),(12,1,-.74,1.30,.22,.28,-.03,11,0),(13,1,-.55,1.10,.15,.12,.05,12,.003),(14,1,-2.98,1.50,.13,.18,.03,13,0),(15,0,-1.60,1.42,.46,.58,.012,14,0),(16,0,-1.16,1.12,.16,.13,-.05,6,.003),(17,0,1.22,1.36,.34,.44,-.015,15,0),(18,0,1.52,1.52,.14,.18,.06,10,.003)]
for a in PIC: pic(f'picture_{a[0]}',a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8])
IMG={f'picture_{a[0]}_image':a[7] for a in PIC}
def hang(n,parts): grp(n,parts,'hang')
hx=lambda s:-2.052 if s<0 else 2.052
def cord(s,z,y0,y1,w=.012): x=hx(s); return tube([(x,y0,z),(x+.0,(y0+y1)/2,z+w),(x,y1,z+.002)],.002,5,4)
x=hx(-1); hang('hanging_bottle',{'hanging_bottle':(lathe([(0,0),(.034,.002),(.038,.012),(.038,.08),(.030,.105),(.012,.125),(.012,.155),(.015,.158),(.015,.168),(0,.168)],(x,1.60,-2.54),18),'glass_brown','#5a3018'),'hanging_bottle_cord':(J(cord(-1,-2.54,1.86,1.76),torus((x,1.735,-2.54),.014,.0025,'y',14,5)),'black','#6b5236')})
hang('tag_chain',{'tag_chain':(J(tube([(x,1.86,-2.98),(x,1.80,-2.965),(x,1.745,-2.975)],.0022,5),box(x-.0015,1.68,-2.99,x+.0015,1.745,-2.96,.0012),box(x+.002,1.67,-2.975,x+.005,1.735,-2.945,.0012)),'gold','#b9a27a')})
hang('watch_chain',{'watch_chain':(J(tube([(x,1.87,-2.74),(x,1.835,-2.73),(x,1.80,-2.745)],.0022,5),torus((x,1.79,-2.745),.008,.002,'x',12,5),lathe([(0,-.006),(.026,-.006),(.028,0),(.026,.006),(0,.006)],(x,1.755,-2.745),20,'x')),'gold',GOLD)})
def coil(c,r,k,d,sd): return tube([(c[0]+sd*(.004*(i%3)-.004),c[1]+r*(1+.03*sin(i*1.7))*cos(i*2*pi/10),c[2]+r*(1+.03*cos(i*2.3))*sin(i*2*pi/10)) for i in range(k*10+1)],d,6,2)
hang('rope_coil',{'rope_coil':(coil((x+.004,1.48,-.88),.095,4,.0085,1),'fabric','#a5834f')})
hang('cable_coil',{'cable_coil':(coil((hx(1)-.004,1.50,-1.12),.095,4,.007,-1),'black','#a8481e')})
def satchel(c,s):
    x0=c[0]; T=J(prism(cut(c[2]-.13,c[1]-.10,c[2]+.13,c[1]+.09,.03),0,.075,.012,'z',.01)); T=rotY(T-v3(c[2],0,0),-s*pi/2)+v3(x0+ (-.0 if s<0 else 0),0,c[2]); F_=rotY(prism(cut(-.135,c[1]-.02,.135,c[1]+.097,.03),.070,.084,.005,'z',.004),-s*pi/2)+v3(x0,0,c[2]); return T,F_
T,Fl=satchel((2.106,1.44,-.80),1); hang('satchel',{'satchel':(J(T,Fl),'leather','#7a4a28'),'satchel_strap':(J(tube([(2.06,1.53,-.92),(2.055,1.62,-.86),(2.055,1.665,-.80),(2.055,1.62,-.74),(2.06,1.53,-.68)],.006,6),box(2.012,1.40,-.815,2.024,1.445,-.785,.003)),'copper',COP)})
hang('goggles',{'goggles':(J(torus((-2.045,1.545,-.395),.034,.010,'x',18,7),torus((-2.045,1.545,-.315),.034,.010,'x',18,7),box(-2.052,1.54,-.362,-2.040,1.55,-.348,.002),tube([(-2.05,1.55,-.43),(-2.055,1.63,-.40),(-2.055,1.67,-.36),(-2.055,1.63,-.31),(-2.05,1.55,-.28)],.006,6)),'leather_dark','#4a2c1c'),'goggles_glass':(J(lathe([(.030,0),(0,.004)],(-2.046,1.545,-.395),16,'x'),lathe([(.030,0),(0,.004)],(-2.046,1.545,-.315),16,'x')),'visor','#6a3a14')})
def spanner(x,y,z,L,ax): 
    q=[(-.007,0),(.007,0),(.008,L*.80),(.020,L*.86),(.021,L*.97),(.010,L),(.008,L*.90),(-.008,L*.90),(-.010,L),(-.021,L*.97),(-.020,L*.86),(-.008,L*.80)]; T=prism([(a,b-L) for a,b in q],0,.007,.0015,'z'); return rotY(T,ax)+v3(x,y,z)
for i,(xx,L) in enumerate(((-1.86,.24),(-1.62,.19),(-1.38,.16))): hang(f'spanner_{i+1}',{f'spanner_{i+1}':(spanner(xx,1.800,-.062,L,pi),'metal','#a39a92')})
def cup(c,r=.036,h=.075,col=0): return J(lathe([(0,0),(r*.9,0),(r,.006),(r,h),(r-.004,h),(r-.005,.008),(0,.008)],c,20),tube([(c[0],c[1]+h*.82,c[2]+r-.002),(c[0],c[1]+h*.80,c[2]+r+.022),(c[0],c[1]+h*.25,c[2]+r+.022),(c[0],c[1]+h*.18,c[2]+r-.002)],.0045,6))
for i,(xx,cl) in enumerate(((1.0,'#6b2e22'),(1.24,'#c9b896'),(1.48,'#39454c'))): hang(f'hook_mug_{i+1}',{f'hook_mug_{i+1}':(cup((xx,1.705,-.078-.0)),'ceramic',cl)})
hang('respirator',{'respirator':(J(rotY(prism(cut(-.045,-.05,.045,.045,.025),0,.05,.018,'z',.004),-pi/2)+v3(2.10,1.60,-.22),lathe([(0,.0),(.026,0),(.028,.022),(.024,.028),(0,.028)],(2.07,1.575,-.275),16,'z')-v3(0,0,.0),tube([(2.09,1.62,-.27),(2.085,1.70,-.25),(2.055,1.735,-.22),(2.085,1.70,-.19),(2.09,1.62,-.17)],.004,5)),'black','#3b3a34')})
hang('clipboard',{'clipboard':(rotY(prism(cut(-.085,-.13,.085,.12,.01),0,.005,.001,'z'),-pi/2)+v3(2.085,1.17,-.52),'wood','#6b4428'),'clipboard_paper':(rotY(prism([(-.075,-.12),(.075,-.12),(.075,.10),(-.075,.10)],.005,.007,0,'z'),-pi/2)+v3(2.085,1.17,-.52),'paper','#dccfb4'),'clipboard_clip':(rotY(box(-.03,.095,.004,.03,.125,.014,.003),-pi/2)+v3(2.085,1.17,-.52),'metal','#a39a92')})
hang('dream_ring',{'dream_ring':(J(torus((-1.10,2.0,-3.03),.050,.0035,'z',26,6),*[tube([(-1.10+.05*cos(a),2.0+.05*sin(a),-3.03),(-1.10+.05*cos(a+2.3),2.0+.05*sin(a+2.3),-3.03)],.0012,4,1) for a in np.linspace(0,2*pi,9)[:-1]],tube([(-1.10,2.15,-3.03),(-1.10,2.05,-3.03)],.0015,4,1),*[tube([(-1.10+dx,1.955,-3.03),(-1.10+dx,1.955-L,-3.03)],.0012,4,1) for dx,L in((-.025,.10),(0,.15),(.025,.09))],*[lathe([(0,-.012),(.007,0),(0,.012)],(-1.10+dx,1.955-L,-3.03),8) for dx,L in((-.025,.10),(0,.15),(.025,.09))]),'gold',GOLD)})
# books: a fuller shelf
bc=['#5a3a28','#a89a80','#4f5648','#2c3444','#6a2a1e','#3a3436','#8a6a44','#364038']
def book(n,x,y,z,t,h,d,c,g=None): return J(box(x,y,z,x+d,y+h,z+t,.002)),c
bk=0
for y,zs,ze,skip in((1.6999,-1.735,-1.835,0),(1.2999,-1.735,-1.76,0)):
    z=zs
    while z-.025>ze:
        t=R.uniform(.022,.036); h=R.uniform(.19,.245); d=R.uniform(.15,.175); bk+=1; grp(f'book_more_{bk}',{f'book_more_{bk}':(box(-2.05,y,z-t,-2.05+d,y+h,z,.003),'book',R.choice(bc))},'book'); z-=t+.0025
def stack(x,y,z,k,a0,nm):
    for i in range(k): t=R.uniform(.022,.034); grp(f'book_{nm}_{i+1}',{f'book_{nm}_{i+1}':(rotY(box(x-.075,y,z-.105,x+.075,y+t,z+.105,.003),a0+R.uniform(-.3,.3),(x,0,z)),'book',R.choice(bc))},'book'); y+=t+.0006
    return y
yb=stack(1.86,.6865,-.62,3,.3,'crate'); stack(-1.05,.7626,-3.36,2,1.4,'counter'); 
tin=lambda c,r,h:lathe([(0,0),(r,0),(r,h*.78),(r*1.05,h*.79),(r*1.05,h),(r*.98,h*1.02),(0,h*1.02)],c,20)
IT={'tin_green':(tin((1.99,1.4999,-1.50),.040,.10),'paint_red','#4a5a3c'),'tin_brass':(tin((1.90,1.4999,-1.47),.026,.05),'gold',GOLD),'spice_jar':(tin((1.87,1.4999,-2.605),.024,.07),'ceramic','#7a5a3a'),'canister_tall':(lathe([(0,0),(.045,0),(.047,.01),(.047,.20),(.040,.225),(.022,.235),(.022,.262),(0,.262)],(1.96,1.4999,-1.66-.0),20),'metal','#8b827a')}
IT={k:v for k,v in IT.items() if k!='canister_tall'}
IT.update({'compass':(J(lathe([(0,0),(.034,0),(.036,.006),(.034,.014),(.029,.012),(0,.012)],(1.25,.7626,-1.42),22)),'gold',GOLD),'notebook':(rotY(box(1.36,.7626,-1.92,1.47,.776,-1.77,.003),.25,(1.42,0,-1.85)),'leather','#5a3420'),'pencil_cup':(lathe([(0,0),(.030,0),(.031,.095),(.028,.095),(.027,.006),(0,.006)],(1.99,.7626,-1.20),16),'copper',COP),'fruit_tin':(tin((1.38,.6866,-.36),.045,.055),'paint_red','#6b4a26'),
 'data_box':(J(box(.42,.7626,-3.46,.56,.80,-3.36,.006),box(.435,.80,-3.45,.545,.806,-3.37,.003)),'black','#34302e'),'small_pot':(lathe([(0,0),(.034,0),(.042,.02),(.044,.05),(.038,.052),(0,.045)],(-1.24,.7626,-3.30),18),'ceramic','#6d4a3a'),'model_ship':(J(prism([(0,-.10),(.018,-.02),(.060,.045),(.022,.040),(.012,.065),(-.012,.065),(-.022,.040),(-.060,.045),(-.018,-.02)],.035,.052,.006,'y',.006)+v3(1.32,.7626+.012,-3.30+.0)*0+v3(.98+.22,.7626,-3.32),lathe([(0,0),(.026,0),(.024,.006),(.004,.010),(.004,.037),(0,.037)],(1.20,.7626,-3.32),14)),'metal','#a39a92')})
for k,p in IT.items(): grp(k,{k:p})
scr=lambda c,L,a,r=.016:rotY(lathe([(0,-L/2),(r,-L/2),(r,L/2),(0,L/2)],(0,0,0),12,'x'),a)+v3(*c)
grp('scroll_1',{'scroll_1':(scr((-1.98,1.7165,-2.05-.0),.0+.24,pi/2),'paper','#cdbb93')}) if 0 else None
grp('scroll_1',{'scroll_1':(scr((-.98,.7790,-3.20),.30,.12),'paper','#cdbb93')}); grp('scroll_2',{'scroll_2':(scr((-1.00,.7770,-3.165),.26,.05,.014),'paper','#b9a27a')})
# a mouse for the flight computer, on its own pad
room('gx_mouse_pad',prism(cut(1.452,1.440,1.655,1.660,.014),.7622,.7650,.0012,'y'),'black','#2b2a2e')
ms=[(-.030,-.050),(.030,-.050),(.033,-.020),(.031,.030),(.018,.052),(-.018,.052),(-.031,.030),(-.033,-.020)]
body=J(prism(ms,0,.016,.003,'y',.002),prism(inset(ms,.003),.016,.028,.011,'y')); wheel=lathe([(0,-.004),(.007,-.004),(.007,.004),(0,.004)],(0,.026,-.030),12,'x'); led_=box(-.006,.0265,.012,.006,.0290,.018,.001)
pl_=lambda T:rotY(T,-pi/2)+v3(1.555,.7651,-1.550)
grp('mouse',{'mouse':(pl_(body),'black','#4a464a'),'mouse_wheel':(pl_(wheel),'metal','#8a8078'),'mouse_led':(pl_(led_),'light_amber',AMB)},'hang',at=(1.555,.7651,-1.550))
# foreground: a second flask and a low copper pot by the door, as in the picture
grp('steel_vacuum',{'steel_vacuum':(lathe([(0,0),(.052,0),(.054,.008),(.054,.17),(.044,.20),(.034,.205),(.034,.215),(0,.215)],(1.62,.6866,-.66),24),'metal','#a39c96')})
# ================================================================ cloth: every stitch is a real strand riding on a sheet
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(seed,kx,ky,m=5):
    r=np.random.default_rng(seed); P=[(r.uniform(-1,1)*kx,r.uniform(-1,1)*ky,r.uniform(0,6.28),r.uniform(.5,1)) for _ in range(m)]; s=sum(p[3] for p in P)**.8; return lambda x,y:sum(p[3]*np.sin(x*p[0]+y*p[1]+p[2]) for p in P)/s
def drape(L,W,ns,nw,xs,zc,h,seed,wr=.022,fold=.035,k=26,flare=.10,skew=0,pool=.05,hf=None):
    s=np.linspace(0,1,ns+1)[:,None]*np.ones((1,nw+1)); w=np.ones((ns+1,1))*np.linspace(0,1,nw+1)[None]; l=s*L; z=zc+W/2-w*W; n1=nz(seed,9,13); n2=nz(seed+1,16,22); n3=nz(seed+2,7,9)
    l=l+.03*n3(z*2,0*l)*1.0; H=h if hf is None else hf(z); xe=BX-.03; r=.075; Lb=xe-xs-r; q=r*pi/2; Ld=BY-.02-r
    a=np.clip((l-Lb)/q,0,1)*pi/2; x=xs+np.minimum(l,Lb)+(r+H)*np.sin(a); y=BY+.004+H-(r+H)*(1-np.cos(a)); dn=np.clip(l-Lb-q,0,None); hg=np.minimum(dn,Ld); y=y-hg; fl=np.clip(dn-Ld,0,None)
    bed=1-smooth(Lb-.05,Lb+.10,l); y=y+bed*wr*np.maximum(0,.55+n1(l,z)+.5*n2(l,z))*smooth(0,.12,l); 
    rmp=smooth(0,.30,dn); ph=k*(z-zc)+1.7*n3(l,z)+seed; x=x+rmp*fold*(1+np.sin(ph))*(1+.5*smooth(.2,.5,dn)); z=z+rmp*.018*np.cos(ph)+(z-zc)*flare*smooth(0,.7,dn)+skew*smooth(.1,.9,dn)**1.5
    pf=smooth(0,.08,fl); x=x+fl*.62+pf*.03*n2(l,z); y=np.where(fl>0,np.maximum(y-.0,0)*(1-pf)+pf*(.012+H*.3+pool*np.maximum(0,.45+np.sin(fl*30+3*n3(l,z)+z*6)+.5*n1(l,z))),y); y=np.maximum(y,.012); z=z+pf*.05*n1(l*1.3,z*.8)
    return np.stack([x,y,z],-1)
def legs(cx,cy,ang,a,p,r,m,nc,rs,side,zoff):   # fat yarn lumps: arrays of centres -> vertices in (along,up,across)
    N=len(cx); t=np.linspace(0,1,m+1)[None,:]; X=cx[:,None]+side[:,None]*a*(.03+.40*t**.85); Y=cy[:,None]+p*(-.42+1.46*t); Z=r[:,None]*(.55+.75*np.sin(pi*np.clip(t*.92+.04,0,1)))+zoff[:,None]; ca,sa=np.cos(ang)[:,None],np.sin(ang)[:,None]; X,Y=cx[:,None]+(X-cx[:,None])*ca-(Y-cy[:,None])*sa*.5,cy[:,None]+(Y-cy[:,None])*ca+(X-cx[:,None])*sa*.5
    dX,dY=np.gradient(X,axis=1),np.gradient(Y,axis=1); dl=np.hypot(dX,dY)+1e-9; bx,by=dY/dl,-dX/dl; rad=r[:,None]*(.50+.58*np.sin(pi*np.clip(t*.86+.07,0,1))); th=np.linspace(-.42,pi+.42,nc)[None,None,:]
    c,s=np.cos(th),np.sin(th); VX=X[...,None]+bx[...,None]*rad[...,None]*c; VY=Y[...,None]+by[...,None]*rad[...,None]*c; VZ=Z[...,None]+rad[...,None]*s*1.05
    NX=bx[...,None]*c; NY=by[...,None]*c; NZ=s*np.ones_like(NX); tt=np.broadcast_to(t[...,None],VX.shape); tilt=(tt-.5)*1.1; NX=NX+dX[...,None]/dl[...,None]*tilt; NY=NY+dY[...,None]/dl[...,None]*tilt
    U=np.stack([tt*.34+rs.random((N,1,1)),np.broadcast_to(th,VX.shape)/pi*.13+rs.random((N,1,1))],-1)
    k=(m+1)*nc; f=[]
    for i in range(m):
        for j in range(nc-1): q=i*nc+j; f+=[(q,q+nc,q+1),(q+1,q+nc,q+nc+1)]
    F=(np.array(f)[None]+np.arange(N)[:,None,None]*k).reshape(-1,3); ao=.24+.76*smooth(-.1,2.0,(VZ-zoff[:,None,None])/r[:,None,None]); return VY.reshape(-1),VZ.reshape(-1),VX.reshape(-1),np.stack([NY,NZ,NX],-1).reshape(-1,3),U.reshape(-1,2),ao.reshape(-1),F,k
def fixw(V,N,F):   # wind triangles along their normals (frame: along, up, across is right-handed with up = along x across)
    P=np.stack(V,1); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=np.stack([-n[:,0],-n[:,1],-n[:,2]],1)*0+n; g=((n*N[F].mean(1)).sum(1)<0); F=F.copy(); F[g]=F[g][:,::-1]; return F
def knit(name,grid,L,W,a,p,seed,color,m,nc,base=True,messy=1.,var=.12,fringe=0,skin='yarn'):
    rs=np.random.default_rng(seed); nw=int(round(W/a)); nr=int(round(L/p)); a=W/nw; p=L/nr; i,j=np.meshgrid(np.arange(nw),np.arange(nr)); i,j=i.ravel(),j.ravel(); wob=nz(seed+9,5,3); cx=(i+.5)*a+messy*a*.22*wob(j*p*2,i*.7); cy=(j+.5)*p+messy*p*.22*rs.normal(size=len(i))
    CX=np.r_[cx,cx];CY=np.r_[cy,cy+p*.12*rs.normal(size=len(cy))]; sd=np.r_[-np.ones(len(cx)),np.ones(len(cx))]; r=a*.285*(1+messy*.16*rs.normal(size=len(CX))).clip(.7,1.4); zo=a*.10*messy*rs.random(len(CX)); al,up,ac,N,U,ao,F,k=legs(CX,CY,messy*.16*rs.normal(size=len(CX)),a,p,r,m,nc,rs,sd,zo)
    N/=np.linalg.norm(N,axis=1,keepdims=True); ex=np.stack([al/L,ac/W],1); ov=ex-ex.clip(0,1); off=np.stack([ov[:,0]*L,up,ov[:,1]*W],1); st=np.repeat(1+var*rs.normal(size=len(CX)),k).clip(.6,1.4); F=fixw((al,up,ac),N,F); col=st
    out=[(off,N,U,ex.clip(0,1),ao,col,F)]
    if base:
        gs,gw=grid.shape[0]-1,grid.shape[1]-1; q=np.stack(np.meshgrid(np.linspace(0,1,gs+1),np.linspace(0,1,gw+1),indexing='ij'),-1).reshape(-1,2); f=[]
        for x in range(gs):
            for y in range(gw): b=x*(gw+1)+y; f+=[(b,b+1,b+gw+1),(b+1,b+gw+2,b+gw+1)]
        f=np.array(f); P=np.stack([q[:,0],0*q[:,0],q[:,1]],1); n=np.repeat([[0,1.,0]],len(q),0); f=fixw((q[:,0],0*q[:,0],q[:,1]),n,f); out.append((np.repeat([[0,.001,0]],len(q),0),n,np.stack([q[:,1]*nw/16,q[:,0]*nr/22],1),q,np.full(len(q),.55),np.full(len(q),.72),f)); bsz=len(q)
    if fringe:
        for e in(0,1):
            nf=int(W/.012); u=(np.arange(nf)+.5)/nf; Lf=fringe*(1+.25*rs.normal(size=nf)).clip(.5,1.5); jx=rs.normal(size=nf)*.012; vs=[];ns_=[];fs=[]
            for q in range(nf):
                b=len(vs); d=1 if e else -1
                for t in range(4): 
                    for o in(-1,1): vs.append((d*Lf[q]*t/3,.004+.003*sin(q*1.3+t),o*.0035*(1-.4*t/3)+jx[q]*t/3)); ns_.append((0,.85,o*.5))
                for t in range(3): fs+=[(b+2*t,b+2*t+1,b+2*t+2),(b+2*t+1,b+2*t+3,b+2*t+2)]
            vs=np.array(vs); n=np.array(ns_); n/=np.linalg.norm(n,axis=1,keepdims=True); ex=np.stack([np.full(len(vs),float(e)),np.repeat(u,8)],1); F=fixw((vs[:,0],vs[:,1],vs[:,2]),n,np.array(fs)); out.append((vs,n,np.stack([vs[:,2]*8,vs[:,0]*5],1),ex,np.full(len(vs),.8),np.repeat(1+.12*rs.normal(size=nf),8),F))
    b=0; A_=[[] for _ in range(7)]
    for o in out:
        for q in range(6): A_[q].append(o[q])
        A_[6].append(o[6]+b); b+=len(o[0])
    A_=[np.concatenate(q) for q in A_]; c=np.array([int(color[q:q+2],16) for q in(1,3,5)],float); C=c[None]*A_[5][:,None]; print(name,'verts',b,'tris',len(A_[6]))
    ln_=len(out[0][0]); back=np.zeros(b,np.uint8); back[ln_:ln_+(bsz if base else 0)]=1
    np.savez(B+f'cloth_{name}.npz',back=back,grid=grid,off=A_[0],n=A_[1],uv=A_[2],ex=A_[3],ao=A_[4],col=C,F=A_[6],skin=skin)
xs=-1.52
knit('blanket_cream',drape(1.98,.70,46,15,xs-.02,-1.63,.01,31,wr=.030,fold=.045,k=20,flare=.22,skew=.10,pool=.055,hf=lambda z:.008+.040*smooth(-1.80,-1.92,z)),1.98,.70,.060,.050,31,'#ead6b6',4,5,var=.09)
knit('blanket_slate',drape(1.72,.66,42,13,xs+.05,-2.10,.006,47,wr=.024,fold=.038,k=26,flare=.12,skew=.06,pool=.035),1.72,.66,.044,.037,47,'#62606a',4,4,var=.20)
knit('blanket_rust',drape(1.66,.46,42,11,xs-.06,-2.50,.042,59,wr=.028,fold=.040,k=25,flare=.12,skew=.07,pool=.035,hf=lambda z:.030+.030*smooth(-2.56,-2.72,z)),1.66,.46,.040,.036,59,'#7c2618',4,4,var=.12)
# the shaggy throw: a soft sheet, plus thousands of separate hairs
g=drape(1.34,.58,28,12,xs-.0,-2.82,.004,71,wr=.030,fold=.030,k=22,flare=.08,pool=0); np.save(B+'fur_grid.npy',g)
rs=np.random.default_rng(3); K=6400; u=rs.random((K,2)); cl=nz(77,40,30); LL=.052*(1+.35*rs.normal(size=K)).clip(.45,1.8); a=.6+1.3*cl(u[:,0]*1.3,u[:,1]*.52)+rs.normal(size=K)*.45; dx,dy=np.cos(a),np.sin(a); vs=[];ns_=[];ex=[];ao=[];co=[];fs=[]
q=np.stack(np.meshgrid(np.linspace(0,1,29),np.linspace(0,1,13),indexing='ij'),-1).reshape(-1,2); base=len(q)
for i in range(K):
    b=base+len(vs)//1; wd=.0010+.0006*rs.random(); tone=(.80+.30*rs.random())
    for t,(o_,h_) in enumerate(((0,.0),(.35,.55),(1.0,.72))):
        for o in((-1,1) if t<2 else (0,)): vs.append((LL[i]*o_*.95*dx[i]-dy[i]*wd*o,LL[i]*h_*(.75+.25*sin(i)),LL[i]*o_*.95*dy[i]+dx[i]*wd*o)); ns_.append((dx[i]*.45+.2*rs.normal(),.85,dy[i]*.45+.2*rs.normal())); ex.append(u[i]); ao.append((.30,.72,1.)[t]); co.append(tone*(.72,.92,1.10)[t])
    fs+=[(b,b+1,b+2),(b+1,b+3,b+2),(b+2,b+3,b+4)]
f=[]
for x in range(28):
    for y in range(12): b=x*13+y; f+=[(b,b+1,b+13),(b+1,b+14,b+13)]
V=np.concatenate([np.repeat([[0,.004,0]],base,0),np.array(vs)]); N=np.concatenate([np.repeat([[0,1.,0]],base,0),np.array(ns_)]); N/=np.linalg.norm(N,axis=1,keepdims=True); f=fixw((q[:,0],0*q[:,0],q[:,1]),N[:base],np.array(f)); F=np.concatenate([f,np.array(fs)]); E=np.concatenate([q,np.array(ex)]); c=np.array([0xb8,0xa0,0xa0],float); print('fur',len(V),len(F))
np.savez(B+'cloth_fur_throw.npz',grid=g,off=V,n=N,uv=np.stack([E[:,1]*3.2,E[:,0]*8],1),ex=E,ao=np.r_[np.full(base,.35),ao],col=c[None]*np.r_[np.full(base,.7),co][:,None],F=F,skin='velvet')
# chair throw: over the back, down onto the seat, fringe at both ends
V,_=rdobj('chair_back'); fo=v3(.927,0,.375); sd=v3(.375,0,-.927); c0=v3(1.0414,0,-2.2098); f=(V-c0)@fo; ytop=V[:,1].max(); prof=lambda y,s:(lambda m:(f[m].max() if s>0 else f[m].min()))(np.abs(V[:,1]-y)<.05)
S_,_=rdobj('chair_seat'); sy=S_[:,1].max(); pts=[(.20,sy+.030),(.05,sy+.018),(prof(.56,1)+.07,sy+.022),(prof(.62,1)+.022,.62),(prof(.75,1)+.02,.75),(prof(.90,1)+.02,.90),(prof(ytop-.05,1)+.016,ytop-.02),((prof(ytop-.04,1)+prof(ytop-.04,-1))/2,ytop+.020),(prof(ytop-.05,-1)-.018,ytop-.02),(prof(.88,-1)-.024,.88),(prof(.88,-1)-.045,.70),(prof(.88,-1)-.05,.48),(prof(.88,-1)-.045,.24)]
C_=np.array(spline([(a,b,0) for a,b in pts],10)); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))]; Lc=d[-1]; ns,nw=34,10; s=np.linspace(0,Lc,ns+1); px,py=np.interp(s,d,C_[:,0]),np.interp(s,d,C_[:,1]); W=.40; wv=np.linspace(-.5,.5,nw+1); g=np.zeros((ns+1,nw+1,3)); n1=nz(5,8,20)
for i in range(ns+1):
    hang_=smooth(.55*Lc,.95*Lc,s[i]); sit=1-smooth(0,.28*Lc,s[i])
    for j in range(nw+1):
        b=wv[j]*W*(1-.12*hang_)+.05; e=.022*hang_*sin(wv[j]*17+1)+.014*sit*max(0,n1(s[i],wv[j])); y=py[i]+(.018*max(0,n1(s[i]*1.5,wv[j]))*sit); g[i,j]=c0+fo*(px[i]-e*(1 if hang_>.1 else 0))+sd*b+v3(0,y,0)
if np.cross(g[1,0]-g[0,0],g[0,1]-g[0,0])[1]<0: g=g[:,::-1]
knit('chair_throw',g,Lc,W,.042,.036,83,'#8f7f68',3,4,var=.17,fringe=.075,messy=.8)
# rug: coils of chunky braid, a stitch at a time
RR=1.0; rw=.036; rows=int(RR/rw); rs=np.random.default_rng(8); cen=v3(-.1016,.0008,-2.032); cx=[];cz=[];an=[];hs=[];cc=[]; pal=[(146,78,50),(182,140,102),(84,78,86),(166,98,62),(206,172,132),(68,64,76),(140,70,46),(134,110,96)]
seq=[3,3,0,0,1,1,1,7,2,2,5,2,7,1,4,1,3,3,0,2,5,2,2,1,4,1,3,0,0]
for k in range(rows):
    r=(k+.55)*rw; n=max(4,round(2*pi*r/.040)); ph=rs.random()*6
    for i in range(n): t=2*pi*i/n+ph; q=1+.02*rs.normal(); cx.append(r*q*cos(t)); cz.append(r*q*sin(t)); an.append(t+pi/2+(.42 if k%2 else -.42)+.10*rs.normal()); m_=pal[seq[k%len(seq)]] if rs.random()>.10 else pal[rs.integers(len(pal))]; cc.append(np.array(m_)*(1+.14*rs.normal())); hs.append(1+.13*rs.normal())
cx,cz,an,hs=map(np.array,(cx,cz,an,hs)); K=len(cx); m,nc=3,4; t=np.linspace(-1,1,m+1)[None,:,None]; th=np.linspace(-.1,pi+.1,nc)[None,None,:]; hl=.0285*hs[:,None,None]; rad=.0165*hs[:,None,None]*np.sqrt(np.clip(1.12-t*t,0,1)); dX,dZ=np.cos(an)[:,None,None],np.sin(an)[:,None,None]; al=t*hl; ca=np.cos(th)*rad; up=np.sin(th)*rad*.95+.002
X=cx[:,None,None]+dX*al-dZ*ca; Zz=cz[:,None,None]+dZ*al+dX*ca; Yv=np.broadcast_to(up,X.shape); NX=-dZ*np.cos(th)+dX*t*.7; NZ=dX*np.cos(th)+dZ*t*.7; NY=np.broadcast_to(np.sin(th),NX.shape); sz=2*(RR+.03); hf=sz/2
f=[]
for i in range(m):
    for j in range(nc-1): q=i*nc+j; f+=[(q,q+nc,q+1),(q+1,q+nc,q+nc+1)]
kk=(m+1)*nc; F=(np.array(f)[None]+np.arange(K)[:,None,None]*kk).reshape(-1,3); X,Yv,Zz=X.reshape(-1),Yv.reshape(-1),Zz.reshape(-1); N=np.stack([NX,NY,-NZ],-1).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True)
gs=np.linspace(-hf,hf,21); grid=np.stack([np.repeat(gs[:,None],21,1)+cen[0],np.full((21,21),cen[1]),-np.repeat(gs[None],21,0)+cen[2]],-1)   # along = +x, across = -z
E=np.stack([(X+hf)/sz,(hf-Zz)/sz],1); F=fixw((X,Yv,-Zz),N,F); tt=np.broadcast_to(t,(K,m+1,nc)).reshape(-1); uu=np.stack([tt*.16+np.repeat(rs.random(K),kk),np.broadcast_to(th,(K,m+1,nc)).reshape(-1)*.05],1); ao=.30+.70*smooth(.0,.017,Yv)
nb=40; ring=[(hf+0*0,0)]; BV=[(0,0)]+[(RR*1.0*cos(2*pi*i/nb),RR*1.0*sin(2*pi*i/nb)) for i in range(nb)]; bv=np.array(BV); BF=np.array([(0,1+i,1+(i+1)%nb) for i in range(nb)]); BN=np.repeat([[0,1.,0]],len(bv),0); BF=fixw((bv[:,0],0*bv[:,0],-bv[:,1]),BN,BF)
o=len(X); np.savez(B+'cloth_rug.npz',back=np.r_[np.zeros(o,np.uint8),np.full(len(bv),2,np.uint8)],grid=grid,off=np.concatenate([np.stack([0*X,Yv,0*X],1),np.repeat([[0,.002,0]],len(bv),0)]),n=np.concatenate([N,BN]),uv=np.concatenate([uu,bv/.44]),ex=np.concatenate([E,np.stack([(bv[:,0]+hf)/sz,(hf-bv[:,1])/sz],1)]),ao=np.r_[ao,np.full(len(bv),.6)],col=np.concatenate([np.repeat(np.array(cc),kk,0),np.repeat([[70,48,40]],len(bv),0)]),F=np.concatenate([F,BF+o]),skin='yarn'); print('rug',o,len(F))
for n in('blanket_cream','blanket_slate','blanket_rust','fur_throw','chair_throw'): drop(n); GR[n]['parts']=[]
drop(*[f'rug_ring_{i}' for i in range(1,8)]); GR['rug']['parts']=[]
man['objects']=[OB[n] for n in order]; man['photo']=IMG; json.dump(man,open(B+'objects.json','w')); print(len(order),'parts',sum(o['tris'] for o in man['objects']),'tris besides cloth',len(GR),'groups')
