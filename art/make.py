"""Makes the players and the world, in soft rounded shapes, on the skeleton the recorded moves need.
Blender --background --python art/make.py -- [boy girl mom dad world]
Colours are written as they should look on the screen: draw/toon.wgsl doesn't convert them."""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix, Euler
V = Vector
WANT = sys.argv[sys.argv.index('--') + 1:] or ['boy', 'girl', 'mom', 'dad', 'world']
PAINT = {
    'hair': (.36, .25, .20), 'skin': (.98, .83, .73), 'top': (.55, .75, .95), 'bottom': (.40, .52, .76), 'shoes': (.96, .97, 1.0),
    'face': (.17, .17, .25), 'cheek': (1.0, .70, .72), 'trim': (1, 1, 1), 'pack': (.97, .98, 1.0), 'gold': (1.0, .87, .48),
    'white': (.97, .98, 1.0), 'snow': (.93, .965, 1.0), 'baby': (.79, .885, .985), 'sky': (.62, .80, .96), 'blue': (.48, .68, .93), 'grass': (.72, .86, .87),
    'leaf': (.66, .86, .90), 'leaf2': (.77, .85, .98), 'leaf3': (.96, .84, .91), 'bark': (.86, .81, .84), 'pink': (.98, .78, .85), 'lilac': (.84, .80, .97), 'mint': (.75, .93, .86), 'lemon': (1.0, .94, .72), 'peach': (1.0, .85, .75), 'carrot': (1.0, .72, .50),
}
def paint(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*PAINT[name], 1); b.inputs['Roughness'].default_value = .35 if name in ('gold', 'face', 'shoes') else .85; b.inputs['Metallic'].default_value = 0
    return m
def add(bm, colour):
    me = bpy.data.meshes.new('m'); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); me.materials.append(paint(colour))
    for p in me.polygons: p.use_smooth = True
    return o
def ball(at, size, turn=(0, 0, 0), fine=3):
    size = (size,) * 3 if isinstance(size, (int, float)) else size
    return ('ball', Matrix.Translation(at) @ Euler(turn).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1)), fine)
def limb(a, b, ra, rb): return ('limb', V(a), V(b), ra, rb)
def shape(parts, colour, melt=0, soft=6, most=0):
    """Many round pieces, melted into one skin when `melt` (the size of a dot) is given."""
    most = int(most * .72)
    bm = bmesh.new()
    for p in parts:
        if p[0] == 'ball': bmesh.ops.create_icosphere(bm, subdivisions=p[2] if melt or p[1].to_scale().length > .15 else 2, radius=1, matrix=p[1])
        elif p[0] == 'limb':
            _, a, b, ra, rb = p; d = b - a; turn = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, segments=8 if max(ra, rb) < .012 else 20, radius1=ra, radius2=rb, depth=d.length, cap_ends=True, matrix=Matrix.Translation((a + b) / 2) @ turn)
            for q, r in ((a, ra), (b, rb)): bmesh.ops.create_icosphere(bm, subdivisions=1 if r < .012 else 3 if melt else 2, radius=r, matrix=Matrix.Translation(q))
        else: p[1](bm)
    o = add(bm, colour)
    if melt:
        bpy.context.view_layer.objects.active = o
        m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = melt; m.use_smooth_shade = True
        if soft: s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = soft
        if most: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 1
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        if most and n > most:
            d.ratio = most / n; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear(); o.data = me
        for p in me.polygons: p.use_smooth = True
    return o
def join(all, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in all: o.select_set(True)
    bpy.context.view_layer.objects.active = all[0]
    if len(all) > 1: bpy.ops.object.join()
    all[0].name = all[0].data.name = name; return all[0]
def star_solid(r, thick, at=(0, 0, 0), points=5, dip=.52):
    def make(bm):
        ring = [bm.verts.new(V(at) + V((math.sin(i * math.pi / points) * r * (1 if i % 2 == 0 else dip), 0, math.cos(i * math.pi / points) * r * (1 if i % 2 == 0 else dip)))) for i in range(points * 2)]
        f, b = bm.verts.new(V(at) + V((0, -thick, 0))), bm.verts.new(V(at) + V((0, thick, 0)))
        for i in range(len(ring)):
            j = (i + 1) % len(ring); bm.faces.new((ring[i], ring[j], f)); bm.faces.new((ring[j], ring[i], b))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return ('make', make)

# ---------------------------------------------------------------- people
PEOPLE = {
    # leg, spine, arm: length against the 1.83 m mannequin. hip, shoulder: half widths. head: radius
    'boy':  dict(leg=.40, spine=.47, arm=.50, hip=.070, shoulder=.118, head=.200, chest=.118, waist=.112, arm_r=.042, leg_r=.052, foot=.62),
    'girl': dict(leg=.40, spine=.47, arm=.49, hip=.064, shoulder=.110, head=.200, chest=.106, waist=.098, arm_r=.038, leg_r=.046, foot=.60),
    'mom':  dict(leg=.84, spine=.82, arm=.80, hip=.092, shoulder=.158, head=.175, chest=.142, waist=.118, arm_r=.046, leg_r=.070, foot=.86),
    'dad':  dict(leg=.90, spine=.93, arm=.90, hip=.104, shoulder=.200, head=.180, chest=.185, waist=.165, arm_r=.060, leg_r=.080, foot=1.0),
}
def side(n): return 1 if n.endswith('_l') else -1
def person(who):
    c = PEOPLE[who]; kid = who in ('boy', 'girl')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath='library/parts/humanoid/mannequin-m.glb')
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for o in list(bpy.data.objects):
        if o != rig: bpy.data.objects.remove(o)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    old = {b.name: b.head.copy() for b in rig.data.edit_bones}; tails = {b.name: b.tail.copy() for b in rig.data.edit_bones}
    hipz = old['thigh_l'].z * c['leg']; J = {}
    def spine(p): return V((p.x, p.y * c['spine'], hipz + (p.z - .932) * c['spine']))
    for b in rig.data.edit_bones:
        n, p = b.name, old[b.name]; s = side(n); k = c['spine']
        if n == 'root': q = p.copy()
        elif any(n.startswith(x) for x in ('thigh', 'calf')): q, k = V((s * c['hip'], p.y * c['leg'], p.z * c['leg'])), c['leg']
        elif n.startswith(('foot', 'ball')): q, k = V((s * c['hip'], old['foot_l'].y * c['leg'] + (p.y - old['foot_l'].y) * c['foot'], p.z * c['leg'])), c['foot']
        elif n.startswith('clavicle'): q = spine(V((p.x, p.y, p.z)))
        elif n[-2:] in ('_l', '_r'):  # arms and hands
            sh = spine(old['upperarm' + n[-2:]]); k = c['arm']
            q = V((s * (c['shoulder'] + (abs(p.x) - .192) * k), sh.y + (p.y - .065) * k, sh.z + (p.z - 1.441) * k))
        else: q = spine(p)
        J[n] = q; b['k'] = k
    for b in rig.data.edit_bones: b.use_connect = False
    for b in rig.data.edit_bones: b.head = J[b.name]; b.tail = J[b.name] + (tails[b.name] - old[b.name]) * b['k']
    bpy.ops.object.mode_set(mode='OBJECT')

    R = c['head']; head = J['Head'] + V((0, -.01, R * (.86 if kid else .80))); dot = .0125 if kid else .017
    made = []
    def put(o, bones=None, blend=None): made.append((o, bones, blend or (.045 if kid else .075)))
    # the head, a little wider than tall for the children
    wide = (R * (1.04 if kid else .90), R * .96, R * (.97 if kid else 1.08))
    skin = [ball(head, wide, fine=4)] + [] if who == 'mom' else [ball(head, wide, fine=4), ball(head + V((wide[0] * .98, .015, -R * .12)), (R * .13, R * .16, R * .21)), ball(head + V((-wide[0] * .98, .015, -R * .12)), (R * .13, R * .16, R * .21))]
    put(shape(skin, 'skin', dot, 4, 2200), ['Head'])
    put(shape([limb(J['neck_01'] - V((0, 0, .03)), head - V((0, 0, R * .7)), R * .30, R * .30)], 'skin'), ['neck_01', 'Head', 'spine_03'])
    f = lambda x, z, out=1.0: head + V((x * R, -wide[1] * math.sqrt(max(0, 1 - (x * R / wide[0]) ** 2 - (z * R / wide[2]) ** 2)) * out, z * R))
    for s in (1, -1):
        e = f(s * .36, -.02)
        put(shape([ball(e, (R * .105, R * .05, R * .155))], 'face'), ['Head'])
        put(shape([ball(e + V((-R * .03, -R * .043, R * .055)), R * .036, fine=2)], 'trim'), ['Head'])
        put(shape([ball(f(s * .58, -.30), (R * .15, R * .05, R * .10), (0, 0, s * .6))], 'cheek'), ['Head'])
        put(shape([limb(f(s * .26, .33, 1.0), f(s * .44, .27, 1.0), R * .024, R * .020)], 'hair'), ['Head'])
    smile = [f(math.sin(a) * .20, -.24 - math.cos(a) * .13, 1.005) for a in [x * .22 - 1.1 for x in range(11)]]
    put(shape([limb(smile[i], smile[i + 1], R * .024, R * .024) for i in range(10)], 'face', 0), ['Head'])
    put(shape([ball(f(0, -.13, 1.02), (R * .06, R * .05, R * .05), fine=2)], 'skin'), ['Head'])

    # hair, made to be seen from behind
    cap = [ball(head + V((0, R * .13, R * .11)), (wide[0] * 1.06, wide[1] * 1.03, wide[2] * 1.03), fine=4)]
    back = head + V((0, R * .75, 0))
    if who == 'boy':
        cap += [limb(head + V((x * R, y * R, z * R)), head + V(((x * 1.0 + tx) * R, (y + ty) * R, (z + tz) * R)), R * .24, R * .05) for x, y, z, tx, ty, tz in
                ((0, .1, .95, .14, -.12, .38), (.35, .1, .85, .26, .05, .30), (-.35, .15, .85, -.24, .05, .26), (.1, .55, .75, .06, .28, .28), (-.2, -.45, .82, -.22, -.30, .10), (.25, -.45, .82, .10, -.34, .12), (.5, .75, .1, .16, .22, -.08), (-.5, .75, .1, -.16, .22, -.08), (0, .92, -.1, 0, .22, -.14))]
        put(shape(cap, 'hair', dot, 3, 2600), ['Head'])
    elif who == 'girl':
        cap += [limb(head + V((s * R * .55, -R * .72, R * .52)), head + V((s * R * .10, -R * .80, R * .66)), R * .16, R * .18) for s in (1, -1)]
        for s in (1, -1):
            b = head + V((s * R * .74, R * .20, R * .92))
            put(shape([ball(b, R * .36), ball(b + V((s * R * .08, 0, R * .10)), R * .28)], 'hair', dot, 3, 700), ['Head'])
            t = head + V((s * R * .60, R * .16, R * .70)); put(shape([ball(t + V((x * R, 0, 0)), (R * .15, R * .09, R * .12), (0, 0, 0), 2) for x in (-.13, .13)] + [ball(t, R * .08, fine=2)], 'pack'), ['Head'])
        put(shape(cap, 'hair', dot, 4, 2200), ['Head'])
    elif who == 'mom':
        cap = [ball(head + V((0, R * .13, R * .11)), (wide[0] * 1.13, wide[1] * 1.04, wide[2] * 1.04), fine=4)]
        cap += [limb(back + V((0, -.02, 0)), J['spine_03'] + V((0, .105, .03)), R * .80, R * .46), limb(head + V((-R * .5, -R * .62, R * .62)), head + V((R * .72, -R * .42, R * .30)), R * .22, R * .16)]
        cap += [limb(head + V((s * R * .72, R * .1, 0)), head + V((s * R * .66, R * .35, -R * 1.25)), R * .34, R * .20) for s in (1, -1)]
        put(shape(cap, 'hair', dot, 5, 3000), ['Head', 'neck_01', 'spine_03'], .16)
    else:
        cap = [ball(head + V((0, R * .10, R * .16)), (wide[0] * 1.05, wide[1] * 1.02, wide[2] * .98), fine=4), limb(head + V((-R * .42, -R * .58, R * .66)), head + V((R * .40, -R * .58, R * .72)), R * .20, R * .24)]
        put(shape(cap, 'hair', dot, 4, 2200), ['Head'])
        for s in (1, -1): # glasses
            put(shape([('make', lambda bm, s=s: ring(bm, f(s * .36, -.02, 1.09), R * .24, R * .026))], 'face'), ['Head'])
        put(shape([limb(f(-.12, 0, 1.10), f(.12, 0, 1.10), R * .022, R * .022)], 'face'), ['Head'])

    # the body
    p, chest, neck = J['pelvis'], J['spine_03'], J['neck_01']; w, ch, ar, lr = c['waist'], c['chest'], c['arm_r'], c['leg_r']; flat = .82
    torso = [ball(p + V((0, 0, .02)), (w, w * flat, w * .85)), ball((p + chest) / 2, (w * 1.0, w * flat, (chest.z - p.z) * .62)), ball(chest + V((0, 0, .0)), (ch, ch * flat, ch * .92)), limb(neck - V((0, 0, .02)), neck + V((0, 0, .004)), R * .36, R * .34)]
    ends = {'boy': .30, 'girl': -.25, 'mom': .80, 'dad': -.15}[who]  # sleeve: how far down the forearm; below nought, short of the elbow
    skins, legs = [], []
    for s in ('_l', '_r'):
        a, e, h = J['upperarm' + s], J['lowerarm' + s], J['hand' + s]; m = side(s)
        cut = e.lerp(h, ends) if ends > 0 else a.lerp(e, 1 + ends)
        torso += [limb(a - V((m * ar * .6, 0, 0)), a, ar * 1.35, ar * 1.30)] + ([limb(a, e, ar * 1.30, ar * 1.22), limb(e, cut, ar * 1.22, ar * 1.26)] if ends > 0 else [limb(a, cut, ar * 1.32, ar * 1.42)])
        palm = h + V((m * ar * 1.0, 0, -.002))
        skins.append((shape(([limb(a.lerp(e, max(.3, .8 + ends)), e, ar, ar * .95), limb(e, h, ar * .95, ar * .82)] if ends <= 0 else [limb(cut.lerp(e, .12), h, ar * .92, ar * .82)]) + [ ball(palm, (ar * 1.30, ar * 1.05, ar * .82)), limb(h + V((m * ar * .5, -ar * .5, 0)), h + V((m * ar * 1.4, -ar * 1.35, 0)), ar * .42, ar * .36)], 'skin', dot * .8, 3, 700), ['upperarm' + s, 'lowerarm' + s, 'hand' + s]))
        t, k, an = J['thigh' + s], J['calf' + s], J['foot' + s]
        long = {'boy': .12, 'girl': .70, 'mom': .86, 'dad': .88}[who]; hem = k.lerp(an, long)
        legs += [limb(t, k, lr * 1.12, lr * (.98 if who != 'boy' else 1.12)), limb(k, hem, lr * (.98 if who != 'boy' else 1.12), lr * (.80 if who != 'boy' else 1.14))]
        skins.append((shape([limb(hem.lerp(k, .10), an, lr * .70, lr * .60)], 'skin'), ['calf' + s, 'thigh' + s]))
        toe = J['ball' + s]; big = lr * (.92 if kid else .72); z = big * .72
        put(shape([ball(V((an.x, an.y, z)), (big, big * 1.05, z * 1.05)), ball(V((toe.x, (toe.y + an.y) / 2, z * .95)), (big * .98, abs(toe.y - an.y) * .62, z * .90)), ball(V((toe.x, toe.y, z * .86)), (big * 1.02, big * 1.15, z * .84)), limb(V((an.x, an.y, z)), V((an.x, an.y, an.z + lr * .55)), lr * .74, lr * .78)], 'shoes', dot * .9, 3, 700), ['foot' + s, 'ball' + s])
        put(shape([ball(V((an.x, an.y, z * .26)), (big * 1.10, big * 1.14, z * .27)), ball(V((toe.x, (toe.y + an.y) / 2, z * .26)), (big * 1.06, abs(toe.y - an.y) * .68, z * .27)), ball(V((toe.x, toe.y, z * .26)), (big * 1.10, big * 1.24, z * .27))], 'sky' if kid else 'trim', dot * .9, 2, 360), ['foot' + s, 'ball' + s])
    for o, b in skins: put(o, b)
    legs.append(ball(p - V((0, 0, .01)), (w * 1.03, w * flat * 1.04, w * .74)))
    put(shape(legs, 'bottom', dot, 5, 1900), ['pelvis', 'spine_01', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r'])
    if who == 'boy': torso.append(ball(neck + V((0, ch * .62, -.012)), (ch * .80, ch * .46, ch * .50), (.5, 0, 0))) # his hood
    put(shape(torso, 'top', dot, 5, 2600), ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r'])
    if who == 'girl':
        def skirt(bm):
            rows = []
            for i in range(9):
                u = i / 8; r = w * (.92 + 1.15 * u ** .8); z = p.z + .075 - u * .205
                rows.append([bm.verts.new((math.cos(a) * r * (1 + .05 * u * math.cos(a * 8)), p.y * .5 + math.sin(a) * r * .92 * (1 + .05 * u * math.cos(a * 8)), z)) for a in [k * math.tau / 48 for k in range(48)]])
            for q, t in zip(rows, rows[1:]):
                for k in range(48): bm.faces.new((q[k], t[k], t[(k + 1) % 48], q[(k + 1) % 48]))
            bm.faces.new(rows[-1])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        put(shape([('make', skirt)], 'top'), ['pelvis', 'thigh_l', 'thigh_r'], .22)
    if kid: # a little backpack with a star, what one sees most of the game
        b = chest.lerp(p, .30) + V((0, ch * .98, .015)); r = ch * .80
        put(shape([ball(b, (r, r * .55, r * 1.08)), ball(b + V((0, r * .30, -r * .42)), (r * .72, r * .44, r * .46))], 'pack', dot, 4, 900), ['spine_03', 'spine_02'])
        put(shape([star_solid(r * .46, r * .10, b + V((0, r * .60, r * .38)))], 'gold'), ['spine_03', 'spine_02'])
        for s in (1, -1): put(shape([limb(b + V((s * r * .62, -r * .2, r * .75)), chest + V((s * ch * .62, -ch * .30, ch * .78)), r * .13, r * .13), limb(chest + V((s * ch * .62, -ch * .30, ch * .78)), chest + V((s * ch * .66, -ch * .74, -ch * .1)), r * .13, r * .12)], 'pack'), ['spine_03'])

    # the skin follows the nearest bones, softly where they meet
    line = {}
    after = {'pelvis': 'spine_01', 'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck_01', 'neck_01': 'Head'}
    for s in ('_l', '_r'): after |= {'clavicle' + s: 'upperarm' + s, 'upperarm' + s: 'lowerarm' + s, 'lowerarm' + s: 'hand' + s, 'thigh' + s: 'calf' + s, 'calf' + s: 'foot' + s, 'foot' + s: 'ball' + s}
    for n in J: line[n] = (J[n], J[after[n]] if n in after else rig.data.bones[n].tail_local.copy())
    line['Head'] = (head, head + V((0, 0, .01)))
    def far(q, n):
        a, b = line[n]; d = b - a; u = max(0, min(1, (q - a).dot(d) / max(d.length_squared, 1e-9))); return (q - a - d * u).length
    for o, bones, blend in made:
        g = {n: o.vertex_groups.new(name=n) for n in bones}
        for v in o.data.vertices:
            d = sorted((far(v.co, n), n) for n in bones)[:4]; ws = [(max(0, 1 - (x - d[0][0]) / blend) ** 2, n) for x, n in d]; t = sum(x for x, _ in ws)
            for x, n in ws:
                if x > 0: g[n].add([v.index], x / t, 'REPLACE')
    body = join([o for o, _, _ in made], who)
    top = max(v.co.z for v in body.data.vertices); print('MADE', who, round(top, 3), 'm', len(body.data.polygons))
    body.parent = rig; body.modifiers.new('a', 'ARMATURE').object = rig
    save(who)

def ring(bm, at, r, thick, n=24, m=8):
    v = [[bm.verts.new(V(at) + V((math.cos(a) * (r + math.cos(b) * thick), math.sin(b) * thick, math.sin(a) * (r + math.cos(b) * thick)))) for b in [k * math.tau / m for k in range(m)]] for a in [k * math.tau / n for k in range(n)]]
    for i in range(n):
        for k in range(m): bm.faces.new((v[i][k], v[(i + 1) % n][k], v[(i + 1) % n][(k + 1) % m], v[i][(k + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
def save(name):
    bpy.ops.export_scene.gltf(filepath=f'web/assets/{name}.glb', export_format='GLB', export_yup=True, export_animations=False, export_texcoords=False, export_materials='EXPORT', export_def_bones=False, export_leaf_bone=False)

# ---------------------------------------------------------------- the world
def slab(cx, cy, w, l, top, thick, r, colour):
    def make(bm):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, top - thick / 2)) @ Matrix.Diagonal((w, l, thick, 1)))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=3, affect='EDGES', profile=.5)
    return shape([('make', make)], colour)
def grid(wide, near, far, nx, ny, colour):
    def make(bm):
        v = [[bm.verts.new((-wide + 2 * wide * i / nx, -(near + (far - near) * (k / ny)), 0)) for i in range(nx + 1)] for k in range(ny + 1)]
        for k in range(ny):
            for i in range(nx): bm.faces.new((v[k][i], v[k + 1][i], v[k + 1][i + 1], v[k][i + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bm.faces[:][0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return shape([('make', make)], colour)
def face(at, r, out, asleep=False):
    """A friendly face looking back at the player: towards +Y here."""
    all = []; at = V(at)
    for s in (1, -1):
        if asleep: all.append(shape([limb(at + V((s * r * (.42 + .16 * math.cos(a)), out, -.10 * r * math.sin(a))), at + V((s * r * (.42 + .16 * math.cos(a + .5)), out, -.10 * r * math.sin(a + .5))), r * .035, r * .035) for a in [x * .5 for x in range(6)]], 'face'))
        else: all.append(shape([ball(at + V((s * r * .38, out, 0)), (r * .09, r * .06, r * .13), fine=2)], 'face'))
        all.append(shape([ball(at + V((s * r * .66, out * .96, -r * .20)), (r * .13, r * .06, r * .09), fine=2)], 'cheek'))
    all.append(shape([limb(at + V((math.sin(a) * r * .18, out, -r * .14 - math.cos(a) * r * .11)), at + V((math.sin(a + .35) * r * .18, out, -r * .14 - math.cos(a + .35) * r * .11)), r * .03, r * .03) for a in [x * .35 - 1.05 for x in range(6)]], 'face'))
    return all
def world():
    bpy.ops.wm.read_factory_settings(use_empty=True); made = []
    def thing(name, parts): made.append(join(parts, name))
    thing('path', [slab(x * 1.3, y, 1.20, 1.90, .0, .14, .055, 'white' if (x + k) % 2 == 0 else 'baby') for x in (-1, 0, 1) for k, y in enumerate((1.0, -1.0))] + [slab(s * 2.10, 0, .16, 3.98, .10, .22, .07, 'sky') for s in (1, -1)])
    thing('ground', [grid(90, -14, 210, 30, 112, 'grass')])
    thing('hill', [shape([ball((0, 0, -6), (22, 12, 14), fine=4)], 'leaf')]); thing('hill2', [shape([ball((0, 0, -5), (17, 11, 13), fine=4)], 'leaf2')])
    fluff = lambda k=1.0: [ball((x * k, y * k, z * k), r * k) for x, y, z, r in ((0, 0, .1, .9), (.95, .1, -.05, .66), (-.95, .05, -.05, .70), (.45, -.15, .5, .62), (-.4, .1, .48, .60), (1.6, 0, -.2, .40), (-1.6, 0, -.22, .42))]
    thing('cloud', [shape(fluff(), 'white', .10, 4, 1400)])
    # low ones reach over all three lanes: they are for jumping
    puffs = [ball((x, 0, .20 + .05 * math.sin(x * 3)), (.42, .34, .27 + .05 * math.cos(x * 5))) for x in (-1.65, -1.1, -.55, 0, .55, 1.1, 1.65)]
    thing('puff', [shape(puffs, 'white', .05, 4, 2200)] + face((0, 0, .27), .34, .345, True))
    log = [limb((-1.75, 0, .22), (1.75, 0, .22), .22, .22)]
    thing('log', [shape(log, 'pink')] + [shape([limb((x - .10, 0, .22), (x + .10, 0, .22), .232, .232)], 'white') for x in (-1.4, -.7, 0, .7, 1.4)])
    # tall ones fill one lane: step aside
    thing('snowman', [shape([ball((0, 0, .42), .46), ball((0, 0, 1.02), .33)], 'snow', .035, 2, 1800)] + face((0, 0, 1.08), .33, .315) + [shape([limb((0, .30, 1.0), (0, .50, .98), .045, .012)], 'carrot'), shape([('make', lambda bm: flat_ring(bm, (0, 0, .78), .27, .075))], 'blue'), shape([limb((.12, .26, .76), (.17, .40, .46), .06, .07)], 'blue'),
        shape([limb((0, 0, 1.30), (0, 0, 1.33), .30, .30), limb((0, 0, 1.33), (0, 0, 1.56), .20, .21)], 'sky')] + [shape([ball((0, .44, z), .035, fine=2)], 'face') for z in (.36, .55)])
    def balloon(x, y, z, colour): return [shape([ball((x, y, z), (.30, .30, .36)), limb((x, y, z - .36), (x, y, z - .41), .03, .06)], colour), shape([limb((x, y, z - .40), (0, 0, .42), .010, .010)], 'white')]
    thing('balloon', balloon(-.20, 0, 1.40, 'pink') + balloon(.24, .10, 1.55, 'sky') + balloon(.05, -.18, 1.92, 'lemon') + [slab(0, 0, .62, .62, .46, .46, .05, 'lilac'), slab(0, 0, .14, .64, .47, .475, .02, 'white'), slab(0, 0, .64, .14, .47, .475, .02, 'white')] + face((0, 0, .24), .30, .325))
    thing('star', [shape([star_solid(.27, .10)], 'gold')])
    for i, leaf in enumerate(('leaf', 'leaf2', 'leaf3')):
        thing(('tree', 'tree2', 'tree3')[i], [shape([limb((0, 0, 0), (0, 0, 1.3), .15, .11)], 'bark'), shape([ball((0, 0, 2.0), (.95, .95, .92)), ball((.55, .1, 1.72), .55), ball((-.55, -.1, 1.76), .52), ball((.1, .4, 2.55), .52)], leaf, .09, 4, 900)])
    thing('pine', [shape([limb((0, 0, 0), (0, 0, .6), .13, .12)], 'bark')] + [shape([limb((0, 0, z), (0, 0, z + h), r, .05)], 'leaf' if i % 2 else 'mint') for i, (z, h, r) in enumerate(((.65, 1.0, .85), (1.25, .9, .66), (1.85, .9, .46)))] + [shape([star_solid(.18, .07, (0, 0, 2.98))], 'gold')])
    thing('bush', [shape([ball((0, 0, .22), (.55, .42, .40)), ball((.42, .05, .18), .32), ball((-.42, 0, .16), .30)], 'mint', .05, 4, 500)] + [shape([ball(q, .06, fine=2)], c) for q, c in (((.1, .38, .42), 'pink'), ((-.3, .30, .30), 'white'), ((.42, .30, .32), 'lemon'), ((-.05, .10, .62), 'pink'))])
    def bow(bm, r, t):
        n = 40; m = 8; v = [[bm.verts.new((math.cos(a) * (r + math.cos(b) * t), math.sin(b) * t * 1.4, math.sin(a) * (r + math.cos(b) * t))) for b in [k * math.tau / m for k in range(m)]] for a in [k * math.pi / n for k in range(n + 1)]]
        for i in range(n):
            for k in range(m): bm.faces.new((v[i][k], v[i + 1][k], v[i + 1][(k + 1) % m], v[i][(k + 1) % m]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    thing('arch', [shape([('make', lambda bm, i=i: bow(bm, 3.9 - i * .27, .15))], c) for i, c in enumerate(('pink', 'peach', 'lemon', 'mint', 'sky', 'lilac'))] + [shape([ball((s * 3.25 + x, y, .1), r) for x, y, r in ((0, 0, .75), (.6, .1, .5), (-.6, 0, .5), (0, .45, .5))], 'white', .08, 4, 700) for s in (1, -1)])
    print('MADE world', {o.name: len(o.data.polygons) for o in made}); save('world')
def flat_ring(bm, at, r, thick, n=28, m=10):
    v = [[bm.verts.new(V(at) + V((math.cos(a) * (r + math.cos(b) * thick), math.sin(a) * (r + math.cos(b) * thick), math.sin(b) * thick))) for b in [k * math.tau / m for k in range(m)]] for a in [k * math.tau / n for k in range(n)]]
    for i in range(n):
        for k in range(m): bm.faces.new((v[i][k], v[(i + 1) % n][k], v[(i + 1) % n][(k + 1) % m], v[i][(k + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for who in WANT: world() if who == 'world' else person(who)
