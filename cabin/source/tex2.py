# Skins for the galley and lab: the woven runner, the screens and the field notes. Run after tex.py.
import numpy as np, cv2, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
T='/home/claude/cabin/tex/'; rn=random.Random(4); rng=np.random.default_rng(4)
# ---------------------------------------------------------------- runner 0.8 x 2.4 m, one image cut in three squares
W,H=512,1536; S=2; im=Image.new('RGB',(W*S,H*S),(94,26,20)); d=ImageDraw.Draw(im)
RED,DK,CR,NV,OC,BR=(112,30,22),(58,16,16),(196,164,118),(36,32,44),(168,96,44),(128,56,34)
def stepped(cx,cy,w,h,c,n=6):   # a lozenge with stair-step edges, the way knots make them
    for i in range(n): a=(i+1)/n; d.rectangle(((cx-w*a)*S,(cy-h*(1-i/n))*S,(cx+w*a)*S,(cy+h*(1-i/n))*S),fill=c)
def box(m,c): d.rectangle((m*S,m*S,(W-m)*S,(H-m)*S),fill=c)
box(0,DK); box(10,NV); box(16,OC); box(20,RED); box(54,CR); box(58,NV); box(64,CR)
def ring(m0,m1,step,f):   # run a motif round a border
    c=(m0+m1)/2; nx=round((W-2*c)/step); ny=round((H-2*c)/step)
    for i in range(nx): x=c+(i+.5)*(W-2*c)/nx; f(x,c,i); f(x,H-c,i)
    for i in range(ny+1): y=c+i*(H-2*c)/ny; f(c,y,i); f(W-c,y,i)
def m1(x,y,i): stepped(x,y,12,13,(CR,OC)[i%2],4); stepped(x,y,7,8,(NV,DK)[i%2],3); stepped(x,y,3,3,CR,2)
ring(20,54,33,m1); ring(10,16,9,lambda x,y,i:d.rectangle(((x-2)*S,(y-2)*S,(x+2)*S,(y+2)*S),fill=CR))
box(64,CR); ring(64,104,44,lambda x,y,i:(stepped(x,y,17,15,RED,5),stepped(x,y,11,10,OC,4),stepped(x,y,6,6,NV,3),stepped(x,y,2,2,CR,1)))
box(104,NV); box(108,OC); box(112,RED)
d2=Image.new('RGB',im.size,RED); d0=d; d=ImageDraw.Draw(d2); gx=(W-224)/2
for r in range(-1,12):
    for c in range(-1,4):
        cx=W/2+(c-1)*96+(48 if r%2 else 0); cy=112+r*132*.5*2+66-(0 if r%2 else 0)
        cy=112+66+r*124; A,B_,C=((DK,OC,CR),(NV,BR,OC),(BR,NV,CR))[(r*2+c)%3]
        stepped(cx,cy,46,60,CR,10); stepped(cx,cy,43,56,A,10); stepped(cx,cy,31,40,B_,8); stepped(cx,cy,22,29,RED,6); stepped(cx,cy,13,17,C,5); stepped(cx,cy,6,8,DK,3)
        for s in(-1,1): stepped(cx+s*48,cy+62,9,11,OC,4); stepped(cx+s*48,cy+62,5,6,NV,3)
        for a,b in((-1,0),(1,0)): stepped(cx+a*24,cy-44,5,6,OC,3); stepped(cx+a*24,cy+44,5,6,OC,3)
im.paste(d2.crop((112*S,112*S,(W-112)*S,(H-112)*S)),(112*S,112*S))
a=np.asarray(im.resize((W,H),Image.BOX),np.float32)/255; Y,X=np.mgrid[0:H,0:W]
j=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),1.2)*1.6; a=cv2.remap(a,(X+j).astype(np.float32),(Y+np.roll(j,40,0)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
rows=(1+.10*np.repeat(cv2.GaussianBlur(rng.normal(size=(H,1)).astype(np.float32),(0,0),3)*3,W,1)); wear=cv2.resize(rng.random((24,8)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); fleck=rng.normal(size=(H,W)).astype(np.float32)
a=a*rows[...,None]*(1+.10*fleck)[...,None]; a=a*(1-.20*wear[...,None])+.20*wear[...,None]*np.array([.52,.40,.32]); a=np.clip(a,0,1)**.5/1.0*.0+np.clip(a,0,1)   # stored plain
knot=np.abs(np.sin(X*math.pi/2.6))*.5+np.abs(np.sin(Y*math.pi/3.1))*.6+.25*fleck; nx=-(np.roll(knot,-1,1)-np.roll(knot,1,1))*.55; ny=-(np.roll(knot,-1,0)-np.roll(knot,1,0))*.55; z=1/np.sqrt(nx*nx+ny*ny+1)
L=open(T+'layers.txt').read().split()[:20]
for k in range(3):
    s=slice(k*512,k*512+512); Image.fromarray((np.clip(a[s]*.5*(.72+.5*np.clip(knot[s],0,1))[...,None]*.95,0,1)*255).astype('u1')).save(f'{T}c_{20+k}.webp',quality=90); Image.fromarray((np.clip(np.stack([nx*z*.5+.5,ny*z*.5+.5,np.full_like(nx,.95)],-1)[s],0,1)*255).astype('u1')).save(f'{T}n_{20+k}.webp',quality=88); L.append(f'rug{k}')
open(T+'layers.txt','w').write(' '.join(L))
# ---------------------------------------------------------------- screens: 2048 square
N=2048; im=Image.new('RGB',(N,N),(0,0,0)); d=ImageDraw.Draw(im); C,M,D,A_=(120,226,255),(56,150,190),(22,66,88),(255,176,90); BG=(3,11,17)
def cm(P,k=10,closed=False):
    P=[np.array(p,float) for p in P]; P=[P[-1]]+P+[P[0],P[1]] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        for j in range(k): t=j/k; a,b,c,e=P[i-1:i+3]; o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)))
    return o if closed else o+[tuple(P[-2])]
def glyph(x,y,s,c,w=2):
    p=[(x+rn.random()*s*.7,y+rn.random()*s) for _ in range(rn.choice((2,3,3,4)))]; d.line(p,fill=c,width=w)
def words(x,y,n,s,c):
    for _ in range(n):
        if rn.random()<.16: x+=s*.8; continue
        glyph(x,y,s,c,max(1,int(s/8))); x+=s*.92
def panel(x0,y0,x1,y1,t=7): d.rectangle((x0,y0,x1,y1),outline=M,width=2); d.line((x0,y0,x0+40,y0),fill=C,width=5); words(x0+14,y0+12,t,16,C)
def xf(P,x,y,sx,sy): return [(x+a*sx,y+b*sy) for a,b in P]
def helix(x,y0,y1,r,t,w=4):
    n=int((y1-y0)/4); a=[(x+r*math.sin(i/n*t*2*math.pi),y0+i*(y1-y0)/n) for i in range(n+1)]; b=[(2*x-p,q) for p,q in a]
    for i in range(0,n,4): d.line((a[i],b[i]),fill=M,width=2)
    d.line(a,fill=C,width=w); d.line(b,fill=C,width=w)
# the big wall screen, 2048 x 901
d.rectangle((0,0,2047,900),fill=BG)
for i in range(0,2048,64): d.line((i,0,i,900),fill=(6,22,31))
for i in range(0,900,64): d.line((0,i,2047,i),fill=(6,22,31))
d.rectangle((8,8,2039,892),outline=M,width=3); d.line((20,64,2028,64),fill=D,width=2); words(30,26,14,24,C); words(900,28,12,18,M); words(1780,28,11,18,A_)
panel(24,84,1230,876,16); 
body=[(96,22),(90,13),(83,10),(80,4),(77,12),(70,19),(58,24),(40,27),(24,26),(16,31),(9,43),(5,58),(3,68),(6,68),(9,58),(13,45),(15,50),(13,60),(8,68),(10,80),(9,90),(18,92),(18,88),(15,82),(16,71),(25,60),(31,52),(42,50),(53,52),(57,58),(56,72),(55,88),(56,92),(65,92),(64,88),(61,84),(62,70),(66,56),(72,45),(78,33),(85,31),(94,29)]
B=xf(body,190,130,9.6,7.7); far=[(28,54),(33,62),(28,70),(31,82),(30,91),(38,92),(36,84),(35,72),(40,60),(38,52)]; fr2=[(60,52),(67,60),(70,74),(69,90),(77,91),(75,86),(74,72),(71,56),(70,48)]
g=Image.new('RGB',(N,N),(0,0,0)); gd=ImageDraw.Draw(g)
for q,f in((far,(6,28,40)),(fr2,(6,28,40))): p=cm(xf(q,190,130,9.6,7.7),10,True); gd.polygon(p,fill=f); d.polygon(p,fill=f,outline=M)
p=cm(B,10,True); d.polygon(p,fill=(9,40,56)); d.line(p+[p[0]],fill=C,width=5)
X=lambda q:xf(q,190,130,9.6,7.7)
sp=cm(X([(83,17),(76,24),(68,27),(58,29),(46,32),(34,32),(22,32),(14,38),(8,52),(5,64)]),10); d.line(sp,fill=C,width=6)
for i in range(2,len(sp)-2,3): a,b=np.array(sp[i-1]),np.array(sp[i+1]); t=(b-a)/np.linalg.norm(b-a); n_=np.array([-t[1],t[0]]); l=13 if i<62 else 6; d.line((*(np.array(sp[i])-n_*l*1.5),*(np.array(sp[i])+n_*l*.6)),fill=C,width=4)
for i in range(11): x=60-i*2.9; h=(17,20,21.5,22,22,21,19.5,18,15,12,8)[i]; d.line(cm(X([(x,30),(x-2.6,30+h*.45),(x-.6,30+h)]),8),fill=(150,236,255),width=4)
for bn in([(64,30),(59,44),(62,57),(58,73),(59,87),(63,90)],[(18,34),(24,48),(13,66),(12,80),(12,89),(17,90)],[(66,32),(67,46),(70,58),(72,74),(71,88)],[(20,36),(32,52),(30,68),(33,82),(33,90)]):
    q=X(bn); d.line(q,fill=(168,240,255),width=8)
    for a in q: d.ellipse((a[0]-9,a[1]-9,a[0]+9,a[1]+9),fill=(12,52,70),outline=C,width=3)
d.line(cm(X([(95,23),(88,15),(81,14),(79,20),(83,26),(94,26)]),8,True),fill=C,width=4); e=X([(86.5,18)])[0]; d.ellipse((e[0]-10,e[1]-10,e[0]+10,e[1]+10),outline=A_,width=4); d.line(X([(81,27),(86,29.5),(93,28.4)]),fill=C,width=4)
for i in range(7): z_=X([(87+i*1.2,26.4)])[0]; d.line((z_[0],z_[1],z_[0]+2,z_[1]+9),fill=C,width=3)
ht=X([(56,42)])[0]; d.ellipse((ht[0]-26,ht[1]-26,ht[0]+26,ht[1]+26),outline=A_,width=4); d.line((ht[0]+20,ht[1]+20,ht[0]+70,ht[1]+190,ht[0]+210,ht[1]+190),fill=A_,width=2); words(ht[0]+84,ht[1]+160,8,18,A_)
for y in range(150,520,30): words(46,y,rn.randint(4,8),15,rn.choice((M,M,C)))
for y in range(700,860,28): words(600,y,rn.randint(8,18),14,M)
# brain
panel(1250,84,1640,480,8); bx,by=1445,270; br=cm([(bx-140,by+10),(bx-125,by-62),(bx-60,by-108),(bx+20,by-112),(bx+96,by-82),(bx+140,by-20),(bx+128,by+42),(bx+70,by+62),(bx+40,by+92),(bx-6,by+84),(bx-40,by+56),(bx-104,by+58)],10,True); d.polygon(br,fill=(9,40,56)); d.line(br+[br[0]],fill=C,width=5)
import colorsys
for i in range(15):
    a=rn.uniform(0,6.28); r=rn.uniform(.10,.78); x,y=bx+150*r*math.cos(a)*.9,by-18+92*r*math.sin(a)*.9; P=[(x,y)]; an=rn.uniform(0,6.28)
    for k in range(6): an+=rn.choice((-1,1))*rn.uniform(.6,1.5); x+=20*math.cos(an); y+=16*math.sin(an); P.append((x,y))
    P=[q for q in P if ((q[0]-bx)/132)**2+((q[1]-by+18)/86)**2<1]
    if len(P)>2: d.line(cm(P,8),fill=C,width=4)
d.line(cm([(bx+36,by+84),(bx+48,by+120),(bx+44,by+150)],8),fill=C,width=10); [words(1270,y,rn.randint(5,9),14,M) for y in(425,448)]
# panels of readings
panel(1660,84,2024,876,8); helix(1842,150,500,64,2.2,6); [words(1680,y,rn.randint(8,18),14,rn.choice((M,M,C))) for y in range(530,690,26)]
for i in range(9): h_=rn.uniform(20,120); d.rectangle((1690+i*36,850-h_,1712+i*36,850),fill=A_ if i==5 else M)
panel(1250,500,1640,876,8); ox,oy=1290,820
for s,c in((1,C),(2,A_),(3,M)): r=np.random.default_rng(s); w=np.convolve(r.normal(size=400),np.ones(18)/18,'same'); d.line([(ox+i*.82,oy-60-70*s+w[i]*90) for i in range(390)],fill=c,width=4)
d.line((ox,560,ox,oy,1620,oy),fill=C,width=3)
# galley monitor 620x540 at 0,920 : the ship from above
def frame(x,y,w,h): d.rectangle((x,y,x+w-1,y+h-1),fill=BG); d.rectangle((x+6,y+6,x+w-7,y+h-7),outline=M,width=3); [d.line((x+i,y+8,x+i,y+h-8),fill=(6,22,31)) for i in range(40,w,40)]; [d.line((x+8,y+i,x+w-8,y+i),fill=(6,22,31)) for i in range(40,h,40)]
frame(0,920,620,540); words(24,942,9,20,C); words(450,942,6,20,A_); cx,cy=310,1190
hull=cm([(cx-235,cy),(cx-150,cy-36),(cx-70,cy-52),(cx-50,cy-92),(cx+50,cy-92),(cx+70,cy-52),(cx+150,cy-36),(cx+235,cy),(cx+150,cy+36),(cx+70,cy+46),(cx,cy+60),(cx-70,cy+46),(cx-150,cy+36)],10,True); d.polygon(hull,fill=(9,40,56)); d.line(hull+[hull[0]],fill=C,width=6)
for r_ in(60,40): d.ellipse((cx-r_*1.6,cy-r_*.72,cx+r_*1.6,cy+r_*.72),outline=C,width=4)
for k in range(-4,5): d.line((cx+k*42,cy-16,cx+k*42,cy+16),fill=M,width=4)
d.line((cx-250,cy,cx+250,cy),fill=M,width=2); d.ellipse((cx-9,cy-9,cx+9,cy+9),fill=A_)
for y in range(1310,1430,28): words(30,y,rn.randint(5,9),15,M); words(420,y,rn.randint(5,9),15,M)
for y in range(1010,1110,26): words(30,y,rn.randint(3,5),15,M)
# tablets: 600x400 at 640,920 and 1260,920
frame(640,920,600,410); d.ellipse((740,980,1000,1240),outline=C,width=5)
for k in range(5): d.ellipse((740+k*26,980,1000-k*26,1240),outline=M,width=3); d.line((742+k*2,1110+k*24-48,998,1110+k*24-48),fill=M,width=2)
d.arc((720,960,1020,1260),200,330,fill=A_,width=6); [words(1030,y,rn.randint(5,8),16,rn.choice((C,M,A_))) for y in range(970,1290,32)]; words(664,1284,14,18,M)
frame(1260,920,600,410)
for s,c in((1,C),(2,A_)): r=np.random.default_rng(s+9); w=np.convolve(r.normal(size=580),np.ones(14)/14,'same'); d.line([(1280+i,1000+110*s+w[i]*120) for i in range(0,560)],fill=c,width=5)
words(1290,944,12,20,C); [d.rectangle((1290+i*34,1300-rn.uniform(8,60),1312+i*34,1300),fill=M) for i in range(16)]
# ---- the engine room: the E-37 in outline, two scopes, two slates
frame(0,1470,640,366); words(22,1488,7,18,C); words(440,1488,8,18,A_)
def eg(x,r): return [(x,1665-r),(x+9*r/70,1665-r*.7),(x+14*r/70,1665),(x+9*r/70,1665+r*.7),(x,1665+r),(x-9*r/70,1665+r*.7),(x-14*r/70,1665),(x-9*r/70,1665-r*.7)]
RS=[(112,42),(140,62),(160,66),(205,74),(262,74),(274,84),(306,84),(316,66),(330,48),(392,48),(404,66),(420,74),(440,82),(540,82),(556,70),(566,40)]
up=[(x,1665-r) for x,r in RS]; dn_=[(x,1665+r) for x,r in RS][::-1]; d.polygon(up+dn_,fill=(7,34,46)); d.line(up,fill=C,width=4); d.line(dn_,fill=C,width=4)
for x,r in RS: d.line(cm(eg(x,r),6,True),fill=C if r in(84,82) else M,width=3 if r in(84,82) else 2)
for k in(-.66,-.33,0,.33,.66):
    for (a,ra_),(b,rb_) in zip(RS[:-1],RS[1:]): d.line((a,1665+k*ra_,b,1665+k*rb_),fill=M,width=2)
for s_ in(-1,1): d.rectangle((300,1665+s_*92-8,420,1665+s_*92+8),outline=C,width=3)
d.ellipse((338,1642,384,1688),outline=A_,width=4); d.line((361,1642,361,1560,470,1560),fill=A_,width=2); words(478,1552,7,15,A_)
for y in range(1530,1600,22): words(26,y,rn.randint(3,5),13,M)
for y in range(1770,1822,22): words(26,y,rn.randint(5,9),13,rn.choice((M,C)))
for i in range(8): h_=rn.uniform(10,46); d.rectangle((440+i*22,1822-h_,454+i*22,1822),fill=A_ if i==3 else M)
for j,(x,y) in enumerate(((660,1470),(660,1700))): frame(x,y,330,220); words(x+16,y+14,6,13,(C,A_)[j]); [words(x+16+i*64,y+196,2,11,M) for i in range(4)]
for j,x in enumerate((0,310)):
    frame(x,1846,300,196); words(x+18,1862,6,15,(C,A_)[j]); [words(x+18,y,rn.randint(4,9),13,rn.choice((M,M,C))) for y in range(1892,2000,24)]; d.ellipse((x+190,1900,x+270,1980),outline=C,width=4); d.arc((x+180,1890,x+280,1990),20,200+60*j,fill=A_,width=5)
gl=np.asarray(im,np.float32); bl=cv2.GaussianBlur(gl,(0,0),5)*.55+cv2.GaussianBlur(gl,(0,0),16)*.35; im=Image.fromarray(np.clip(gl+bl,0,255).astype('u1')); d=ImageDraw.Draw(im)
# the field notes: an open spread, 1000x700 at 1000,1340
pg=np.ones((700,1000,3),np.float32)*np.array([.84,.74,.56]); nz=cv2.resize(rng.random((24,34)).astype(np.float32),(1000,700),interpolation=cv2.INTER_CUBIC); pg*=(.88+.20*nz)[...,None]; pg*=(1-.35*np.exp(-((np.arange(1000)-500)/36.)**2))[None,:,None]; pi_=Image.fromarray((np.clip(pg,0,1)*255).astype('u1')); d=ImageDraw.Draw(pi_); ink=(58,40,30)
def scrawl(x,y,w):
    P=[];q=x
    while q<x+w: P.append((q,y+rn.uniform(-6,6))); q+=rn.uniform(4,9)
    d.line(P,fill=ink,width=2)
for y in range(70,300,26): scrawl(50,y,rn.uniform(240,390))
def sk(P,w=3,c=False): d.line(cm(P,10,c),fill=ink,width=w)
for k in range(7): a=-1.2+k*.4; sk([(250,620),(250+70*math.sin(a),560-60*math.cos(a)),(250+150*math.sin(a),520-120*math.cos(a)+40*abs(a))]); sk([(250,620),(250+40*math.sin(a),540-70*math.cos(a)),(250+150*math.sin(a),520-120*math.cos(a)+40*abs(a))],2)
sk([(640,210),(660,130),(750,90),(840,130),(862,210),(820,200),(780,214),(750,200),(710,214),(680,200)],3,True)
for k in range(7): x=672+k*27; sk([(x,212),(x-12,280),(x+12,350),(x-6,420+rn.uniform(-20,40))],2)
d.ellipse((600,70,900,450),outline=(150,60,40),width=3)
for y in range(490,660,26): scrawl(560,y,rn.uniform(220,390))
im.paste(pi_,(1000,1340)); im.save(T+'screens2.webp',quality=88); im.resize((1024,1024)).save('/home/claude/t/s2.png'); Image.open(T+'c_20.webp').save('/home/claude/t/rug0.png')
