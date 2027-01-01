# Turns the 3D Builds parts into the compact geometry the headset loads.
import bpy, numpy as np, json, math, cv2, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D='/home/claude/vr-parts2/'; C='/home/claude/cabin/'; O=C+'out/'; T=C+'tex/'
man=json.load(open(D+'objects.json')); G=man['groups']; OB={o['name']:o for o in man['objects']}
L=open(T+'layers.txt').read().split(); LI={n:i for i,n in enumerate(L)}
# skin -> (texture, tile size m, roughness 0..1, metal 0..1)
SK=dict(rust=('rust',.85,1,.30),wall=('wall',1.,1,.2),floor=('floor',1.25,.85,.3),metal=('metal',.35,1,.9),metal_bronze=('metal',.35,.9,.9),copper=('patina',.30,1,1),gold=('patina',.22,.85,1),
 black=('plastic',.3,.9,0),linen=('linen',.30,1,0),velvet=('velvet',.45,1,0),fabric=('linen',.24,1,0),kilim=('kilim',1,1,0),knit=('knit',.26,1,0),knit_chunky=('yarn',.20,1,0),fur=('fur',.105,1,0),
 leather=('leather',.40,.72,0),leather_dark=('leather',.40,.62,0),paper=('cover',.3,1,0),book=('cover',.16,1,0),wood=('wood',.3,1,0),bark=('bark',.10,1,0),moss=('moss',.07,1,0),ceramic=('ceramic',.14,1,0),braid=('braid',.44,1,0),
 paint_white=('plastic',.25,.75,0),paint_red=('rust',.4,.9,.1),leaf=('leaf',1,1,0),leaf_red=('leaf',1,1,0),visor=('plastic',.3,.10,.35),glass_brown=('plastic',.3,.25,0),stickers=('badges',1,.8,0),photo=('badges',1,.8,0),keys=('plastic',.3,1,0))
FIX={}
for g,l in enumerate([['bulkhead_left_light','bulkhead_right_light','door_lamp'],['left_shelf_lights','right_shelf_lights'],['counter_lights','bed_light','counter_panel_lights'],[],['neon_sign','header_lights'],['console_keys','console_front_keys']]):
    for n in l: FIX[n]=g
WEAR={'rust','metal','black','copper'}
LAMPS=[('crystal_lamp','crystal_lamp'),('lantern','lantern_glow'),('globe_lamp','globe_lamp_bulb'),('amber_lamp','amber_lamp_glow'),('tube_lamp','tube_lamp_glow'),('orb','orb'),('plasma_globe','plasma_globe')]
LAMP={g:6+i for i,(g,_) in enumerate(LAMPS)}
GEM={'orb':0,'plasma_globe':1,'crystal_vase_crystals':2,'crystal_lamp':3,'tube_lamp_glow':4}
SCREEN={'console_screen':[(0,0,1366,1024)],'console_side_screens':[(1376,0,672,505),(1376,518,672,506)],'monitor_wave_screen':[(1376,518,672,506)],'monitor_ship_screen':[(1376,0,672,505)]}
def read(n):
    V=[];N=[];U=[];F=[]
    for l in open(D+OB[n]['file']):
        k=l[:2]
        if k=='v ': V.append(l.split()[1:4])
        elif k=='vn': N.append(l.split()[1:4])
        elif k=='vt': U.append(l.split()[1:3])
        elif k=='f ': F.append([int(q.split('/')[0])-1 for q in l.split()[1:4]])
    return np.array(V,float),np.array(N,float),(np.array(U,float) if U else None),np.array(F)
KIT=json.load(open(C+'out/kit.json')); CUTB=[np.array([np.min(c,0),np.max(c,0)]) for q in KIT['cuts'] for c in q]
def gone(n,c,nn):   # c: middle of each triangle where it stands in the ship, nn: which way it faces
    k=np.zeros(len(c),bool); w=c*np.array([-1,1,-1])
    if n in('g_doors','g_strips','g_strip_mounts','g_pulls','l_fronts','l_mounts','l_bars','desk_doors','desk_handles'):
        for a in CUTB: k|=((w>a[0]-.001)&(w<a[1]+.001)).all(1)
    if n=='g_sink': k[:]=True
    if n=='g_counter_top': k|=(np.abs(nn[:,1])>.9)&(c[:,1]<.872)   # a hidden sheet that ran straight across the sink
    if n=='g_counter_body': k|=(np.abs(nn[:,1])>.9)&(c[:,1]>.6)
    return k
read0=read
def read(n):
    P,N,U,F=read0(n)
    if n in('g_doors','g_strips','g_strip_mounts','g_pulls','l_fronts','l_mounts','l_bars','desk_doors','desk_handles','g_sink','g_counter_body','g_counter_top'):
        t=P[F]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); F=F[~gone(n,t.mean(1),c/(np.linalg.norm(c,axis=1,keepdims=True)+1e-12))]
    return P,N,U,F
def comps(P,F):
    key=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].reshape(-1); f=key[F]; m=key.max()+1
    a=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(m,m)); k,lab=connected_components(a,directed=False); return k,lab[key]
def srgb(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def boxuv(P,N,tile):
    a=np.abs(N); ax=np.where(a[:,1]>=np.maximum(a[:,0],a[:,2])*.999,1,np.where(a[:,0]>a[:,2],0,2)); uv=np.zeros((len(P),2))
    for k,(i,j) in enumerate(((2,1),(0,2),(0,1))): m=ax==k; uv[m]=np.stack([P[m,i],P[m,j]],1)
    return uv/tile
def planar(P,F,cells,flipu=None):   # each separate face panel gets its own cell of a sheet (px of 2048x1024 or 1024 sheet)
    k,lab=comps(P,F); uv=np.zeros((len(P),2)); order=sorted(range(k),key=lambda q:tuple(-P[lab==q].mean(0).round(2)[[1,2,0]]))
    for r,q in enumerate(order): yield r,q,lab==q
def panel_uv(P,m,N,F):   # upright 0..1 coordinates seen from the front: the biggest face that looks into the room
    f=F[m[F[:,0]]]; c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); a=np.linalg.norm(c,axis=1)+1e-12; d=c/a[:,None]; w=a*(((np.array([0,1.2,-1.8])-P[f[:,0]])*d).sum(1)>0); k=np.argmax([(w*(d@v>.95)).sum() for v in d]); n=d[k]; up=np.array([0,1.,0]) if abs(n[1])<.8 else np.array([0,0,-1.]); r=np.cross(up,n); r/=np.linalg.norm(r); u=np.cross(n,r); a=P[m]@r; b=P[m]@u
    return np.stack([(a-a.min())/np.ptp(a),1-(b-b.min())/np.ptp(b)],1),n
GREEB={'gx_hoses','gx_cables','gx_gauges','gx_dials','gx_needles','gx_hooks','left_pipes','right_pipes','ceiling_pipes','left_bolts','right_bolts','door_bolts','left_vents','right_vents','door_vents','counter_cables','counter_grille','desk_studs','desk_handles','gx_under_left','gx_under_right','bulkhead_left_ribs','bulkhead_right_ribs','left_brackets','right_brackets','bed_trim','door_rail','gx_arm','gx_mouse_pad'}
buf=[]; idx=[]; vn=0; inn=0; meshes=[]; hold=[]
def emit(name,kind,P,N,AO,col,met,lay,rou,emi,lid,uv,ex,F,q=4.5/32767,**k):
    global vn,inn
    n=len(P); one=lambda v,s:np.clip(np.round(np.broadcast_to(np.asarray(v,float),(n,))*s),0,255).astype('u1')
    A=np.zeros(n,dtype=[('p','<i2',4),('n','i1',4),('c','u1',4),('m','u1',4),('u','<i2',2),('x','<u2',2)])
    A['p'][:,:3]=np.clip(np.round(P/q),-32767,32767); A['n'][:,:3]=np.round(N*127); A['n'][:,3]=np.round(np.clip(np.broadcast_to(AO,(n,)),0,1)*127)
    A['c'][:,:3]=np.clip(np.broadcast_to(col,(n,3)),0,255); A['c'][:,3]=one(met,255); A['m'][:,0]=one(lay,1); A['m'][:,1]=one(rou,255); A['m'][:,2]=one(emi,255); A['m'][:,3]=one(lid,1)
    A['u']=np.clip(np.round(uv*1024),-32767,32767); A['x']=np.round(np.clip(ex,0,1)*65535)
    A,inv=np.unique(A,return_inverse=True); inv=inv.reshape(-1); assert len(A)<65536,(name,len(A)); f=inv[F].astype('<u2'); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    buf.append(A.tobytes()); idx.append(f.tobytes()); meshes.append(dict(n=name,k=kind,v=[vn,len(A)],i=[inn,f.size],q=q,**k)); vn+=len(A); inn+=f.size
def wear(t3,sk):   # t3: triangles (n,3,3) -> 1 on narrow bevel strips
    e=np.stack([t3[:,1]-t3[:,0],t3[:,2]-t3[:,1],t3[:,0]-t3[:,2]],1); l=np.linalg.norm(e,axis=2); a=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1); h=a/np.maximum(l.max(1),1e-9); n=np.abs(np.cross(e[:,0],e[:,1])/np.maximum(a,1e-12)[:,None]); tilt=(n.max(1)<.97)
    return ((h<.024)&(l.max(1)>.035)&tilt).astype(float)
# ---------------------------------------------------------------- the fixed room
Z=np.load(O+'room.npz',allow_pickle=True); P3=Z['P'].astype(float); P3=np.stack([P3[...,0],P3[...,2],-P3[...,1]],-1); U3=Z['U']; pt=Z['part']; names=[str(n) for n in Z['names']]
_f=np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]); _f/=np.linalg.norm(_f,axis=1,keepdims=True)+1e-12; _k=np.ones(len(P3),bool)
for _i,_n in enumerate(names): _m=pt==_i; _k[_m]=~gone(_n,P3[_m].mean(1),_f[_m])
P3,U3,pt=P3[_k],U3[_k],pt[_k]
fn=np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]); fl=np.linalg.norm(fn,axis=1); ok=fl>1e-10; P3,U3,pt,fn,fl=P3[ok],U3[ok],pt[ok],fn[ok],fl[ok]; fu=fn/fl[:,None]
ok=~np.isin(pt,[i for i,n in enumerate(names) if n=='airlock']); P3,U3,pt,fn,fl,fu=P3[ok],U3[ok],pt[ok],fn[ok],fl[ok],fu[ok]   # the stub behind the door is now a real room
key=np.unique(np.concatenate([np.round(P3.reshape(-1,3),4),np.repeat(pt,3)[:,None]],1),axis=0,return_inverse=True)[1].reshape(-1); cn=np.repeat(np.arange(len(P3)),3); N3=np.zeros((len(key),3)); o=np.argsort(key); s=np.r_[0,np.flatnonzero(np.diff(key[o]))+1,len(o)]
for a,b in zip(s[:-1],s[1:]):
    c=o[a:b]; f=cn[c]; d=(fu[f]@fu[f].T)>.80; N3[c]=d@fn[f]
N3/=np.linalg.norm(N3,axis=1,keepdims=True)
PP=P3.reshape(-1,3); fN=np.repeat(fu,3,0); parts=np.repeat(pt,3); col=np.zeros((len(PP),3)); lay=np.zeros(len(PP)); rou=np.zeros(len(PP)); met=np.zeros(len(PP)); uv=np.zeros((len(PP),2)); rs=np.random.default_rng(3)
for i,n in enumerate(names):
    m=parts==i
    if not m.any(): continue
    t,ti,r,me=SK[OB[n]['skin']]; lay[m]=LI[t]; rou[m]=r; met[m]=me; col[m]=srgb(OB[n]['color']); uv[m]=boxuv(PP[m],fN[m],ti)
    if OB[n]['skin'] in('rust',): wq=np.repeat(wear(PP[m].reshape(-1,3,3),0),3); col[m]=col[m]*(1+.75*wq)[:,None]; met[m]=met[m]+.35*wq
    k,lab=comps(PP[m],np.arange(m.sum()).reshape(-1,3))
    if 1<k<120 and 'panel' in n or n=='floor_plates':   # every plate a slightly different shade and patch of wear
        col[m]*=(1+rs.uniform(-.16,.13,k))[lab][:,None]; uv[m]+=rs.uniform(0,3,(k,2)).round(2)[lab]
emit('room','room',PP,N3,1,col,met,lay,rou,0,15,uv,U3.reshape(-1,2),np.arange(len(PP)).reshape(-1,3)); print('room verts',meshes[-1]['v'][1],'tris',meshes[-1]['i'][1]//3)
# faces the light bake skipped because they only show through seams: keep them, dark
bp=[];bn=[];bf=[];b=0; have={}
for i,n in enumerate(names):
    if n not in('left_wall','right_wall','door_wall','ceiling','floor','window_center_wall','window_left_wall','window_right_wall','window_posts','ceiling_beams','bulkhead_left','bulkhead_right','left_ribs','right_ribs'): continue
    P,_,_,F=read(n); t=P[F]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(c,axis=1); g=ar>1e-8; t=t[g]; c=c[g]/ar[g][:,None]; ar=ar[g]
    kept=P3[pt==i]; kc=kept.mean(1); kn=fu[pt==i]
    for q in range(len(t)):
        if ((np.array([0,1.2,-1.8])-t[q].mean(0))*c[q]).sum()<=0: continue
        same=(kn@c[q]>.999)&(np.abs((kc-t[q][0])@c[q])<1e-3) if len(kc) else np.zeros(0,bool); cov=0
        if same.any():      # is this triangle already covered by baked ones?
            e0,e1=t[q][1]-t[q][0],t[q][2]-t[q][0]; w=kc[same]-t[q][0]; A=np.array([[e0@e0,e0@e1],[e0@e1,e1@e1]]); uvb=np.linalg.solve(A,np.stack([w@e0,w@e1])); cov=((uvb>-1e-3).all(0)&(uvb.sum(0)<1.001)).sum()
        if cov: continue
        bp.append(t[q]); bn.append(np.repeat(c[q][None],3,0)); bf.append([b,b+1,b+2]); b+=3
if b: P=np.concatenate(bp); emit('seams','obj',P,np.concatenate(bn),.25,(48,42,42),0,LI['wall'],1,0,15,np.zeros((len(P),2)),np.zeros((len(P),2)),np.array(bf),g='fixed'); print('seam faces',b//3)
gq=[[] for _ in range(8)]; b=0      # small fittings: lit by the probes, not the lightmap
for n in OB:
    if n not in GREEB: continue
    P,N,_,F=read(n); t_,ti,r,me=SK[OB[n]['skin']]; q_=len(P); f_=F
    for k_,v_ in enumerate((P,N,np.repeat(srgb(OB[n]['color'])[None],q_,0),np.full(q_,me),np.full(q_,LI[t_]),np.full(q_,r),boxuv(P,N,ti),F+b)): gq[k_].append(v_)
    b+=q_
gq=[np.concatenate(v_) for v_ in gq]; emit('fittings','obj',gq[0],gq[1],.72,gq[2],gq[3],gq[4],gq[5],0,15,gq[6],np.zeros((b,2)),gq[7],g='fixed'); print('fittings',b,len(gq[7]))
em=[[],[],[],[],[],[]]   # fixed glowing pieces in one mesh
b=0
for n in list(FIX)+['door_pad_light','gx_leds']:
    P,N,_,F=read(n); cc_=np.repeat(srgb(OB[n]['color'])[None],len(P),0)
    if n in('console_keys','console_front_keys'):   # mostly amber, a few red and pale blue
        k,lab=comps(P,F); ch=np.array([[255,150,48],[255,164,70],[255,128,36],[255,196,120],[150,200,235],[255,88,40]])[np.random.default_rng(4).choice(6,k,p=[.34,.26,.16,.10,.08,.06])]; cc_=ch[lab]
    em[0].append(P);em[1].append(N);em[2].append(cc_);em[3].append(np.full(len(P),FIX.get(n,15)));em[4].append(F+b);em[5].append(np.full(len(P),{'neon_sign':1,'header_lights':.55,'console_keys':.35,'console_front_keys':.4,'door_pad_light':.4,'gx_leds':.9,'airlock_light':.5}.get(n,.8))); b+=len(P)
P=np.concatenate(em[0]); emit('glow','obj',P,np.concatenate(em[1]),1,np.concatenate(em[2]),0,LI['plastic'],1,np.concatenate(em[5]),np.concatenate(em[3]),np.zeros((len(P),2)),np.zeros((len(P),2)),np.concatenate(em[4]),g='fixed')
def screens(n,g,M=None):
    P,N,_,F=read(n); uv=np.zeros((len(P),2)); 
    for r,q,m in planar(P,F,0):
        c=SCREEN[n][min(r,len(SCREEN[n])-1)]; u,_=panel_uv(P,m,N,F); uv[m]=np.stack([(c[0]+3+u[:,0]*(c[2]-6))/2048,(c[1]+3+u[:,1]*(c[3]-6))/1024],1)
    if M is not None: P=(P-M[:3,3])@M[:3,:3]; N=N@M[:3,:3]
    emit(n,'screen',P,N,1,255,0,0,1,1,5,uv,np.zeros((len(P),2)),F,g=g)
screens('console_screen','fixed'); screens('console_side_screens','fixed')
gp=[];gf=[];gn=[];b=0
for n in('window_center_glass','window_left_glass','window_right_glass'): P,N,_,F=read(n); gp.append(P);gn.append(N);gf.append(F+b);b+=len(P)
P=np.concatenate(gp); emit('panes','glass',P,np.concatenate(gn),1,255,0,0,.1,0,15,np.zeros((len(P),2)),np.zeros((len(P),2)),np.concatenate(gf),g='fixed')
def thin(h,lim):   # drop near-duplicate corners: rounded edges make hull faces the physics engine trips over
    e=np.ptp(h,axis=0); d=min(lim,.45*max(e.min(),2e-3)); o=np.argsort(-np.linalg.norm((h-h.mean(0))/np.maximum(e,1e-3),axis=1)); k=[]
    for i in o:
        if all(np.linalg.norm(h[i]-h[j])>d for j in k): k.append(i)
    r=h[k]
    try: ConvexHull(r); return r
    except Exception: return h
# ---------------------------------------------------------------- fixed colliders
stat=[]
NO={'door_wall','floor','floor_plates','airlock','airlock_light','ceiling','left_wall','right_wall','left_panels','right_panels','door_wall_panels','ceiling_panels','neon_sign','counter_top','desk_body','left_pipes','right_pipes','ceiling_pipes','door_rail','desk_handles','mattress','bed_trim','door_vents','door_bolts','left_vents','right_vents','left_bolts','right_bolts','counter_cables','desk_studs','counter_doors','counter_grille','desk_doors','desk_top'}
for o in man['objects']:
    if o['group']!='room' or o['name'] in NO or o['name'].startswith(('window','gx_','bulkhead')): continue
    P,_,_,F=read(o['name']); k,lab=comps(P,F)
    for q in range(k):
        p=P[lab==q]; e=np.ptp(p,axis=0)
        if e.max()<.10 or e.min()<1e-4: continue
        if e.min()>2e-3 and ConvexHull(p).volume>.93*np.prod(e): stat.append([o['name'],[*p.min(0).round(4).tolist(),*p.max(0).round(4).tolist()]]); continue
        h=thin(p[ConvexHull(p).vertices],.03)
        stat.append([o['name'],h.round(3).ravel().tolist()])
for q,(x_,z_) in enumerate(((2.03,-3.20),(1.56,-3.47),(1.10,-3.74))): stat.append([f'counter{q}',[-x_,.668,z_,x_,.7622,-3.10]])
tri=[]
for nm,(a_,b_) in dict(desk1=([1.40,.668,-3.06],[2.09,.7622,-1.98]),desk2=([1.18,.668,-1.84],[2.09,.7622,-1.02]),desk3=([1.30,.668,-1.98],[2.09,.7622,-1.84]),desk4=([1.33,.668,-1.02],[2.09,.7622,-.86]),bed=([-2.07,.36,-3.07],[-.69,.64,-1.34]),bulk_l=([-2.13,2.08,-3.1],[-1.17,2.28,-.15]),bulk_r=([1.17,2.08,-3.1],[2.13,2.28,-.15])).items(): stat.append([nm,[*a_,*b_]])
for n in('desk_body',): P,_,_,F=read(n); tri.append([P.round(3).ravel().tolist(),F.ravel().tolist()])
SET=json.load(open(O+'settle.json')) if os.path.exists(O+'settle.json') else {}
# ---------------------------------------------------------------- movable things
def ray_ao(bv,P,N,k=26,eps=.0015,far=.6):
    r=np.random.default_rng(5); z=np.sqrt(r.random(k)); a=np.arange(k)*2.39996; rr=np.sqrt(1-z*z); dirs=np.stack([rr*np.cos(a),rr*np.sin(a),z],1); out=np.ones(len(P))
    for i in range(len(P)):
        n=N[i]; t=np.cross(n,[1,0,0] if abs(n[0])<.8 else [0,1,0]); l=np.linalg.norm(t); 
        if l<1e-6: continue
        t/=l; b=np.cross(n,t); d=dirs[:,:1]*t+dirs[:,1:2]*b+dirs[:,2:]*n; p=Vector(P[i]+n*eps); h=0
        for q in d:
            if bv.ray_cast(p,Vector(q),far)[0] is not None: h+=1
        out[i]=1-h/k
    return out
CLOTH={'blanket_cream':(28,10),'blanket_slate':(24,7),'blanket_rust':(25,7),'fur_throw':(15,6),'chair_throw':(18,9),'rug':(20,20)}
DEC=64; dn=0; decal=np.full((960,640),255,np.uint8); groups=[]; hung={'pictures'}
badge=0
for g,Gr in G.items():
    if g in('room','window_c','window_l','window_r'): continue
    if Gr.get('moves_with') and g!='chair_throw': continue
    if os.path.exists(D+f'cloth_{g}.npz'):
        z=np.load(D+f'cloth_{g}.npz'); t_,ti,r,me=SK[{'yarn':'knit_chunky','velvet':'velvet'}[str(z['skin'])]]; F=z['F']; grid=z['grid']; n_=len(z['off'])
        emit(g,'cloth',z['off'],z['n'],z['ao'],z['col'],me,(np.where(z['back']==1,LI['knit'],np.where(z['back']==2,LI['braid'],LI[t_])) if 'back' in z else LI[t_]),r,0,15,z['uv'],z['ex'],F,q=.3/32767,g=g); groups.append(dict(n=g,k='cloth',ns=grid.shape[0]-1,nw=grid.shape[1]-1,grid=grid.round(4).ravel().tolist(),up=1,round=g=='rug')); continue
    M=np.array(Gr['matrix']); pl=list(Gr['parts']); 
    for g2,G2 in G.items():
        if G2.get('moves_with')==g: pl+=G2['parts']
    geo={n:read(n) for n in pl}; W=np.concatenate([geo[n][0] for n in pl]); fb=0; AF=[]
    for n in pl: AF.append(geo[n][3]+fb); fb+=len(geo[n][0])
    AF=np.concatenate(AF); bv=BVHTree.FromPolygons([Vector(v) for v in W],[tuple(map(int,f)) for f in AF])
    if g in CLOTH:
        ns,nw=CLOTH[g]; acc=[]
        if g=='rug':
            c=np.array([(W[:,0].min()+W[:,0].max())/2,W[:,1].min(),(W[:,2].min()+W[:,2].max())/2]); R=(np.ptp(W[:,0])/2)*1.0; sz=2*R
            gs=np.linspace(-R,R,ns+1); grid=np.stack([np.repeat(gs[:,None],nw+1,1)+c[0],np.full((ns+1,nw+1),c[1]),np.repeat(gs[None],ns+1,0)[:, ::-1]+c[2]],-1); Lm=Wm=sz
            for n in pl:
                P,N,_,F=geo[n]; Pc=P[F].reshape(-1,3); Nc=N[F].reshape(-1,3); d=Pc-c; r=np.hypot(d[:,0],d[:,2]); th=np.arctan2(d[:,2],d[:,0]).reshape(-1,3); th=np.where(th.max(1,keepdims=True)-th.min(1,keepdims=True)>pi_ if (pi_:=math.pi) else 0,np.where(th<0,th+2*math.pi,th),th).ravel(); k=max(1,round(2*math.pi*r.mean()/.44)); uvx=np.stack([th/(2*math.pi)*k,r/.44],1)
                acc.append((n,Pc,Nc,(d[:,0]+R)/sz,(R-d[:,2])/sz,uvx,np.arange(len(Pc)).reshape(-1,3)))
        else:
            n=pl[0]; P,N,UV,F=geo[n]; w=UV[:,1]; rings=len(np.unique(w.round(4))); M1=len(P)//rings; Nn=M1-1; fs=Nn//2-1; j=np.arange(len(P))%M1; j=np.where(j==Nn,0,j); top=j<=fs; sv=np.where(top,j,Nn-1-j)/fs
            B=np.zeros((rings,fs+1,3)); Q=P.reshape(rings,M1,3); B=Q[:,Nn-1-np.arange(fs+1)]; 
            si=np.linspace(0,fs,ns+1); wi=np.linspace(0,rings-1,nw+1); mp=[np.repeat(a,1).astype(np.float32) for a in np.meshgrid(si,wi,indexing='ij')]
            grid=cv2.remap(B.astype(np.float32),mp[0].reshape(ns+1,nw+1),mp[1].reshape(ns+1,nw+1),cv2.INTER_LINEAR); Lm=np.linalg.norm(np.diff(grid,axis=0),axis=2).sum(0).mean(); Wm=np.linalg.norm(np.diff(grid,axis=1),axis=2).sum(1).mean(); ti=SK[OB[n]['skin']][1]
            acc.append((n,P,N,sv,w,np.stack([w*Wm,sv*Lm],1)/ti,F))
        Ts=np.gradient(grid,axis=0); Tw=np.gradient(grid,axis=1); nn=np.cross(Ts,Tw); nl=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9); Nn_=nl(nn)
        # which way is up
        def frame(s_,w_):
            x=np.clip(s_*ns,0,ns-1e-6); y=np.clip(w_*nw,0,nw-1e-6); i,j=x.astype(int),y.astype(int); a,b=(x-i)[:,None],(y-j)[:,None]; bl=lambda A:(A[i,j]*(1-a)+A[i+1,j]*a)*(1-b)+(A[i,j+1]*(1-a)+A[i+1,j+1]*a)*b
            p=bl(grid); n_=nl(bl(Nn_)); t=bl(nl(Ts)); t=nl(t-n_*(t*n_).sum(1,keepdims=True)); return p,t,n_,np.cross(n_,t)
        sg=0; pre=[]
        for n,P,N,s_,w_,uvx,F in acc: p,t,n_,b_=frame(s_,w_); d=P-p; sg+=((d*n_).sum(1)).sum(); pre.append((p,t,n_,b_,d))
        AOv=[]
        for (n,P,N,s_,w_,uvx,F),(p,t,n_,b_,d) in zip(acc,pre):
            off=np.stack([(d*t).sum(1),(d*n_).sum(1),(d*b_).sum(1)],1); no=np.stack([(N*t).sum(1),(N*n_).sum(1),(N*b_).sum(1)],1); no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-9); u_,iv=np.unique(np.concatenate([P,N],1).round(4),axis=0,return_inverse=True); ao=ray_ao(bv,u_[:,:3],u_[:,3:],20,.003,.35)[iv.reshape(-1)]; t_,ti,r,me=SK[OB[n]['skin']]
            c_=srgb(OB[n]['color']); emit(n,'fur' if OB[n]['skin']=='fur' else 'cloth',off,no,ao,c_,me,LI[t_],r,0,15,uvx,np.stack([s_,w_],1),F,q=.3/32767,g=g)
        groups.append(dict(n=g,k='cloth',ns=ns,nw=nw,grid=grid.round(4).ravel().tolist(),up=1 if sg>0 else -1,round=g=='rug')); continue
    loc=(W-M[:3,3])@M[:3,:3]
    if g=='door': M=np.eye(4); loc=W
    fz=0; cc=[];
    for n in pl:
        P,N,UV,F=geo[n]; o=OB[n]; sk=o['skin']; Pl=(P-M[:3,3])@M[:3,:3]; Nl=N@M[:3,:3]
        if n in SCREEN: screens(n,g,M); continue
        if n in GEM: emit(n,'gem',Pl,Nl,1,srgb(o['color']),0,GEM[n],1,1,LAMP.get(g,15),np.zeros((len(P),2)),np.zeros((len(P),2)),F,g=g,gem=GEM[n]); cc.append(Pl); continue
        if sk=='glass_warm': emit(n,'glass',Pl,Nl,1,srgb(o['color']),0,0,.1,0,15,np.zeros((len(P),2)),np.zeros((len(P),2)),F,g=g); cc.append(Pl); continue
        ex=np.zeros((len(P),2)); kind='obj'; c_=srgb(o['color'])
        if sk in('rust','metal') and g in('crate','trunk','door'): wq=np.zeros(len(P)); wq[F.ravel()]=np.repeat(wear(P[F],0),3); c_=c_[None]*(1+.7*wq)[:,None]
        ao=ray_ao(bv,P,N,22); emi=0; lid=15
        if sk.startswith('light_') or sk=='keys': t_,ti,r,me=('plastic',.3,1,0); emi=dict(joystick_button=.35,keyboard_main_keys=.12,keyboard_nav_keys=.12,orb_ring=.8).get(n,.8); lid=LAMP.get(g,5 if sk=='keys' else 15)
        else: t_,ti,r,me=SK[sk]
        if 0:   # a crest stripe and a dark neck ring, so it reads as a pilot's helmet
            c_=np.repeat(c_[None],len(P),0); x=np.abs(Pl[:,0]); w_=np.clip((.040-x)/.016,0,1)*np.clip((Pl[:,1]-.12)/.03,0,1); w_=(w_*w_*(3-2*w_))[:,None]; c_=c_*(1-w_)+np.array([188,84,38])*w_; c_[Pl[:,1]<.035]=(58,58,64)
        if 0: c_=np.repeat(c_[None],len(P),0); c_[np.abs(Pl[:,0])>.10]=(176,92,48)
        if t_=='badges':
            uvv=np.zeros((len(P),2)); 
            for rr,q,m in planar(P,F,0):
                u,_=panel_uv(P,m,N,F)
                if sk=='photo':
                    i=man['photo'][n]; j=i-5; cell=((i%3)*341+3,512+(i//3)*256+3,335,250) if i<5 else (1024+(j%3)*341+3,(j//3)*341+3,335,335) if i<13 else {13:(1024+341+3,3,335,335),14:(1024+3,682+3,335,335),15:(1024+341+3,682+3,335,335)}[i]
                else: i=badge%7; badge+=1; cell=((i%4)*256+4,(i//4)*256+4,248,248)
                uvv[m]=np.stack([(cell[0]+u[:,0]*cell[2])/2048,(cell[1]+u[:,1]*cell[3])/1024],1)
            emit(n,'badge',Pl,Nl,ao,255,0,0,r,0,15,uvv,ex,F,g=g); cc.append(Pl); continue
        if sk in('leaf','leaf_red'):
            kind='plant'; uvv=UV.copy(); 
            if sk=='leaf': top_=1.72; stem=UV[:,0]<-.5; uvv[stem]=(.5,.02); dep=np.clip((P[:,1].max()-P[:,1])/1.1,0,1); ex=np.stack([dep,np.full(len(P),(int(n[-1])-1)/8)],1); lf=.62+.42*((np.floor(np.arange(len(P))/18)*.618)%1); c_=c_[None]*lf[:,None]
            else: k,lab=comps(P,F); rr=np.random.default_rng(2).uniform(.65,1.35,k)[lab]; c_=c_[None]*rr[:,None]; ex=np.stack([np.clip((P[:,1]-.8)/.8,0,1),np.full(len(P),4/8)],1)
        elif sk=='kilim': uvv=UV*np.array([1,1]); c_=np.array([255,255,255])
        elif UV is not None: e=np.ptp(Pl,axis=0); e=np.sort(e)[::-1]; uvv=UV*np.array([2*e[0],e[1]])/ti
        else: 
            fN=np.zeros_like(Nl); uvv=boxuv(Pl,Nl,ti)
        if sk=='book':   # paper block: pale inside faces
            ext=np.ptp(Pl,axis=0)
        if kind=='obj': hold.append((Pl,Nl,np.broadcast_to(ao,(len(Pl),)),np.broadcast_to(c_,(len(Pl),3)),*[np.full(len(Pl),float(v_)) for v_ in(me,LI[t_],r,emi,lid)],uvv,ex,F))
        else: emit(n,kind,Pl,Nl,ao,c_,me,LI[t_],r,emi,lid,uvv,ex,F,g=g)
        if sk!='leaf': cc.append(Pl)
    if hold:
        o_=np.cumsum([0]+[len(h[0]) for h in hold]); H_=[np.concatenate([h[q] for h in hold]) for q in range(11)]; emit(g,'obj',*H_,np.concatenate([h[11]+o_[q] for q,h in enumerate(hold)]),g=g); hold.clear()
    A=np.concatenate(cc) if cc else loc
    hulls=[]
    srcs=cc if len(cc)<=3 and g not in('armillary_left','armillary_right','bonsai') else [A]
    if g=='chair': srcs=[np.concatenate([a for a in cc if a[:,1].max()<.25] or cc[:1]),np.concatenate([a for a in cc if a[:,1].max()>=.25])]
    if g=='helmet': srcs=[A]
    if g=='crate': srcs=cc[:1]
    for a in srcs:
        if np.ptp(a,axis=0).max()<.03 and len(srcs)>1: continue
        try: h=a[ConvexHull(a).vertices]
        except Exception: continue
        if len(h)>36:   # keep the most outlying points in even directions
            i=np.arange(36)+.5; ph=np.arccos(1-2*i/36); th=math.pi*(1+5**.5)*i; d=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1); h=np.unique(h[np.argmax((h-h.mean(0))@d.T,0)],axis=0)
        bl,bh=a.min(0),a.max(0); e=bh-bl
        if g=='crate': bl[1]=0; bh[1]=.686
        if abs(e[0]-e[2])<.05*max(e[0],e[2]) and not g.startswith(('armillary','bonsai','chair','helmet','joystick','orb')):   # turned things: a stack of plain cylinders
            c=(bl+bh)/2; r=np.hypot(a[:,0]-c[0],a[:,2]-c[2]); sl=max(1,min(4,int(e[1]/.035))); cyl=[]
            for q in range(sl):
                y0,y1=bl[1]+e[1]*q/sl,bl[1]+e[1]*(q+1)/sl; m=(a[:,1]>=y0-e[1]*.06)&(a[:,1]<=y1+e[1]*.06)
                if m.any():
                    rr=float(r[m].max()); 
                    if cyl and abs(cyl[-1][3]-rr)<.004: cyl[-1][2]=y1; cyl[-1][3]=max(rr,cyl[-1][3])
                    else: cyl.append([c,y0,y1,rr])
            hulls+=[[round(float(v),4) for v in(c_[0],c_[2],y0,y1,rr)] for c_,y0,y1,rr in cyl]; continue
        if ConvexHull(a).volume>.90*np.prod(bh-bl): hulls.append([*bl.round(4).tolist(),*bh.round(4).tolist()]); continue
        if not g.startswith('pillow') and g!='chair':   # odd shapes: a stack of boxes, which never sinks or snags
            sl=max(1,min(5,int(e[1]/.045))); bx=[]; tri_=np.concatenate([Pq for Pq in [a]])
            for q in range(sl):
                y0,y1=bl[1]+e[1]*q/sl,bl[1]+e[1]*(q+1)/sl; m=(a[:,1]>=y0-e[1]*.04)&(a[:,1]<=y1+e[1]*.04)
                if not m.any(): bx.append([*(bx[-1][:1] if bx else [bl[0]]),y0,*(bx[-1][2:4] if bx else [bl[2],bh[0]]),y1,(bx[-1][5] if bx else bh[2])]); continue
                s=a[m]; x0_,z0_=s[:,0].min(),s[:,2].min(); x1_,z1_=s[:,0].max(),s[:,2].max()
                if x1_-x0_<.012: x0_-=.006; x1_+=.006
                if z1_-z0_<.012: z0_-=.006; z1_+=.006
                bx.append([x0_,y0,z0_,x1_,y1,z1_])
            hulls+=[[round(float(v),4) for v in b_] for b_ in bx]; continue
        h=thin(h,.012)
        hulls.append(h.round(4).ravel().tolist())
    lo,hi=A.min(0),A.max(0); rec=dict(n=g,k=Gr['kind'] or 'obj',m=M.T.round(5).ravel().tolist(),lo=lo.round(4).tolist(),hi=hi.round(4).tolist(),hull=hulls)
    if g in('charm','armillary_left','armillary_right','garland') or g.startswith('picture') or g=='vine' or Gr['kind']=='hang': rec['hung']=1
    elif g!='door':          # the soft shadow it leaves on whatever it stands on
        wlo,whi=W.min(0),W.max(0); ctr=(wlo+whi)/2; hx=(whi[0]-wlo[0])/2; hz=(whi[2]-wlo[2])/2; pad=min(.12,max(hx,hz)*.55+.02); hx+=pad;hz+=pad; Dn=48; r=np.random.default_rng(1); k=22; z=np.sqrt((np.arange(k)+.5)/k); a=np.arange(k)*2.39996; rr=np.sqrt(1-z*z); im=np.zeros((Dn,Dn),np.float32); y0=wlo[1]+.0008
        for iy in range(Dn):
            for ix in range(Dn):
                p=Vector((ctr[0]+((ix+.5)/Dn*2-1)*hx,y0,ctr[2]+((iy+.5)/Dn*2-1)*hz)); im[iy,ix]=sum(bv.ray_cast(p,Vector((rr[q]*math.cos(a[q]),z[q],rr[q]*math.sin(a[q]))),.5)[0] is not None for q in range(k))/k
        im=cv2.GaussianBlur(im,(0,0),1); f=np.minimum(1,np.minimum(np.arange(Dn),np.arange(Dn)[::-1])/5); im*=f[None]*f[:,None]; cx,cy=dn%10,dn//10; decal[cy*64+8:cy*64+56,cx*64+8:cx*64+56]=255-(im*255).astype('u1'); rec['dec']=[dn,round(float(hx),4),round(float(hz),4),round(float(ctr[0]-M[0,3]),4),round(float(ctr[2]-M[2,3]),4),round(math.atan2(-M[2,0],M[0,0]),4)]; dn+=1
    if g in SET and not rec.get('hung'): rec['m']=SET[g]
    if g=='smoke_jar': rec['m'][12]-=.055
    groups.append(rec)
# the flight computer: where the screen and every key sit
P,N,_,F=read('console_screen'); mk_=np.ones(len(P),bool); u_,nn_=panel_uv(P,mk_,N,F); fm=(N@nn_)>.9; A_=np.stack([np.ones(fm.sum()),u_[fm][:,0],u_[fm][:,1]],1); so=np.linalg.lstsq(A_,P[fm],rcond=None)[0]; APP=dict(o=so[0].round(5).tolist(),du=so[1].round(5).tolist(),dv=so[2].round(5).tolist(),keys={})
for g in('keyboard_main','keyboard_nav'):
    P,N,_,F=read(g+'_keys'); M=np.array(G[g]['matrix']); Pl=(P-M[:3,3])@M[:3,:3]; k,lab=comps(P,F); ks=[]
    for q in range(k):
        s=Pl[lab==q]; c=s.mean(0); f_=s[s[:,2]>c[2]][:,1].max(); b_=s[s[:,2]<=c[2]][:,1].max(); e=np.ptp(s,axis=0); ks.append([*c[[0,2]],b_,f_,e[0]/2,e[2]/2])
    ks.sort(key=lambda a:(round(a[1]/.0226),a[0])); APP['keys'][g]=[[round(float(a),5) for a in r] for r in ks]
lamps=[]
for g,p in LAMPS:
    P=read(p)[0]; M=np.array(G[g]['matrix']); c=((P.min(0)+P.max(0))/2-M[:3,3])@M[:3,:3]; lamps.append(dict(g=g,at=c.round(3).tolist(),r=round(float(np.ptp(P,axis=0).max()/2),3)))
halo=[]
for n in FIX:
    if n in('neon_sign','console_keys','console_front_keys'): continue
    P,_,_,F=read(n); k,lab=comps(P,F)
    for q in range(k):
        p=P[lab==q]; halo.append([FIX[n],*((p.min(0)+p.max(0))/2).round(3).tolist(),*(np.ptp(p,axis=0)).round(3).tolist()])
cv2.imwrite(T+'decals.png',decal)
stat=[q for q in stat if q[0]!='door_frame']+[['door_frame',[-.5588,0,-.0559,-.5,2.1336,0]],['door_frame',[.5,0,-.0559,.5588,2.1336,0]]]   # jambs only, so the doorway is open
json.dump(dict(meshes=meshes,groups=groups,lamps=lamps,halo=halo,stat=stat,tri=tri,app=APP),open(O+'man.json','w'),separators=(',',':'))
open(O+'geo.bin','wb').write(b''.join(buf)+b''.join(idx)); json.dump(dict(v=vn,i=inn),open(O+'geo.json','w'))
print('verts',vn,'tris',inn//3,'meshes',len(meshes),'groups',len(groups),'decals',dn,'static hulls',len(stat),'MB',(vn*28+inn*2)/1e6)
