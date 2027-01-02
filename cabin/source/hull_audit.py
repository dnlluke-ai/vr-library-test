# Looks at the hull from thousands of directions and reports any line of sight that goes in and out again without touching anything solid.
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
z=np.load('/home/claude/hull/hull.npz',allow_pickle=True); V=z['V']; n=len(V); b=BVHTree.FromPolygons([tuple(p) for p in V.reshape(-1,3)],np.arange(n*3).reshape(-1,3).tolist()); r=np.random.default_rng(1); bad=[]; M=250000
d=r.normal(size=(M,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); core=np.stack([r.uniform(-1.6,1.6,M),r.uniform(-.4,2.5,M),r.uniform(-4.5,12.6,M)],1)   # points well inside the ship
for p,q in zip(core,d):
    h=b.ray_cast(Vector(p),Vector(q))[0]; g=b.ray_cast(Vector(p),Vector(-q))[0]
    if h is None and g is None: bad.append((*p,*q))
print('see-through lines:',len(bad),'of',M)
if bad:
    B=np.array(bad); H,e=np.histogram(B[:,2],bins=12); print(list(zip(e.round(1).tolist(),H.tolist()))); print('mean |dir|',np.abs(B[:,3:]).mean(0).round(2)); print(B[:12].round(2))
one=[p for p,q in zip(core,d) if b.ray_cast(Vector(p),Vector(q))[0] is None]; O=np.array(one); print('open one way:',len(one)); H,e=np.histogram(O[:,2],bins=12); print(list(zip(e.round(1).tolist(),H.tolist())))
