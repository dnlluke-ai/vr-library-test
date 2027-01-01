# The whole sky round the ship for every place, joined to the sharper front view by the page. usage: python3 cosmos_full.py [place,place..]
import sys,time; sys.path.insert(0,'/home/claude/cabin/src'); from cosmos import *
import numpy as np, cv2; from PIL import Image
P=[int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else range(16); W,H=3072,1536
for s in P:
    t=time.time(); im=run(s,W,H,0,0,180,90,(110 if s==15 else 72),2 if s==6 else 1); q=np.concatenate([im[:,-200:],im,im[:,:200]],1); bl=bloom(q,W/360)[:,200:-200]   # bloom wraps round the back
    Image.fromarray(develop(im+bl,EX.get(s,1.))).save(f'/home/claude/cabin/sky/f{s}.webp',quality=84,method=5); print(s,round(time.time()-t),flush=True)
