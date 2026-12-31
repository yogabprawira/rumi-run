"""Films the mannequin doing known moves at known seconds, as a stand-in for a child at the webcam.
Blender --background --python art/film.py -- OUT_DIR FIRST LAST"""
import bpy, math, sys
from mathutils import Quaternion, Vector
out, first, last = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='library/parts/humanoid/mannequin-m.glb')
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
def turn(name, axis, deg):
    b = rig.pose.bones[name]; rest = b.bone.matrix_local.to_quaternion(); b.rotation_mode = 'QUATERNION'
    b.rotation_quaternion = rest.inverted() @ Quaternion(axis, math.radians(deg)) @ rest
def skin(col):
    m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8; return m
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i in range(len(o.material_slots)): o.material_slots[i].material = skin((.55, .33, .22, 1) if i else (.12, .2, .5, 1))
s = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(skin((.45, .4, .34, 1)))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(skin((.75, .73, .68, 1)))
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (.7, .2, .3); s.collection.objects.link(sun)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .65, .7, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.angle = math.radians(65); cam.location = (0, -4.0, 1.0); cam.rotation_euler = (math.radians(90), 0, 0); s.collection.objects.link(cam); s.camera = cam
r = s.render; r.resolution_x, r.resolution_y = 640, 480; r.image_settings.file_format = 'JPEG'
names = [e.identifier for e in type(r).bl_rna.properties['engine'].enum_items]; r.engine = next(n for n in names if 'EEVEE' in n)
base = rig.location.copy()
def ease(a, b, t): u = max(0, min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u)
for f in range(first, last):
    t = f / 30
    run = 1 if 4 <= t < 9 else 0; ph = (t - 4) * 2 * math.pi * 1.5
    jump = max(0, *(math.sin((t - a) / .45 * math.pi) if a <= t < a + .45 else 0 for a in (11, 13)))
    side = .5 * (ease(15, 15.4, t) - ease(17, 17.4, t) - ease(19, 19.4, t) + ease(21, 21.4, t))
    sway = math.sin(t * 1.3) * .008
    for k, a in (('l', 1), ('r', -1)):
        up = max(0, math.sin(ph) * a) * run
        turn(f'thigh_{k}', (1, 0, 0), -45 * up); turn(f'calf_{k}', (1, 0, 0), 75 * up)
        turn(f'upperarm_{k}', (0, 1, 0), a * (70 - 30 * jump)); turn(f'lowerarm_{k}', (1, 0, 0), -60 * run)
    rig.location = base + Vector((side + sway, 0, .17 * jump + .035 * abs(math.sin(ph)) * run))
    r.filepath = f'{out}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
