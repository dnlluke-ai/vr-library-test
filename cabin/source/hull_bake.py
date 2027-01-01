# Light for the hull, worked out per corner: open sky, sunlight, violet rim light, amber lamps, blue engine glow. Then packs it for the page.
import bpy,numpy as np,sys,json; from mathutils import Vector
z=np.load('/home/claude/hull/hull.npz',allow_pickle=True); V,C,E,N,LAY,TIL,ROU,MET,EMI,G=[z[k] for k in('V','C','E','N','LAY','TIL','ROU','MET','EMI','G')]; n=len(V); SPP=int(sys.argv[1]) if len(sys.argv)>1 else 64
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.max_bounces=3; Z=lambda P:np.stack([P[...,0],-P[...,2],P[...,1]],-1)
me=bpy.data.meshes.new('h'); me.vertices.add(n*3); me.vertices.foreach_set('co',Z(V).astype('f4').ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index',np.arange(n*3)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n)*3); me.polygons.foreach_set('loop_total',np.full(n,3)); me.update(); me.polygons.foreach_set('use_smooth',np.ones(n,bool)); me.normals_split_custom_set([tuple(a) for a in Z(N).reshape(-1,3)])
ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.c_[(C.reshape(-1,3)**2.2)*.8,np.ones(n*3)].astype('f4').ravel()); bk=me.color_attributes.new('Bake','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=bk; me.attributes.active_color_index=list(me.color_attributes).index(me.color_attributes['Bake'])
o=bpy.data.objects.new('h',me); S.collection.objects.link(o); mats=[]
for k in range(5):
    m=bpy.data.materials.new(f'm{k}'); m.use_nodes=True; t=m.node_tree; B=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; t.links.new(a.outputs[0],B.inputs['Base Color']); B.inputs['Roughness'].default_value=1; B.inputs['Specular IOR Level'].default_value=0; B.inputs['Emission Color'].default_value=(1,1,1,1); B.inputs['Emission Strength'].default_value=0; me.materials.append(m); mats.append(B)
me.polygons.foreach_set('material_index',EMI.astype(int)); W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background'].inputs; bg[0].default_value=(1,1,1,1)
L=bpy.data.lights.new('s','SUN'); L.angle=.05; so=bpy.data.objects.new('s',L); S.collection.objects.link(so); bpy.context.view_layer.objects.active=o; o.select_set(True)
def bake(world=0,sun=None,em={}):
    bg[1].default_value=world; L.energy=3.14159 if sun else 0
    if sun: so.rotation_euler=Vector(Z(np.array(sun,float))).to_track_quat('Z','Y').to_euler()
    for k,B in enumerate(mats): B.inputs['Emission Strength'].default_value=em.get(k,0)
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); r=np.zeros(n*12,'f4'); me.color_attributes['Bake'].data.foreach_get('color',r); return r.reshape(n,3,4)[...,:3].mean(-1)
SUN=(.55,.75,-.45); RIM=(-.62,.28,.55)
out=[]
for nm,a in(('sky',dict(world=1)),('sun',dict(sun=SUN)),('rim',dict(sun=RIM)),('amber',dict(em={1:9,3:9,4:2})),('blue',dict(em={2:9}))): r=bake(**a); out.append(r); print(nm,np.percentile(r,[1,25,50,75,99]).round(3),flush=True)
np.savez('/home/claude/hull/bake.npz',B=np.stack(out,-1))
