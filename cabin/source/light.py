# Lightmaps, probes and reflections -> small images the page can load. Cleans up render noise first.
import numpy as np, cv2, json, os, sys, glob
from PIL import Image
O='/home/claude/cabin/'+(sys.argv[1] if len(sys.argv)>1 else 'out')+'/'; T='/home/claude/cabin/tex/'; K='/home/claude/cabin/out/'
RM=os.environ.get('ROOM',''); X=('_'+RM.lower()) if RM else ''
if RM: sys.path.insert(0,'/home/claude/cabin/src'); import rooms; O=getattr(rooms,RM)['O']
Z=np.load(O+'room.npz',allow_pickle=True); L=[np.load(O+f'lm{g}.npy')[::1] for g in range(6)]; n=L[0].shape[0]; U=Z['U']; P=Z['P']; part=Z['part']
# chart mask: texels that belong to one flat island, so the clean-up never bleeds light between surfaces
fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
nm=np.zeros((n,n,3),np.float32); ps=np.zeros((n,n,3),np.float32); cov=np.zeros((n,n),np.uint8)
for i in range(len(U)):
    t=np.round(U[i]*n*16-8).astype(np.int32); cv2.fillConvexPoly(cov,t,1,shift=4); cv2.fillConvexPoly(nm,t,tuple(map(float,fn[i])),shift=4)
    A=np.stack([U[i][:,0]*n-.5,U[i][:,1]*n-.5,np.ones(3)],1)
    try: M=np.linalg.solve(A,P[i])
    except np.linalg.LinAlgError: continue
    x0,y0=np.maximum(np.floor(A[:,:2].min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(A[:,:2].max(0)).astype(int)+1,n)
    if x1<=x0 or y1<=y0: continue
    m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillConvexPoly(m,t-np.array([x0,y0])*16,1,shift=4); yy,xx=np.nonzero(m); ps[y0+yy,x0+xx]=np.stack([x0+xx,y0+yy,np.ones(len(xx))],1)@M
R=[]; out=[]
for g,l in enumerate(L):
    l=np.minimum(l,np.percentile(l[cov>0],99.7)*1.3)
    for it,(rad) in enumerate((2,2)):   # position and normal aware smoothing
        acc=np.zeros_like(l); w=np.zeros_like(l); tx=.035 if n>1000 else .08
        for dy in range(-rad,rad+1):
            for dx in range(-rad,rad+1):
                s=1 if it==0 else 2; sh=lambda a:np.roll(a,(dy*s,dx*s),(0,1)); c=sh(cov)*cov; d=((sh(ps)-ps)**2).sum(-1); q=c*np.exp(-d/(tx*s*.8)**2)*np.clip((sh(nm)*nm).sum(-1)*8-7,0,1); v=sh(l); q=q*np.exp(-((np.sqrt(v)-np.sqrt(l))/(.10+.35*np.sqrt(l)))**2); acc+=v*q; w+=q
        l=np.where(w>1e-3,acc/np.maximum(w,1e-6),l)
    m=(cov>0)&(l>=0); f=l.copy(); mm=m.astype(np.float32)    # grow the edges outwards
    for _ in range(5): a=cv2.blur(f*mm,(3,3)); b=cv2.blur(mm,(3,3)); new=(mm==0)&(b>0); f[new]=a[new]/b[new]; mm[new]=1
    r=float(np.percentile(f[m],99.8)); R.append(r); out.append(np.sqrt(np.clip(f/r,0,1)))
enc=lambda a:Image.fromarray(np.round(np.stack(a,-1)*255).astype('u1'))
enc(out[:3]).save(T+f'lm1{X}.webp',quality=90,method=6); enc(out[3:]).save(T+f'lm2{X}.webp',quality=90,method=6)
# probes: x,y,z then face, black ones (inside furniture) borrow from their neighbours
GX,GY,GZ=json.load(open(O+'probe.json'))['dim']; ins=np.load(O+'probe_in.npy').reshape(GZ,GY,GX); pr=[]
for g in range(6):
    a=np.load(O+f'pr{g}.npy'); N=GX*GY*GZ*6; per=a.shape[0]//6; c=np.arange(N); cx,cy=c%per,c//per; v=np.mean([a[cy*6+y,cx*6+x] for x in(1,2,3,4) for y in(1,2,3,4)],0).reshape(GZ,GY,GX,6); pr.append(v)
pr=np.stack(pr,-1); bad=ins|(pr.sum((-1,-2))<1e-4)
for _ in range(4):
    nb=bad.copy()
    for z,y,x in zip(*np.nonzero(bad)):
        q=[(z+a,y+b,x+c) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)) if 0<=z+a<GZ and 0<=y+b<GY and 0<=x+c<GX and not bad[z+a,y+b,x+c]]
        if q: pr[z,y,x]=np.mean([pr[k] for k in q],0); nb[z,y,x]=False
    bad=nb
pr=np.moveaxis(pr,3,0); rp=[float(np.percentile(pr[...,g],99.7)) for g in range(6)]; b=np.round(np.sqrt(np.clip(pr/np.array(rp),0,1))*255).astype('u1'); open(K+f'probe{X}.bin','wb').write(b.tobytes())
# reflections: equirect -> cube faces
E=[np.load(O+f'env{g}.npy').astype(np.float32) if os.path.exists(O+f'env{g}.npy') else np.zeros((384,768),np.float32) for g in range(6)]; H,W=E[0].shape; s=(np.arange(128)+.5)/64-1; a,bb=np.meshgrid(s,s); o=np.ones_like(a); re=[]; faces=[]
for d in((o,-bb,-a),(-o,-bb,a),(a,o,bb),(a,-o,-bb),(a,-bb,o),(-a,-bb,-o)):
    x,y,z=d; l=np.sqrt(x*x+y*y+z*z); az=np.arctan2(x,-z); el=np.arcsin(y/l); faces.append(((az/(2*np.pi)+.5)*W-.5,(.5-el/np.pi)*H-.5))
cu=[]
for g in range(6):
    e=np.minimum(E[g],np.percentile(E[g],99.6)*1.5); r=float(max(np.percentile(e,99.9),1e-4)); re.append(r); cu.append(np.concatenate([np.sqrt(np.clip(cv2.remap(e,fx.astype(np.float32),fy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)/r,0,1)) for fx,fy in faces],0))
enc(cu[:3]).save(T+f'env1{X}.webp',quality=88); enc(cu[3:]).save(T+f'env2{X}.webp',quality=88)
p=json.load(open(O+'probe.json')); json.dump(dict(dim=p['dim'],layers=len(glob.glob(T+'c_*.webp')),lm=[r for r in R],pr=rp,env=re,lo=','.join(f'{v:.3f}' for v in p['lo']),hi=','.join(f'{v:.3f}' for v in p['hi'])),open(K+f'light{X}.json','w')); print(R,rp,re)
