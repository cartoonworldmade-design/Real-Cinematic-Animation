import bpy, math, random, os
from mathutils import Vector
random.seed(42)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def mat(n,c,r=.8):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r
 return m
mud=mat('Wet earth',(.16,.09,.035),.42)
water=mat('Paddy water',(.12,.19,.09),.12)
greens=[mat('Rice leaf '+str(i),(.035+i*.018,.18+i*.055,.018)) for i in range(5)]
def cube(n,loc,scale,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; o.data.materials.append(m); return o
cube('Earth',(0,0,-.22),(60,60,.4),mud)
cube('Flooded field',(0,0,.005),(40,40,.04),water)
cube('Raised footpath',(0,0,.12),(2,40,.25),mud)
verts=[]; faces=[]; mids=[]
for i in range(4200):
 x=random.uniform(-19,19); y=random.uniform(-19,19)
 if abs(x)<1.2: continue
 for j in range(5):
  a=random.random()*6.283; h=random.uniform(.35,.85); bend=random.uniform(.12,.32); w=random.uniform(.014,.028)
  k=len(verts)
  for t in (0,.33,.66,1):
   cx=x+math.cos(a)*bend*t*t; cy=y+math.sin(a)*bend*t*t
   for side in (-1,1): verts.append((cx+side*w*(1-t)*math.sin(a),cy-side*w*(1-t)*math.cos(a),.03+h*t))
  for q in range(3): faces.append((k+2*q,k+2*q+1,k+2*q+3,k+2*q+2)); mids.append(random.randrange(5))
mesh=bpy.data.meshes.new('Rice mesh'); mesh.from_pydata(verts,[],faces); mesh.update()
o=bpy.data.objects.new('Rice plants',mesh); s.collection.objects.link(o)
for m in greens: mesh.materials.append(m)
for p,i in zip(mesh.polygons,mids): p.material_index=i
o.shape_key_add(name='Basis'); key=o.shape_key_add(name='Breeze')
for v in key.data:
 v.co.x+=.10*max(0,v.co.z)**2*math.sin(v.co.y*.8)
for f,val in [(1,0),(24,1),(48,0)]: key.value=val; key.keyframe_insert(data_path='value',frame=f)
s.world=bpy.data.worlds.new('Sky'); s.world.use_nodes=True
nodes=s.world.node_tree.nodes; sky=nodes.new('ShaderNodeTexSky'); sky.sky_type='MULTIPLE_SCATTERING' if bpy.app.version >= (5,0,0) else 'NISHITA'; sky.sun_elevation=math.radians(22); sky.sun_rotation=math.radians(125)
s.world.node_tree.links.new(sky.outputs['Color'],nodes.get('Background').inputs['Color'])
nodes.get('Background').inputs['Strength'].default_value=.35
bpy.ops.object.camera_add(); cam=bpy.context.object; s.camera=cam; cam.data.lens=32
for f,loc in [(1,(2.5,-9,1.5)),(48,(2.1,-7,1.65))]:
 cam.location=loc; cam.rotation_euler=(Vector((-.8,5,.65))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_euler',frame=f)
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True
s.render.resolution_x=960; s.render.resolution_y=540; s.render.resolution_percentage=100
s.render.fps=24; s.frame_start=1; s.frame_end=48
os.makedirs('output',exist_ok=True)
s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.abspath('output/frame_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('output/paddy.blend'))
bpy.ops.render.render(animation=True)
