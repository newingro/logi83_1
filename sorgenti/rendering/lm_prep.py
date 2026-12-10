"""Prepare the Cycles scene for light baking.
- poses the parked forklifts, picking workers and parcels (one moment, nothing else moves except the hero)
- removes walkers, stretch film and floor decals
- joins every static mesh (world space) into two halves + the outside ground, drops faces hidden by
  touching geometry, and lays out a lightmap UV layer 'LM' on each.
Saves lm.blend. usage: bvenv/bin/python lm_prep.py"""
import bpy, bmesh, sys, json, math, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
sys.path.insert(0, RP)
import mhuman as H, props as PR
H.CURL_AXIS[0] = (0, 0, 1)
bpy.ops.wm.open_mainfile(filepath=RP + 'scene.blend')
sc = bpy.context.scene; O = bpy.data.objects
META = json.load(open(RP + 'meta.json')); B3 = lambda v: Vector((v[0], -v[2], v[1]))
T0 = time.time()
def log(*a): print('LM', round(time.time() - T0, 1), *a, flush=True)

# ---------- one calm moment ----------
def fk(i):
    root = O['FK%d' % i]; wh = []
    for n in root['wheels']:
        piv = O[n]; t = piv.children[0]; st = abs(piv.location.x + 1.12) < .01
        wh.append((piv, t, .25 if st else .31, st, 1 if piv.location.y > 0 else -1))
    return {'root': root, 'inner': O['FK%d_inner' % i], 'mid': O.get('FK%d_mid' % i), 'car': O['FK%d_car' % i], 'chn': O.get('FK%d_chn' % i), 'wheels': wh}
FK = [fk(i) for i in range(4)]
f = META['frames'][24]; t = f['t']
for i, p in enumerate(f['pats']): PR.pose_fork(FK[i + 1], p['x'], -p['z'], p['th'], 0, 0, p['h'])
h = f['hero']; PR.pose_fork(FK[0], h['x'], -h['z'], h['th'], 0, 0, h['h'])
for n in ('HERO_PAL', 'WRT', 'WRC'):
    if n in O: O[n].rotation_mode = 'XYZ'
for i in range(4):
    a = O['PICK%d' % i]; H.pose(a, 'work', t * 1.3 + i * 1.7); H.ground(a)
for i, q in enumerate(META['psz']):
    x = -.6 + ((t * 1.1 + i * 1.46) % 23.4); o = O['PARC%d' % i]
    o.location = B3([x, .875 + q[1] / 2, META['cz'] + (i % 3 - 1) * .06]); o.rotation_euler = (0, 0, (i % 5) * .05)
if 'WRT' in O: O['WRT'].rotation_euler = (0, 0, .7)
bpy.context.view_layer.update()

# ---------- what moves (exported separately) and what goes ----------
HERO = {o.name for r in ('FK0', 'HERO_PAL') for o in [O[r]] + list(O[r].children_recursive)}
json.dump(sorted(HERO), open(RP + 'lm_hero.json', 'w'))
gone = set()
for o in list(sc.objects):
    if o.name.startswith('WALK'): gone |= {o.name} | {c.name for c in o.children_recursive}
    if o.type == 'MESH' and o.name not in HERO:
        ms = [s.material.name.split('.')[0] for s in o.material_slots if s.material]
        if ms and all(m in ('film', 'decal') for m in ms): gone.add(o.name)
for n in gone: bpy.data.objects.remove(O[n], do_unlink=True)
log('removed', len(gone), 'hero objects', len(HERO))

# ---------- lighter people and truck tyres (subdivision off, bodies decimated) ----------
for o in sc.objects:
    if o.type != 'MESH' or o.name in HERO: continue
    top = o
    while top.parent: top = top.parent
    person = top.name.startswith(('PICK', 'IDLE', 'DRV')) or o.name.startswith('DRV')
    if person or o.name.startswith('TW'):
        heavy = o.name.startswith('TW') or o.name.endswith(('_body', '_vest'))   # boots, helmets and hair keep one level
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.levels = m.render_levels = 0 if heavy else min(m.levels, 1)
    if person and o.name.endswith('_body'):
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = .65
bpy.context.view_layer.update()
# ---------- world-space copies of every static mesh ----------
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.new('LMSTATIC'); sc.collection.children.link(col)
parts = []; ground = None
for o in list(sc.objects):
    if o.type != 'MESH' or o.name in HERO or o.hide_render or o.users_collection[0] == col: continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(o.matrix_world)
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers[0].name = 'UVMap'
    for i, s in enumerate(o.material_slots):
        if i < len(me.materials): me.materials[i] = s.material
    n = bpy.data.objects.new('S_' + o.name, me); col.objects.link(n)
    if o.name == 'Mesh_0': ground = n
    else: parts.append(n)
for o in list(sc.objects):
    if o.type == 'MESH' and o.name not in HERO and o.users_collection[0] != col: o.hide_render = True; o.hide_viewport = True
log('copies', len(parts))

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); j = bpy.context.view_layer.objects.active; j.name = name; return j
S = join(parts, 'LM_ALL')
log('joined faces', len(S.data.polygons))

# ---------- weld the triangle soup from the glTF import (shared vertices -> real UV islands) ----------
bm = bmesh.new(); bm.from_mesh(S.data)
ORG = {'skin', 'hivis', 'shirt', 'trousers', 'glove', 'boot', 'sole', 'helmet', 'eye', 'tread', 'truck_rim', 'fk_seat', 'fk_yellow', 'fk_dark'}
mnames = [m.name.split('.')[0].split('_1')[0] if m else '' for m in S.data.materials]
def organic(i): n = mnames[i]; return any(n.startswith(k) for k in ORG)
nb = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if not any(organic(f.material_index) for f in v.link_faces)], dist=.0004)
for fc in bm.faces: fc.smooth = organic(fc.material_index)
log('welded verts', nb, '->', len(bm.verts))
bm.to_mesh(S.data); bm.free()
# ---------- drop faces covered by touching geometry ----------
bm = bmesh.new(); bm.from_mesh(S.data); bm.faces.ensure_lookup_table()
tree = BVHTree.FromBMesh(bm)
kill = []
for fc in bm.faces:
    n = fc.normal
    if n.length < .5: continue
    c = fc.calc_center_median(); pts = [c] + [c.lerp(v.co, .8) for v in fc.verts[:4]]
    hid = True
    for p in pts:
        loc, nn, idx, d = tree.ray_cast(p + n * .0015, n, .02)
        if loc is None: hid = False; break
    if hid or (n.z < -.7 and c.z < .03): kill.append(fc)
log('covered faces', len(kill), 'of', len(bm.faces))
bmesh.ops.delete(bm, geom=kill, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(S.data); bm.free()

# ---------- split in two halves of equal area (west / east) ----------
bm = bmesh.new(); bm.from_mesh(S.data); bm.faces.ensure_lookup_table()
fa = sorted(((f.calc_center_median().x, f.calc_area()) for f in bm.faces))
tot = sum(a for _, a in fa); acc = 0; xs = fa[-1][0]
for x, a in fa:
    acc += a
    if acc >= tot / 2: xs = x; break
bm.free()
log('area m2', round(tot), 'split x', round(xs, 2))
bpy.ops.object.select_all(action='DESELECT'); S.select_set(True); bpy.context.view_layer.objects.active = S
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
bm = bmesh.from_edit_mesh(S.data)
for fc in bm.faces: fc.select = fc.calc_center_median().x >= xs
bmesh.update_edit_mesh(S.data); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
E = [o for o in bpy.context.selected_objects if o != S][0]; S.name = 'LM_W'; E.name = 'LM_E'
ground.name = 'LM_G'

# ---------- lightmap UVs ----------
SHAPE = sys.argv[-1] if sys.argv[-1] in ('AABB', 'CONVEX', 'CONCAVE') else 'AABB'
WEIGHT = {'floor': 1.5, 'slab': .45, 'asph': .45, 'clad': .5, 'win': .5}
def lm_uv(o, margin):
    """texel density per material class: unwrap each class on its own, bring all classes to
    metres x weight, then pack every island together"""
    me = o.data; uv = me.uv_layers.new(name='LM'); me.uv_layers.active = uv
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    cls = {}
    for i, m in enumerate(me.materials):
        w = WEIGHT.get(m.name.split('.')[0], 1.0) if m else 1.0; cls.setdefault(w, set()).add(i)
    t = time.time()
    for w, idx in cls.items():
        bpy.ops.object.mode_set(mode='EDIT'); bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        bm = bmesh.from_edit_mesh(me); bm.select_mode = {'FACE'}
        for fc in bm.faces: fc.select_set(False)
        for fc in bm.faces:
            if fc.material_index in idx: fc.select_set(True)
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        d = me.uv_layers['LM'].data; ps = [p for p in me.polygons if p.material_index in idx]
        ua = sum(abs(sum(d[l[k]].uv.x * d[l[k - 1]].uv.y - d[l[k - 1]].uv.x * d[l[k]].uv.y for k in range(len(l)))) / 2 for l in (list(p.loop_indices) for p in ps))
        sa = sum(p.area for p in ps); f = (sa / max(ua, 1e-12)) ** .5 * w
        for p in ps:
            for li in p.loop_indices: d[li].uv = d[li].uv * f
        log(o.name, 'class', w, 'faces', len(ps), 'm2', round(sa))
    log(o.name, 'smart_project', round(time.time() - t, 1))
    for p in me.polygons: p.select = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    t = time.time(); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=False, margin_method='FRACTION', margin=margin, shape_method=SHAPE)
    log(o.name, 'pack', round(time.time() - t, 1))
    bpy.ops.object.mode_set(mode='OBJECT')
for o in (S, E): lm_uv(o, .0003)
# ground: planar lightmap over the 140 m around the building (clamped beyond)
me = ground.data; uv = me.uv_layers.new(name='LM')
x0, x1, y0, y1 = -70, 70, -70, 70
for lp in me.loops:
    co = me.vertices[lp.vertex_index].co; uv.data[lp.index].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
def uvarea(me):
    d = me.uv_layers['LM'].data; tot = 0
    for p in me.polygons:
        q = [d[i].uv for i in p.loop_indices]
        tot += abs(sum(q[i].x * q[i - 1].y - q[i - 1].x * q[i].y for i in range(len(q)))) / 2
    return tot
for o in (S, E):
    me = o.data; d = me.uv_layers['LM'].data; per = {}
    for p in me.polygons:
        q = [d[i].uv for i in p.loop_indices]; ua = abs(sum(q[i].x * q[i - 1].y - q[i - 1].x * q[i].y for i in range(len(q)))) / 2
        w = WEIGHT.get(me.materials[p.material_index].name.split('.')[0], 1.0); a, u = per.get(w, (0, 0)); per[w] = (a + p.area, u + ua)
    log(o.name, 'uv used', round(uvarea(me), 3), 'texel cm @4096', {w: round(100 * (a / (u * 4096 ** 2)) ** .5, 2) for w, (a, u) in per.items()})
for o in (S, E, ground):
    a = sum(p.area for p in o.data.polygons); log(o.name, 'faces', len(o.data.polygons), 'verts', len(o.data.vertices), 'area', round(a), 'mats', len(o.data.materials))
bpy.ops.wm.save_as_mainfile(filepath=RP + 'lm.blend')
json.dump({'split': xs, 'ground': [x0, x1, y0, y1]}, open(RP + 'lm_info.json', 'w'))
log('saved lm.blend')
