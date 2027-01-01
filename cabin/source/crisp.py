# Lifts contrast in the two cloudiest nebulas so the folds read from across the cabin. Run once after cosmos.py.
import cv2,numpy as np,glob,re,json
from PIL import Image
S=json.load(open('/home/claude/cabin/src/sights.json'))
for f in sorted(glob.glob('/home/claude/cabin/sky/*.webp')):
    m=re.match(r'.*/(\d+)(?:_(\d))?\.webp',f);s=int(m[1])
    if s not in(0,3): continue
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255;ppd=4096/230 if m[2] is None else 1920/(6*S[m[1]][int(m[2])][3])
    L=a.mean(-1,keepdims=True);d=np.zeros_like(L[...,0])
    for sg,k in((.35,.55),(1.3,.60),(4.,.45)):
        q=sg*ppd;r=max(1,int(q/4));t=cv2.resize(L[...,0],None,fx=1/r,fy=1/r,interpolation=cv2.INTER_AREA);t=cv2.resize(cv2.GaussianBlur(t,(0,0),q/r),(L.shape[1],L.shape[0]),interpolation=cv2.INTER_LINEAR);d+=np.clip(L[...,0]-t,-.22,.16)*k
    k=np.clip((L[...,0]+d)/(L[...,0]+.02),.25,1.7)[...,None];o=a*k;g=o.mean(-1,keepdims=True);o=g+(o-g)*1.18;o=np.where(o>.85,.85+.15*np.tanh((o-.85)/.15),o);Image.fromarray((np.clip(o,0,1)*255+.5).astype('u1')).save(f,quality=90 if m[2] is None else 86,method=5)
