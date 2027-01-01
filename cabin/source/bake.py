# Bakes the cabin lighting: one mono lightmap per light group, a probe grid for movable things, and reflection panoramas.
import sys; sys.path.insert(0,'/home/claude/cabin/src')
import bpy,json,sys,os,math,random,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CF=getattr(__import__('rooms'),os.environ['ROOM']) if os.environ.get('ROOM') else None
D='/home/claude/vr-parts2/'; O='/home/claude/cabin/out/'
RES=int(os.environ.get('RES',2048)); SPP=int(os.environ.get('SPP',96))
man=json.load(open(D+'objects.json'))
GROUPS=[['bulkhead_left_light','bulkhead_right_light','door_lamp','airlock_light'],['left_shelf_lights','right_shelf_lights'],
 ['counter_lights','bed_light','counter_panel_lights'],['window_center_glass','window_left_glass','window_right_glass'],
 ['neon_sign','header_lights'],['console_screen','console_side_screens','console_keys']]
GAIN={'airlock_light':.6,'neon_sign':3,'console_keys':.6,'bed_light':.8}
EM={n:g for g,l in enumerate(GROUPS) for n in l}
GREEB={'gx_hoses','gx_cables','gx_gauges','gx_dials','gx_needles','gx_hooks','left_pipes','right_pipes','ceiling_pipes','left_bolts','right_bolts','door_bolts','left_vents','right_vents','door_vents','counter_cables','counter_grille','desk_studs','desk_handles','gx_under_left','gx_under_right','bulkhead_left_ribs','bulkhead_right_ribs','left_brackets','right_brackets','bed_trim','door_rail','gx_arm','gx_mouse_pad'}
SKIP=set(EM)|GREEB|{'console_front_keys','door_pad_light','gx_leds'}
PROXY=set(); WIN=3
if CF: D,O,GROUPS,GAIN,GREEB,PROXY,WIN=[CF[k] for k in('D','O','GROUPS','GAIN','GREEB','PROXY','WINDOW')]; os.makedirs(O,exist_ok=True); EM={n:g for g,l in enumerate(GROUPS) for n in l}; SKIP=set(EM)|GREEB|set(CF['SCREENS']); man=json.load(open(D+'objects.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def lin(h): return [(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)]
def read(o):
    V=[];F=[]
    for l in open(D+o['file']):
        if l[:2]=='v ': x,y,z=map(float,l.split()[1:4]); V.append((x,-z,y))
        elif l[:2]=='f ': F.append([int(q.split('/')[0])-1 for q in l.split()[1:4]])
    return V,F
def mat(name,col,e=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial')
    if e is None: s=nt.nodes.new('ShaderNodeBsdfDiffuse'); s.inputs[0].default_value=(*col,1)
    else: s=nt.nodes.new('ShaderNodeEmission'); s.inputs[0].default_value=(1,1,1,1); s.inputs[1].default_value=0
    nt.links.new(s.outputs[0],out.inputs[0]); im=nt.nodes.new('ShaderNodeTexImage'); im.name='T'; nt.nodes.active=im; return m
objs={}
static=[o for o in man['objects'] if o['group'] in('room','window_c','window_l','window_r','window_b') and not(CF and o['name'] in CF['GLASS'] and o['name'] not in EM)]
rnd=random.Random(1)
eyes=[Vector((rnd.uniform(-2,2),rnd.uniform(.2,3.5),rnd.uniform(.05,2.1))) for _ in range(260)]+[Vector((rnd.uniform(-.5,.5),rnd.uniform(-.9,-.15),rnd.uniform(.2,2.1))) for _ in range(30)]
if CF: eyes=[Vector((rnd.uniform(a,b_),-rnd.uniform(e,f),rnd.uniform(c,d))) for a,b_,c,d,e,f in CF['EYES'] for _ in range(300)]
allV=[];allF=[]
for o in static:
    if 'glass' in o['name'] or o['name'] in PROXY: continue
    V,F=read(o); b=len(allV); allV+=[Vector(v) for v in V]; allF+=[[i+b for i in f] for f in F]
bvh=BVHTree.FromPolygons(allV,allF)
eyes=[e for e in eyes if all(bvh.ray_cast(e,d)[3] is None or bvh.ray_cast(e,d)[1].dot(d)<0 for d in(Vector((0,0,1)),Vector((1,0,0)),Vector((0,1,0))))]
print('eyes',len(eyes))
def seen(p,n):
    q=p+n*.004
    for e in eyes:
        d=e-q; L=d.length
        if d.dot(n)<=0: continue
        if bvh.ray_cast(q,d/L,L)[0] is None: return True
    return False
def link(ob): sc.collection.objects.link(ob); return ob
room=bmesh.new(); part=room.faces.layers.int.new('part'); kept=0; tot=0; mats=[]; me_room=bpy.data.meshes.new('room')
for i,o in enumerate(static):
    if o['name'] in SKIP: continue
    V,F=read(o); vs=[room.verts.new(v) for v in V]; mi=len(mats); mats.append(mat(o['name'],[min(.75,c*1.5) if o['skin'] in('copper','metal') else c for c in lin(o['color'])]))
    for f in F:
        a,b,c=[Vector(V[k]) for k in f]; n=(b-a).cross(c-a); A=n.length
        if A<1e-10: continue
        n.normalize(); tot+=1; cc=(a+b+c)/3; pts=[cc]+[cc*.25+k*.75 for k in(a,b,c)]
        if A>.05: pts+=[a*u+b*v+c*(1-u-v) for u,v in((.6,.2),(.2,.6),(.2,.2),(.45,.45),(.1,.45),(.45,.1))]
        if any(seen(p,n) for p in pts):
            try: fc=room.faces.new([vs[k] for k in f])
            except ValueError: continue
            fc[part]=i; fc.material_index=mi; kept+=1
for _ in range(3):
    ed=[e for e in room.edges if e.calc_length()>.6]
    if ed: bmesh.ops.subdivide_edges(room,edges=ed,cuts=1); bmesh.ops.triangulate(room,faces=[f for f in room.faces if len(f.verts)>3])
bmesh.ops.delete(room,geom=[v for v in room.verts if not v.link_faces],context='VERTS')
bmesh.ops.remove_doubles(room,verts=room.verts,dist=1e-5)
room.to_mesh(me_room); print('static tris',tot,'kept',kept,'after split',len(me_room.polygons))
for m in mats: me_room.materials.append(m)
ro=link(bpy.data.objects.new('room',me_room)); bpy.context.view_layer.objects.active=ro; ro.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
me_room.uv_layers.new(name='lm') if not me_room.uv_layers else None
bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0.0022,area_weight=0,correct_aspect=True,scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
# export
uv=me_room.uv_layers[0].data; T=len(me_room.polygons)
P=np.zeros((T,3,3),np.float32);U=np.zeros((T,3,2),np.float32);PI=np.zeros(T,np.int32); pa=me_room.attributes['part'].data
for i,p in enumerate(me_room.polygons):
    PI[i]=pa[i].value
    for k,l in enumerate(p.loop_indices): P[i,k]=me_room.vertices[me_room.loops[l].vertex_index].co; U[i,k]=uv[l].uv
area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; e1,e2=U[:,1]-U[:,0],U[:,2]-U[:,0]; ua=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2
print('area m2',area.sum(),'uv fill',ua.sum(),'texels per m',RES*math.sqrt(ua.sum()/area.sum()))
np.savez(O+'room.npz',P=P,U=U,part=PI,names=np.array([o['name'] for o in static]))
# emitters
for o in static:
    if o['name'] in EM:
        V,F=read(o); me=bpy.data.meshes.new(o['name']); me.from_pydata(V,[],F); m=mat('E_'+o['name'],None,1); me.materials.append(m); ob=link(bpy.data.objects.new(o['name'],me)); objs[o['name']]=(ob,m)
        if 'glass' in o['name']:   # shine inwards only
            nt=m.node_tree; ge=nt.nodes.new('ShaderNodeNewGeometry'); e=[n for n in nt.nodes if n.type=='EMISSION'][0]; ob.hide_render=False
# big fixed-looking movables catch and bounce light in the panorama only
# probes
GX,GY,GZ=9,6,9; LO=(-1.95,.12,-3.5); HI=(1.95,2.1,-.12)
if CF: (GX,GY,GZ),LO,HI=CF['PROBE']
pts=[(LO[0]+(HI[0]-LO[0])*i/(GX-1),LO[1]+(HI[1]-LO[1])*j/(GY-1),LO[2]+(HI[2]-LO[2])*k/(GZ-1)) for k in range(GZ) for j in range(GY) for i in range(GX)]
V=[];F=[];UV=[]; h=.008; cell=0; PR=336 if not CF else 420; per=PR//6
AX=[(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]  # three axes
def b3(v): return (v[0],-v[2],v[1])
for p in pts:
    for ax,s in AX:
        n=[0,0,0]; n[ax]=s; a=[0,0,0]; a[(ax+1)%3]=1; b=[0,0,0]; b[(ax+2)%3]=s
        q=[tuple(p[t]+h*(n[t]+x*a[t]+y*b[t]) for t in range(3)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        i=len(V); V+=[b3(v) for v in q]; F.append((i,i+1,i+2,i+3)); cx,cy=cell%per,cell//per; UV+=[((cx*6+x)/PR,(cy*6+y)/PR) for x,y in((.5,.5),(5.5,.5),(5.5,5.5),(.5,5.5))]; cell+=1
me=bpy.data.meshes.new('probe'); me.from_pydata(V,[],F); ul=me.uv_layers.new(name='p'); 
for i,u in enumerate(UV): ul.data[i].uv=u
pm=mat('probe',(.3,.3,.3)); me.materials.append(pm); po=link(bpy.data.objects.new('probe',me))
json.dump(dict(dim=[GX,GY,GZ],lo=LO,hi=HI),open(O+'probe.json','w'))
inside=[bool((lambda r:r[3] is not None and r[1].dot(Vector((0,0,1)))>0)(bvh.ray_cast(Vector(b3(p)),Vector((0,0,1))))) for p in pts]; np.save(O+'probe_in.npy',np.array(inside))
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.max_bounces=5; c.diffuse_bounces=5; c.use_adaptive_sampling=False; c.sample_clamp_indirect=4; sc.render.threads_mode='AUTO'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
bk=sc.render.bake; bk.use_pass_direct=True; bk.use_pass_indirect=True; bk.use_pass_color=False; bk.margin=3; bk.use_clear=True
def setg(g):
    for n,(ob,m) in objs.items():
        e=[x for x in m.node_tree.nodes if x.type=='EMISSION'][0]; e.inputs[1].default_value=(8*GAIN.get(n,1) if g!=WIN else 1) if EM[n]==g else 0
        if 'glass' in n or n in PROXY: ob.hide_render= g!=EM[n]
def bake(ob,ms,res,name):
    im=bpy.data.images.new(name,res,res,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
    for m in ms: m.node_tree.nodes['T'].image=im
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='DIFFUSE'); a=np.empty(res*res*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a=a.reshape(res,res,4)
    np.save(O+name+'.npy',(a[...,0]*.3+a[...,1]*.55+a[...,2]*.15).astype(np.float32)); print('BAKED',name,a[...,:3].mean(),flush=True)
only=os.environ.get('ONLY','')
for g in range(6):
    setg(g); po.hide_render=True; bake(ro,mats,RES,f'lm{g}')
    po.hide_render=False; s=c.samples; c.samples=SPP*4; bake(po,[pm],PR,f'pr{g}'); c.samples=s
# panoramas, with the movable things in place
po.hide_render=True
for cf in __import__('glob').glob(D+'cloth_*.npz'):
    z=np.load(cf); g_=z['grid']; a_,b_=g_.shape[:2]; V=[(p[0],-p[2],p[1]) for p in g_.reshape(-1,3)]; F=[(i*b_+j,i*b_+j+1,i*b_+j+b_+1,i*b_+j+b_) for i in range(a_-1) for j in range(b_-1)]; me=bpy.data.meshes.new('c'); me.from_pydata(V,[],F); me.materials.append(mat('c',[float(v) for v in (z['col'].mean(0)/255)**2.2])); link(bpy.data.objects.new('c',me))
for o in man['objects']:
    if o in static or CF and o['name'] in CF['GLASS'] or o['skin'].startswith(('glass','light')) and (o['group']=='room' or CF): continue
    V,F=read(o); me=bpy.data.meshes.new(o['name']); me.from_pydata(V,[],F); me.materials.append(mat(o['name'],lin(o['color']))); link(bpy.data.objects.new(o['name'],me))
cam=bpy.data.cameras.new('c'); cam.type='PANO'; 
try: cam.panorama_type='EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type='EQUIRECTANGULAR'
co=link(bpy.data.objects.new('c',cam)); co.location=(0,1.75,1.25) if not CF else (CF['CAM'][0],-CF['CAM'][2],CF['CAM'][1]); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
sc.render.resolution_x=768; sc.render.resolution_y=384; c.samples=128; c.use_denoising=True; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
for g in range(0 if os.environ.get('NOENV') else 6):
    setg(g); sc.render.filepath=O+f'env{g}.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(O+f'env{g}.exr'); a=np.empty(768*384*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(384,768,4)[::-1]; np.save(O+f'env{g}.npy',a[...,:3].mean(-1)); print('ENV',g,flush=True)
print('ALLDONE',flush=True)
