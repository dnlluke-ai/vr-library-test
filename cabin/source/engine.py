# The engine room on the port side, behind the galley's sink wall. You enter from the laboratory. Drawn straight in ship coordinates,
# looking aft from the door to the tool wall: x right, y up, -z ahead. x -3.40..-1.45, z 0.10..3.58.
src_=open('/home/claude/cabin/src/galley.py').read(); src_=src_[:src_.index('# ================================================================ shell')].replace("vr-parts-g/","vr-parts-e/").replace("TURN=np.array([-1.,1.,-1.])","TURN=np.array([1.,1.,1.])").replace("M[0,0]=M[2,2]=-1; ",""); exec(src_)
g_=open('/home/claude/cabin/src/galley.py').read(); exec('\n'.join(l for l in g_.split('\n') if l.startswith(('def slab','def strip','def mug('))))
l_=open('/home/claude/cabin/src/lab.py').read(); exec('\n'.join(l for l in l_.split('\n') if l.startswith(('def vial(',))))
XA,XB,ZN,ZF_,H=-3.40,-1.45,3.58,.10,2.20; R=random.Random(37)
IRN='#4d453e'; DRK='#37322e'; MID='#5a5047'; TAN='#6f6252'; WORN='#7d6a55'; STL='#8a8178'; HZ='#c08a24'; GUN='#3e3d40'; BRS='#b08a4a'
A_L=lambda T:L_(T,XA); A_R=lambda T:R_(T,XB); A_F=lambda T:F_(T,ZF_); A_N=lambda T:N_(T,ZN)
DX=(-2.50,-1.80); DH=1.95; DC=(.03,.03,.20,.20); DD=rr(DX[0],.015,DX[1],DH,0,4,DC)[0]; DN=rr(-DX[1],.015,-DX[0],DH,0,4,DC)[0]
quad=lambda P:[[P[0],P[1],P[2]],[P[0],P[2],P[3]]]
# ================================================================ shell
room('e_floor',slab(XA-.06,-.1,ZF_-.06,XB+.06,-.014,3.72),'floor','#2a2624')
GR_=[(-2.74,.86,-2.08,1.66),(-2.16,2.30,-2.04,3.30)]   # the big grate, and a long thin one beside the engine
fp=[]
for x0,z0,x1,z1 in((XA,ZF_,-2.79,ZN),(-2.78,ZF_,-2.05,.84),(-2.78,1.68,-2.18,2.60),(-2.78,2.61,-2.18,3.57),(-2.04,ZF_,XB,1.9),(-2.02,1.91,XB,ZN),(-2.17,1.68,-2.03,2.28),(-2.78,.85,-2.75,1.67),(-2.07,.85,-2.045,1.67)): fp.append(prism(cut(x0+.002,-z1+.004,x1-.002,-z0-.004,.03 if x1-x0>.2 else 0),-.014,0,.004 if x1-x0>.1 else 0,'y'))
room('e_floor_plates',J(*fp),'floor','#4f463f')
gb=[]
for k,(x0,z0,x1,z1) in enumerate(GR_):
    gb+=[box(x0,-.012,z0,x0+.022,.006,z1,.002),box(x1-.022,-.012,z0,x1,.006,z1,.002),box(x0,-.012,z0,x1,.006,z0+.022,.002),box(x0,-.012,z1-.022,x1,.006,z1,.002)]
    for q in np.arange(x0+.05,x1-.03,.036 if k==0 else .05): gb.append(box(q-.005,-.010,z0+.02,q+.005,.003,z1-.02,.001))
    for q in np.arange(z0+.05,z1-.03,.036 if k==0 else .06): gb.append(box(x0+.02,-.010,q-.005,x1-.02,.003,q+.005,.001))
room('e_grates',J(*gb),'metal','#5a4f46')
room('e_grate_pits',J(*[box(x0+.01,-.06,z0+.01,x1-.01,-.0135,z1-.01,.0001) for x0,z0,x1,z1 in GR_]),'black','#0a0808')
hz=[]
def hazard(x0,z0,x1,z1,w=.020,y=.0012,miss=.14):
    d=v3(x1-x0,0,z1-z0); L=np.linalg.norm(d); d/=L; n=v3(-d[2],0,d[0])*w; k=max(1,int(L/.085))
    for i in range(k):
        if R.random()<miss: continue
        a=v3(x0,y,z0)+d*(i*L/k); e=a+d*(L/k*.55); s=d*w*1.1; hz.extend(quad([a-n,e-n,e+n+s,a+n+s]))
hazard(-2.05,.90,-2.05,1.62,.018);hazard(-2.17,1.72,-2.17,2.28,.014);hazard(-2.72,3.50,-2.10,3.50,.030);hazard(-2.19,2.34,-2.19,3.26,.012,miss=.3)
T_=np.array(hz); fl_=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])[:,1]<0; T_[fl_]=T_[fl_][:,::-1]; room('e_hazard',T_,'rust',HZ)
room('e_ceiling',slab(XA-.06,H,ZF_-.06,XB+.06,H+.1,ZN+.1),'wall','#2e2a27'); CE=lambda T,y=H:on(T,(0,y,0),(-1,0,0),(0,0,-1),(0,-1,0))
cp,cb=grid(-XB,-ZN,-XA,-ZF_,3,5,171,jit=.10); room('e_ceiling_panels',CE(cp),'rust','#443c35')
room('e_walls',J(slab(XA-.06,0,ZF_-.06,XA,H,ZN+.1),slab(XB,0,ZF_-.06,XB+.06,H,ZN+.1),slab(XA-.06,0,ZF_-.06,XB+.06,H,ZF_)),'wall','#312c28')
NW=square(-XB,-.01,-XA,H,-DX[1],.015,-DX[0],DH,0,4,DC); room('e_near',A_N(loft([(NW,0),(grow(DN,.13),0)])),'rust','#4a413a')
room('e_near_frame',A_N(loft([(grow(DN,.13),0),(grow(DN,.12),.040),(grow(DN,.075),.055),(grow(DN,.06),.075),(grow(DN,.018),.075),(grow(DN,.006),.06),(DN,.0),(DN,-.14)])),'rust','#6e5f51')
bo=[]
for nm,fn,a,b,nx,sd,sk in(('e_plates_left',A_L,-ZN,-ZF_,5,181,None),('e_plates_right',A_R,ZF_,ZN,5,182,None),('e_plates_near',A_N,-XB,-XA,4,184,lambda q:q[2]>1.64 and q[0]<2.66 and q[1]<2.08)):
    p_,b_=grid(a+.02,.03,b-.02,H-.06,nx,3,sd,skip=sk,jit=.16); room(nm,fn(p_),'rust',R.choice(('#4b423a','#51463c','#453e38'))); bo.append(fn(b_))
# beams, and the heavy eight-sided frame round the tool wall
room('e_beams',J(*[box(XA,H-.10,z-.05,XB,H,z+.05,.016) for z in(.95,2.05,3.05)],box(-2.94,H-.07,ZF_,-2.86,H,ZN,.012),box(-2.02,H-.07,ZF_,-1.94,H,ZN,.012)),'rust','#4e443b')
oc=lambda g:cut(-3.06+g,.84+g*.2,-1.96-g,2.06-g,0,(.02,.02,.24-g*.4,.24-g*.4))
def ringf(a,b,d0,d1,d2): return loft([(np.array(oc(a)),d0),(np.array(oc(a+.015)),d1),(np.array(oc(b-.02)),d1),(np.array(oc(b)),d2)])
room('e_tool_frame',A_F(J(ringf(0,.085,.0,.075,.045),ringf(.085,.125,.045,.045,.018))),'rust','#6b5c4e')
room('e_tool_board',A_F(cap(np.array(oc(.10)),.016)),'rust','#3a332e')
pt_=[(-2.97,1.0),(-2.97,1.5),(-2.05,1.0),(-2.05,1.5),(-2.72,2.02),(-2.30,2.02),(-2.5,2.02)]
bo.append(A_F(bolts(pt_,.013,.010)+v3(0,0,.075)))
p_,b_=grid(XA+.01,.03,-3.07,H-.06,1,3,186,jit=.12); q_,c_=grid(-1.95,.03,XB-.01,H-.06,1,3,187,jit=.12); room('e_plates_far',A_F(J(p_,q_)),'rust','#4a4139'); bo+=[A_F(b_),A_F(c_)]
room('e_bolts',J(CE(cb),*bo),'metal','#7d6f60')
# ================================================================ the long lamp, ceiling vents, pipes
room('e_lamp_box',J(box(-2.82,H-.13,.52,-2.06,H-.02,.86,.025),box(-2.86,H-.16,.56,-2.76,H-.08,.82,.012),box(-2.12,H-.16,.56,-2.02,H-.08,.82,.012),*[box(x-.006,H-.168,.57,x+.006,H-.128,.81,.002) for x in np.arange(-2.68,-2.14,.090)]),'rust','#6a5a4b')
room('e_lamp',box(-2.75,H-.150,.60,-2.13,H-.126,.78,.008),'light_amber','#ffe0b0')
room('e_vents',J(*[J(box(x0,H-.055,z0,x0+.40,H-.012,z0+.03,.004),box(x0,H-.055,z0+.27,x0+.40,H-.012,z0+.30,.004),box(x0,H-.055,z0,x0+.02,H-.012,z0+.30,.004),box(x0+.38,H-.055,z0,x0+.40,H-.012,z0+.30,.004),*[box(x0+.02+.03*i,H-.045,z0+.03,x0+.03+.03*i,H-.02,z0+.27,.001) for i in range(12)]) for x0,z0 in((-2.66,1.18),(-2.66,2.40))]),'metal','#57493d')
TB=lambda P,r,n=14,k=6:tube(P,r,n,k)
def flex(P,r,pitch=.030,n=14,k=.12):   # a ribbed hose
    Q=spline(P,10); L=np.r_[0,np.cumsum([np.linalg.norm(Q[i+1]-Q[i]) for i in range(len(Q)-1)])]; m=max(4,int(L[-1]/pitch*2)); s=np.linspace(0,L[-1],m+1); W=np.array(Q); return tube([tuple(np.interp(t,L,W[:,a]) for a in range(3)) for t in s],r,n,1,k)
pp=[];pq=[]
pp+=[TB([(-3.24,2.03,ZF_+.02),(-3.24,2.05,1.0),(-3.24,2.05,2.4),(-3.24,2.04,ZN-.02)],.060),TB([(-3.10,2.10,ZF_+.02),(-3.10,2.11,1.4),(-3.10,2.11,ZN-.02)],.032),TB([(-1.66,2.06,ZF_+.02),(-1.66,2.07,1.2),(-1.66,2.07,2.6),(-1.66,2.06,ZN-.02)],.075),TB([(-1.87,2.11,ZF_+.02),(-1.87,2.12,1.8),(-1.87,2.11,ZN-.02)],.040)]
for z in(.40,1.35,2.35,3.25): pp+=[lathe([(.060,-.025),(.078,-.022),(.078,.022),(.060,.025)],(-3.24,2.05,z),16,'z'),lathe([(.075,-.03),(.094,-.026),(.094,.026),(.075,.03)],(-1.66,2.068,z+.1),18,'z')]
pq+=[flex([(-1.98,2.08,.42),(-1.99,1.92,.24),(-1.90,1.70,.20),(-1.97,1.30,.19),(-2.00,.90,.20),(-1.98,.40,.22),(-1.96,.02,.22)],.042,.044),flex([(-1.80,2.10,.30),(-1.78,1.90,.22),(-1.70,1.4,.20),(-1.72,.7,.20),(-1.74,.02,.20)],.055,.050),flex([(-1.86,.34,.40),(-1.88,.36,1.0),(-1.86,.35,1.7),(-1.84,.36,2.32)],.062,.034),TB([(-1.72,.22,.3),(-1.73,.22,1.4),(-1.72,.22,2.5)],.035)]
room('e_pipes',J(*pp),'copper','#6a4a34',crease=.5); room('e_hoses',J(*pq),'rust','#a08a72',crease=.75)
room('e_red_hose',flex([(-1.84,1.60,1.44),(-1.93,1.80,1.47),(-1.95,1.98,1.62),(-1.86,2.08,1.85),(-1.68,2.10,2.02)],.052,.030),'paint_red','#8e2a1e',crease=.3)
room('e_cables',J(*[TB(P,r,7,8) for P,r in(([(-3.05,2.18,.8),(-3.03,1.98,.75),(-3.12,1.86,.5),(-3.16,1.6,.14)],.008),([(-2.05,2.16,.50),(-2.12,2.00,.42),(-2.06,1.88,.28),(-2.02,1.95,.14)],.009),([(-2.3,2.17,1.1),(-2.2,2.05,1.35),(-2.02,2.12,1.6)],.007),([(-3.36,1.95,3.5),(-3.30,1.75,3.52),(-3.34,1.5,3.46),(-3.37,1.25,3.5)],.011),([(-3.0,2.17,2.7),(-2.9,2.03,2.9),(-3.06,2.12,3.2)],.007),([(-2.06,1.62,.9),(-2.10,1.80,.88),(-1.98,2.02,.9)],.010),([(-1.98,.62,2.28),(-2.05,.40,2.30),(-1.99,.15,2.28)],.010))]),'black','#161313')
# the small breaker box on the far left, with one red light
room('e_breaker',A_F(J(plate(-3.33,1.06,-3.12,1.52,.02,.085,.02,.01),plate(-3.30,1.10,-3.15,1.40,.085,.094,.012,.003),box(-3.245,1.17,.094,-3.205,1.30,.125,.006))),'black','#2a2625'); room('e_breaker_light',A_F(box(-3.27,1.43,.085,-3.18,1.475,.090,.002)),'light_red','#ff4020')
room('e_conduit',J(box(-2.05,1.80,ZF_+.02,-1.95,2.02,ZF_+.09,.010),TB([(-2.0,1.80,ZF_+.05),(-2.0,1.4,ZF_+.05),(-2.0,.9,ZF_+.05)],.014,10,2)),'metal','#6a5d50')
# ================================================================ left: bench, drawers, shelves
BW=-2.82; BT=.90; BZ0,BZ1=1.02,3.44; LF=lambda T:L_(T,BW-.035)
room('e_bench_top',J(box(XA,BT-.055,BZ0,BW,BT,BZ1,.012),box(BW-.03,BT-.075,BZ0-.006,BW+.008,BT+.004,BZ1+.006,.010),*[box(XA+.01,BT-.002,z-.004,BW-.03,BT+.0015,z+.004,.0005) for z in(1.62,2.22,2.84)]),'metal','#756451')
room('e_bench_body',J(box(XA,.07,BZ0+.02,BW-.045,BT-.055,1.68,.006),box(XA,.0,BZ0+.05,BW-.10,.07,1.66,.003),box(XA,.0,2.56,BW-.10,.07,BZ1-.04,.003),box(XA,.07,3.40,BW-.045,BT-.055,BZ1-.02,.004),box(XA,.07,2.54,BW-.045,BT-.055,2.57,.004),box(XA,.07,2.57,XA+.02,BT-.055,3.40,.003),box(XA,.05,2.56,BW-.045,.075,3.41,.003)),'rust','#3c342e')
room('e_bench_front',J(LF(plate(-1.66,.10,-1.06,.82,0,.024,.02,.007)),LF(plate(-1.61,.15,-1.11,.77,.024,.030,.02,.004)),LF(box(-1.60,.40,.030,-1.575,.56,.055,.004))),'rust','#5f5145')
room('e_shelves',J(box(XA,1.285,1.00,XA+.36,1.315,2.38,.008),box(XA,1.255,1.00,XA+.02,1.30,2.38,.003),box(XA,1.62,1.00,XA+.47,1.655,3.10,.010),box(XA+.45,1.605,1.00,XA+.478,1.668,3.10,.006),*[box(XA,1.03,z-.012,XA+.05,2.0,z+.012,.004) for z in(1.04,2.10,3.05)],*[on(prism([(0,0),(.36,0),(.36,-.03),(.03,-.20),(0,-.20)],-.010,.010,.003,'z'),(XA,1.62,z),(1,0,0),(0,1,0),(0,0,1)) for z in(2.72,3.05)]),'rust','#665646')
room('e_shelf_light',J(box(XA+.30,1.604,1.10,XA+.335,1.618,2.55,.003),box(XA+.25,1.271,1.10,XA+.28,1.283,2.28,.003)),'light_amber','#ffb868')
# ================================================================ far end: the small bench and its drawers
FX0,FX1,FZ=-3.00,-2.05,.58; FT=.86; FF=lambda T:F_(T,FZ-.03)
room('e_far_top',J(box(FX0,FT-.05,ZF_,FX1,FT,FZ,.010),box(FX0-.004,FT-.066,FZ-.025,FX1+.004,FT+.003,FZ+.008,.008)),'metal','#7a6856')
room('e_far_body',J(box(FX0+.01,.06,ZF_,FX0+.05,FT-.05,FZ-.03,.004),box(-2.385,.06,ZF_,-2.345,FT-.05,FZ-.03,.004),box(FX1-.045,.06,ZF_,FX1-.01,FT-.05,FZ-.03,.004),box(FX0+.01,.04,ZF_,FX1-.01,.065,FZ-.04,.004),box(FX0+.03,0,ZF_+.03,FX1-.03,.045,FZ-.08,.003),box(FX0+.05,.06,ZF_,-2.385,FT-.05,ZF_+.02,.002),box(-2.345,.06,ZF_,FX1-.045,FT-.05,ZF_+.02,.002),box(FX0+.05,.775,ZF_,-2.385,FT-.05,FZ-.03,.003)),'rust','#423931')
# ================================================================ right: the E-37
EX,EY=-1.56,1.20; RA=.50; ep=(EX,EY,0); ra=lambda T,a:rotax(np.asarray(T,float),(0,0,1),a,(0,0,0))+v3(EX,EY,0); D2=pi/180
tz=lambda P,n=40:lathe(P,ep,n,'z')
room('e_engine',J(
 tz([(0,.36),(.30,.36),(.34,.38),(.36,.46),(.44,.50),(.455,.52),(.455,.66),(.44,.68),(.44,.72),(.485,.75),(.50,.77),(.50,1.16),(.485,1.18),(.47,1.19),(.47,1.22),(.52,1.24),(.535,1.26),(.535,1.42),(.52,1.44),(.47,1.45),(.45,1.50),(.45,1.56),(.43,1.58),(.33,1.59)]),
 tz([(.33,2.13),(.43,2.14),(.46,2.16),(.46,2.20),(.49,2.22),(.49,2.26),(.46,2.28),(.46,2.32),(.49,2.34),(.49,2.38),(.475,2.40)]),
 tz([(.475,2.40),(.51,2.42),(.525,2.44),(.525,3.22),(.51,3.25),(.46,3.28),(.30,3.30),(0,3.30)],48)),'rust','#4c4540',crease=.72)
cl=[];cm=[];cb_=[]
for a in(108,146,196,236):   # the four clamps that hold the core
    b=lambda *q,a=a:ra(box(*q),a*D2); cl+=[b(.44,-.115,1.50,.585,.115,1.66,.022),b(.44,-.115,2.06,.585,.115,2.22,.022),b(.535,-.085,1.60,.605,.085,2.12,.020)]; cm+=[b(.600,-.045,1.66,.622,.045,2.06,.008),b(.585,-.100,1.53,.597,-.070,1.63,.003),b(.585,.070,1.53,.597,.100,1.63,.003)]
    cb_.append(ra(on(bolts([(-.07,1.57),(.07,1.57),(-.07,2.15),(.07,2.15)],.012,.010),(.585,0,0),(0,1,0),(0,0,1),(1,0,0)),a*D2))
for a in(125,165,205,240): cl.append(ra(J(box(.49,-.10,.80,.522,.10,1.13,.012),box(.52,-.05,.85,.535,.05,1.08,.006)),a*D2)); cb_.append(ra(on(bolts([(-.085,.83),(.085,.83),(-.085,1.10),(.085,1.10)],.008,.006),(.522,0,0),(0,1,0),(0,0,1),(1,0,0)),a*D2))
for a in(150,215): cl.append(ra(box(.525,-.09,1.27,.575,.09,1.41,.012),a*D2))
cl.append(ra(J(box(.50,-.17,2.46,.60,.17,2.98,.035),box(.58,-.12,2.52,.625,.12,2.90,.02)),112*D2))   # the blunt housing on top
cl.append(ra(J(box(.49,-.12,1.62,.56,.12,2.10,.02)),92*D2))
room('e_clamps',J(*cl),'rust','#6b5d4f'); room('e_clamp_bits',J(*cm,*[ra(box(.52,-.022,2.50+.10*i,.532,.022,2.54+.10*i,.003),222*D2) for i in range(6)]),'black','#26221f'); room('e_engine_bolts',J(*cb_,*[lathe([(.010,0),(.008,.008),(0,.008)],(EX+.497*cos(a*D2),EY+.497*sin(a*D2),z),6,'z') for z in(3.245,) for a in range(95,266,17)]),'metal','#9a8875')
room('e_engine_ring',tz([(.44,2.385),(.522,2.388),(.536,2.398),(.536,2.436),(.5255,2.446)],56),'metal','#6a5d50',crease=.6)
# painted hull: one yellow belt round the nose
bl=[]
for a0 in range(92,268,8):
    p=lambda a,z:v3(EX+.5262*cos(a*D2),EY+.5262*sin(a*D2),z); bl+=quad([p(a0+8,2.66),p(a0+8,2.78),p(a0,2.78),p(a0,2.66)])
bl=np.array(bl); c_=(bl.mean(1)-v3(EX,EY,0))*v3(1,1,0); f_=(np.cross(bl[:,1]-bl[:,0],bl[:,2]-bl[:,0])*c_).sum(1)<0; bl[f_]=bl[f_][:,::-1]; room('e_belt',bl,'rust',HZ,crease=.5)
# the open heart: a dark ribbed throat with lit rims
room('e_throat',J(tz([(.33,1.59),(.30,1.60),(.30,1.64),(.20,1.645)]),tz([(.20,2.075),(.30,2.08),(.30,2.12),(.33,2.13)]),*[tz([(.335,z-.008),(.315,z-.008),(.315,z+.008),(.335,z+.008)]) for z in(1.70,1.78,1.94,2.02)]),'metal','#3a3330',crease=.6)
room('e_core_rim',J(tz([(.305,1.643),(.345,1.643),(.345,1.650),(.305,1.650),(.305,1.643)]),tz([(.305,2.070),(.345,2.070),(.345,2.077),(.305,2.077),(.305,2.070)])),'light_amber','#ffb040')
room('e_core_glow',tz([(0,1.66),(.16,1.66),(.16,2.06),(0,2.06)],20),'light_amber','#ffb040')   # only used to throw light while baking
room('e_engine_marks',J(ra(box(.5005,-.032,.90,.5045,.032,.98,.001),177*D2),*[ra(box(.536,-.05+.028*i,1.30,.5385,-.034+.028*i,1.345,.0006),186*D2) for i in range(4)],ra(box(.6255,-.07,2.62,.629,.07,2.645,.001),112*D2)),'light_blue','#58d8ff')
# cradles and the low casing under the engine
def cradle(z0,z1,col=None): return on(prism([(-.60,0),(-.52,.40),(-.38,.84),(-.22,.72),(.11,.66),(.11,0)],z0,z1,.014,'z',.014),(EX,0,0),(1,0,0),(0,1,0),(0,0,1))
room('e_cradles',J(cradle(.52,.64),cradle(1.28,1.40)),'rust','#584c42')
room('e_casing',on(prism([(-.47,0),(-.47,.46),(-.36,.66),(-.14,.72),(.11,.72),(.11,0)],1.86,2.26,.018,'z',.018),(EX,0,0),(1,0,0),(0,1,0),(0,0,1)),'rust','#8a7256')
room('e_casing_bits',J(box(EX-.485,.10,1.92,EX-.468,.40,2.02,.004),box(EX-.485,.42,2.05,EX-.465,.45,2.20,.004),box(EX-.49,.12,2.06,EX-.47,.34,2.21,.004)),'black','#2a2522')
sh=[]
for i in range(4): y=.10+.085*i; sh+=quad([v3(EX-.4705,y,1.89),v3(EX-.4705,y+.045,1.89),v3(EX-.4705,y+.085,1.915),v3(EX-.4705,y+.04,1.915)])
sh=np.array(sh); f_=np.cross(sh[:,1]-sh[:,0],sh[:,2]-sh[:,0])[:,0]>0; sh[f_]=sh[f_][:,::-1]; room('e_casing_marks',sh,'rust',HZ)
# the sloping console below the nose
CZ0,CZ1=2.36,3.30; P0,P1=(-2.03,.50),(-1.79,.68); cs=lambda T:on(T,(P0[0],P0[1],0),(0,0,1),(.8,.6,0),(-.6,.8,0))
room('e_console',J(on(prism([(XB,0),(-2.00,0),(-2.03,.05),(-2.03,.50),(-1.79,.68),(XB,.68)],CZ0,CZ1,.014,'z',.014),(0,0,0),(1,0,0),(0,1,0),(0,0,1)),cs(J(*[box(z0,.02,-.002,z0+.012,.275,.022,.003) for z0 in(2.40,2.755,3.11)],box(2.40,.02,-.002,3.12,.034,.022,.003),box(2.40,.262,-.002,3.12,.276,.022,.003)))),'rust','#74624f')
OCON=lambda T:on(T,(-2.03,0,0),(0,0,1),(0,1,0),(-1,0,0))
room('e_console_bits',OCON(J(box(2.42,.06,0,2.80,.42,.016,.006),box(2.84,.06,0,3.24,.42,.016,.006),*[box(z-.045,.36,.014,z+.045,.38,.034,.004) for z in(2.61,3.04)],*[box(2.47+.05*i,.12,.014,2.49+.05*i,.28,.020,.002) for i in range(6)])),'black','#2b2624')
room('e_console_leds',cs(J(*[box(3.15,.05+.035*i,.0,3.17,.065+.035*i,.004,.0008) for i in range(6)],*[box(3.20,.05+.035*i,.0,3.22,.065+.035*i,.004,.0008) for i in(0,2,3,5)])),'light_amber','#ffb040')
sq=lambda a,b,c,d,h:cap([(a,b),(c,b),(c,d),(a,d)],h)
room('e_scope_1',cs(sq(2.415,.036,2.752,.260,.006)),'screen','#0a1a22'); room('e_scope_2',cs(sq(2.770,.036,3.107,.260,.006)),'screen','#0a1a22')
room('e_screen_glow',J(cs(sq(2.42,.04,3.10,.26,.05)),on(sq(-.22,-.16,.22,.16,.0),(-3.04,1.14,2.72),(cos(.95),0,-sin(.95)),(0,1,0),(sin(.95),0,cos(.95)))),'light_blue','#58d8ff')   # bake only
room('e_door_glow',A_N(cap([(1.84,.05),(2.46,.05),(2.46,1.8),(1.84,1.8)],-.05)),'light_blue','#cfeaff')   # bake only: what spills in from the lab
# ================================================================ the way in, seen from the laboratory (lit by the laboratory)
LZ=3.822; LB=lambda T:F_(T,LZ)
grp('engine_frame',{'engine_frame_rim':(J(LB(loft([(grow(DD,.16),-.03),(grow(DD,.155),.05),(grow(DD,.10),.066),(grow(DD,.085),.095),(grow(DD,.025),.095),(grow(DD,.010),.08),(DD,.0),(DD,-.032)])),box(DX[0],-.012,3.70,DX[1],.0005,3.83,.001)),'rust','#6b5c50'),
 'engine_frame_marks':(LB(J(*[on(prism([(-.028,0),(.006,0),(.030,.055),(-.004,.055)],0,.0012,0,'z'),(x,y,.0945),(1,0,0),(0,1,0),(0,0,1)) for x in(DX[0]-.055,DX[1]+.055) for y in np.arange(.12,1.62,.115)])),'rust','#d09a28'),
 'engine_frame_bolts':(LB(bolts([(x,y) for x in(DX[0]-.128,DX[1]+.128) for y in(.2,.8,1.4,1.85)],.012,.008)+v3(0,0,.056)),'metal','#8d8278'),
 'engine_sign_box':(LB(J(plate(-2.50,2.13,-1.48,2.385,-.01,.075,.035,.014),box(-2.34,2.375,.0,-2.28,2.46,.04,.006),box(-1.70,2.375,.0,-1.64,2.46,.04,.006))),'black','#232022')},'hang',at=(-2.15,0,LZ))
# the door itself slides towards the galley's doorway
lf=pz(cut(DX[0]-.045,.004,DX[1]+.045,DH+.045,.10),0,.040,.006,.006); fx=lambda T:np.asarray(T)+v3(0,0,3.738)
rb=J(*[pz(cut(DX[0]+.05,y0,DX[1]-.05,y1,.02),.040,.050,.005) for y0,y1 in((.10,.50),(1.62,1.86))],*[pz(cut(DX[0]+.05,y0,DX[1]-.05,y1,.02),-.010,.0,0,.005) for y0,y1 in((.10,.50),(.60,1.02),(1.12,1.50),(1.62,1.86))])
hd=J(*[tube([(DX[0]+.085,.96,z),(DX[0]+.085,.97,z+s*.035),(DX[0]+.085,1.10,z+s*.046),(DX[0]+.085,1.23,z+s*.035),(DX[0]+.085,1.24,z)],.0115,10,4) for z,s in((.040,1),(0,-1))])
hs=J(*[on(prism([(-.03,0),(.015,0),(.055,.075),(.010,.075)],0,.0012,0,'z'),(x,.545,.0402),(1,0,0),(0,1,0),(0,0,1)) for x in np.arange(DX[0]+.06,DX[1]-.07,.085)])
GR['engine_door']=dict(movable=False,kind='slider',moves_with=None,parts=['ed_leaf','ed_ribs','ed_handle','ed_marks','ed_light'],matrix=np.eye(4).tolist())
for n,T,sk,c in(('ed_leaf',fx(lf),'rust','#8a7462'),('ed_ribs',fx(rb),'rust','#a08a76'),('ed_handle',fx(hd),'black','#1f1d1f'),('ed_marks',fx(hs),'rust','#d09a28'),('ed_light',fx(J(box(-2.30,1.545,.040,-2.00,1.565,.046,.002),box(-2.30,1.545,-.006,-2.00,1.565,0,.002))),'light_amber','#ffb040')): write0(n,T,'engine_door',sk,c)
# ================================================================ things to pick up
exec(open('/home/claude/cabin/src/engine_kit.py').read())
json.dump(dict(objects=[OB[n] for n in order],groups=GR,photo=IMG),open(B+'objects.json','w')); print('parts',len(order),'groups',len(GR),'tris',sum(OB[n]['tris'] for n in order))
