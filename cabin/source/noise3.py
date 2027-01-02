# One small block of tiling 3D noise that every nebula and planet is made from: R soft clouds, G ridges, B cells, A fine grain.
import numpy as np
N=64; r=np.random.default_rng(11)
def perlin(p,s):
    g=np.random.default_rng(s).normal(size=(p,p,p,3)); g/=np.linalg.norm(g,axis=-1,keepdims=True); x=np.arange(N)/N*p; i=x.astype(int); f=x-i; w=f*f*f*(f*(f*6-15)+10); o=0
    I=np.meshgrid(i,i,i,indexing='ij'); F_=np.meshgrid(f,f,f,indexing='ij'); W=np.meshgrid(w,w,w,indexing='ij')
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                G=g[(I[0]+a)%p,(I[1]+b)%p,(I[2]+c)%p]; d=G[...,0]*(F_[0]-a)+G[...,1]*(F_[1]-b)+G[...,2]*(F_[2]-c); o=o+d*(W[0] if a else 1-W[0])*(W[1] if b else 1-W[1])*(W[2] if c else 1-W[2])
    return o
def worley(p,s):
    q=np.random.default_rng(s).random((p,p,p,3)); x=(np.arange(N)+.5)/N*p; X=np.stack(np.meshgrid(x,x,x,indexing='ij'),-1); i=X.astype(int); b=np.full((N,N,N),9.)
    for a in(-1,0,1):
        for c in(-1,0,1):
            for d in(-1,0,1): k=i+[a,c,d]; b=np.minimum(b,np.linalg.norm(k+q[k[...,0]%p,k[...,1]%p,k[...,2]%p]-X,axis=-1))
    return b
def nm(a): lo,hi=np.percentile(a,[.5,99.5]); return np.clip((a-lo)/(hi-lo),0,1)
A=nm(perlin(4,1)+.5*perlin(8,2)+.25*perlin(16,3)+.12*perlin(32,4)); G=nm(-(np.abs(perlin(4,5))+.5*np.abs(perlin(8,6))+.25*np.abs(perlin(16,7)))); W=nm(worley(6,8)); H=nm(perlin(16,9)+.6*perlin(32,10))
(np.stack([A,G,W,H],-1)*255).astype(np.uint8).transpose(2,1,0,3).tofile('/home/claude/cabin/ship/noise.bin'); print([a.mean().round(2) for a in(A,G,W,H)])
