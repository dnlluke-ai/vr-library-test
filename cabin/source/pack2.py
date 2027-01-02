# Packs the galley and the lab: python3 pack2.py G|L. Borrows the cabin packer's tools and its handling of movable things.
import sys; sys.path.insert(0,'/home/claude/cabin/src'); import rooms
RM=sys.argv[1]; CF=getattr(rooms,RM); src=open('/home/claude/cabin/src/pack.py').read()
head=src[:src.index('# ---------------------------------------------------------------- the fixed room')].replace("D='/home/claude/vr-parts2/'","D=CF['D']").replace("O=C+'out/'","O=CF['O']").replace("np.array([0,1.2,-1.8])","EYE")
EYE=None; exec(head); KIT=json.load(open(C+'out/kit_e.json')) if RM=='E' else KIT; EYE=np.array(CF['CAM'],float); Q=9/32767; qs=rooms.__dict__
SK.update(bone=('ceramic',.16,.8,0),plastic_violet=('plastic',.25,.6,0),notes=('plastic',.3,1,0))
SK['leather']=('leather',.34,.60,0)
FIX={n:g for g,l in enumerate(CF['GROUPS']) for n in l if n not in CF['PROXY'] and n not in CF['SCREENS'] and n not in CF['GLASS']}
LAMPS=[('table_lantern','table_lantern_glow',13),('wall_lantern','wall_lantern_glow',14)] if RM=='G' else [('amber_geode','amber_geode',16),('violet_crystal','violet_crystal',17),('glow_egg','glow_egg',18)] if RM=='L' else [('engine_lantern','engine_lantern_glow',20)]
LAMP={g:i for g,_,i in LAMPS}; GEM={'amber_geode':3,'violet_crystal':5,'glow_egg':3}; GREEB=CF['GREEB']
SCREEN2={'g_monitor_screen':(0,920,620,540),'l_screen':(0,0,2048,901),'tablet_island_screen':(640,920,600,410),'tablet_counter_screen':(1260,920,600,410),'tablet_shelf_screen':(640,920,600,410),'engine_monitor_screen':(0,1470,640,366),'e_scope_1':(660,1470,330,220),'e_scope_2':(660,1700,330,220),'data_slate_1_screen':(0,1846,300,196),'data_slate_2_screen':(310,1846,300,196)}; SCREEN=SCREEN2
def screens(n,g,M=None):
    P,N,_,F=read(n); c=SCREEN2[n]; u,_=panel_uv(P,np.ones(len(P),bool),N,F); uv=np.stack([(c[0]+2+u[:,0]*(c[2]-4))/2048,(c[1]+2+u[:,1]*(c[3]-4))/2048],1)
    if M is not None: P=(P-M[:3,3])@M[:3,:3]; N=N@M[:3,:3]
    emit(n,'screen2',P,N,1,255,0,0,1,1,(3 if RM=='L' else 4) if RM!='G' and g=='fixed' else 19,uv,np.zeros((len(P),2)),F,g=g,**({} if M is not None else dict(q=Q)))
# ---------------------------------------------------------------- the fixed room
Z=np.load(O+'room.npz',allow_pickle=True); P3=Z['P'].astype(float); P3=np.stack([P3[...,0],P3[...,2],-P3[...,1]],-1); U3=Z['U']; pt=Z['part']; names=[str(n) for n in Z['names']]
_f=np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]); _f/=np.linalg.norm(_f,axis=1,keepdims=True)+1e-12; _k=np.ones(len(P3),bool)
for _i,_n in enumerate(names): _m=pt==_i; _k[_m]=~gone(_n,P3[_m].mean(1),_f[_m])
P3,U3,pt=P3[_k],U3[_k],pt[_k]
fn=np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]); fl=np.linalg.norm(fn,axis=1); ok=(fl>1e-10)&~np.isin(pt,[i for i,n in enumerate(names) if n=='l_leds']); P3,U3,pt,fn,fl=P3[ok],U3[ok],pt[ok],fn[ok],fl[ok]; fu=fn/fl[:,None]
key=np.unique(np.concatenate([np.round(P3.reshape(-1,3),4),np.repeat(pt,3)[:,None]],1),axis=0,return_inverse=True)[1].reshape(-1); cn=np.repeat(np.arange(len(P3)),3); N3=np.zeros((len(key),3)); o=np.argsort(key); s=np.r_[0,np.flatnonzero(np.diff(key[o]))+1,len(o)]
SM={'g_booth_seat':.35,'g_booth_back':.35,'l_soil':.1}; cr_=np.array([SM.get(names[p],.80) for p in pt])
for a,b in zip(s[:-1],s[1:]): c=o[a:b]; f=cn[c]; N3[c]=((fu[f]@fu[f].T)>cr_[f][:,None])@fn[f]
N3/=np.linalg.norm(N3,axis=1,keepdims=True)
PP=P3.reshape(-1,3); fN=np.repeat(fu,3,0); parts=np.repeat(pt,3); col=np.zeros((len(PP),3)); lay=np.zeros(len(PP)); rou=np.zeros(len(PP)); met=np.zeros(len(PP)); uv=np.zeros((len(PP),2)); rs=np.random.default_rng(3)
for i,n in enumerate(names):
    m=parts==i
    if not m.any(): continue
    t,ti,r,me=SK[OB[n]['skin']]; lay[m]=LI[t]; rou[m]=r; met[m]=me; col[m]=srgb({'g_splash':'#625a53','g_booth_seat':'#553424','g_booth_back':'#553424'}.get(n,OB[n]['color'])); uv[m]=boxuv(PP[m],fN[m],ti)
    if OB[n]['skin']=='rust': wq=np.repeat(wear(PP[m].reshape(-1,3,3),0),3); col[m]=col[m]*(1+.75*wq)[:,None]; met[m]=met[m]+.35*wq
    k,lab=comps(PP[m],np.arange(m.sum()).reshape(-1,3))
    if 1<k<140 and any(w in n for w in('panel','plates','splash','doors','fronts')): col[m]*=(1+rs.uniform(-.16,.13,k))[lab][:,None]; uv[m]+=rs.uniform(0,3,(k,2)).round(2)[lab]
# split in two when one piece would hold too many corners
half=np.zeros(len(P3),bool) if len(P3)*3<60000 else P3.mean(1)[:,2]>np.median(P3.mean(1)[:,2])
for h in((False,True) if half.any() else (False,)):
    t=half==h; v=np.repeat(t,3); emit('room_'+RM+str(int(h)),'room',PP[v],N3[v],1,col[v],met[v],lay[v],rou[v],0,15,uv[v],U3[t].reshape(-1,2),np.arange(v.sum()).reshape(-1,3),q=Q); print('room verts',meshes[-1]['v'][1],'tris',meshes[-1]['i'][1]//3)
# wall faces that only show through the gaps between plates: kept, but dark, so no stars peek in
bp=[];bn=[];bf=[];bo_=[];b=0
for i,n in enumerate(names):
    if n not in('g_right_wall','g_left_low','g_left_top','g_ceiling','g_floor','g_far','g_near','g_window_wall','g_counter_body','l_walls','l_floor','l_ceiling','l_near','l_back_body','l_left_body','l_island_body','e_walls','e_floor','e_ceiling','e_near','e_bench_body','e_far_body','e_engine','e_clamps','e_throat'): continue
    P,_,_,F=read(n); t=P[F]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(c,axis=1); g=ar>1e-8; t=t[g]; c=c[g]/ar[g][:,None]
    kc=P3[pt==i].mean(1); kn=fu[pt==i]
    for q in range(len(t)):
        if n.endswith(('wall','walls','low','top','ceiling','floor','far','near')) and ((EYE-t[q].mean(0))*c[q]).sum()<=0: continue
        same=(kn@c[q]>.999)&(np.abs((kc-t[q][0])@c[q])<1e-3) if len(kc) else np.zeros(0,bool); cov=0
        if same.any(): e0,e1=t[q][1]-t[q][0],t[q][2]-t[q][0]; w=kc[same]-t[q][0]; A=np.array([[e0@e0,e0@e1],[e0@e1,e1@e1]]); uvb=np.linalg.solve(A,np.stack([w@e0,w@e1])); cov=((uvb>-1e-3).all(0)&(uvb.sum(0)<1.001)).sum()
        if cov: continue
        bp.append(t[q]-c[q]*.0006); bn.append(np.repeat(c[q][None],3,0)); bf.append([b,b+1,b+2]); bo_+=[n in('e_engine','e_clamps')]*3; b+=3
if b: P=np.concatenate(bp); own=np.array(bo_,bool); BN=np.concatenate(bn); emit('seams_'+RM,'obj',P,BN,np.where(own,.85,.22),np.where(own[:,None],srgb('#4c4540'),np.array([46,40,38])),np.where(own,.3,0.),np.where(own,LI['rust'],LI['wall']),np.where(own,.85,1.),0,15,np.where(own[:,None],boxuv(P,BN,.85),0),np.zeros((len(P),2)),np.array(bf),q=Q,g='fixed'); print('seam faces',b//3)
gq=[[] for _ in range(8)]; b=0
for n in OB:
    if n not in GREEB: continue
    P,N,_,F=read(n); t_,ti,r,me=SK[OB[n]['skin']]; q_=len(P)
    for k_,v_ in enumerate((P,N,np.repeat(srgb(OB[n]['color'])[None],q_,0),np.full(q_,me),np.full(q_,LI[t_]),np.full(q_,r),boxuv(P,N,ti),F+b)): gq[k_].append(v_)
    b+=q_
gq=[np.concatenate(v_) for v_ in gq]; emit('fittings_'+RM,'obj',gq[0],gq[1],.72,gq[2],gq[3],gq[4],gq[5],0,15,gq[6],np.zeros((b,2)),gq[7],q=Q,g='fixed'); print('fittings',b,len(gq[7]))
em=[[] for _ in range(6)]; b=0; WARM=np.sqrt(np.array([.95,.60,.45]))
for n,g in FIX.items():
    P,N,_,F=read(n); c_=srgb(OB[n]['color'])*(WARM if OB[n]['skin']=='light_amber' else 1)
    em[0].append(P);em[1].append(N);em[2].append(np.repeat(c_[None],len(P),0));em[3].append(np.full(len(P),g));em[4].append(F+b);em[5].append(np.full(len(P),{'l_holo_ring':.8}.get(n,.8)));b+=len(P)
if RM=='L': P,N,_,F=read('l_leds'); em[0].append(P);em[1].append(N);em[2].append(np.repeat(srgb('#ffb060')[None],len(P),0));em[3].append(np.full(len(P),15));em[4].append(F+b);em[5].append(np.full(len(P),.5))
P=np.concatenate(em[0]); emit('glow_'+RM,'obj',P,np.concatenate(em[1]),1,np.concatenate(em[2]),0,LI['plastic'],1,np.concatenate(em[5]),np.concatenate(em[3]),np.zeros((len(P),2)),np.zeros((len(P),2)),np.concatenate(em[4]),q=Q,g='fixed')
for n in CF['SCREENS']: screens(n,'fixed')
gp=[];gf=[];gn=[];gc=[];b=0
for n in CF['GLASS']: P,N,_,F=read(n); gp.append(P);gn.append(N);gf.append(F+b);gc.append(np.repeat(srgb(OB[n]['color'])[None],len(P),0));b+=len(P)
if gp: P=np.concatenate(gp); emit('panes_'+RM,'glass',P,np.concatenate(gn),1,np.concatenate(gc),0,0,.1,0,15,np.zeros((len(P),2)),np.zeros((len(P),2)),np.concatenate(gf),q=Q,g='fixed')
i=src.index('def thin(h,lim)'); exec(src[i:src.index('# ---------------------------------------------------------------- fixed colliders')])
# ---------------------------------------------------------------- plain solid shapes for the physics, drawn in the room's own frame then swung round
stat=[]; soft=[]; tri=[]; SET={}
def S(n,x0,y0,z0,x1,y1,z1,sf=0): b=[round(float(v),4) for v in(-x1,y0,-z1,-x0,y1,-z0)]; stat.append([n,b]); (soft.append(b) if sf else 0)
def Cy(n,x,z,y0,y1,r): stat.append([n,[round(float(v),4) for v in(-x,-z,y0,y1,r)]])
def Hu(n,pts): stat.append([n,[round(float(v),4) for p in pts for v in(-p[0],p[1],-p[2])]])
if RM=='G':
    cy=.905
    S('floor',-1.8,-1,-3.95,1.6,0,-.05); S('ceiling',-1.8,2.2,-3.95,1.6,2.6,-.05); S('left',-1.9,0,-3.9,-1.6,.98,-.1); Hu('window wall',[(x,y,z) for z in(-.1,-3.7) for x,y in((-1.60,.98),(-1.32,1.95),(-1.95,1.95),(-1.95,.98))]); S('left top',-1.9,1.95,-3.7,-1.32,2.3,-.1); S('right',1.30,0,-3.9,1.6,2.3,-.1)
    for s in(1,-1): a=lambda p,q:(min(s*p,s*q),max(s*p,s*q)); x0,x1=a(.56,1.7); S('near',x0,0,-.20,x1,2.3,-.10); x0,x1=a(.68,1.7); S('arch',x0,0,-.50,x1,2.3,-.20); x0,x1=a(.435,1.7); S('far',x0,0,-3.84,x1,2.3,-3.62)
    S('near top',-.6,2.14,-.5,.6,2.3,-.1); S('far top',-.45,1.98,-3.84,.45,2.3,-3.62)
    S('booth seat',-1.6,0,-3.42,-.94,.488,-.70,1); S('booth seat 2',-.95,0,-3.42,-.70,.488,-2.96,1); S('booth back',-1.6,.48,-3.5,-1.385,.925,-.70,1); S('booth back 2',-1.6,.48,-3.6,-.70,.925,-3.38,1)
    [S('table',-.60-.402*math.cos(a),.66,-1.95-.402*math.sin(a),-.60+.402*math.cos(a),.7425,-1.95+.402*math.sin(a)) for a in(.25,.52,.785,1.05,1.32)]; Cy('table leg',-.60,-1.95,0,.70,.075); Cy('table foot',-.60,-1.95,0,.05,.20); soft.append([.60-.30,0,1.95-.30,.60+.30,.744,1.95+.30])
    S('counter',.64,0,-3.62,1.3,cy,-2.87,1); S('counter 2',.64,0,-2.27,1.3,cy,-.66,1); S('sink front',.64,0,-2.88,.722,cy,-2.26,1); S('sink back',1.118,0,-2.88,1.3,cy,-2.26,1); S('sink',.7,0,-2.88,1.13,cy-.285,-2.26)
    S('burner',.865,cy,-1.255,1.075,cy+.0578,-1.045); S('burner 2',.96,cy,-1.445,1.08,cy+.0578,-1.325); S('stove',.70,cy,-1.50,1.16,cy+.014,-.92); S('spice shelf',1.13,1.27,-1.62,1.3,1.345,-.72); S('open shelf',.94,1.76,-1.47,1.3,1.835,-.52); S('uppers',.93,1.665,-2.91,1.3,2.18,-1.49); S('oven',.90,1.565,-3.57,1.3,1.98,-2.96); S('left shelf',-1.35,1.89,-3.55,-1.055,1.958,-.56); S('bracket',-1.47,1.235,-.66,-1.28,1.255,-.53)
    CUP='fruit_bowl'
elif RM=='E':
    exec(open('/home/claude/cabin/src/engine_solid.py').read()); CUP=None
else:
    c=.92; S('floor',-3,-1,-8.6,3,0,-3.7); S('ceiling',-3,2.48,-8.6,3,2.9,-3.7); S('left',-3,0,-8.6,-2.7,2.6,-3.7); S('right',2.8,0,-8.6,3.1,2.6,-3.7); S('back',-3,0,-8.6,3,2.6,-8.3)
    for s in(1,-1): a=lambda p,q:(min(s*p,s*q),max(s*p,s*q)); x0,x1=a(.435,3); S('near',x0,0,-3.86,x1,2.6,-3.70); x0,x1=a(.72,1.26); S('arch',x0,0,-4.35,x1,2.6,-3.97)
    S('near top',-.45,1.98,-3.86,.45,2.6,-3.70)
    S('left top',-2.7,c-.05,-8.3,-1.96,c,-4.38,1); S('left body',-2.7,0,-6.12,-2.0,c-.05,-5.36,1); S('left body 2',-2.7,0,-8.3,-2.0,c-.05,-6.62,1); S('left wall',-2.7,0,-5.02,-2.02,c-.05,-4.96); S('left wall 2',-2.7,0,-4.44,-2.02,c-.05,-4.39); [S('bay',-2.7,0,z0,-2.02,.085,z1) for z0,z1 in((-4.96,-4.44),(-5.36,-5.02),(-6.62,-6.12))]
    S('back counter',-1.33,0,-8.3,2.8,c,-7.72,1); S('island top',-1.28,c-.10,-6.78,1.06,c,-5.38,1)
    for q in((-1.17,-6.68,-.56,-5.475),(.02,-5.98,.74,-5.475),(.02,-6.68,.95,-6.36),(-.56,-6.68,.02,-6.62),(.74,-5.56,.96,-5.45)): S('island',q[0],0,q[1],q[2],c-.1,q[3],1)
    S('island bay',.02,0,-6.38,.95,.09,-5.9)
    S('plant tank',-2.66,c,-6.13,-2.02,1.745,-4.50); S('shelf',-2.7,1.17,-7.86,-2.28,1.24,-6.28); S('shelf 2',-2.7,1.53,-7.86,-2.28,1.60,-6.28)
    z=-8.3; S('cab back',1.1,.9,z,2.5,2.1,z+.012); S('cab l',1.1,.92,z,1.165,2.06,z+.40); S('cab r',2.455,.92,z,2.51,2.06,z+.40); S('cab top',1.1,2.015,z,2.5,2.06,z+.40); S('cab floor',1.16,.90,z,2.46,.980,z+.37); S('cab shelf',1.16,1.23,z,2.46,1.29,z+.36); S('cab shelf 2',1.16,1.56,z,2.46,1.62,z+.36)
    Cy('jar',2.20,-6.95,0,2.5,.42); Cy('plinth',-.02,-6.22,c,c+.058,.205); S('pillar',-1.70,0,-8.3,-1.34,2.5,-8.04); S('pillar 2',2.5,0,-8.3,2.8,2.5,-8.0); S('box',2.69,1.15,-5.05,2.8,1.75,-4.62)
    CUP=None
KHULL={d['n']:d['hull'] for d in KIT['drawers']}; KHULL.update({g:[[-.0225,-.0245,-.001,.0225,.0245,.007]] for w in KIT['switches'] for g in w['r']}); KHULL.update({'switch_'+w['n']:[[-.046,-.075,-.004,.046,.075,.008]] for w in KIT['switches']}); KHULL.update(drawer_holes=[],drawer_holes_e=[],sink_basin=[],engine_frame=[]); KHULL.update({f'slide_{k}':[[-.0195,0,-.003,.0195,.105,.003]] for k in range(19)}); KHULL.update(slide_rack=[[-.06,0,-.14,.06,.036,.14]])
KHULL.update({g:[] for g in G if g.startswith(('svc_','mk_'))}); KITN={i for d in KIT['drawers'] for i in d['items']}; NOSH=KITN|set(KHULL)
body=src[src.index('# ---------------------------------------------------------------- movable things'):src.index('# the flight computer: where')]
def sw(a,b):
    global body
    assert a in body,a[:70]; body=body.replace(a,b)
sw("if g in('room','window_c','window_l','window_r'): continue","if g in('room','window_b'): continue"); sw("np.where(z['back']==2,LI['braid'],LI[t_])","np.where(z['back']==2,LI['braid'],np.where(z['back']>=3,20+np.maximum(z['back'].astype(int),3)-3,LI[t_]))")
sw("'velvet':'velvet'}","'velvet':'velvet','knit':'knit'}"); sw("if g=='door': M=np.eye(4); loc=W","slider=Gr['kind']=='slider'"); sw("g in('crate','trunk','door')","(slider or g.startswith(('case','top_case','lab_case','parts_case','floor_case','tall_can','engine_frame')))"); sw("elif g!='door':","elif not slider:"); sw("or Gr['kind']=='hang': rec['hung']=1","or Gr['kind'] in('hang','picture'): rec['hung']=1")
sw("if t_=='badges':","if sk=='notes': emit(n,'page',Pl,Nl,ao,255,0,0,1,0,15,np.stack([(1004+UV[:,0]*992)/2048,(1344+UV[:,1]*692)/2048],1),ex,F,g=g); cc.append(Pl); continue\n        if t_=='badges':")
sw("keyboard_nav_keys=.12,orb_ring=.8).get(n,.8); lid=LAMP.get(g,5 if sk=='keys' else 15)","keyboard_nav_keys=.12,orb_ring=.8).get(n,.45 if sk=='light_vial' else .8); lid=LAMP.get(g,2 if n.endswith('_strip') else 19)"); sw("not g.startswith(('armillary'","not g.startswith(('case','top_case','lab_case','armillary'"); sw("if g=='smoke_jar': rec['m'][12]-=.055\n","if g==CUP: rec['hull']=bowl(rec)\n    if g=='sample_dock': rec['hull']=[[-.10,0,-.10,.10,.038,.10],[-.075,.232,-.075,.075,.312,.075],[-.05,.31,-.05,.05,1.56,.05],[-.072,.03,-.060,-.053,.24,-.044],[.053,.03,-.060,.072,.24,-.044]]\n    if g=='analyser': rec['hull']=[[-.125,0,-.125,.125,.046,.115],[-.045,.04,-.11,.045,.36,-.068],[-.045,.318,-.11,.045,.366,.064],[-.034,.276,-.034,.034,.32,.034]]\n    if g.startswith('sample_') and g[7:].isdigit(): rec['hull']=[[0,0,0,.172,.037]]\n    if g in KHULL: rec['hull']=KHULL[g]\n    if g.startswith('rack_'): w=rec['hi'][0]; rec['hull']=[[-w,0,-.03,w,.016,.03],[-w,0,-.03,-w+.012,.07,.03],[w-.012,0,-.03,w,.07,.03],[-w,.058,-.028,w,.07,-.018],[-w,.058,.018,w,.07,.028]]\n")
sw("; dn+=1","; dn+=0 if g in NOSH or g in('sample_1','sample_2','sample_3') else 1")   # the four canisters share one shadow
def bowl(rec):   # a real hollow bowl, so the fruit sits inside it
    h=[[0,0,0,.014,.062]]; n=10
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; p=[]
        for t in(a,b):
            for r,y in((.055,.0),(.060,.022),(.098,.052),(.136,.092),(.140,.088),(.108,.040)): p+=[round(r*math.cos(t),4),y,round(r*math.sin(t),4)]
        h.append(p)
    return h
exec(body)
for r in groups:
    if r.get('dec'): r['dec'][0]+=150 if RM=='G' else 200 if RM=='L' else 250
if RM=='L':
    c_=[r['dec'][0] for r in groups if r['n']=='sample_1'][0]
    for r in groups:
        if r['n'] in KITN and r.get('dec'): r['dec'][0]=c_   # small things share one round shadow
        elif r['n'] in KHULL: r.pop('dec',None)
if RM=='E':
    for r in groups:
        if r['n'] in KITN or r['n'] in KHULL: r.pop('dec',None)
lamps=[]
for g,p,i in LAMPS: P=read(p)[0]; M=np.array(G[g]['matrix']); c=((P.min(0)+P.max(0))/2-M[:3,3])@M[:3,:3]; lamps.append(dict(g=g,at=c.round(3).tolist(),r=round(float(np.ptp(P,axis=0).max()/2),3),id=i))
halo=[]
for n,g in FIX.items():
    P,_,_,F=read(n); k,lab=comps(P,F)
    for q in range(k): p=P[lab==q]; halo.append([g,*((p.min(0)+p.max(0))/2).round(3).tolist(),*(np.ptp(p,axis=0)).round(3).tolist()])
# the soft shadows join the cabin's on one taller sheet
A=cv2.imread(T+'decals.png',0); sheet=np.full((1920,640),255,np.uint8); sheet[:len(A)]=A[:1920]; o_=dict(G=960,L=1280,E=1600)[RM]; sheet[o_:o_+320]=decal[:320]; cv2.imwrite(T+'decals.png',sheet); assert dn<=50,dn
s_=RM.lower(); json.dump(dict(meshes=meshes,groups=groups,lamps=lamps,halo=halo,stat=stat,soft=soft,tri=tri,**({'kit':dict(drawers=KIT['drawers'],switches=KIT['switches'])} if RM!='G' else {}),**({'svc':json.load(open(C+'out/svc_e.json'))} if RM=='E' else {})),open(C+f'out/man_{s_}.json','w'),separators=(',',':')); open(C+f'out/geo_{s_}.bin','wb').write(b''.join(buf)+b''.join(idx)); json.dump(dict(v=vn,i=inn),open(C+f'out/geo_{s_}.json','w'))
print('verts',vn,'tris',inn//3,'meshes',len(meshes),'groups',len(groups),'decals',dn,'MB',(vn*28+inn*2)/1e6)
