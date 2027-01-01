# Packs the creatures for the page: a light mesh for the hologram and a portrait each, into life/
import numpy as np, pickle, os, sys, json; sys.path.insert(0,'/home/claude/cabin/src'); import life, fast_simplification as fs; from scipy.spatial import cKDTree; from PIL import Image, ImageEnhance
O='/home/claude/cabin/life/'; os.makedirs(O,exist_ok=True); T=9000; idx=[]
def pack(name,M):
    V0=np.vstack([m['V'] for m in M]); lo,hi=V0.min(0),V0.max(0); c=(lo+hi)/2; r=max(np.hypot(V0[:,0]-c[0],V0[:,2]-c[2]).max()/.19,(hi[1]-lo[1])/2/.235); tot=sum(len(m['F']) for m in M); out=[];b=0
    for m in M:
        V,F=m['V'],m['F']; want=max(20,int(len(F)*min(1,T/tot*(1.0 if len(F)<3000 else .8))))
        if m.get('flat') or len(F)<40: v,f=V,F
        else: 
            u,inv=np.unique(np.round(V,5),axis=0,return_inverse=True); g=inv.reshape(-1)[F]; g=g[(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2])]; v,f=fs.simplify(u.astype(np.float32),g.astype(np.int32),target_count=min(want,len(g)),agg=4) if want<len(g) else (u,g)
        k=cKDTree(V).query(v)[1]; C=m['C'][k]; G=m['G'][k]; n=np.zeros_like(v,dtype=float); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,j],fn) for j in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; out.append((v,n,C,G,f+b)); b+=len(v)
    V=(np.vstack([o[0] for o in out])-c)/r; N=np.vstack([o[1] for o in out]); C=np.vstack([o[2] for o in out]); G=np.concatenate([o[3] for o in out]); F=np.vstack([o[4] for o in out]); assert len(V)<65536 and np.abs(V).max()<.5
    a=np.zeros((len(V),),dtype=[('p','<i2',4),('n','i1',4),('c','u1',4)]); a['p'][:,:3]=np.round(V*65000).astype('i2'); a['n'][:,:3]=np.round(N*127).astype('i1'); a['c'][:,:3]=np.round(np.clip(C,0,1)*255).astype('u1'); a['c'][:,3]=np.round(np.clip(G/3,0,1)*255).astype('u1')
    open(O+name+'.bin','wb').write(np.array([len(V),F.size],'<u4').tobytes()+a.tobytes()+F.astype('<u2').tobytes()); print(name,len(V),len(F),round(os.path.getsize(O+name+'.bin')/1e3),'KB',V.min(0).round(2),V.max(0).round(2))
# what the probe brings back that is not alive: four stand-ins for the hologram
def things():
    cr=lambda *a,**k:life.crystal(*a,**k); rs=np.random.default_rng(3); X=[cr((0,-.5,0),(.05,1,.02),.20,1.15,'#e8f4ff',.4,6,1)]
    for i in range(11): a=i*2.4; X.append(cr((.14*np.cos(a),-.5,.14*np.sin(a)),(np.cos(a)*(.3+.06*i),1,np.sin(a)*(.3+.06*i)),.10+.04*rs.random(),.45+.5*rs.random(),'#cfe4ff',.25,6,i+5))
    b=life.Body().ell((0,0,0),(.55,.42,.50),'#b8a898',k=.1).ell((.25,.15,.1),(.30,.28,.3),'#c8b8a8',k=.1); R=[b.mesh((-.8,-.7,-.8),(.85,.75,.8),.03,lambda P:.16*(life.fbm(P,2.5)-.5)+.05*(life.noise(P,9)-.5),lambda V,C,G:((C*(.5+1.0*life.fbm(V,5))[:,None]),1.3*life.ss(.74,.8,life.noise(V,7))))]
    a=np.linspace(0,2*np.pi,60); L=[life.sweep([(.55*np.cos(x),.55*np.sin(x),0) for x in a],(.07,.07),'#d8b070',0,8),life.sweep([(.36*np.cos(x),0,.36*np.sin(x)) for x in a],(.035,.035),'#8fe0ff',1.0,7),life.ball((0,0,0),.16,'#fff0d0',1.5,16)]+[life.ball((.55*np.cos(q),.55*np.sin(q),0),.11,'#a87840',0,10) for q in np.arange(5)*2*np.pi/5]
    S=[life.ball((0,0,0),(.30,.44,.30),'#c8a070',.05,20)]+[life.sweep([(.29*np.cos(q)*np.sin(t),.45*np.cos(t),.29*np.sin(q)*np.sin(t)) for t in np.linspace(.1,3.0,9)],(.01,.04,.01),'#ffdca0',.5,6) for q in np.arange(9)*2*np.pi/9]+[life.sweep([(0,.42,0),(.05,.62,.02),(.22*np.cos(q),.80,.22*np.sin(q))],(.03,.02,.006),'#e0f0c0',.6,6) for q in np.arange(5)*1.257]
    return dict(t_crystal=X,t_rock=R,t_relic=L,t_seed=S)
for n in life.ORDER: pack(n,pickle.load(open(life.OUT+n+'.pkl','rb')))
for n,M in things().items(): pack(n,M)
for n in life.ORDER:
    p=life.OUT+'im_'+n+'.png'
    if os.path.exists(p): im=Image.open(p).convert('RGB'); a=np.asarray(im,float)/255; k=np.clip(.40/np.percentile(a.mean(-1),88),1,1.5); im=Image.fromarray((np.clip(a*k,0,1)**.92*255).astype('u1')); ImageEnhance.Color(im).enhance(1.12).save(O+n+'.webp',quality=82,method=6)
