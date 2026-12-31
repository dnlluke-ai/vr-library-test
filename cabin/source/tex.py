# Paints every skin, the nebula, the screens, the badges and the pictures. All original, all procedural.
import numpy as np, cv2, math, random, os
from PIL import Image, ImageDraw, ImageFilter
T='/home/claude/cabin/tex/'; N=512
def noise(w,h,fx,fy,seed):   # tileable value-gradient noise
    r=np.random.default_rng(seed); g=r.random((fy,fx),np.float32); g=np.pad(g,((2,3),(2,3)),'wrap')
    x=(np.arange(w)+.5)/w*fx+1.5; y=(np.arange(h)+.5)/h*fy+1.5
    return cv2.remap(g,*[a.astype(np.float32) for a in np.meshgrid(x,y)],cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def fbm(w,h,f,seed,o=5,ar=1,g=.5):
    s=0;a=1;t=0
    for i in range(o):
        if f*2**i>min(w,h)/1.5: break
        s=s+a*noise(w,h,max(1,int(f*ar))*2**i,f*2**i,seed+i*17); t+=a; a*=g
    return s/t
def nrm(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; z=1/np.sqrt(gx*gx+gy*gy+1); return -gx*z,-gy*z
def blur(a,s): 
    p=int(s*4)+2; b=cv2.GaussianBlur(cv2.copyMakeBorder(a.astype(np.float32),p,p,p,p,cv2.BORDER_WRAP),(0,0),s); return b[p:-p,p:-p]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
LAYERS=[]
def layer(name,col,h,k,rough):  # col: 0..1 (0.5 = the part's own color); rough 0..1
    if col.ndim==2: col=np.stack([col]*3,-1)
    rough=np.broadcast_to(np.asarray(rough,np.float32),(N,N)); nx,ny=nrm(h.astype(np.float32),k); LAYERS.append(name)
    Image.fromarray((np.clip(col,0,1)*255).astype('u1')).save(f'{T}c_{len(LAYERS)-1:02d}.webp',quality=86)
    Image.fromarray((np.clip(np.stack([nx*.5+.5,ny*.5+.5,rough],-1),0,1)*255).astype('u1')).save(f'{T}n_{len(LAYERS)-1:02d}.webp',quality=88)
Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N; pi=math.pi
def tint(base,mask,rgb,k=1): return base*(1-mask[...,None]*k)+np.array(rgb,np.float32)*mask[...,None]*k
def scratches(n,seed,L=(20,160),horiz=False):
    im=Image.new('L',(N*2,N*2),0); d=ImageDraw.Draw(im); r=random.Random(seed)
    for _ in range(n):
        x,y=r.uniform(0,2*N),r.uniform(0,2*N); a=r.gauss(0,.12) if horiz else r.uniform(0,2*pi); l=r.uniform(*L)*2; c=int(r.uniform(40,200))
        for ox in(-2*N,0,2*N):
            for oy in(-2*N,0,2*N): d.line((x+ox,y+oy,x+ox+l*math.cos(a),y+oy+l*math.sin(a)),fill=c,width=r.choice((1,1,2)))
    return np.asarray(im.resize((N,N),Image.LANCZOS),np.float32)/255
# 0 hull plate: gray-brown steel, scuffed and handled, with only a few freckles of rust
a=fbm(N,N,3,1); b=fbm(N,N,9,2); c=fbm(N,N,40,3,3); f2=fbm(N,N,5,6,5); w=ss(.665,.72,a*.45+b*.40+.15*c); sc=scratches(260,4,(8,90)); sm=scratches(70,8,(60,200),True)
base=np.stack([.445+.17*(f2-.5)+.12*(b-.5)+.07*(c-.5)]*3,-1)*np.array([1.045,1,.955],np.float32); stain=ss(.52,.70,fbm(N,N,4,11,6)); base*=(1-.20*stain)[...,None]; base=tint(base,w,(.44,.30,.20),.75); base+=(sc*.17+sm*.10)[...,None]*np.array([1,.97,.92])
layer('rust',base,c*.22-sc*.25-sm*.15+b*.22-w*.2,.8,np.clip(.40+.30*w+.26*(f2-.5)+.14*stain-.10*sc,.2,.9))
# 1 wall: dark plate
c=fbm(N,N,30,13,4); b=fbm(N,N,4,14); sc=scratches(60,15); layer('wall',.47+.14*(b-.5)+.08*(c-.5)+sc*.08,c*.4+b*.3,.7,.55+.2*(b-.5))
# 2 floor: worn steel deck, scuffed and oily
c=fbm(N,N,24,23,4); b=fbm(N,N,3,24); sc=scratches(420,25,(10,120)); layer('floor',(np.stack([.45+.22*(b-.5)+.10*(c-.5)+sc*.10]*3,-1)*np.array([1.03,1,.95])),c*.3-sc*.22+b*.2,1.3,np.clip(.46+.35*(b-.45)+.10*(c-.5),.30,.8))
# 3 metal brushed
c=noise(N,N,6,256,33)*.6+noise(N,N,20,512,34)*.4; b=fbm(N,N,5,35); layer('metal',.47+.035*(c-.5)+.12*(b-.5),c*.10+b*.3,.5,.32+.25*(b-.5)+.1*(c-.5))
# 4 patina: brass and copper
b=fbm(N,N,5,43); c=fbm(N,N,30,44,4); w=ss(.52,.7,b*.75+c*.25); layer('patina',tint(np.stack([.5+.18*(c-.5)]*3,-1),w,(.27,.24,.20),.75),c*.35-w*.15,.9,.24+.35*w+.15*(c-.5))
# 5 plastic
c=fbm(N,N,90,53,3); b=fbm(N,N,5,54); layer('plastic',.49+.08*(b-.5)+.05*(c-.5),c*.5,.28,.50+.2*(b-.5))
# 6 linen weave
def weave(n,s):
    u=np.sin(X*n*pi*2); v=np.sin(Y*n*pi*2); ch=(np.floor(X*n*2)+np.floor(Y*n*2))%2; return np.where(ch>0,np.abs(np.cos(Y*n*2*pi)),np.abs(np.cos(X*n*2*pi)))*(.8+.4*noise(N,N,n*2,8,s))
h=weave(48,63); b=fbm(N,N,4,64); layer('linen',.34+.24*h+.10*(b-.5),h+b*2,1.1,.88)
# 7 knit: rows of V stitches
def stitch(nx,ny,s):
    a=X*nx; fx=a%1; side=np.where(fx<.5,1,-1); t=np.abs(fx-.5)*2; ph=(Y*ny+t*.9)%1; r=np.abs(t-.5)*2
    return np.sqrt(np.clip(1-r*r,0,1))*np.sqrt(np.clip(1-((ph-.5)*2)**2,0,1)),t,ph
h,t,ph=stitch(16,22,0); fz=noise(N,N,256,64,73)*.5+fbm(N,N,60,74,3)*.5; layer('knit',.20+.34*h**.7+.16*(fz-.5),blur(h,1)*1.5+fz*.35,1.6,.95)
# 8 chunky yarn: twisted strands
h2=np.abs(np.sin(pi*(X*26+Y*14))); fz=noise(N,N,200,200,83)*.5+fbm(N,N,50,84,3)*.5; layer('yarn',.38+.10*h2+.20*(fz-.5),h2*.8+fz*.5,1.3,.95)
# 9 leather
r=np.random.default_rng(9); pts=r.random((1500,2),np.float32); g=np.concatenate([pts+[i,j] for i in(-1,0,1) for j in(-1,0,1)])
from scipy.spatial import cKDTree
d,_=cKDTree(g).query(np.stack([X,Y],-1).reshape(-1,2),k=2); cel=ss(0,.012,(d[:,1]-d[:,0])).reshape(N,N).astype(np.float32); b=fbm(N,N,3,94); cr=ss(.0,.03,np.abs(fbm(N,N,5,95)-.5)); layer('leather',.43+.05*cel+.16*(b-.5)-.05*(1-cr),cel*.5+cr*.7,.35,.42+.25*(b-.5)+.08*(1-cel))
# 10 wood
b=fbm(N,N,2,103,5,12); c=noise(N,N,180,10,104); layer('wood',.42+.32*(b-.5)+.12*(c-.5),b+c*.3,1.,.5)
# 11 bark
b=fbm(N,N,3,113,5,8); layer('bark',.40+.6*(b-.5),np.abs(b-.5)*4,2.4,.85)
# 12 paper / cloth cover
c=weave(90,123); b=fbm(N,N,4,124); layer('cover',.42+.10*c+.18*(b-.5),c*.5+b*.4,.8,.72)
# 13 braid
a=Y*20; row=a%1; ph=(X*26+np.where(np.floor(a)%2>0,row,-row)*.8)%1; h=np.sqrt(np.clip(1-((row-.5)*2)**2,0,1))*np.sqrt(np.clip(1-((ph-.5)*2)**2,0,1)); v=noise(N,N,26,20,133); layer('braid',.20+.30*h+.34*(v-.5),h*1.4,1.7,.95)
# 14 kilim: painted colors, used with the cushion's own coordinates
P=dict(r=(.45,.13,.08),c=(.78,.66,.46),k=(.10,.09,.11),t=(.55,.27,.13),g=(.25,.25,.24)); G=64; im=np.zeros((G,G,3),np.float32); im[:]=P['r']
for y in range(G):
    for x in range(G):
        band=y%32; u=abs((x%16)-8); v=abs(band-16)
        if v>=14: q='k'
        elif v>=12: q='c'
        elif u+v<3: q='c'
        elif u+v<5: q='k'
        elif u+v<7: q='t'
        elif u+v<9: q='c' if (y//32)%2 else 'g'
        elif abs(u+v-11)<1: q='k'
        else: q='r'
        im[y,x]=P[q]
col=cv2.resize(im,(N,N),interpolation=cv2.INTER_NEAREST); h=weave(64,143); layer('kilim',np.sqrt(col*1.15)*.5*(.72+.35*h+.2*(fbm(N,N,20,144,3)-.5))[...,None],h,1.2,.92)
# 15 fur seed (r = strand height, g= tone)
r=np.random.default_rng(15); s=blur((r.random((N,N))),.9); s=(s-s.min())/(s.max()-s.min()); s=np.argsort(np.argsort(s.ravel())).reshape(N,N)/(N*N); tone=fbm(N,N,14,153,4); layer('fur',np.stack([s,tone,s*0],-1).astype(np.float32),tone,.5,.95)
# 16 ceramic
b=fbm(N,N,6,163); sp=ss(.72,.78,noise(N,N,128,128,164)); layer('ceramic',.48+.12*(b-.5)-.16*sp,b*.6,.7,.30+.2*b)
# 17 moss
c=fbm(N,N,30,173,4); layer('moss',.2+.65*c,c*2,2,.95)
# 18 leaf: painted by uv
xx=(X-.5)*2; vein=np.exp(-(xx/.035)**2)+.5*np.exp(-(((np.abs(xx)*.9-Y*1.0+10)*7%1-.5)/.13)**2)*(np.abs(xx)<.9); b=fbm(N,N,8,183); layer('leaf',np.stack([.42+.18*vein+.2*(b-.5)+.10*(1-Y),.45+.16*vein+.25*(b-.5),.36+.1*vein+.1*(b-.5)],-1),-vein*.5+b*.3,1.,.42)
# 19 velvet
c=fbm(N,N,60,193,3); b=fbm(N,N,4,194,4); layer('velvet',.42+.25*(b-.5)+.14*(c-.5),c*.6+b*1.5,.9,.8)
open(T+'layers.txt','w').write(' '.join(LAYERS)); print(len(LAYERS),'skins')

# ---- nebula: az -115..115, el -62..62
W,H=4096,2208; S=2; w,h=W//S,H//S
def nz(f,seed,o=7,g=.52,ar=2): return fbm(w,h,f,seed,o,ar,g)
y,x=np.mgrid[0:h,0:w].astype(np.float32); u=(x/w-.5)*230; v=(.5-y/h)*124       # degrees
wx=(nz(3,501)-.5)*2; wy=(nz(3,521)-.5)*2
def warp(f,seed,k,o=8,g=.55):
    n=nz(f,seed,o,g); return cv2.remap(n,x+wx*k*w/20,y+wy*k*w/20,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
A=warp(3,541,3.2); B=warp(5,561,2.4); C=warp(9,581,1.6,7,.6); D=warp(4,601,4)
def band(cx,cy,ang,L,Wd): 
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); p=(u-cx)*c+(v-cy)*s; q=-(u-cx)*s+(v-cy)*c+ (wx*7+wy*4); return np.exp(-(p/L)**2-(q/Wd)**2)
m=band(14,5,36,40,13)
hot=ss(.38,.75,A*.55+B*.45+.42*m-.10)*m; rid=1-np.abs(B-.5)*4; rid=np.clip(rid,0,1)**2*np.clip(1-np.abs(C-.5)*3,0,1)
img=np.zeros((h,w,3),np.float32); add=lambda k,c: img.__iadd__(k[...,None]*np.array(c,np.float32))
add(ss(.30,.85,D),(.030,.014,.075)); add(ss(.42,.80,A)*(.45+m),(.20,.045,.36)); add(ss(.45,.8,B)*band(-30,6,20,34,24),(.05,.12,.55)); add(ss(.50,.78,C*.6+A*.4)*band(-62,2,35,26,9),(.55,.10,.50)); add(ss(.45,.85,C)*band(-52,-14,-20,36,20),(.30,.05,.42)); add(ss(.42,.8,A)*band(66,12,-30,36,26),(.24,.05,.45)); add(ss(.5,.85,B)*band(-5,-25,10,60,14),(.42,.05,.34)); add(ss(.45,.85,C)*band(80,-22,10,40,18),(.06,.10,.40))
add(hot,(.95,.20,.50)); add(hot**2.2*(.4+rid),(1.5,.62,.50)); add(rid*m*ss(.3,.6,A),(.75,.22,.50)); add(band(23,9,36,13,4.5)*ss(.3,.62,B),(2.0,1.15,.95)); add(rid*ss(.45,.7,A)*.35,(.30,.10,.42))
dust=ss(.52,.70,C*.5+D*.5+.06*(1-m))*ss(.15,.6,m+.25); lane=ss(.50,.64,B*.45+C*.55)*band(20,-3,40,34,7)
img*=(1-.86*np.clip(dust*1.25+lane,0,1))[...,None]; img*=(.30+1.05*ss(.30,.72,A*.4+B*.35+C*.25))[...,None]; img=np.where(img>0,np.power(np.clip(img,0,None),1.18),0); img=cv2.resize(img,(W,H),interpolation=cv2.INTER_CUBIC); img=np.clip(img,0,None)
r=np.random.default_rng(77)      # faint far stars baked in, the bright ones are live
for n,a0,s in((16000,.5,.55),(4200,1.3,.75),(900,2.6,1.1)):
    st=np.zeros((H,W),np.float32); st[r.integers(0,H,n),r.integers(0,W,n)]=r.random(n)**2*a0*(2*pi*s*s); st=cv2.GaussianBlur(st,(0,0),s); img+=st[...,None]*np.array([.85,.9,1.],np.float32)
out=1-np.exp(-img*.80); out=out**(1/2.2); out+= (r.random((H,W,1))-.5)/255*1.5; Image.fromarray((np.clip(out,0,1)*255).astype('u1')).save(T+'nebula.webp',quality=84); Image.fromarray((np.clip(out,0,1)*255).astype('u1')).resize((1600,863)).save('/home/claude/t/neb.png')
# nearer veil that slides against it
g=fbm(1024,512,3,701,6,2,.5); g2=fbm(1024,512,7,721,5,2,.55); Image.fromarray((np.clip(ss(.48,.78,g*.6+g2*.4),0,1)*255).astype('u1')).save(T+'veil.webp',quality=80)

# ---- screens (linear light drawn on black)
from PIL import ImageFont
def F(s): 
    for p in('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',): 
        if os.path.exists(p): return ImageFont.truetype(p,s)
    return ImageFont.load_default(s)
A_=Image.new('RGB',(2048,1024),(2,10,16)); d=ImageDraw.Draw(A_); C1=(70,205,235); C2=(28,92,116); C3=(255,176,84); rr=random.Random(5)
def glyph(x,y,s,c,w=2):
    p=[(rr.randint(0,2),rr.randint(0,2)) for _ in range(4)]; d.line([(x+a*s/2,y+b*s/2) for a,b in p],fill=c,width=w)
def words(x,y,n,s,c): 
    for i in range(n):
        if rr.random()<.85: glyph(x+i*s*1.45,y,s,c)
# main map 0..1366 x 0..1024
MX,MY=1366,1024
for i in range(0,MX,57): d.line((i,0,i,MY),fill=(5,24,32))
for i in range(0,MY,57): d.line((0,i,MX,i),fill=(5,24,32))
cx,cy=660,520
for R in(70,125,190,262,340,425): d.ellipse((cx-R,cy-R*.93,cx+R,cy+R*.93),outline=C1 if R in(190,340) else C2,width=3)
for q in range(0,360,10): a=math.radians(q); r0,r1=(425,447 if q%30 else 462); d.line((cx+r0*math.cos(a),cy+r0*.93*math.sin(a),cx+r1*math.cos(a),cy+r1*.93*math.sin(a)),fill=C1,width=3)
for q in(18,72,141,205,290): a=math.radians(q); d.line((cx+90*math.cos(a),cy+84*math.sin(a),cx+430*math.cos(a),cy+400*math.sin(a)),fill=C2,width=2)
for R,q,s,c in((70,200,9,C1),(125,40,12,C1),(190,130,15,(120,240,255)),(262,310,20,C3),(340,222,16,(120,240,255)),(425,15,13,C1),(340,60,11,C1)):
    a=math.radians(q); x_,y_=cx+R*math.cos(a),cy+R*.93*math.sin(a); d.ellipse((x_-s,y_-s,x_+s,y_+s),fill=c); d.ellipse((x_-s-11,y_-s-11,x_+s+11,y_+s+11),outline=c,width=2); words(x_+s+20,y_-22,4,15,C1)
d.line([(cx+190*math.cos(2.27),cy+177*math.sin(2.27)),(500,760),(420,830),(300,860),(150,905)],fill=C3,width=4)
for k,s in((80,40),(56,90),(40,160),(28,255)): d.ellipse((cx-k,cy-k,cx+k,cy+k),fill=(int(255*s/255),int(170*s/255),int(80*s/255)))
for j in range(12): words(30,40+j*30,rr.randint(5,9),16,C1 if j%4==0 else C2); words(1150,640+j*29,rr.randint(5,8),16,C1 if j%5==0 else C2)
for j in range(9): d.rectangle((1150,60+j*34,1150+rr.randint(40,180),76+j*34),fill=C1 if j%3 else C3)
d.rectangle((10,10,MX-12,MY-12),outline=C2,width=4)
# ship 1376..2047 x 0..505
ox,oy=1376,0; d.rectangle((ox+8,8,2039,497),outline=C2,width=4)
for i in range(7): d.line((ox+20,60+i*62,2028,60+i*62),fill=(6,30,38))
q=[(1450,255),(1530,225),(1610,212),(1660,170),(1716,168),(1742,208),(1850,214),(1930,238),(1985,255)]; d.line(q+[(a,510-b) for a,b in q[::-1]]+[q[0]],fill=C1,width=5); d.line((1450,255,1985,255),fill=C2,width=3); d.ellipse((1650,215,1730,295),outline=C1,width=4); d.ellipse((1890,240,1925,270),outline=C3,width=4)
for a in(1530,1610,1742,1850): d.line((a,214,a,296),fill=C2,width=3)
d.line((1610,212,1560,130,1700,130,1716,168),fill=C1,width=4); d.line((1610,298,1560,380,1700,380,1716,342),fill=C1,width=4); words(1410,30,11,18,C1); words(1410,430,8,16,C2); words(1800,430,7,16,C3); d.line((1690,170,1800,90,1960,90),fill=C2,width=2); words(1810,60,6,14,C1)
# waves 1376..2047 x 518..1023
d.rectangle((ox+8,526,2039,1015),outline=C2,width=4)
for i in range(8): d.line((ox+20,580+i*56,2028,580+i*56),fill=(6,30,38))
for k,(yy,c,am) in enumerate(((640,C1,52),(770,C3,24),(890,C1,36))):
    pts=[(ox+24+i*4,yy+am*math.sin(i*.13*(1+k*.4))*math.exp(-((i-80)/46)**2)*(1.3+.6*math.sin(i*.61+k))+rr.uniform(-3,3)) for i in range(161)]; d.line(pts,fill=c,width=4)
for i in range(22): hh=rr.randint(8,64); d.rectangle((1420+i*26,1000-hh,1436+i*26,1000),fill=C2)
words(1410,545,10,17,C1)
A_.save(T+'screens.webp',quality=90)
# ---- badges 4x2 and pictures 4x1, one 1024 sheet
Bd=Image.new('RGB',(2048,1024),(120,60,40)); d=ImageDraw.Draw(Bd)
pal=[((28,38,62),(222,140,60),(232,214,180)),((150,58,36),(240,214,160),(30,34,50)),((36,72,78),(230,190,90),(230,226,210)),((68,40,84),(236,120,130),(240,214,170)),((214,196,160),(150,58,36),(34,40,60)),((30,60,96),(236,232,220),(224,120,50)),((60,66,48),(224,176,70),(236,226,200))]
for i,(a,b_,c_) in enumerate(pal):
    x0,y0=(i%4)*256,(i//4)*256; m_=lambda r_:(x0+128-r_,y0+128-r_,x0+128+r_,y0+128+r_); d.rectangle((x0,y0,x0+255,y0+255),fill=a); d.ellipse(m_(122),outline=b_,width=9); d.ellipse(m_(104),outline=c_,width=3); X0,Y0=x0+128,y0+128
    if i==0: d.ellipse(m_(44),fill=b_); d.arc((X0-86,Y0-26,X0+86,Y0+26),0,360,fill=c_,width=8)
    if i==1: d.polygon([(X0-80,Y0+50),(X0-26,Y0-46),(X0+6,Y0+4),(X0+30,Y0-26),(X0+80,Y0+50)],fill=c_); d.ellipse((X0+26,Y0-76,X0+58,Y0-44),fill=b_)
    if i==2:
        for q in range(8): a_=q*pi/4; d.line((X0,Y0,X0+80*math.cos(a_)*(1 if q%2 else .55),Y0+80*math.sin(a_)*(1 if q%2 else .55)),fill=b_,width=10)
        d.ellipse(m_(22),fill=c_)
    if i==3: d.ellipse(m_(66),fill=b_); d.ellipse((X0-36,Y0-76,X0+86,Y0+46),fill=a)
    if i==4: d.polygon([(X0,Y0-78),(X0+26,Y0+20),(X0+58,Y0+58),(X0,Y0+38),(X0-58,Y0+58),(X0-26,Y0+20)],fill=b_); d.ellipse((X0-11,Y0-22,X0+11,Y0),fill=c_)
    if i==5:
        for r_ in(24,48,72): d.arc(m_(r_),200,340,fill=b_,width=9)
        d.polygon([(X0-9,Y0+70),(X0+9,Y0+70),(X0,Y0)],fill=c_)
    if i==6:
        for k in(-40,0,40): d.line([(X0-70,Y0+k),(X0-35,Y0+k-20),(X0,Y0+k),(X0+35,Y0+k-20),(X0+70,Y0+k)],fill=b_,width=9)
nn=fbm(1024,1024,60,900,3)
for i in range(5):       # little landscapes: made-up places
    r=random.Random(40+i); w_,h_=341,256; x0,y0=(i%3)*341,512+(i//3)*256; sky=np.linspace(0,1,h_)[:,None,None]; top,bot=[((.42,.44,.50),(.80,.76,.70)),((.20,.20,.34),(.80,.48,.36)),((.34,.44,.46),(.82,.80,.68)),((.12,.12,.22),(.50,.34,.50)),((.50,.42,.34),(.88,.78,.60))][i]
    im=np.ones((h_,w_,3))*(np.array(top)*(1-sky)+np.array(bot)*sky); xs=np.arange(w_)
    if i in(1,3): yy,xx=np.mgrid[0:h_,0:w_]; im[(xx-230)**2+(yy-80)**2<(34 if i==1 else 24)**2]=(.95,.86,.70)
    for L in range(4):
        n1=np.interp(xs,np.linspace(0,w_,9+L*5),[r.random() for _ in range(9+L*5)]); n2=np.interp(xs,np.linspace(0,w_,60),[r.random() for _ in range(60)]); hy=(70+L*44+ (1-n1)*(74-L*9)+n2*9); mk=np.arange(h_)[:,None]>hy[None]; tn=np.array(bot)*(.72-.18*L)*np.array([.8,.85,1]); im[mk]=tn
        if L==0: sn=mk&(np.arange(h_)[:,None]<hy[None]+16+14*n2[None]); im[sn]=(.9,.9,.92)
    im+= (nn[y0:y0+h_,x0:x0+w_,None]-.5)*.12; Bd.paste(Image.fromarray((np.clip(im,0,1)*255).astype('u1')),(x0,y0))
# more pinned-up prints on the right half, 3 x 3 cells of 341: planet, ship plan, two photos of places, notes, maps
def cell(k): return 1024+(k%3)*341,(k//3)*341
def grain(im,s=.10):
    a=np.asarray(im,np.float32)/255; g=np.random.default_rng(9).normal(size=a.shape[:2]).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.8); return Image.fromarray((np.clip(a+g[...,None]*s*.35,0,1)*255).astype('u1'))
nb=Image.open(T+'nebula.webp')
for k in range(9):
    im=Image.new('RGB',(341,341),(214,198,164)); q=ImageDraw.Draw(im); r=random.Random(70+k); ink=(58,48,44)
    if k==0: # ringed planet
        yy,xx=np.mgrid[0:341,0:341]; D_=np.hypot(xx-170,yy-170); L_=np.clip(((170-xx)*.6+(170-yy)*.6)/95+.45,0.04,1); bd=.7+.3*np.sin((yy-170+ (xx-170)*.25)*.16+np.sin(yy*.05)); A3=np.zeros((341,341,3))+np.array([.05,.045,.08]); m_=D_<95; A3[m_]=(np.array([.82,.55,.36])*(L_*bd)[...,None])[m_]; im=Image.fromarray((A3*255).astype('u1')); q=ImageDraw.Draw(im); [q.arc((170-z_,170-z_*.26,170+z_,170+z_*.26),-8,188,fill=(206,176,138),width=3) for z_ in(118,128,136,150)]; [q.point((r.randrange(341),r.randrange(341)),fill=(220,220,240)) for _ in range(90)]
    elif k==1: im=nb.crop((2100,700,2900,1500)).resize((341,341))
    elif k==2: im=nb.crop((500,700,1300,1500)).resize((341,341))
    elif k in(3,5): # drawn plans
        im.paste((38,62,92) if k==3 else (206,190,154),(0,0,341,341)); q=ImageDraw.Draw(im); ln=(176,206,226) if k==3 else ink
        for i in range(0,341,28): q.line((i,0,i,341),fill=(52,80,112) if k==3 else (190,174,140)); q.line((0,i,341,i),fill=(52,80,112) if k==3 else (190,174,140))
        P_=[(170,30),(190,90),(200,170),(262,250),(262,276),(200,262),(188,300),(152,300),(140,262),(78,276),(78,250),(140,170),(150,90)]; q.line(P_+[P_[0]],fill=ln,width=3); q.ellipse((158,80,182,118),outline=ln,width=2); q.line((170,30,170,310),fill=ln,width=1); q.rectangle((156,180,184,240),outline=ln,width=2)
        for i in range(6): y_=40+i*18; q.line((20,y_,20+r.randrange(30,80),y_),fill=ln,width=2); q.line((255,y_,255+r.randrange(20,66),y_),fill=ln,width=2)
    elif k==4: # handwritten page
        for i in range(15):
            y_=26+i*20; x_=24
            while x_<310: w_=r.randrange(10,38); q.line([(x_+j*4,y_+r.uniform(-4,4)) for j in range(w_//4+1)],fill=(70,60,66),width=2); x_+=w_+9
            if i in(6,7,8): q.rectangle((200,y_-10,320,y_+11),fill=(214,198,164))
        q.ellipse((214,136,306,196),outline=(150,60,40),width=3); q.line((214,166,306,166),fill=(150,60,40),width=2)
    elif k==6: # tall star chart, wide cell reused for the poster
        im.paste((26,30,48),(0,0,341,341)); q=ImageDraw.Draw(im); au=(206,172,110)
        for z_ in(150,120,92,60,28): q.ellipse((170-z_,170-z_,170+z_,170+z_),outline=au if z_ in(150,92) else (112,98,84),width=2)
        for i in range(12): a_=i*pi/6; q.line((170+28*math.cos(a_),170+28*math.sin(a_),170+150*math.cos(a_),170+150*math.sin(a_)),fill=(84,78,82),width=1)
        for c_ in range(9):
            a_=r.uniform(0,6.28); z_=r.uniform(40,130); p_=[(170+z_*math.cos(a_)+r.uniform(-22,22),170+z_*math.sin(a_)+r.uniform(-22,22)) for _ in range(r.randrange(3,6))]; q.line(p_,fill=(160,150,140),width=1); [q.ellipse((x_-3,y_-3,x_+3,y_+3),fill=(240,222,180)) for x_,y_ in p_]
        q.ellipse((158,158,182,182),fill=(226,150,70)); q.rectangle((8,8,332,332),outline=au,width=3)
    elif k==7: # travel poster: mountains and two moons
        yy=np.linspace(0,1,341)[:,None,None]; im=Image.fromarray(((np.array([.86,.52,.30])*(1-yy)+np.array([.94,.78,.52])*yy)*np.ones((341,341,3))*255).astype('u1')); q=ImageDraw.Draw(im); q.ellipse((200,40,280,120),fill=(248,226,180)); q.ellipse((118,66,148,96),fill=(210,120,80))
        for i,cl in enumerate(((168,84,58),(116,54,48),(58,36,44))): q.polygon([(0,341)]+[(x_,170+i*48+36*math.sin(x_*.021*(i+1)+i*2)+r.uniform(-9,9)) for x_ in range(0,360,18)]+[(341,341)],fill=cl)
        q.rectangle((0,296,341,341),fill=(238,220,184)); [q.rectangle((60+j*30,308,78+j*30,328),fill=(116,54,48)) for j in range(8)]
    else: im=nb.crop((2900,200,3600,900)).resize((341,341))
    Bd.paste(grain(im),cell(k))
Bd.save(T+'badges.webp',quality=88); print('ok')
