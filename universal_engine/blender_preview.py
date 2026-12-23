"""Render an actual skinned animated character, not a warped still."""
import bpy, math, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("character.glb"))
rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
assert rigs, "Asset must contain a skeleton"
assert any(o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers) for o in bpy.context.scene.objects)
assert bpy.data.actions, "Asset must contain real skeletal animation"
scene=bpy.context.scene
rig=rigs[0]
points=[o.matrix_world@Vector(v) for o in scene.objects if o.type=='MESH' for v in o.bound_box]
lo=Vector(tuple(min(p[i] for p in points) for i in range(3)))
hi=Vector(tuple(max(p[i] for p in points) for i in range(3)))
h=max(.01,hi.z-lo.z); center=(lo+hi)/2
scene.render.fps=24
scene.frame_start=1;scene.frame_end=120
action=rig.animation_data.action if rig.animation_data else None
if action:
    start,end=action.frame_range
    scene.frame_end=min(120,max(2,int(end)))
def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
bpy.ops.mesh.primitive_plane_add(size=h*200,location=(center.x,center.y,lo.z-.015*h))
bpy.context.object.data.materials.append(material("Meadow",(.15,.28,.12)))
world=bpy.data.worlds.new("Sky");scene.world=world;world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.45,.65,.9,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.45
def aim(o,target):o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
for name,offset,power,size in [('Key',(3,-4,6),1200,4),('Fill',(-4,-2,3),500,5),('Rim',(1,4,5),1000,3)]:
    bpy.ops.object.light_add(type='AREA',location=center+Vector(offset)*h)
    o=bpy.context.object;o.name=name;o.data.energy=power*h*h;o.data.shape='DISK';o.data.size=size*h;aim(o,center)
bpy.ops.object.camera_add(location=center+Vector((3,-6,1.1))*h)
cam=bpy.context.object;aim(cam,center);cam.data.type='ORTHO';cam.data.ortho_scale=h*2.5;scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.abspath("frames/frame_")
bpy.ops.render.render(animation=True)
