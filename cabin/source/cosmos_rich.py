# Fills the dark parts of every sky with glowing gas in that place's own colours. Leaves the main sight alone in the middle. Needs the originals in /home/claude/sky0.
import sys,os,time; sys.path.insert(0,'/home/claude/cabin/src'); from cosmos import *
O='/home/claude/sky0/'; OUT='/home/claude/cabin/sky/'; W,H=2048,1024
@njit(parallel=True,**K)
def layer(W,H,M,N):
    o=np.zeros((H,W,3),np.float32)
    for j in prange(H):
        el=(.5-(j+.5)/H)*180
        for i in range(W):
            dx,dy,dz=dirv(((i+.5)/W-.5)*360,el); x,y,z=M[0,0]*dx+M[0,1]*dy+M[0,2]*dz,M[1,0]*dx+M[1,1]*dy+M[1,2]*dz,M[2,0]*dx+M[2,1]*dy+M[2,2]*dz
            if z<-.45: continue
            r,g,b,T=nebula(0,x,y,z,8.,N,h1(i,j,0,5)*.9+.05); w=ss(-.45,.15,z); o[j,i,0]=r*w;o[j,i,1]=g*w;o[j,i,2]=b*w
    return o
def R_(az,el,roll): B=basis(az,el,roll); return B.copy()
if not os.path.exists('/tmp/rich.npz'):
    L=[]
    for k,(a,e,r) in enumerate(((128,18,.9),(-118,-12,2.2),(178,-34,4.0),(20,68,1.4),(-30,-72,5.2))): t=time.time(); im=layer(W,H,R_(a,e,r),54); im=cv2.GaussianBlur(im,(0,0),.9); L.append(im); print('layer',k,round(time.time()-t),flush=True)
    np.savez('/tmp/rich.npz',L=np.array(L))
L=np.load('/tmp/rich.npz')['L']
PAL=[((1,.26,.62),(.36,.24,1)),((.95,.62,.34),(.20,.38,1)),((1,.42,.14),(.55,.14,.42)),((.95,.55,.24),(.10,.62,.56)),((1,.68,.40),(.50,.30,.78)),((.78,.46,1),(.24,.34,1)),((1,.48,.16),(.52,.18,.16)),((.55,.80,1),(.14,.38,.92)),((.52,.50,.95),(.18,.24,.66)),((1,.36,.10),(.62,.10,.20)),((.30,.84,.80),(.14,.34,.95)),((1,.50,.40),(.52,.20,.74)),((1,.70,.38),(.62,.32,.34)),((1,.34,.38),(.40,.28,1)),((.74,.58,1),(.30,.24,.95)),((.42,.64,1),(.14,.28,1))]
def sph(W,H): az=((np.arange(W)+.5)/W-.5)*360; el=(.5-(np.arange(H)+.5)/H)*180; return np.meshgrid(az,el)
A,E=sph(W,H)
def away(a,e): d=np.degrees(np.arccos(np.clip(np.sin(np.radians(e))*np.sin(np.radians(-3.5))+np.cos(np.radians(e))*np.cos(np.radians(-3.5))*np.cos(np.radians(a-2)),-1,1))); t=np.clip((d-20)/34,0,1); return t*t*(3-2*t)
for s in range(16):
    rng=np.random.default_rng(40+s); sh=int(rng.integers(-60,60)/360*W); cA,cB=[np.array(c,np.float32) for c in PAL[s]]; lay=np.zeros((H,W,3),np.float32)
    for k in range(5):
        q=np.roll(L[(k+s)%5] if s else L[k],sh if s else 0,1); q=q[:,::-1] if (s+k)%2 and s else q; hot=q[...,0]-.35*q[...,2]; cool=q[...,2]-.25*q[...,0]; w=rng.uniform(.75,1.15); lay+=w*(np.maximum(0,hot)[...,None]*cA+np.maximum(0,cool)[...,None]*cB)
    lay*=(.95 if s==0 else .55 if s==8 else .78); y=lay*.85; y=(y*(2.51*y+.03))/(y*(2.43*y+.59)+.14); y=np.clip(y,0,1)**(1/2.2); y=np.maximum(0,y-.02)
    for f,a0,e0 in((f'f{s}',180,90),(f'{s}',115,62)):
        im=np.asarray(Image.open(O+f+'.webp').convert('RGB'),np.float32)/255; h,w=im.shape[:2]; a=((np.arange(w)+.5)/w-.5)*2*a0; e=(.5-(np.arange(h)+.5)/h)*2*e0; aa,ee=np.meshgrid(a,e)
        mx=((aa/360+.5)*W-.5).astype(np.float32); my=((.5-ee/180)*H-.5).astype(np.float32); big=cv2.copyMakeBorder(y,2,2,4,4,cv2.BORDER_WRAP); g=cv2.remap(big,mx+4,np.clip(my,0,H-1)+2,cv2.INTER_CUBIC); g=np.clip(g,0,1)*away(aa,ee)[...,None]; im=1-(1-im)*(1-g*.94); im=np.clip(im+np.random.default_rng(1).normal(0,.0035,(h,w,1)),0,1); Image.fromarray((im*255).astype(np.uint8)).save(OUT+f+'.webp',quality=88 if f==str(s) else 84,method=4)
    print(s,flush=True)
