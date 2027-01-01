# Joins the hull and its light into one small file the page can load when somebody steps outside.
import numpy as np,json; from PIL import Image,ImageDraw,ImageFont
z=np.load('/home/claude/hull/hull.npz',allow_pickle=True); B=np.load('/home/claude/hull/bake.npz')['B']; V,C,E,N,LAY,TIL,ROU,MET,EMI,G,HAL=[z[k] for k in('V','C','E','N','LAY','TIL','ROU','MET','EMI','G','HAL')]
LI={n:i for i,n in enumerate(open('/home/claude/cabin/tex/layers.txt').read().split())}; n=len(V); lo=V.reshape(-1,3).min(0); hi=V.reshape(-1,3).max(0); q=float((hi-lo).max()/65535); u8=lambda a:np.clip(np.round(a),0,255).astype(np.uint8)
# corners buried inside another part come out black: lift them part of the way to their triangle's own average
m=B.max(1,keepdims=True); B=np.where(B<m*.15,B*.5+m*.18,B)
rep=lambda a:np.repeat(a,3); enc=lambda a,s:u8(np.sqrt(np.clip(a/s,0,1))*255); b=B.reshape(-1,5)
pos=np.round((V.reshape(-1,3)-lo)/q).astype(np.uint16); nr=np.clip(np.round(N.reshape(-1,3)*127),-127,127).astype(np.int8); ed=u8(E.reshape(-1)/.30*127).astype(np.int8)
key=np.c_[pos,nr,u8(C.reshape(-1,3)*255),rep(EMI.astype(int))]; _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); cn=np.bincount(iv); b=np.stack([np.bincount(iv,b[:,k])/cn for k in range(5)],-1)[iv]; ed=np.round(np.bincount(iv,ed)/cn).astype(np.int8)[iv]
co=np.c_[u8(C.reshape(-1,3)*255),rep(np.array([LI[x] for x in LAY],np.uint8))]; lt=np.c_[enc(b[:,0],1.1),enc(b[:,1],1.1),enc(b[:,2],1.1),enc(b[:,3],2.)]; mt=np.c_[enc(b[:,4],6.),u8(rep(TIL.astype(float))*100),u8(rep(ROU.astype(float))*255),u8(np.round(rep(MET.astype(float))*15)+16*rep(EMI.astype(int)))]
from scipy.spatial import cKDTree
am=HAL[:,4]==1; ai=np.flatnonzero(am)+1; dd,kk=cKDTree(HAL[am,:3]).query(V.reshape(-1,3)); lid=rep(z['LID']); lid=np.where(lid>0,lid,np.where(dd<2.2,ai[kk],0))
R=np.zeros(n*3,np.dtype([('p','<u2',3),('x','<u2'),('n','i1',4),('c','u1',4),('l','u1',4),('m','u1',4)])); R['p']=pos; R['x']=lid; R['n'][:,:3]=nr; R['n'][:,3]=ed; R['c']=co; R['l']=lt&0xFC; R['m']=mt; R['m'][:,0]&=0xFC
U,ix=np.unique(R.view(f'V{R.dtype.itemsize}'),return_inverse=True); ix=ix.reshape(-1).astype(np.uint32); g=G.reshape(-1,3); gp=np.round((g-lo)/q).clip(0,65535).astype('<u2'); gn=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]); gn/=np.linalg.norm(gn,axis=1,keepdims=True); gn=np.repeat(np.round(gn*127).astype(np.int8),3,0)
blob=[U.tobytes(),ix.astype('<u4').tobytes(),np.c_[gp,np.zeros(len(gp),'<u2')].astype('<u2').tobytes(),np.c_[gn,np.zeros(len(gn),np.int8)].astype(np.int8).tobytes()]; open('/home/claude/cabin/ship/hull.bin','wb').write(b''.join(blob))
json.dump({'nv':len(U),'ni':len(ix),'ng':len(gp),'lo':lo.tolist(),'q':q,'halo':np.round(HAL,3).tolist(),'engines':[[1.72*s,2.55,.92,15.1] for s in(1,-1)]+[[1.78*s,.12,.84,15.0] for s in(1,-1)]},open('/home/claude/cabin/ship/hull.json','w'),separators=(',',':'))
print('verts',len(U),'tris',n,'MB',sum(map(len,blob))/1e6)
# the name, as worn paint: white = paint
W,H=1024,384; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); import glob; F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)]; pick=lambda *k:next((f for w in k for f in F if w in f),F[0]); f1=pick('Oswald-Bold','BebasNeue','LiberationSansNarrow-Bold.','DejaVuSansCondensed-Bold.','DejaVuSans-Bold'); print(f1); ft=ImageFont.truetype(f1,150); tw=d.textlength('THE DRIFTER',font=ft); t=Image.new('L',(int(tw)+8,200),0); ImageDraw.Draw(t).text((4,10),'THE DRIFTER',font=ft,fill=255); im.paste(t.resize((780,200)),(10,40)); ft=ImageFont.truetype(f1,92); d.text((830,205),'D-37',font=ft,fill=255)
d.line([(826,170),(872,95),(892,128),(930,58),(990,170)],fill=255,width=9,joint='curve'); d.line([(905,104),(930,118),(948,96)],fill=255,width=6)
a=np.asarray(im,float)/255; r=np.random.default_rng(3); import cv2; no=sum(cv2.resize(r.random((H//s+2,W//s+2)),(W,H),interpolation=cv2.INTER_CUBIC)*w for s,w in((48,.35),(12,.3),(4,.35))); a*=np.clip((no-.27)*9,0,1); Image.fromarray((a*255).astype(np.uint8)).save('/home/claude/cabin/ship/name.webp',quality=88)
