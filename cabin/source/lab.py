# The laboratory behind the galley. Same drawing frame as galley.py: x right, y up, -z ahead, cabin door at z=0.
src_=open('/home/claude/cabin/src/galley.py').read(); src_=src_[:src_.index('# ================================================================ shell')].replace("vr-parts-g/","vr-parts-l/"); exec(src_)
g_=open('/home/claude/cabin/src/galley.py').read(); exec('\n'.join(l for l in g_.split('\n') if l.startswith(('def slab','def strip','Y_=','def jar(','    body=lathe([(0,0),(r*.94','def mug('))))
from skimage.measure import marching_cubes
XA,XB,Z0,Z1,H=-2.70,2.80,-3.82,-8.30,2.50; DARK='#45413f'; MID='#58524e'; IR='#6c6560'; STL='#8f8a86'; CY_='#7fe0ff'; MG='#ff4fd8'
DC=(.03,.03,.24,.24); D0=rr(-.43,.015,.43,1.98,0,4,DC)[0]
B_=lambda T:F_(T,Z1); A_L=lambda T:L_(T,XA); A_R=lambda T:R_(T,XB); A_N=lambda T:N_(T,Z0)
# ================================================================ shell
room('l_floor',slab(XA-.1,-.1,Z1-.1,XB+.1,-.014,Z0),'floor','#2e2b2b')
GRT=[(-1.05,-4.40,1.05,-4.16),(1.32,-6.35,1.72,-4.75),(-2.5,-4.95,-1.5,-4.66),(1.0,-7.3,2.0,-7.1)]
fp=[]; xs=[XA,-1.55,-.35,.95,2.0,XB]; zs=[Z0,-4.62,-5.55,-6.5,-7.45,Z1]
for i in range(5):
    for j in range(5): fp.append(prism(cut(xs[i]+.005,-zs[j]+.005,xs[i+1]-.005,-zs[j+1]-.005,.03),-.014,0,.005,'y'))
room('l_floor_plates',J(*fp),'floor','#4c4745')
gb=[];gf=[]
for x0,z0,x1,z1 in GRT:
    gf.append(Y_(loft([(rr(x0,-z1,x1,-z0,0,2,(.03,)*4)[0],.0),(rr(x0+.004,-z1+.004,x1-.004,-z0-.004,0,2,(.03,)*4)[0],.008),(rr(x0+.035,-z1+.035,x1-.035,-z0-.035,0,2,(.012,)*4)[0],.008),(rr(x0+.037,-z1+.037,x1-.037,-z0-.037,0,2,(.012,)*4)[0],.001)])))
    long=(x1-x0)>(z1-z0); a,b=(x0,x1) if long else (z0,z1)
    for q in np.arange(a+.05,b-.04,.026): gb.append(box(q-.006,.001,z0+.036,q+.006,.0065,z1-.036,.001) if long else box(x0+.036,.001,q-.006,x1-.036,.0065,q+.006,.001))
    gb.append(box((x0+x1)/2-.006,.001,z0+.04,(x0+x1)/2+.006,.0068,z1-.04,.001) if not long else box(x0+.04,.001,(z0+z1)/2-.006,x1-.04,.0068,(z0+z1)/2+.006,.001))
room('l_grates',J(*gf,*gb),'metal','#4a4544'); room('l_grate_pits',J(*[box(x0+.037,-.002,z0+.037,x1-.037,.0012,z1-.037,0.0001) for x0,z0,x1,z1 in GRT]),'black','#0c0b0c')
hz=[]   # worn hazard lines round the walkway
def hazard(x0,z0,x1,z1):
    d=v3(x1-x0,0,z1-z0); L=np.linalg.norm(d); d/=L; n=v3(-d[2],0,d[0])*.018; k=int(L/.07)
    for i in range(k):
        if R.random()<.10: continue
        a=v3(x0,.0014,z0)+d*(i*L/k); e=a+d*(L/k*.55); s=d*.02; q=[a-n,e-n,e+n+s,a+n+s]; hz.append([q[0],q[1],q[2]]);hz.append([q[0],q[2],q[3]])
hazard(1.27,-4.66,1.27,-7.0);hazard(1.77,-4.66,1.77,-6.2);hazard(1.27,-4.68,2.7,-4.68);hazard(-2.6,-4.60,-1.3,-4.60);hazard(1.0,-7.36,2.7,-7.36)
T_=np.array(hz); fl_=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])[:,1]<0; T_[fl_]=T_[fl_][:,::-1]; room('l_hazard',T_,'rust','#b8802a')
room('l_ceiling',slab(XA-.1,H,Z1-.1,XB+.1,H+.1,Z0),'wall','#34302f'); CE=lambda T,y=H:on(T,(0,y,0),(-1,0,0),(0,0,-1),(0,-1,0))
cp,cb=grid(-XB,-Z0,-XA,-Z1,7,6,71,jit=.12); room('l_ceiling_panels',CE(cp),'rust','#47413e')
room('l_beams',J(*[box(XA,H-.12,z-.07,XB,H,z+.07,.018) for z in(-4.05,-5.02,-6.05,-7.08,-8.2)],*[box(x-.06,H-.09,Z1,x+.06,H,Z0,.014) for x in(-1.72,1.35)]),'rust','#4b4541')
room('l_walls',J(slab(XA-.1,0,Z1-.1,XB+.1,H,Z1),slab(XA-.1,0,Z1,XA,H,Z0),slab(XB,0,Z1,XB+.1,H,Z0)),'wall','#37332f')
NW=square(-XB,-.01,-XA,H,-.43,.015,.43,1.98,0,4,DC); room('l_near',A_N(loft([(NW,0),(grow(D0,.17),0)])),'rust','#4f4945')
room('l_near_frame',A_N(loft([(grow(D0,.17),0),(grow(D0,.158),.05),(grow(D0,.10),.065),(grow(D0,.085),.095),(grow(D0,.025),.095),(grow(D0,.010),.08),(D0,.0),(D0,-.10)])),'rust','#6b625c')
AR=[(.66,0),(.62,.34),(.78,.92),(.78,1.55),(.62,2.05),(.36,2.24),(0,2.26)]
def arch(s,a,b,c,g=0): P=[(x+(g if i<6 else 0),y+(g*.6 if i>=4 else 0)) for i,(x,y) in enumerate(AR)]; q=P+[(0,H-.002),(1.28,H-.002),(1.20,1.9),(1.28,0)]; return prism([(s*x,y) for x,y in q],a,b,c,'z',c)
room('l_arch',J(arch(1,-4.30,-4.02,.022),arch(-1,-4.30,-4.02,.022),arch(1,-4.35,-3.97,.012,.06),arch(-1,-4.35,-3.97,.012,.06)),'rust','#665d57')
room('l_arch_lights',J(*[strip(s,.845,1.00,.845,1.46,.036,z0,z1) for s in(-1,1) for z0,z1 in((-3.98,-3.955),(-4.365,-4.34))],*[strip(s,.72,.20,.775,.50,.05,z0,z1) for s in(-1,1) for z0,z1 in((-3.98,-3.96),(-4.36,-4.34))]),'light_blue','#9fdcff')
room('l_arch_bolts',J(*[rotY(bolts([(s*x,y)],.012,.007),a)+v3(0,0,z) for s in(-1,1) for x,y in((.95,.12),(.98,.75),(1.02,1.7),(.9,2.1)) for a,z in((0,-3.97),(pi,-4.35))]),'metal','#8d8278')
bo=[]
for nm,fn,a,b,sd,sk in(('l_plates_back',B_,XA,XB,81,lambda q:q[2]>-1.2 and q[3]>.95 and q[1]<2.05 and q[0]<1.0 or q[1]<.85 and q[0]>-1.3 or (q[2]>1.1 and q[1]<2.0 and q[3]>.95)),('l_plates_left',A_L,-Z0,-Z1,82,None),('l_plates_right',A_R,Z1,Z0,83,None),('l_plates_near',A_N,-XB,XA*-1,84,lambda q:q[2]>-.62 and q[0]<.62)):
    p_,b_=grid(a+.02,.03,b-.02,H-.10,6,3,sd,skip=sk,jit=.18); room(nm,fn(p_),'rust',R.choice(('#4f4945','#54493f','#4b4745'))); bo.append(fn(b_))
# pillars, one with a tall amber light
def pillar(x,z,w,d): return J(box(x-w/2,0,z-d/2,x+w/2,H,z+d/2,.03),box(x-w/2-.02,.0,z-d/2-.0,x+w/2+.02,.10,z+d/2+.02,.01),box(x-w/2-.025,1.95,z-d/2,x+w/2+.025,2.10,z+d/2+.03,.015),box(x-w/2+.05,1.10,z+d/2-.01,x+w/2-.05,1.9,z+d/2+.018,.008))
room('l_pillars',J(pillar(-1.52,-8.18,.34,.26),pillar(1.02,-8.24,.16,.16),pillar(2.66,-8.16,.30,.30),pillar(-2.60,-4.05,.30,.3),pillar(2.68,-4.05,.26,.3)),'rust','#5d554f')
room('l_pillar_light',J(box(-1.545,1.30,-8.03,-1.495,1.78,-8.015,.005)),'light_amber',AMB); room('l_bolts',J(CE(cb),*bo),'metal','#77706b')
# ================================================================ overhead
LB=[];LG=[]
for x0,x1,z0,z1 in((-1.72,-.85,-5.45,-4.55),(-.05,1.15,-5.05,-4.70),(-.05,1.05,-7.45,-7.17),(1.62,1.82,-6.4,-5.3)):
    LB+=[box(x0-.06,H-.20,z0-.06,x1+.06,H-.06,z1+.06,.025),box(x0-.03,H-.225,z0-.03,x1+.03,H-.19,z1+.03,.010)]; w=min(.30,(z1-z0)); zc=(z0+z1)/2
    LG.append(box(x0,H-.240,zc-w/2,x1,H-.222,zc+w/2,.006) if x1-x0>.3 else box(x0+.03,H-.24,z0,x1-.03,H-.222,z1,.006))
room('l_lamps_box',J(*LB),'rust','#54504f'); room('l_lamps',J(*LG),'light_blue','#cfeaff')
pp=[];pq=[]; r=random.Random(3)
for y,z,rad,c in((2.20,-7.80,.045,1),(2.28,-7.95,.030,0),(2.33,-6.55,.035,1),(2.31,-6.68,.022,0),(2.34,-5.60,.03,0)): (pp if c else pq).append(tube([(XA+.03,y-.12,z),(XA+.18,y-.02,z),(-1.6,y,z),(0,y-.01,z),(1.6,y,z),(XB-.2,y-.02,z),(XB-.03,y-.16,z)],rad,10,5))
for x,y,rad,c in((-2.35,2.34,.045,1),(-2.20,2.38,.026,0),(2.45,2.33,.05,1),(2.28,2.38,.028,0),(2.60,2.22,.035,0)): (pp if c else pq).append(tube([(x,y,-4.1),(x,y-.01,-5.6),(x+.01,y,-7.0),(x,y-.03,-8.15),(x,y-.30,-8.27)],rad,10,4))
for x in(-2.35,2.45):
    for z in(-4.6,-5.9,-7.3): pp.append(lathe([(.045,-.03),(.062,-.027),(.062,.027),(.045,.03)],(x,2.335,z),14,'z'))
pq+=[tube([(XB-.05,.0,-5.2),(XB-.05,1.2,-5.2),(XB-.05,2.0,-5.2),(XB-.10,2.20,-5.2),(XB-.3,2.30,-5.2)],.032,10,4),tube([(XB-.05,.0,-5.35),(XB-.05,1.2,-5.35),(XB-.05,2.35,-5.35)],.020,8,2),tube([(XB-.05,.4,-4.5),(XB-.05,.4,-5.9),(XB-.06,.42,-6.3),(2.60,.45,-6.55)],.022,8,4)]
room('l_pipes',J(*pp),'copper','#70503c',crease=.5); room('l_pipes2',J(*pq),'metal','#5d5552',crease=.5)
room('l_cables',J(*[tube([(x0,2.36,z),((x0+x1)/2,2.22-dy,z-.2),(x1,2.38,z-.4)],.007,6,6) for x0,x1,z,dy in((-.9,-.2,-5.3,.02),(.2,.9,-5.6,0),(1.3,2.0,-4.6,.05),(-2.2,-1.5,-6.2,.02),(-.6,.5,-7.3,.0),(1.9,2.4,-6.2,.04))]),'black','#161518')
# right wall fittings
room('l_boxes',J(A_R(pz(cut(-5.05,1.15,-4.62,1.75,.03),0,.10,.012)),A_R(pz(cut(-5.00,.35,-4.55,.80,.03),0,.08,.012)),A_R(pz(cut(-7.75,1.2,-7.45,1.6,.03),0,.08,.012)),A_L(pz(cut(7.98,1.20,8.20,1.55,.02),0,.06,.01))),'rust','#625a54')
led=[];
for i in range(7): led.append(A_R(box(-4.98+.05*i,1.62,.10,-4.955+.05*i,1.645,.105,.001)))
room('l_leds',J(*led),'light_amber','#ffb060')
# ================================================================ counters
CT=.92
def front(fn,x0,x1,y0,y1,d=.024): return fn(J(pz(cut(x0+.005,y0+.005,x1-.005,y1-.005,.016),0,d,.007),pz(cut(x0+.04,y0+.04,x1-.04,y1-.04,.012),d,d+.005,.003)))
def fbar(fn,x,y,w,d=.029): return fn(box(x-w/2-.018,y-.018,d,x+w/2+.018,y+.018,d+.012,.004)),fn(box(x-w/2,y-.009,d+.010,x+w/2,y+.009,d+.018,.003))
FR=[];MO=[];BARS=[]
def fb(fn,x,y,w,d=.029): a,b=fbar(fn,x,y,w,d); MO.append(a); BARS.append(b)
# back run
BZ=Z1+.58; BF=lambda T:F_(T,BZ-.05); room('l_back_top',J(box(-1.33,CT-.05,Z1,XB-.0,CT,BZ,.010)),'metal','#6e6866'); room('l_back_body',J(box(-1.30,.08,Z1,XB,CT-.05,BZ-.05,.004),box(-1.28,0,Z1,XB,.08,BZ-.11,.002)),'rust','#38332f')
for x0,x1,k in((-1.28,-.70,0),(-.69,-.12,0),(-.11,.45,0),(.46,1.02,0),(1.03,1.60,1),(1.61,2.05,2),(2.06,2.78,0)):
    if k==2:
        for y0,y1 in((.10,.35),(.36,.60),(.61,.85)): FR.append(front(BF,x0,x1,y0,y1)); fb(BF,(x0+x1)/2,(y0+y1)/2+.04,.18)
    else: FR.append(front(BF,x0,x1,.10,.85)); MO.append(BF(box(x1-.07,.62,.028,x1-.05,.74,.045,.004))); 
    if k==1 or x0==-.69: fb(BF,(x0+x1)/2,.14,.26)
# left run, open bays below the plant tank
LX=XA+.74; LF=lambda T:L_(T,LX-.04); room('l_left_top',J(box(XA,CT-.05,Z1,LX,CT,-4.38,.010)),'metal','#6e6866')
room('l_left_body',J(box(XA,.08,-5.02,LX-.05,CT-.05,-4.96,.004),box(XA,.08,-6.12,LX-.04,CT-.05,-5.36,.006),box(XA,.08,BZ,LX-.04,CT-.05,-6.62,.006),box(XA,0,BZ,LX-.12,.08,-4.45,.003),box(XA,.08,-4.44,LX-.05,CT-.05,-4.39,.004),box(XA,.06,-4.96,LX-.06,.085,-4.44,.004),box(XA,.06,-5.36,LX-.06,.085,-5.02,.003),box(XA,.06,-6.62,LX-.06,.085,-6.12,.003)),'rust','#3f3935')
FR.append(front(LF,5.38,6.10,.10,.85)); fb(LF,5.72,.145,.30); fb(LF,5.55,.80,.20); FR.append(front(LF,6.64,7.14,.10,.85)); FR.append(front(LF,7.15,7.68,.10,.85)); fb(LF,7.4,.145,.24); MO.append(LF(tube([(5.55,.70,.03),(5.55,.70,.055),(5.85,.70,.055),(5.85,.70,.03)],.010,6,3)))
# ================================================================ the island
IX0,IX1,IZ0,IZ1=-1.28,1.06,-6.78,-5.38; it_=cut(IX0,-IZ1,IX1,-IZ0,.11); room('l_island_top',prism(it_,CT-.085,CT,.013,'y',.010),'metal','#77706d')
room('l_island_trim',J(prism(inset(it_,.02),CT-.115,CT-.085,0,'y'),*[box(x-.003,CT-.086,IZ1-.002,x+.003,CT+.0006,IZ1+.001,.0005) for x in(-.62,.18)]),'rust','#4d4642')
IF=lambda T:F_(T,IZ1-.085); IR_=lambda T:on(T,(IX1-.10,0,0),(0,0,-1),(0,1,0),(1,0,0)); IL_=lambda T:on(T,(IX0+.10,0,0),(0,0,1),(0,1,0),(-1,0,0)); IBk=lambda T:on(T,(0,0,IZ0+.085),(-1,0,0),(0,1,0),(0,0,-1))
room('l_island_body',J(box(IX0+.11,.07,-6.68,-.56,CT-.115,IZ1-.095,.008),box(.02,.07,-5.98,.74,CT-.115,IZ1-.095,.008),box(.02,.07,-6.68,IX1-.11,CT-.115,-6.36,.008),box(-.56,.07,-6.68,.02,CT-.115,-6.62,.004),box(IX0+.15,0,-6.63,-.60,.07,IZ1-.15,.003),box(.06,0,-6.63,IX1-.15,.07,IZ1-.15,.003),box(.02,.06,-6.38,IX1-.11,.09,-5.9,.004),box(.02,.07,-6.38,.06,CT-.115,-5.9,.004),box(.74,.07,-5.56,.93,CT-.115,IZ1-.095,.03),box(.74,.07,-5.62,.80,CT-.115,-5.56,.004)),'rust','#4a433f')
room('l_island_posts',J(box(.755,.0,-5.55,.96,.16,IZ1-.065,.03),box(.755,.66,-5.55,.96,.80,IZ1-.065,.03),box(IX0+.085,.0,-5.62,IX0+.20,.15,IZ1-.065,.02),box(-.66,.0,-5.62,-.545,.15,IZ1-.065,.02),box(IX1-.13,.05,-6.38,IX1-.085,.80,-6.34,.01)),'rust','#655c56')
FR.append(IF(J(pz(cut(-1.14,.10,-.59,.78,.03),0,.022,.008),pz(cut(-1.10,.14,-.63,.74,.03),.022,.030,.005)))); fb(IF,.38,.745,.28,.006)
for y0,y1 in((.10,.315),(.325,.53),(.54,.705)): FR.append(front(IF,.05,.72,y0,y1)); fb(IF,.38,(y0+y1)/2+.045,.24)
FR.append(front(IR_,6.38,6.66,.10,.78)); fb(IR_,6.52,.60,.13); FR.append(front(IL_,-6.66,-6.08,.10,.78)); FR.append(front(IL_,-6.06,-5.50,.10,.78)); fb(IL_,-6.37,.70,.22); FR.append(front(IBk,-.92,-.06,.10,.78)); FR.append(front(IBk,.60,1.14,.10,.78)); fb(IBk,-.5,.70,.3)
room('l_fronts',J(*FR),'rust','#5d5652'); room('l_mounts',J(*MO),'black','#211f20'); room('l_bars',J(*BARS),'light_amber',AMB)
room('l_bay_light',J(box(IX1-.17,CT-.128,-6.34,IX1-.145,CT-.114,-5.66,.003)),'light_violet','#d9a0ff')
# ================================================================ the plant tank: steel frame, pink grow lights, glass
TX0,TX1,TY0,TY1,TZ0,TZ1=XA+.05,LX-.07,CT,1.66,-6.12,-4.52
post=lambda x,z:box(x-.018,TY0,z-.018,x+.018,TY1,z+.018,.004)
room('l_tank_frame',J(*[post(x,z) for x in(TX0+.018,TX1-.018) for z in(TZ0+.018,TZ1-.018)],box(TX0-.01,TY0,TZ0-.01,TX1+.012,TY0+.075,TZ1+.012,.010),box(TX0-.02,TY1-.01,TZ0-.02,TX1+.03,TY1+.05,TZ1+.03,.016),box(TX0-.0,TY1+.05,TZ0+.03,TX1-.03,TY1+.085,TZ1-.03,.014)),'rust','#55504f')
room('l_tank_light',J(*[box(x-.02,TY1-.026,TZ0+.06,x+.02,TY1-.009,TZ1-.06,.004) for x in(TX0+.15,TX0+.40)]),'light_pink','#ff8ae6')
room('l_tank_glass',J(box(TX1-.014,TY0+.07,TZ0+.03,TX1-.008,TY1-.01,TZ1-.03,.001),box(TX0+.03,TY0+.07,TZ1-.014,TX1-.03,TY1-.01,TZ1-.008,.001),box(TX0+.03,TY0+.07,TZ0+.008,TX1-.03,TY1-.01,TZ0+.014,.001)),'glass','#ffc8f0')
n1=nz(3,9,11);n2=nz(6,21,17); gx=np.linspace(TX0+.02,TX1-.02,12); gz=np.linspace(TZ1-.02,TZ0+.02,30); hh=lambda x,z:TY0+.085+.022*n1(x*1.3,z*.9)+.012*n2(x,z); q=[]
for i in range(11):
    for j in range(29):
        a,b,c,d=[v3(x,hh(x,z),z) for x,z in((gx[i],gz[j]),(gx[i+1],gz[j]),(gx[i+1],gz[j+1]),(gx[i],gz[j+1]))]; q+=[[a,b,c],[a,c,d]]
q=np.array(q); up=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,1]<0; q[up]=q[up][:,::-1]; room('l_soil',q,'moss','#8a4a72',crease=.2)
LV=[];LU=[]
def leaf(base,yaw,L,W,lift,curl,seg=6):   # a broad arching blade, with the leaf picture running along it
    P=[];d=v3(cos(yaw),0,sin(yaw)); s=v3(-sin(yaw),0,cos(yaw)); a=lift; p=np.array(base,float)
    for i in range(seg+1):
        t=i/seg; w=W*sin(pi*min(1,.10+t*.90))**.75*(1 if i<seg else 0.02); fold=.25*w; P.append((p-s*w+v3(0,fold,0),p.copy(),p+s*w+v3(0,fold,0),t)); p=p+(d*cos(a)+v3(0,sin(a),0))*L/seg; a-=curl/seg
    for (a0,b0,c0,t0),(a1,b1,c1,t1) in zip(P[:-1],P[1:]):
        for A,B2,C,D,u0,u1 in((a0,b0,b1,a1,0,.5),(b0,c0,c1,b1,.5,1)): LV.extend([[A,B2,C],[A,C,D]]); LU.extend([[(u0,1-t0),(u1,1-t0),(u1,1-t1)],[(u0,1-t0),(u1,1-t1),(u0,1-t1)]])
rl=random.Random(8)
for x,z,s,n in((TX0+.34,-4.92,1.0,13),(TX0+.36,-5.52,1.12,14),(TX0+.20,-5.22,.75,10),(TX0+.22,-5.90,.8,10),(TX0+.45,-5.20,.42,8),(TX0+.46,-5.80,.45,8),(TX0+.44,-4.68,.45,8),(TX0+.16,-4.66,.6,8)):
    for k in range(n): u=k/n; leaf((x+rl.uniform(-.015,.015),hh(x,z)-.005,z+rl.uniform(-.015,.015)),k*2.4+rl.uniform(-.2,.2),s*(.27+.24*(1-abs(u-.5))+rl.uniform(-.03,.05)),s*.056*(1+rl.uniform(-.2,.3)),.55+.85*u+rl.uniform(-.1,.1),1.0+.5*rl.random())
for k in range(150): x,z=rl.uniform(TX0+.05,TX1-.05),rl.uniform(TZ0+.06,TZ1-.06); leaf((x,hh(x,z)-.004,z),rl.uniform(0,6.28),rl.uniform(.04,.10),rl.uniform(.006,.014),rl.uniform(.5,1.4),rl.uniform(.3,1.2),3)
grp('tank_plants',{'tank_plants':(np.array(LV),'leaf_red','#e24aa8',np.array(LU))},'hang',at=((TX0+TX1)/2,TY0,(TZ0+TZ1)/2))
# ================================================================ left shelves, skull shelf
room('l_shelves',J(*[box(XA,y-.022,-7.86,XA+.42,y,-6.28,.006) for y in(1.24,1.60)],*[box(XA+.405,y-.030,-7.86,XA+.425,y+.012,-6.28,.004) for y in(1.24,1.60)],*[box(XA,.92,z-.012,XA+.05,1.9,z+.012,.004) for z in(-7.8,-7.07,-6.34)]),'metal','#5b5655')
room('l_shelf_light',box(XA+.30,1.566,-7.75,XA+.335,1.579,-6.40,.003),'light_blue','#9fe4ff')
# ================================================================ back wall screen and its frame
SCX,SCY,SW,SH_=-.16,1.50,1.00,.44; s_=lambda d:rr(SCX-SW+d,SCY-SH_+d,SCX+SW-d,SCY+SH_-d,0,3,(.035,.035,.035,.035))[0]
room('l_screen_frame',B_(loft([(s_(-.05),0),(s_(-.048),.055),(s_(-.035),.070),(s_(-.006),.070),(s_(0),.055)])),'black','#242326'); room('l_screen',B_(cap(s_(-.001),.056)),'screen','#0a1a22')
room('l_screen_arm',J(box(SCX-.5,SCY-.2,Z1,SCX+.5,SCY+.2,Z1+.02,.004)),'metal','#5a5552')
# ================================================================ the mineral cabinet
KX0,KX1,KY0,KY1,KD=1.16,2.46,.96,2.02,.40; cs=(.13,.13,.13,.13); k_=lambda d:rr(KX0+d,KY0+d,KX1-d,KY1-d,0,2,tuple(c-.4*d for c in cs))[0]
room('l_cabinet',B_(J(loft([(k_(-.045),0),(k_(-.045),KD-.02),(k_(-.035),KD),(k_(-.005),KD),(k_(0),KD-.012),(k_(.0),.012)]),cap(k_(0),.012))),'rust','#5b504a')
room('l_cabinet_shelves',J(*[box(KX0+.01,y-.014,Z1+.014,KX1-.01,y,Z1+KD-.04,.003) for y in(1.29,1.62)],box(KX0+.06,KY0+.004,Z1+.014,KX1-.06,KY0+.02,Z1+KD-.03,.003)),'metal','#6b625c')
room('l_cabinet_light',J(box(1.48,KY1-.020,Z1+.16,2.14,KY1-.006,Z1+.20,.003),*[box(KX0+.14,y-.022,Z1+KD-.055,KX1-.14,y-.013,Z1+KD-.045,.001) for y in(1.29,1.62)]),'light_amber','#ffb060')
room('l_cabinet_glass',B_(cap(k_(.002),KD-.018)),'glass','#ffd9b0')
# ================================================================ the jellyfish tank
JX,JZ=2.20,-6.95; JR=.36; jc=(JX,0,JZ)
room('l_jar_base',lathe([(JR+.08,0),(JR+.085,.05),(JR+.03,.07),(JR+.03,.40),(JR+.045,.41),(JR+.045,.46),(JR+.03,.47),(JR+.03,.78),(JR+.06,.80),(JR+.065,.93),(JR+.02,.955),(JR-.02,.958),(0,.958)],jc,44),'metal','#7d7570')
room('l_jar_cap',lathe([(0,1.832),(JR-.02,1.832),(JR+.02,1.836),(JR+.055,1.855),(JR+.06,1.95),(JR+.03,1.98),(JR+.03,2.05),(JR-.05,2.12),(.16,2.16),(.15,2.30),(.17,2.31),(.17,2.37),(.10,2.385),(.10,H)],jc,44),'metal','#7d7570')
room('l_jar_bands',J(*[torus((JX,y,JZ),JR+.035,.010,'y',40,6) for y in(.60,1.965)],*[box(JX-JR-.055,.50,JZ-.09+q,JX-JR-.02,.72,JZ-.07+q,.004) for q in(-.12,.28)],tube([(JX-.16,.30,JZ+JR+.02),(JX-.16,.30,JZ+JR+.10),(JX+.08,.30,JZ+JR+.10),(JX+.08,.66,JZ+JR+.10),(JX-.16,.66,JZ+JR+.10),(JX-.16,.66,JZ+JR+.02)],.018,8,3)),'metal','#8f857f')
ja=-2.25; jd=lambda T:rotY(T,-ja+pi/2-pi)+v3(JX,0,JZ)
room('l_jar_light',J(*[rotY(box(-.06,.855,JR+.060,.06,.885,JR+.072,.003),a)+v3(JX,0,JZ) for a in(-.75,.3,-1.9)]),'light_blue','#9fe4ff')
room('l_jar_water',lathe([(0,.96),(JR-.07,.96),(JR-.06,.97),(JR-.06,1.82),(JR-.07,1.83),(0,1.83)],jc,32),'light_blue','#58c8ff')   # only used to throw light while baking
room('l_jar_glass',lathe([(JR,.955),(JR,1.84)],jc,48),'glass','#bfeaff')
# ================================================================ hologram plinth on the island
HX,HZ=-.02,-6.22; room('l_holo_base',lathe([(0,CT),(.235,CT),(.240,CT+.010),(.232,CT+.030),(.205,CT+.036),(.200,CT+.052),(.188,CT+.060),(.168,CT+.060),(.166,CT+.056),(0,CT+.056)],(HX,0,HZ),48),'metal','#4a474a')
room('l_holo_ring',J(torus((HX,CT+.060,HZ),.176,.006,'y',48,6),lathe([(.155,CT+.0565),(.150,CT+.060),(0,CT+.060)],(HX,0,HZ),40)),'light_blue','#9ff0ff')
dz=[(.050*cos(a+s),CT+.07+.62*a/(5*pi),.050*sin(a+s)) for s in(0,pi) for a in np.linspace(0,5*pi,40)]; room('l_holo_glow',J(tube([v3(HX,CT+.08,HZ),v3(HX,CT+.68,HZ)],.055,8,1)),'light_blue','#58d8ff')   # bake only
room('l_door_glow',A_N(cap([(-.42,.02),(.42,.02),(.42,1.8),(-.42,1.8)],-.06)),'light_amber','#ffb060')   # bake only: what spills in from the galley
# ================================================================ things to pick up
def vial(c,r,h,col,fillto=.55): a=lathe([(0,0),(r*.7,.001),(r,r*.6),(r,h*fillto),(0,h*fillto)],c,12); g=lathe([(r,h*fillto),(r,h*.90),(r*1.15,h*.91),(r*1.15,h*.95),(r*.8,h*.95)],c,12); return a,g,lathe([(r*.8,h*.93),(r*.95,h*.95),(r*.95,h),(0,h)],c,12)
# stool on casters
sc_=v3(-.52,0,-4.98); leg=[];cast=[]
for i in range(5):
    a=i*2*pi/5+.3; d=v3(cos(a),0,sin(a)); leg.append(tube([sc_+d*.02+v3(0,.150,0),sc_+d*.12+v3(0,.118,0),sc_+d*.245+v3(0,.085,0)],.014,8,3)); cast.append(rotY(J(lathe([(0,-.014),(.024,-.014),(.028,-.010),(.028,.010),(.024,.014),(0,.014)],(0,0,0),16,'z')),-a+.4*i)+sc_+d*.248+v3(0,.0285,0)); leg.append(tube([sc_+d*.246+v3(0,.05,0),sc_+d*.246+v3(0,.090,0)],.010,8,1))
grp('stool',{'stool_frame':(J(*leg,lathe([(.036,.10),(.036,.17),(.026,.175),(.026,.40),(.030,.405),(.030,.43),(.018,.435),(.018,.575),(.10,.592),(.10,.600),(0,.600)],sc_,20),torus(sc_+v3(0,.235,0),.205,.010,'y',36,7),*[tube([sc_+v3(.02*cos(a),.238,.02*sin(a)),sc_+v3(.20*cos(a),.235,.20*sin(a))],.006,6,1) for a in np.arange(5)*2*pi/5+.3]),'metal','#8f8a86'),'stool_wheels':(J(*cast),'black','#1a191b'),'stool_trim':(lathe([(.165,.598),(.178,.602),(.178,.612),(.165,.616)],sc_,36),'copper','#a5793f'),'stool_seat':(lathe([(0,.606),(.160,.606),(.176,.616),(.184,.645),(.176,.672),(.150,.688),(.08,.694),(0,.695)],sc_,36),'leather_dark','#3a2721')})
# microscope, drawn facing +z then turned
mc=v3(.62,CT,-6.20); Mm=lambda T:rotY(T*1.22,-.95)+mc
def orb(c,a): return rotax(lathe([(0,0),(.010,0),(.013,.006),(.013,.040),(.018,.044),(.018,.060),(0,.060)],(0,0,0),12),(1,0,0),pi+a,(0,0,0))+np.array(c,float)
arm=prism([(-.13,.055),(-.13,.22),(-.105,.30),(-.05,.345),(.02,.350),(.02,.300),(-.035,.290),(-.065,.25),(-.075,.20),(-.075,.055)],-.032,.032,.010,'x',.010)
arm=on(prism([(-.13,.050),(-.075,.050),(-.070,.20),(-.055,.25),(-.02,.285),(.045,.300),(.045,.350),(-.05,.350),(-.105,.305),(-.13,.22)],-.032,.032,.010,'z',.010),(0,0,0),(0,0,1),(0,1,0),(-1,0,0))
body=J(prism(cut(-.085,-.115,.085,.145,.035),0,.040,.012,'y',.004),prism(cut(-.060,.03,.060,.140,.025),.040,.062,.012,'y'),arm,rotax(box(-.042,.335,-.065,.042,.395,.055,.012),(1,0,0),.0,(0,.35,0)))
tub=[rotax(lathe([(.016,0),(.016,.060),(.021,.064),(.021,.105),(.017,.112),(0,.112)],(s*.030,.385,-.0),16),(1,0,0),.80,(0,.385,0)) for s in(-1,1)]; head_=rotax(box(-.050,.36,-.035,.050,.420,.040,.010),(1,0,0),.45,(0,.38,0))
blk=J(*tub,lathe([(.032,.262),(.034,.270),(.034,.290),(.028,.300),(0,.300)],(0,0,.025),18),orb((0,.266,.040),.35),orb((.018,.266,.018),-.3),orb((-.018,.266,.018),-.3),box(-.070,.158,-.055,.070,.172,.085,.003),box(-.020,.10,-.03,.020,.158,.03,.004),*[lathe([(0,-.014),(.024,-.014),(.026,-.010),(.026,.010),(.024,.014),(0,.014)],(s*.046,.11,-.10),16,'x') for s in(-1,1)])
grp('microscope',{'microscope_body':(Mm(J(body,head_)),'paint_white','#b9b4ad'),'microscope_parts':(Mm(blk),'black','#1d1c1f'),'microscope_light':(Mm(lathe([(0,.0625),(.014,.0625),(.014,.066),(0,.066)],(0,0,.02),14)),'light_blue','#cfeaff')})
# tablets on stands
def tablet(n,c,yaw,w,h,tilt,stand=.11):
    M=lambda T:rotY(rotax(T,(1,0,0),-tilt,(0,0,0))+v3(0,stand,0),yaw)+np.array(c,float); S=lambda T:rotY(T,yaw)+np.array(c,float); s=lambda d:rr(-w/2+d,d,w/2-d,h-d,.012,3)[0]
    grp(n,{n+'_case':(J(M(J(loft([(s(0),-.012),(s(-.002),-.004),(s(0),.006),(s(.012),.007)]),cap(s(0),-.012,False))),S(J(prism(cut(-.085,-.055,.085,.055,.02),0,.012,.004,'y'),tube([(0,.01,-.01),(0,.05,-.045),(0,stand+.05,-.030-.03*tilt)],.013,8,4)))),'black','#232226'),n+'_screen':(M(cap(s(.011),.0072)),'screen','#0a1a22')},'screen')
tablet('tablet_island',(-.86,CT,-5.98),.45,.32,.22,.38); tablet('tablet_counter',(.62,CT,-7.95),.15,.22,.15,.75,.02); tablet('tablet_shelf',(-2.42,CT,-6.86),1.25,.20,.16,.30,.05)
# vials
def rack(n,c,yaw,xs_,h,cols,skin,col):
    M=lambda T:rotY(T,yaw)+np.array(c,float); w=max(xs_)+.03; fr_=J(box(-w,0,-.030,w,.016,.030,.004),box(-w,.060,-.026,w,.068,.026,.002),*[box(s*w-.006,.010,-.026,s*w+.006,.068,.026,.002) for s in(-1,1)]); parts={n:(M(fr_),skin,col)}; grp(n,parts)
    for i,x in enumerate(xs_): a,g,l=vial((0,0,0),.0135,h*(1+.18*(i%2)),cols[i%len(cols)]); m=lambda T,x=x:rotY(T+v3(x,.0165,0),yaw)+np.array(c,float); nm=f'{n}_vial_{i+1}'; grp(nm,{nm+'_fill':(m(a),'light_vial',cols[i%len(cols)]),nm+'_glass':(m(g),'glass_warm','#dff4ff'),nm+'_cap':(m(l),'metal','#b8b4b0')})
rack('rack_blue',(.34,CT,-6.44),.10,(-.075,-.025,.025,.075),.13,('#3fc8ff','#5fe0ff','#9fe8ff'),'plastic_violet','#8a5fd0')
# small tray with three pink vials
tc=v3(-.40,CT,-5.90); grp('vial_tray',{'vial_tray':(J(box(tc[0]-.10,CT,tc[2]-.05,tc[0]+.10,CT+.018,tc[2]+.05,.006),box(tc[0]-.075,CT+.018,tc[2]-.022,tc[0]+.075,CT+.028,tc[2]+.022,.003)),'black','#262427')})
for i,(x,z,c,h) in enumerate(((-.045,0,'#ff7fe0',.115),(.0,.004,'#c77fff',.135),(.046,-.002,'#5fd0ff',.105))): a,g,l=vial(tc+v3(x,.0285,z),.0135,h,c); nm=f'tray_vial_{i+1}'; grp(nm,{nm+'_fill':(a,'light_vial',c),nm+'_glass':(g,'glass_warm','#dff4ff'),nm+'_cap':(l,'metal','#b8b4b0')})
for i,(x,z,c,h,r_) in enumerate(((.40,-6.02,'#8fb8ff',.12,.017),(.47,-6.05,'#5fe0ff',.10,.017),(.90,-6.52,'#4fc0c8',.06,.022))): a,g,l=vial((x,CT,z),r_,h,c); nm=f'loose_vial_{i+1}'; grp(nm,{nm+'_fill':(a,'light_vial',c),nm+'_glass':(g,'glass_warm','#dff4ff'),nm+'_cap':(l,'metal','#8f8a86')})
grp('lab_mug',{'lab_mug':(mug((-1.10,CT,-5.84),.045,.10,2.2),'metal','#4e4a49')})
# an open book: two curved leaves of pages
bk=v3(.22,CT,-5.66); pg=[];cv=[];pu=[]
for s in(-1,1):
    k=9; xs_=np.linspace(0,.155,k); yy=.004+.022*np.sin(np.clip(xs_/.155,0,1)*pi*.86+.28)**1.0*(1-.45*xs_/.155)
    for i in range(k-1):
        a,b=(s*xs_[i],yy[i]),(s*xs_[i+1],yy[i+1]); q=[v3(a[0],a[1],.11),v3(b[0],b[1],.11),v3(b[0],b[1],-.11),v3(a[0],a[1],-.11)]; u=[(.5+s*.5*xs_[i]/.155,1),(.5+s*.5*xs_[i+1]/.155,1),(.5+s*.5*xs_[i+1]/.155,0),(.5+s*.5*xs_[i]/.155,0)]
        if s<0: q=[q[1],q[0],q[3],q[2]]; u=[u[1],u[0],u[3],u[2]]
        pg+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]; pu+=[[u[0],u[1],u[2]],[u[0],u[2],u[3]]]
Bk=lambda T:rotY(T,.16)+bk; edge=J(*[box(min(0,s*.153),.003,-.109,max(0,s*.153),.008,.109,.001) for s in(-1,1)]); grp('field_notes',{'field_notes_cover':(Bk(J(box(-.165,0,-.117,.165,.0032,.117,.001))),'leather_dark','#4a2c1a'),'field_notes_pages':(Bk(J(edge)),'paper','#c9b48c'),'field_notes_image':(Bk(np.array(pg)),'notes','#ffffff',np.array(pu))})
grp('pen',{'pen':(rotY(J(lathe([(0,0),(.0045,.006),(.0045,.12),(0,.124)],(0,0,0),10)) @ np.array([[0,0,1.],[1,0,0],[0,1,0]]),.5)+v3(.52,CT+.0048,-5.60),'metal','#b5a890')})
# cases on the floor and in the bays
def case(n,c,w,h,d,yaw,col):
    M=lambda T:rotY(T,yaw)+np.array(c,float); lid=h*.72; b=J(box(-w/2,.012,-d/2,w/2,lid-.004,d/2,.016),box(-w/2-.004,lid,-d/2-.004,w/2+.004,h,d/2+.004,.018),*[box(s*w*.5-.03 if s>0 else -w*.5-.006,0,z-.03,s*w*.5+.006 if s>0 else -w*.5+.03,.05,z+.03,.006) for s in(-1,1) for z in(-d/2+.035,d/2-.035)],*[box(s*w*.30-.022,.05,d/2-.002,s*w*.30+.022,lid-.05,d/2+.012,.005) for s in(-1,1)]); m=J(*[box(s*w*.30-.016,lid-.045,d/2+.004,s*w*.30+.016,lid+.035,d/2+.020,.004) for s in(-1,1)],tube([(-w*.16,h-.045,d/2+.004),(-w*.16,h-.045,d/2+.032),(w*.16,h-.045,d/2+.032),(w*.16,h-.045,d/2+.004)],.008,8,3))
    grp(n,{n+'_shell':(M(b),'rust',col),n+'_latches':(M(m),'metal','#8d857f')})
case('case_front',(-1.70,0,-4.64),.46,.44,.34,.35,'#6a6460'); case('case_bay',(.72,.0905,-6.17),.33,.42,.30,pi/2,'#77706a'); case('case_bay_2',(.72,.5115,-6.17),.31,.18,.26,pi/2,'#6e6762'); case('case_left',(-2.36,.086,-6.37),.40,.36,.40,pi/2,'#5f5a57'); case('case_left_2',(-2.34,.086,-5.19),.26,.34,.36,pi/2,'#6d6661'); case('case_left_3',(-2.36,.086,-4.70),.40,.46,.40,pi/2,'#5a5552')
for i,(z,w,h,c) in enumerate(((-4.78,.26,.17,'#5f5a57'),(-5.20,.24,.20,'#6a6460'),(-5.62,.20,.12,'#57524f'))): case(f'top_case_{i+1}',(-2.36,TY1+.0855,z),w,h,.26,pi/2+.1*(i-1),c)
# jars on the left shelves
def ljar(n,c,r,h,fill,glow=None): a,b,d=jar(c,r,h,fill,''); grp(n,{n+'_fill':(a,'light_vial' if glow else 'ceramic',fill),n+'_neck':(b,'glass_brown','#3a4450'),n+'_lid':(d,'metal','#7f7975')})
for i,(y,z,r,h,c,gl) in enumerate(((1.24,-6.45,.045,.13,'#3f6fb0',1),(1.24,-6.58,.038,.11,'#2f8fa0',1),(1.24,-6.75,.060,.17,'#7a6a5c',0),(1.24,-6.95,.055,.16,'#8a5a3a',0),(1.24,-7.30,.05,.15,'#5a6a58',0),(1.24,-7.45,.045,.19,'#6a5a70',0),(1.60,-6.40,.05,.19,'#4a5f7a',0),(1.60,-6.55,.042,.23,'#6a5a4a',0))): ljar(f'lab_jar_{i+1}',(XA+.22,y,z),r,h,c,gl)
# the skull of something long gone: carved as a solid, then skinned
def skull():
    g=.0068; X,Y,Z=np.meshgrid(np.arange(-.10,.10,g),np.arange(-.02,.26,g),np.arange(-.27,.25,g),indexing='ij')
    el=lambda c,r:(np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
    def cap_(a,b,ra,rb,sx=1,sy=1): a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1); return np.sqrt(((X-a[0]-t*d[0])/sx)**2+((Y-a[1]-t*d[1])/sy)**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
    su=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1)); sm=lambda a,b,k:-su(-a,b,k)   # smooth add, smooth carve
    aX=np.abs(X); m=lambda f:f
    d=su(el((0,.165,-.135),(.072,.062,.095)),cap_((0,.150,-.06),(0,.110,.195),.060,.030,1.0,.85),.035); d=su(d,cap_((0,.190,-.10),(0,.150,.10),.022,.012),.03)
    sX=aX-.0; br=np.sqrt((aX-.058)**2+(Y-.185)**2+(Z+.030)**2)-.022; d=su(d,br,.02); ck=np.sqrt(((aX-.070)/.8)**2+((Y-.115))**2+((Z+.070)/2.6)**2)-.017; d=su(d,ck,.015)
    d=sm(d,np.sqrt((aX-.066)**2+((Y-.158)/1.0)**2+((Z+.035)/1.25)**2)-.030,.010); d=sm(d,np.sqrt(((aX-.070)/.9)**2+((Y-.150)/1.1)**2+((Z+.118)/1.2)**2)-.027,.010); d=sm(d,np.sqrt(((aX-.046)/.7)**2+((Y-.142)/.8)**2+((Z-.065)/1.9)**2)-.017,.008); d=sm(d,np.sqrt(((aX-.020)/.8)**2+((Y-.130)/.8)**2+((Z-.185)/1.5)**2)-.013,.006); d=sm(d,np.sqrt(X**2+((Y-.075)/.8)**2+((Z-.03)/5)**2)-.032,.01)
    jw=np.minimum(cap_((.060,.100,-.160),(.052,.030,-.060),.020,.020),cap_((-.060,.100,-.160),(-.052,.030,-.060),.020,.020)); j2=np.minimum(su(cap_((.052,.030,-.060),(.016,.022,.175),.020,.014,1,1.1),jw,.01),su(cap_((-.052,.030,-.060),(-.016,.022,.175),.020,.014,1,1.1),jw,.01)); j2=su(j2,cap_((-.014,.022,.178),(.014,.022,.178),.014,.014),.012)
    nn=np.sin(X*90)*np.sin(Y*110+1)*np.sin(Z*70)*.0014; d=np.minimum(su(d,j2,.004),j2)+nn
    v,f,_,_=marching_cubes(-d,0,spacing=(g,)*3); v+=np.array([-.10,-.02,-.27]); T=v[f]; 
    vol=(np.cross(T[:,0],T[:,1])*T[:,2]).sum(); T=T if vol>0 else T[:,::-1]
    te=[]; 
    for s in(-1,1):
        for i,z in enumerate(np.linspace(-.005,.195,11)): w=.054-.030*max(0,(z+.0))/.2; l=(.026,.017,.032,.020)[i%4]*(1 if i<9 else 1.3); te.append(rotax(lathe([(.0062,0),(.0048,l*.5),(0,l)],(0,0,0),7),(1,0,0),pi-.12,(0,0,0))+v3(s*w,.100-.03*max(0,z)/.2+.004,z))
        for i,z in enumerate(np.linspace(-.02,.180,11)): w=.050-.030*max(0,(z+.0))/.18; l=(.016,.022,.014,.019)[i%4]; te.append(lathe([(.0052,0),(.0040,l*.5),(0,l)],(0,0,0),7)+v3(s*w,.036,z))
    return T,J(*te)
sk_,te_=skull(); Sk=lambda T:rotY(T*1.22,2.05)+v3(XA+.25,1.606,-7.18); grp('skull',{'skull':(Sk(sk_),'bone','#c9b28f'),'skull_teeth':(Sk(te_),'bone','#e2d3b4')})
# minerals
def rock(c,r,sq,seed,col,n,skin='ceramic',k=.35):
    rs=np.random.default_rng(seed); from_=[]; t=(1+5**.5)/2; V=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float); F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; T=V[np.array(F)]
    for _ in range(2): a,b,d=T[:,0],T[:,1],T[:,2]; ab,bd,da=(a+b)/2,(b+d)/2,(d+a)/2; T=np.concatenate([np.stack(q,1) for q in((a,ab,da),(ab,b,bd),(da,bd,d),(ab,bd,da))])
    T/=np.linalg.norm(T,axis=2,keepdims=True); D=nrm(np.zeros(3)+1); pl=rs.normal(size=(14,3)); pl/=np.linalg.norm(pl,axis=1,keepdims=True); hh_=rs.uniform(1-k,1,14); dd=np.max((T@pl.T)/hh_,axis=2); T=T/np.maximum(dd,1)[...,None]*(1+.05*np.sin(T[...,:1]*9+seed)*np.sin(T[...,1:2]*11)); T=T*np.array(sq)*r; T[...,1]-=T[...,1].min(); T=T+np.array(c,float); grp(n,{n:(T,skin,col)})
ZK=Z1+.20
rock((1.42,1.6205,ZK),.075,(1,.8,.8),1,'#b9a48a','mineral_1'); rock((1.70,1.6205,ZK),.070,(1,.85,.9),2,'#9a7a5a','mineral_2'); rock((2.08,1.6205,ZK),.12,(1.5,.55,.7),3,'#4a3a33','mineral_3'); rock((1.50,1.2905,ZK),.11,(1.2,.75,.8),4,'#5a4638','mineral_4'); rock((1.72,1.2905,ZK+.05),.05,(1.2,.7,.8),5,'#3f3632','mineral_5'); rock((1.66,.9805,ZK+.02),.06,(1.2,.6,.9),6,'#6a5040','mineral_6'); rock((2.32,.9805,ZK),.055,(1,.7,.9),7,'#4f3f45','mineral_7')
def shard(b,d,r,h,n=6,tip=.35): T=lathe([(r*.85,0),(r,h*.12),(r*.92,h*(1-tip)),(0,h)],(0,0,0),n); u=nrm(np.array(d,float)); ax=np.cross((0,1,0),u); a=np.arccos(np.clip(u[1],-1,1)); return (rotax(T,ax,a,(0,0,0)) if np.linalg.norm(ax)>1e-6 else T)+np.array(b,float)
def cluster(c,n,r,h,seed,spread): rs=np.random.default_rng(seed); o=[shard(np.array(c)+v3(0,.004,0),(0,1,0),r*1.15,h)]; 
def cluster(c,n,r,h,seed,spread):
    rs=np.random.default_rng(seed); o=[shard(np.array(c)+v3(0,.004,0),(.05,1,.02),r*1.2,h)]
    for i in range(n): a=i*2.4+rs.uniform(-.2,.2); k=.45+.5*rs.random(); o.append(shard(np.array(c)+v3(cos(a)*r*1.1*(1+i/n),.002,sin(a)*r*.9*(1+i/n)),(cos(a)*spread*(.5+i/n),1,sin(a)*spread*(.5+i/n)),r*(.6+.5*rs.random()),h*k))
    return J(*o)
grp('amber_geode',{'amber_geode':(cluster((1.82,1.2905,ZK),11,.026,.20,3,.55),'light_gem','#ffb050')}); grp('violet_crystal',{'violet_crystal':(cluster((2.05,.9805,ZK+.04),12,.024,.17,5,.95),'light_gem','#c070ff')})
eg=v3(1.36,.9805,ZK+.04); grp('glow_egg',{'glow_egg_stand':(lathe([(0,0),(.040,0),(.042,.006),(.028,.016),(.034,.030),(.030,.030),(0,.022)],eg,20),'copper','#8a5c3a'),'glow_egg':(lathe([(0,.018)]+[(.050*sin(a)*(1+.10*cos(a)),.085-.067*cos(a)) for a in np.linspace(.35,pi,12)],eg,24),'light_gem','#ffc070')})
sp=v3(2.18,1.2905,ZK+.01); grp('glass_orb',{'glass_orb_stand':(torus(sp+v3(0,.012,0),.040,.009,'y',22,7),'copper','#8a5c3a'),'glass_orb':(lathe([(.072*sin(a),.083-.072*cos(a)) for a in np.linspace(0,pi,16)],sp,26),'visor','#a8b4c0')})
# vine from the ceiling pipes by the entrance
vc=v3(-1.966,1.7023,-2.225); vg=lambda P:rotY((P-vc)*1.15,.4)+v3(-1.42,2.20,-4.72)
reuse({'vine_pot':'lab_vine_pot',**{f'vine_strand_{i}':f'lab_vine_strand_{i}' for i in range(1,5)}},'lab_vine',vg,'hang',at=(-1.42,2.20,-4.72)); room('l_vine_hook',J(tube([(-1.42,H-.05,-4.72),(-1.42,2.40,-4.72)],.004,5,1),*[tube([(-1.42,2.41,-4.72),(-1.42+.10*cos(a),2.365,-4.72+.10*sin(a))],.003,5,1) for a in(0,2.1,4.2)]),'metal','#6a625c')
# ================================================================ where the probe's samples arrive, and the machine that reads them
dk=v3(-1.92,CT,-7.98); dk_=lambda T:T+dk
grp('sample_dock',{'sample_dock_base':(J(lathe([(0,0),(.098,0),(.102,.008),(.098,.030),(.080,.038),(.062,.038),(.058,.030),(0,.030)],dk,36),*[dk_(tube([(x,.02,-.052),(x,.30,-.052)],.0085,8,3)) for x in(-.062,.062)],lathe([(.046,.232),(.070,.232),(.074,.240),(.074,.300),(.066,.312),(.0485,.312),(.046,.305)],dk,36),*[dk_(box(-.030,.245,q,.030,.290,q+.010,.003)) for q in(.070,)]),'metal','#6d6560'),
 'sample_dock_trim':(J(torus(dk+v3(0,.303,0),.0715,.0045,'y',36,6),torus(dk+v3(0,1.00,0),.053,.006,'y',28,6),torus(dk+v3(0,1.535,0),.060,.012,'y',28,6),*[lathe([(0,0),(.006,0),(.005,.004),(0,.004)],dk+v3(.086*cos(a),.032,.086*sin(a)),8) for a in np.arange(6)*pi/3+.5]),'copper','#a5793f'),
 'sample_dock_glow':(torus(dk+v3(0,.0375,0),.069,.0035,'y',40,6),'light_blue','#9ff0ff'),'sample_dock_lamp':(dk_(box(-.022,.262,.0805,.022,.274,.083,.001)),'light_amber','#ffb060'),
 'sample_dock_glass':(lathe([(.0475,.312),(.0475,1.56)],dk,32),'glass_warm','#bfeaff')},'hang',at=tuple(dk))
an=v3(1.00,CT,-7.90); an_=lambda T:T+an
grp('analyser',{'analyser_body':(J(an_(prism(cut(-.125,-.115,.125,.125,.030),0,.040,.008,'y')),lathe([(.046,.036),(.046,.046),(.050,.050),(.078,.050),(.084,.044),(.086,.036)],an,36),an_(on(prism([(-.110,.036),(-.070,.036),(-.068,.285),(-.045,.318),(.055,.322),(.060,.300),(.064,.362),(-.060,.366),(-.108,.325)],-.045,.045,.008,'z',.008),(0,0,0),(0,0,1),(0,1,0),(-1,0,0)))),'paint_white','#a9a49d'),
 'analyser_parts':(J(lathe([(0,.3235),(.030,.3235),(.034,.318),(.034,.300),(.026,.290),(.014,.286),(.012,.276),(0,.276)],an,24),*[an_(tube([(x,.036,-.030),(x,.310,-.030)],.0055,8,2)) for x in(-.072,.072)],an_(box(-.080,.300,-.040,.080,.312,-.020,.003)),an_(box(.060,.041,.085,.110,.047,.112,.002)),*[lathe([(0,.041),(.007,.041),(.006,.048),(0,.048)],an+v3(-.095+.024*i,0,.098),10) for i in range(3)]),'black','#1f1e21'),
 'analyser_trim':(J(torus(an+v3(0,.050,0),.064,.004,'y',40,6),an_(box(-.046,.340,.0605,.046,.346,.0665,.001))),'copper','#a5793f'),
 'analyser_light':(J(torus(an+v3(0,.0505,0),.0505,.0022,'y',40,6),lathe([(0,.2755),(.009,.2755),(.009,.278)],an,14)),'light_blue','#9ff0ff')},'hang',at=tuple(an))
def canister(n,c):
    c=v3(*c); grp(n,{n+'_metal':(J(lathe([(0,0),(.034,0),(.037,.004),(.037,.024),(.0345,.028),(.0345,.034),(.030,.036),(0,.036)],c,28),lathe([(0,.131),(.030,.131),(.0345,.133),(.0345,.139),(.037,.143),(.037,.158),(.033,.164),(.016,.166),(.014,.172),(0,.172)],c,28),*[tube([c+v3(.0325*cos(a),.030,.0325*sin(a)),c+v3(.0325*cos(a),.137,.0325*sin(a))],.0024,6,1) for a in np.arange(3)*2*pi/3+.5],tube([c+v3(.018*cos(a),.168+.020*sin(a),0) for a in np.linspace(0,pi,9)],.0032,6,2)),'metal','#9a938c'),
     n+'_trim':(J(torus(c+v3(0,.014,0),.0372,.0018,'y',28,5),torus(c+v3(0,.151,0),.0372,.0018,'y',28,5)),'copper','#c08a48'),n+'_glass':(lathe([(.0295,.036),(.0295,.131)],c,24),'glass_warm','#dff4ff')})
for i in range(4): canister(f'sample_{i+1}',(-1.64+.11*i,CT,-7.84))
def ball_(x,y,z,r,n=10): return lathe([(r*sin(pi*i/n),-r*cos(pi*i/n)) for i in range(n+1)],(x,y,z),14)
def crag_(r):
    T=ball_(0,r*.8,0,r,7); k=np.round(T*1e5); return T*(1+.22*np.sin(T[...,:1]*190+T[...,1:2]*130)+.14*np.cos(T[...,2:]*240))*v3(1,.85,1)
exec(open('/home/claude/cabin/src/kit.py').read())
json.dump(dict(objects=[OB[n] for n in order],groups=GR,photo=IMG),open(B+'objects.json','w')); print(len(order),'parts',sum(o.get('tris',0) for o in OB.values()),'tris',len(GR),'groups'); print(sorted([(o.get('tris',0),o['name']) for o in OB.values()])[-14:])
