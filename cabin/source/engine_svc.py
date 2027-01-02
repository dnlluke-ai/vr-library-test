# Service points on the E-37, and small mechanisms in the drawers that open. Run at the end of engine_kit.py.
SVC=dict(fix={},tool={},mech=[])
def frame_(a,z,r):
    a=a*D2; n=v3(cos(a),sin(a),0); return v3(EX,EY,z)+n*r,v3(0,0,1),v3(sin(a),-cos(a),0),n
def at_(a,z,r): o,e1,e2,n=frame_(a,z,r); return lambda T:on(np.asarray(T,float),o,e1,e2,n)
li=lambda v:[round(float(q),5) for q in v]
def fixp(k,a,z,r,**kw): o,e1,e2,n=frame_(a,z,r); SVC['fix'][k]=dict(p=li(o),e1=li(e1),e2=li(e2),n=li(n),**kw); return o
hex_=lambda af,h0,h1,b=.0015:prism([(af/2/cos(pi/6)*cos(i*pi/3+pi/6),af/2/cos(pi/6)*sin(i*pi/3+pi/6)) for i in range(6)],h0,h1,b,'z')
mnt=[];mnb=[];mnw=[];mny=[]
def nut(k,a,z,r,af,boss,bh,h,extra=None,skin='metal',col='#b3a48f'):
    f=at_(a,z,r); mnt.append(f(J(lathe([(boss*1.25,-.02),(boss*1.25,.006),(boss,.010),(boss,bh),(0,bh)],(0,0,0),28,'z')))); o=fixp(k,a,z,r+bh,h=h)
    g=at_(a,z,r+bh); p={k+'_b':(g(J(hex_(af,0,h),lathe([(af*.30,h),(af*.30,h+.006),(0,h+.007)],(0,0,0),14,'z'))),skin,col),k+'_m':(g(box(af*.05,-.0016,h-.001,af*.52,.0016,h+.0008,.0002)),'paint_white','#e0a020')}
    for kk,v in (extra(g) if extra else {}).items(): p[k+kk]=v
    grp(k,p,'hang',at=tuple(o)); mny.append(f(box(boss*.55,-.0022,bh-.001,boss*.98,.0022,bh+.0008,.0002)))
nut('svc_coupling',170,1.335,.530,.0300,.032,.040,.030)
nut('svc_union',181,.590,.452,.0206,.024,.034,.026,skin='copper',col='#c08a4c')
nut('svc_bleed',176,2.245,.462,.0160,.019,.058,.024,lambda g:{'_n':(g(lathe([(.0045,.024),(.0035,.046),(.0022,.046),(.0022,.040),(0,.040)],(0,0,0),12,'z')),'copper','#c08a4c')})
nut('svc_trim',200,1.335,.530,.0172,.016,.036,.020,lambda g:{'_p':(g(J(box(.008,-.0016,.001,.033,.0016,.0032,.0004))),'paint_red','#d04020')})
mnb.append(at_(200,1.335,.530)(lathe([(.040,-.02),(.040,.030),(.038,.033),(0,.033)],(0,0,0),34,'z'))); mnw.append(at_(200,1.335,.5635)(J(*[rotax(box(.030,-.0008,-.0004,.0365 if i%3 else .0375,.0008 if i%3 else .0016,.0008,.0001),(0,0,1),-pi*.75+i*pi*1.5/12,(0,0,0)) for i in range(13)])))
mny.append(at_(200,1.335,.5637)(J(*[rotax(box(.0305,-.0028,-.0003,.0372,.0028,.0007,.0001),(0,0,1),-pi*.25+q*.10,(0,0,0)) for q in(-1,0,1)])))
for i,a in enumerate((146,196)): nut(f'svc_bolt_{i+1}',a,1.545,.583,.0380,.030,.020,.034)
SVC['trim']=dict(zero=-pi*.25)
# coolant pipe leaving the union
o,e1,e2,n=frame_(181,.590,.452); mcp=[tube([o+n*.045,o+n*.085,o+n*.105+v3(0,-.03,0),o+n*.100+v3(.01,-.22,.02),o+n*.085+v3(.03,-.42,.05),v3(-2.00,.20,.72),v3(-1.95,.02,.74)],.0085,10,7)]; mcp.append(torus(v3(-1.95,.012,.74),.016,.006,'y',18,6))
# ---- two boxes let into the hull: one for the power cell, one for the filter
def recess(a,z0,z1,w,r0,r1):
    f=at_(a,0,0); t=.010; mnt.append(f(J(box(z0-t,-w-t,r0,z0,w+t,r1,.003),box(z1,-w-t,r0,z1+t,w+t,r1,.003),box(z0-t,-w-t,r0,z1+t,-w,r1,.003),box(z0-t,w,r0,z1+t,w+t,r1,.003)))); mnb.append(f(box(z0,-w,r0,z1,w,r0+.0165,.001)))
fl=lambda a:at_(a,0,0)
recess(165,.805,1.125,.098,.510,.588); o,e1,e2,n=frame_(165,.965,.5265); SVC['fix']['cell']=dict(p=li(o),e1=li(e1),e2=li(e2),n=li(n))
mnb.append(fl(165)(J(*[box(.965+s*.076-.006,-.030,.526,.965+s*.076+.006,.030,.552,.003) for s in(-1,1)]))); mcp.append(fl(165)(J(*[box(.965+s*.0705-.0015,-.012,.527,.965+s*.0705+.0015,.012,.545,.0005) for s in(-1,1)])))
def lid_(k,a,z0,z1,w,r,screws,col):
    f=fl(a); hg=f(np.array([[[z0,-w-.008,r]]*3]))[0][0]; p={k+'_b':(f(J(pz(cut(z0-.008,-w-.008,z1+.008,w+.008,.014),r,r+.007,.002),pz(cut(z0+.040,-w+.030,z1-.040,w-.030,.012),r+.007,r+.011,.002),tube([(z0+.02,-w-.008,r+.002),(z1-.02,-w-.008,r+.002)],.0050,8,1),box((z0+z1)/2-.045,w-.014,r+.007,(z0+z1)/2+.045,w+.004,r+.017,.003))),'rust',col)}
    grp(k,p,'hang',at=tuple(hg)); _,e1,e2,n=frame_(a,0,0); SVC['fix'][k]=dict(p=li(hg),e1=li(e1),e2=li(e2),n=li(n),w=2*w+.016,z=[z0,z1])
    for i,(x,y) in enumerate(screws): g=lambda T:f(np.asarray(T,float)+v3(x,y,r+.007)); c=g(np.zeros((1,3,3)))[0][0]; q=f'svc_screw_{i+1}'; grp(q,{q+'_b':(g(J(lathe([(.0085,0),(.0085,.0040),(.0070,.0055),(0,.0055)],(0,0,0),18,'z'),lathe([(.0032,-.020),(.0032,0)],(0,0,0),10,'z'))),'metal','#cbbfae'),q+'_x':(g(J(box(-.0055,-.0011,.0050,.0055,.0011,.0060,.0001),box(-.0011,-.0055,.0050,.0011,.0055,.0060,.0001))),'black','#1a1616')},'hang',at=tuple(c)); SVC['fix'][q]=dict(p=li(c),n=li(n))
lid_('svc_panel',165,.805,1.125,.098,.588,[(.817,.086),(1.113,.086),(1.113,-.084),(.817,-.084)],'#8a6a44')
recess(207,.805,1.125,.098,.510,.580); lid_('svc_flap',207,.805,1.125,.098,.580,[],'#6f655c'); mny.append(fl(207)(J(*[box(.965+x-.02,.1085,.581,.965+x+.02,.1095,.588,.0003) for x in(0,)])))
o=fixp('filter',207,.965,.530); g=at_(207,.965,.530); grp('svc_filter',{'svc_filter_b':(g(J(lathe([(0,-.20),(.066,-.20),(.066,-.19)],(0,0,0),30,'z'),*[lathe([(.056,-.19+.011*i),(.066,-.1845+.011*i),(.056,-.179+.011*i)],(0,0,0),30,'z') for i in range(16)],lathe([(.056,-.012),(.072,-.010),(.072,.004),(.064,.008),(0,.008)],(0,0,0),30,'z'))),'copper','#9a7a58'),'svc_filter_l':(g(tube([(-.026,0,.006),(-.026,0,.026),(0,0,.036),(.026,0,.026),(.026,0,.006)],.0040,8,5)),'paint_red','#c04a20')},'hang',at=tuple(o))
room('e_mounts',J(*mnt),'rust','#7d6c5b'); room('e_mounts_dark',J(*mnb),'black','#262120'); room('e_mounts_marks',J(*mnw),'paint_white','#e8dcc0'); room('e_mounts_paint',J(*mny),'paint_white','#e0a020'); room('e_coolant',J(*mcp),'copper','#a8713c',crease=.5)
# ---- where each wall tool works: its tip and the way its handle points, from the tool's own origin
def tip(n,x,y,a,t,d):
    f=lambda q:A_F(rotax(np.array([[q]*3],float),(0,0,1),a,(0,0,0))+v3(x,y,.022))[0][0]; c=np.array(GR[n]['matrix'])[:3,3]; SVC['tool'][n]=dict(t=li(f(t)-c),d=li(f(d)-f((0,0,0))))
tip('wrench_large',-2.605,1.565,0,(0,.17+.40*.052,0),(0,-1,0)); tip('wrench_medium',-2.825,1.52,0,(0,.13+.40*.036,0),(0,-1,0)); tip('wrench_small',-2.875,1.50,.02,(0,.10+.40*.028,0),(0,-1,0)); tip('wrench_short',-2.50,1.66,.05,(0,.075+.40*.030,0),(0,-1,0))
tip('big_ratchet',-2.735,1.56,0,(0,.17,0),(0,-1,0)); tip('pry_bar',-2.225,1.53,.04,(0,-.212,.008),(0,1,0)); tip('hook_bar',-2.165,1.55,0,(.040,.172,.010),(0,-1,0))
c=np.array(GR['cordless_drill']['matrix'])[:3,3]; q=OB['cordless_drill_c']; lo,hi=np.array(q['min']),np.array(q['max']); k=0 if abs(lo[0]-c[0])>abs(hi[0]-c[0]) else 1; V=np.array([[float(w) for w in l.split()[1:4]] for l in open(B+'cordless_drill_c.obj') if l[:2]=='v ']); e=V[V[:,0].argmin()] if k==0 else V[V[:,0].argmax()]; SVC['tool']['cordless_drill']=dict(t=li(e-c),d=[1 if k==0 else -1,0,0])
V=np.array([[float(w) for w in l.split()[1:4]] for l in open(B+'seam_welder_w.obj') if l[:2]=='v ']); c=np.array(GR['seam_welder']['matrix'])[:3,3]; SVC['tool']['seam_welder']=dict(t=li(V[V[:,0].argmax()]-c),d=[-1,0,0])
# ---- the second power cell, already in the engine
def cell2(n):
    T=lambda P:np.asarray(P,float)+v3(-3.05,BT,1.45); grp(n,{n+'_b':(T(J(box(-.030,0,-.022,.030,.125,.022,.006),box(-.022,.125,-.014,.022,.140,.014,.003))),'black','#3a332e'),n+'_c':(T(box(-.031,.100,-.023,.031,.108,.023,.002)),'metal','#8d8072')})
cell2('power_cell_2')
# the computer's glass
f=lambda q:mo_(np.array([[q]*3],float))[0][0]; c=np.array(GR['engine_monitor']['matrix'])[:3,3]; o=f((0,.1725,.0140)); SVC['screen']=dict(p=li(o-c),x=li(f((1,.1725,.0140))-o),y=li(f((0,1.1725,.0140))-o),w=.56-.058,h=.345-.058)
# ================================================================ small mechanisms. Each is a body, a cover on a hinge or on guide rods, and working parts
def mech(D,n,u,w,a,base,cover,kids,title,text):
    m=lambda T:D['fn'](rotY(np.asarray(T,float),a)+v3(D['cx']+u,D['y']+.0005,-w)); P=lambda q:m(np.array([[q]*3],float))[0][0]; O=P((0,0,0)); put(D,n,u,w,a,base); c0=np.array(GR[n]['matrix'])[:3,3]; rec=dict(n=n,title=title,text=text,kids=[])
    for k,(parts,pv,ax,kind,val) in [('lid',cover)]+list(kids.items()):
        q=f'mk_{n}_{k}'; at=P(pv); grp(q,OrderedDict((q+'_'+i,(m(v[0]),*v[1:])) for i,v in parts.items()),'hang',at=tuple(at)); rec['kids'].append(dict(n=q,rel=li(at-c0),ax=li(P(ax)-O),k=kind,v=val))
    SVC['mech'].append(rec)
def gear(r,t,h0,h1,hub=.3):   # a spur gear about y
    pr=[]; 
    for i in range(t):
        for f_,q in((-.30,.90),(-.16,1.07),(.16,1.07),(.30,.90)): a=2*pi*(i+f_)/t; pr.append((r*q*cos(a),r*q*sin(a)))
    return J(prism(pr,h0,h1,.0004,'y'),lathe([(r*hub,h1),(r*hub,h1+.002),(r*.12,h1+.002),(r*.12,h1+.004),(0,h1+.004)],(0,0,0),16),*[lathe([(r*.13,h1),(r*.13,h1+.0006),(0,h1+.0006)],(r*.62*cos(q),0,r*.62*sin(q)),10) for q in np.arange(5)*2*pi/5])
DKM='#4a423b'; BR='#c09a55'; SVR='#b5ab9e'
def shell(x,z,h,t=.004): return J(box(-x,0,-z,x,t,z,.001),box(-x,t,-z,-x+t,h,z,.001),box(x-t,t,-z,x,h,z,.001),box(-x+t,t,-z,x-t,h,-z+t,.001),box(-x+t,t,z-t,x-t,h,z,.001))
# 1 a gearbox: lift the hinged cover and the train runs
r1,r2,r3=.026,.0135,.0200
mech(B2,'gearbox',-.085,.30,.15,{'b':(J(shell(.064,.044,.034),*[box(s*.064-.004,.004,q*.030-.006,s*.064+.004,.014,q*.030+.006,.001) for s in(-1,1) for q in(-1,1)],lathe([(0,.060),(.0055,.060),(.0055,.082),(0,.083)],(0,.017,0),14,'x')),'rust','#6a5a48'),'s':(J(*[lathe([(.0022,.004),(.0022,.026),(0,.027)],(x,0,z),10) for x,z in((-.032,.004),(.0078,.0),(.0410,.0045))]),'metal',SVR),'p':(box(-.0605,.0042,-.0405,.0605,.0052,.0405,.0002),'black','#1c1816')},
 ({'c':(J(box(-.065,.0345,-.045,.065,.0395,.045,.002),box(-.045,.0395,-.026,.045,.0425,.026,.0015),tube([(-.05,.036,-.046),(.05,.036,-.046)],.0032,8,1)),'rust','#8a7458'),'w':(box(-.030,.0424,-.016,.030,.0432,.016,.0003),'paint_white','#d0a038'),'l':(box(-.010,.033,.0445,.010,.041,.049,.0015),'gold',BR)},(0,.036,-.046),(-1,0,0),'hinge',1.95),
 {'g1':({'g':(gear(r1,24,.006,.013)+v3(-.032,0,.004),'gold',BR)},(-.032,0,.004),(0,1,0),'spin',1.0),'g2':({'g':(J(gear(r2,12,.006,.013)+v3(.0078,0,0),gear(.0095,9,.015,.022)+v3(.0078,0,0)),'metal',SVR)},(.0078,0,0),(0,1,0),'spin',-2.0),'g3':({'g':(gear(r3+.0035,21,.0155,.0215)+v3(.0410,0,.0045),'copper','#b87a48')},(.0410,0,.0045),(0,1,0),'spin',.857)},'Gearbox','Steps the turbine speed down for the ring drive. The brass wheel is the slow one.')
# 2 a twin piston pump under a cover on two rods
def piston(x): return J(lathe([(0,.040),(.0105,.040),(.0110,.042),(.0110,.053),(.0100,.056),(0,.0565)],(x,0,0),20),*[torus((x,y,0),.0110,.0007,'y',20,5) for y in(.045,.049)],box(x-.0022,.022,-.0022,x+.0022,.041,.0022,.0006))
mech(B3,'twin_pump',.07,.33,-.2,{'b':(J(box(-.050,0,-.030,.050,.006,.030,.002),*[box(s*.046-.004,.006,-.014,s*.046+.004,.030,.014,.0015) for s in(-1,1)],*[lathe([(.0125,.034),(.0150,.034),(.0150,.060),(.0125,.060),(.0125,.034)],(x,0,0),24) for x in(-.018,.018)],box(-.038,.031,-.018,.038,.035,-.0155,.0006),box(-.038,.031,.0155,.038,.035,.018,.0006)),'metal','#8d8072'),'r':(J(*[lathe([(.0022,.006),(.0022,.104),(.0034,.105),(0,.108)],(s*.042,0,q*.022),10) for s,q in((-1,-1),(1,1))]),'metal',SVR)},
 ({'c':(J(prism(cut(-.050,-.030,.050,.030,.008),.062,.066,.0015,'y'),*[box(s*.0485-.0015,.034,-.029,s*.0485+.0015,.064,.029,.0006) for s in(-1,1)],box(-.048,.034,-.0300,.048,.064,-.0275,.0006),box(-.048,.034,.0275,.048,.064,.0300,.0006),*[box(-.036+.018*i-.003,.066,-.020,-.036+.018*i+.003,.071,.020,.001) for i in range(5)]),'paint_red','#8a3a22'),'n':(J(*[lathe([(.0036,.066),(.0058,.066),(.0058,.073),(.0036,.073),(.0036,.066)],(s*.042,0,q*.022),12) for s,q in((-1,-1),(1,1))]),'gold',BR)},(0,0,0),(0,1,0),'slide',.034),
 {'crank':({'m':(J(lathe([(0,-.050),(.0035,-.050),(.0035,-.027),(0,-.027)],(0,.018,0),12,'x'),lathe([(0,.027),(.0035,.027),(.0035,.056),(0,.056)],(0,.018,0),12,'x'),lathe([(0,-.010),(.0035,-.010),(.0035,.010),(0,.010)],(0,.018,0),12,'x'),*[lathe([(0,x-.0012),(.0115,x-.0012),(.0115,x+.0012),(0,x+.0012)],(0,.018,0),20,'x') for x in(-.027,-.010,.010,.027)],lathe([(0,-.027),(.0028,-.027),(.0028,-.010),(0,-.010)],(0,.025,0),10,'x'),lathe([(0,.010),(.0028,.010),(.0028,.027),(0,.027)],(0,.011,0),10,'x')),'metal',SVR)},(0,.018,0),(1,0,0),'spin',1.6),'p1':({'m':(piston(-.018),'gold',BR)},(-.018,.018,0),(0,1,0),'stroke',[1.6,.007,0]),'p2':({'m':(piston(.018),'gold',BR)},(.018,.018,0),(0,1,0),'stroke',[1.6,.007,3.1416])},'Twin pump','Pushes coolant round the core. Two pistons take turns, so the flow never stops.')
# 3 a gyro ball: two half shells, two rings and a lit rotor
def dome(s):
    a=[(.044*cos(t),.044*sin(t)) for t in np.linspace(.03,pi/2,10)]; b=[(.040*cos(t),.040*sin(t)) for t in np.linspace(pi/2,.03,10)]; P=a+b+[a[0]]; T=lathe([(max(1e-7,r),h) for r,h in P],(0,0,0),34); T=T if s>0 else T*v3(1,-1,1)[None,None]; T=T if s>0 else T[:,::-1]; return T+v3(0,.050,0)
mech(B2,'gyro_ball',.305,.27,0,{'b':(J(dome(-1),lathe([(0,0),(.030,0),(.032,.003),(.026,.012),(0,.012)],(0,0,0),28)),'metal','#6e675f'),'r':(torus((0,.049,0),.0445,.0030,'y',36,6),'gold',BR)},
 ({'c':(dome(1),'metal','#857c72'),'b':(J(torus((0,.0525,0),.0440,.0020,'y',36,6),lathe([(.008,.093),(.007,.097),(0,.098)],(0,0,0),16)),'gold',BR)},(0,.050,-.045),(-1,0,0),'hinge',1.9),
 {'ring':({'m':(J(torus((0,.050,0),.034,.0017,'z',34,6),*[lathe([(0,a),(.0018,a),(.0018,b),(0,b)],(0,.050,0),8,'x') for a,b in((-.040,-.033),(.033,.040))]),'gold',BR)},(0,.050,0),(1,0,0),'spin',.7),'rotor':({'m':(J(lathe([(.0,-.010),(.0235,-.007),(.0255,-.004),(.0255,.004),(.0235,.007),(0,.010)],(0,.050,0),30),lathe([(0,-.030),(.0016,-.030),(.0016,.030),(0,.030)],(0,.050,0),8)),'metal',SVR),'g':(J(*[rotY(box(.0150,.0565,-.0018,.0220,.0580,.0018,.0003),q*pi/3) for q in range(6)]),'light_blue','#58d8ff')},(0,.050,0),(0,1,0),'spin',7.0)},'Gyro ball','Keeps the ship level when you let go of the stick. The rotor spins up as the shell opens.')
# 4 an injector: pull the sleeve along its rods to see the spring and the needle
coil=lambda x0,x1,r,t:tube([(x0+(x1-x0)*i/(t*10),.024+r*cos(2*pi*i/10),r*sin(2*pi*i/10)) for i in range(t*10+1)],.0012,6,1)
mech(B1,'injector',-.02,.32,1.45,{'b':(J(lathe([(0,-.072),(.016,-.072),(.022,-.066),(.022,-.046),(.018,-.044),(0,-.044)],(0,.024,0),26,'x'),*[box(x-.008,0,-.018,x+.008,.006,.018,.0015) for x in(-.058,)]),'metal','#8d8072'),'r':(J(*[lathe([(0,-.045),(.0016,-.045),(.0016,.062),(0,.062)],(0,.024+.0155*cos(q),.0155*sin(q)),8,'x') for q in(pi/2,-pi/2)],lathe([(0,.056),(.0195,.056),(.0195,.062),(.006,.070),(.0035,.082),(0,.082)],(0,.024,0),24,'x')),'metal',SVR),'f':(box(.052,0,-.014,.064,.0058,.014,.001),'metal','#8d8072')},
 ({'c':(lathe([(.0170,-.044),(.0215,-.044),(.0215,.000),(.0170,.000),(.0170,-.044)],(0,.024,0),28,'x'),'copper','#a8713c'),'g':(J(*[torus((x,.024,0),.0217,.0011,'x',28,5) for x in(-.036,-.030,-.024)]),'black','#1c1816')},(0,.024,0),(1,0,0),'slide',.050),
 {'needle':({'m':(J(lathe([(0,-.030),(.0075,-.030),(.0085,-.027),(.0085,-.020),(.0030,-.018),(.0030,.040),(.0004,.058),(0,.058)],(0,.024,0),16,'x')),'gold',BR)},(0,.024,0),(1,0,0),'stroke',[2.6,.0035,0]),'spring':({'m':(coil(-.016,.030,.0068,7),'metal','#c8beb0')},(0,.024,0),(1,0,0),'stroke',[2.6,.0016,0])},'Injector','Feeds the core in tiny pulses. Slide the sleeve back to see the spring and the needle.')
# 5 a governor: brass balls swing round under a cap
mech(E3,'governor',.165,.315,.1,{'b':(J(lathe([(0,0),(.036,0),(.038,.003),(.038,.010),(.030,.014),(.012,.015),(.010,.020),(0,.020)],(0,0,0),30),lathe([(0,.018),(.0026,.018),(.0026,.080),(0,.081)],(0,0,0),12)),'metal','#7d7266'),'r':(J(*[lathe([(.0020,.010),(.0020,.122),(.0032,.123),(0,.126)],(.033*cos(q),0,.033*sin(q)),10) for q in(0,pi)]),'metal',SVR)},
 ({'c':(J(lathe([(.0340,.016),(.0365,.016),(.0365,.070),(.0300,.084),(.0120,.091),(0,.092),],(0,0,0),34),lathe([(.0340,.0165),(.0340,.069),(.0285,.081),(0,.088)],(0,0,0),34)[:,::-1]),'glass_warm','#f0d8a8'),'b':(J(torus((0,.018,0),.0365,.0022,'y',34,6),torus((0,.070,0),.0360,.0018,'y',34,6),lathe([(.0125,.090),(.0110,.096),(0,.097)],(0,0,0),20),*[lathe([(.0030,.016),(.0055,.016),(.0055,.026),(.0030,.026),(.0030,.016)],(.0365*cos(q)*.905,0,.0365*sin(q)),12) for q in(0,pi)]),'gold',BR)},(0,0,0),(0,1,0),'slide',.030),
 {'balls':({'m':(J(lathe([(0,.072),(.007,.072),(.008,.076),(0,.079)],(0,0,0),16),lathe([(.0030,.040),(.0075,.040),(.0075,.046),(.0030,.046),(.0030,.040)],(0,0,0),16),*[ball_(.0215*cos(q),.052,.0215*sin(q),.0062,8) for q in(pi/2,-pi/2)],*[tube([(.005*cos(q),.075,.005*sin(q)),(.0215*cos(q),.052,.0215*sin(q)),(.006*cos(q),.043,.006*sin(q))],.0011,6,1) for q in(pi/2,-pi/2)]),'gold',BR)},(0,0,0),(0,1,0),'spin',3.0)},'Governor','Stops the core from running away. The faster it turns, the further the balls swing out.')
json.dump(SVC,open('/home/claude/cabin/out/svc_e.json','w'))
