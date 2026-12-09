"""Realistic workers from the CC0 MakeHuman base mesh, rig and weights (makehumancommunity/makehuman)."""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix, Quaternion

MH = '/tmp/claude-0/s/824075182483/scratchpad/mh/'
_cache = {}

def _load():
    if 'base' in _cache: return _cache['base']
    V = []; UV = []; F = []; FG = []; FUV = []; cur = None
    for l in open(MH + 'base.obj'):
        if l.startswith('v '): V.append([float(a) for a in l.split()[1:4]])
        elif l.startswith('vt '): UV.append([float(a) for a in l.split()[1:3]])
        elif l.startswith('g '): cur = l.split()[1]
        elif l.startswith('f '):
            idx = [p.split('/') for p in l.split()[1:]]
            F.append([int(p[0]) - 1 for p in idx]); FUV.append([int(p[1]) - 1 for p in idx]); FG.append(cur)
    skel = json.load(open(MH + 'default.mhskel'))
    W = json.load(open(MH + 'default_weights.mhw'))['weights']
    _cache['base'] = (V, UV, F, FG, FUV, skel, W)
    return _cache['base']

def _target(name):
    d = {}
    for l in open(MH + name):
        if l[0] in '#\n': continue
        p = l.split()
        if len(p) == 4: d[int(p[0])] = (float(p[1]), float(p[2]), float(p[3]))
    return d

def _shape(sex, height=0.0, muscle=0.0, weight=0.0):
    V, *_ = _load()
    key = (sex, height, muscle, weight)
    if key in _cache: return _cache[key]
    P = [v[:] for v in V]
    def add(t, w):
        for i, d in t.items():
            P[i][0] += d[0] * w; P[i][1] += d[1] * w; P[i][2] += d[2] * w
    g = 'male' if sex == 'm' else 'female'
    for e in ('caucasian', 'african', 'asian'): add(_target(f'{e}-{g}-young.target'), 1 / 3)
    if sex == 'm':
        if height: add(_target('male-young-averagemuscle-averageweight-maxheight.target'), height)
        if muscle: add(_target('universal-male-young-maxmuscle-averageweight.target'), muscle)
        if weight: add(_target('universal-male-young-averagemuscle-maxweight.target'), weight)
    _cache[key] = P
    return P

# MakeHuman (x right-of-viewer = model left, y up, z forward, decimetres) -> Blender (X forward, Y left, Z up, metres)
def _cv(p): return Vector((p[2] * .1, p[0] * .1, p[1] * .1))

HEAD_BONES = ('head', 'neck', 'jaw', 'eye', 'tongue', 'special', 'levator', 'oris', 'temporalis', 'risorius', 'orbicularis', 'mandible')
def _region(bone):
    b = bone.lower()
    if b.startswith(('wrist', 'metacarpal', 'finger', 'thumb')): return 'hand'
    if b.startswith(('foot', 'toe')): return 'boot'
    if b.startswith(('upperleg', 'lowerleg', 'pelvis', 'root')): return 'legs'
    if b.startswith(('upperarm', 'lowerarm')): return 'sleeve'
    if b.startswith(('spine', 'clavicle', 'breast', 'shoulder')): return 'torso'
    return 'skin'

def _mat(name, fn):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    fn(m.node_tree, m.node_tree.nodes['Principled BSDF'])
    return m

def P(nt, bsdf, **kw):
    for k, v in kw.items():
        bsdf.inputs[k].default_value = v

def skin_mat(tone):
    def f(nt, b):
        P(nt, b, **{'Base Color': tone, 'Roughness': .48, 'Subsurface Weight': .25, 'Subsurface Radius': (1, .35, .2), 'Subsurface Scale': .012})
    return _mat('skin_%02d%02d%02d' % tuple(int(c * 99) for c in tone[:3]), f)

def fabric_mat(name, col, rough=.85, sheen=.4):
    def f(nt, b):
        P(nt, b, **{'Base Color': col, 'Roughness': rough, 'Sheen Weight': sheen, 'Sheen Roughness': .6})
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 2
        bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .12; bm.inputs['Distance'].default_value = .002
        nt.links.new(n.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    return _mat(name, f)

def striped_mat(name, base, rough, bands, stripe=(.78, .8, .82)):
    """Fabric with retro-reflective bands at the given heights (object space Z, metres)."""
    def f(nt, b):
        P(nt, b, **{'Base Color': base, 'Roughness': rough, 'Sheen Weight': .3})
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        acc = None
        for (z0, z1) in bands:
            a = nt.nodes.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = z0; nt.links.new(sep.outputs['Z'], a.inputs[0])
            c = nt.nodes.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.inputs[1].default_value = z1; nt.links.new(sep.outputs['Z'], c.inputs[0])
            m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; nt.links.new(a.outputs[0], m.inputs[0]); nt.links.new(c.outputs[0], m.inputs[1])
            if acc is None: acc = m
            else:
                mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(acc.outputs[0], mx.inputs[0]); nt.links.new(m.outputs[0], mx.inputs[1]); acc = mx
        mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs['A'].default_value = base; mc.inputs['B'].default_value = (*stripe, 1)
        nt.links.new(acc.outputs[0], mc.inputs['Factor']); nt.links.new(mc.outputs['Result'], b.inputs['Base Color'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough; mr.inputs['To Max'].default_value = .25
        nt.links.new(acc.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
        mm = nt.nodes.new('ShaderNodeMapRange'); mm.inputs['To Min'].default_value = 0; mm.inputs['To Max'].default_value = .55
        nt.links.new(acc.outputs[0], mm.inputs['Value']); nt.links.new(mm.outputs['Result'], b.inputs['Metallic'])
    return _mat(name, f)

def simple(name, col, rough=.5, metal=0.0, **kw):
    def f(nt, b): P(nt, b, **{'Base Color': col, 'Roughness': rough, 'Metallic': metal}, **kw)
    return _mat(name, f)

HIVIS = (0.78, 0.95, 0.02, 1)
NAVY = (0.018, 0.026, 0.05, 1)
CHAR = (0.045, 0.047, 0.05, 1)

def make_human(name, sex='m', tone=(0.62, 0.40, 0.29, 1), helmet=(0.92, 0.92, 0.9, 1), height=0.0, muscle=0.2, weight=0.15,
               shirt=NAVY, trousers=CHAR, vest=True, collection=None):
    V, UV, F, FG, FUV, skel, W = _load()
    Pm = _shape(sex, height, muscle, weight)
    col = collection or bpy.context.scene.collection
    oy = min(p[1] for p in Pm)
    global _cv
    def _cv(p, _o=oy): return Vector((p[2] * .1, p[0] * .1, (p[1] - _o) * .1))
    # joints
    J = {k: sum((_cv(Pm[i]) for i in idx), Vector()) / len(idx) for k, idx in skel['joints'].items()}
    # body + eyes
    keep = [i for i, g in enumerate(FG) if g in ('body', 'helper-l-eye', 'helper-r-eye')]
    used = sorted({v for i in keep for v in F[i]}); remap = {v: n for n, v in enumerate(used)}
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata([_cv(Pm[v]) for v in used], [], [[remap[v] for v in F[i]] for i in keep])
    ob = bpy.data.objects.new(name + '_body', me); col.objects.link(ob)
    # weights
    vg = {}
    for bone, lst in W.items():
        g = ob.vertex_groups.new(name=bone); vg[bone] = g
        for vi, w in lst:
            if vi in remap: g.add([remap[vi]], w, 'REPLACE')
    # face regions by dominant bone
    dom = {}
    for bone, lst in W.items():
        for vi, w in lst:
            if vi in remap and w > dom.get(vi, ('', 0))[1]: dom[vi] = (bone, w)
    mats = {'skin': skin_mat(tone), 'hand': simple('glove', (0.05, 0.05, 0.055, 1), .7) if sex else None,
            'boot': simple('boot', (0.025, 0.022, 0.02, 1), .45),
            'legs': striped_mat('trousers_%d' % id(trousers), trousers, .88, [(.30, .345)]),
            'sleeve': fabric_mat('shirt_%d' % id(shirt), shirt, .82), 'torso': fabric_mat('shirt_%d' % id(shirt), shirt, .82),
            'eye': simple('eye', (0.06, 0.04, 0.03, 1), .15)}
    order = ['skin', 'hand', 'boot', 'legs', 'sleeve', 'torso', 'eye']
    for k in order: me.materials.append(mats[k])
    poly_region = []
    for pi, i in enumerate(keep):
        if FG[i] != 'body': r = 'eye'
        else:
            cnt = {}
            for v in F[i]:
                b = dom.get(v, ('spine01', 1))[0]; r0 = _region(b); cnt[r0] = cnt.get(r0, 0) + 1
            r = max(cnt, key=cnt.get)
        me.polygons[pi].material_index = order.index(r); poly_region.append(r)
    # --- garments: inflate and relax clothing regions so they read as loose workwear, not skin
    vreg = {}
    for vi, (b, w) in dom.items():
        if vi in remap: vreg[remap[vi]] = _region(b)
    OFF = {'legs': .017, 'torso': .013, 'sleeve': .012, 'hand': .003, 'boot': 0.0, 'skin': 0.0}
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.normal_update()
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    co = [v.co.copy() for v in bm.verts]; nr = [v.normal.copy() for v in bm.verts]
    cloth = [vreg.get(i, 'skin') in ('legs', 'torso', 'sleeve') for i in range(len(co))]
    for it in range(6):
        new = co[:]
        for i, c in enumerate(cloth):
            if c and nb[i]:
                avg = sum((co[j] for j in nb[i]), Vector()) / len(nb[i]); new[i] = co[i].lerp(avg, .5)
        co = new
    for i, v in enumerate(bm.verts):
        v.co = co[i] + nr[i] * OFF.get(vreg.get(i, 'skin'), 0)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    # armature
    ad = bpy.data.armatures.new(name + '_rig'); ao = bpy.data.objects.new(name, ad); col.objects.link(ao)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, b in skel['bones'].items():
        e = ad.edit_bones.new(bn); e.head = J[b['head']]; e.tail = J[b['tail']]
        if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, .01))
        d = (e.tail - e.head).normalized()
        e.align_roll(Vector((1, 0, 0)) if abs(d.x) < .8 else Vector((0, 0, 1)))
        eb[bn] = e
    for bn, b in skel['bones'].items():
        if b['parent']: eb[bn].parent = eb[b['parent']]; eb[bn].use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent = ao
    am = ob.modifiers.new('arm', 'ARMATURE'); am.object = ao
    ob.modifiers.move(1, 0)  # armature before subsurf
    # vest shell: torso faces offset outward
    if vest:
        bm = bmesh.new(); bm.from_mesh(me)
        zw = (J['upperleg01.L____head'].z + J['spine05____head'].z) / 2 + .1 if 'spine05____head' in J else 1.0
        ys = abs(J['upperarm01.L____head'].y) + .02; zn = J['neck01____head'].z - .02
        def vestf(f, r):
            c = f.calc_center_median()
            return r in ('torso', 'sleeve', 'legs') and zw < c.z < zn + .05 and abs(c.y) < ys and not (c.z > zn - .06 and c.x > -.02 and abs(c.y) < .07)
        keepf = [vestf(f, r) for f, r in zip(bm.faces, poly_region)]
        dl = [f for f, k in zip(bm.faces, keepf) if not k]
        bmesh.ops.delete(bm, geom=dl, context='FACES')
        bm.normal_update()
        for v in bm.verts: v.co += v.normal * .012
        vm = bpy.data.meshes.new(name + '_vest'); bm.to_mesh(vm); bm.free()
        vm.materials.clear(); vm.materials.append(striped_mat('hivis', HIVIS, .62, [(1.02, 1.07), (1.24, 1.29)]))
        for p in vm.polygons: p.material_index = 0; p.use_smooth = True
        vo = bpy.data.objects.new(name + '_vest', vm); col.objects.link(vo); vo.parent = ao
        # copy weights by vertex position order (bmesh keeps order of surviving verts)
        src = {tuple(round(c, 5) for c in (v.co - v.normal * 0).to_tuple()): v.index for v in me.vertices}
        for g in ob.vertex_groups: vo.vertex_groups.new(name=g.name)
        # map: nearest original vertex (same index ordering after deletion of faces keeps verts that remain)
        bm2 = bmesh.new(); bm2.from_mesh(me)
        keepv = sorted({v.index for f, k in zip(bm2.faces, keepf) if k for v in f.verts}); bm2.free()
        for ni, oi in enumerate(keepv):
            for ge in me.vertices[oi].groups:
                vo.vertex_groups[ge.group].add([ni], ge.weight, 'REPLACE')
        so = vo.modifiers.new('sol', 'SOLIDIFY'); so.thickness = .006; so.offset = -1
        a2 = vo.modifiers.new('arm', 'ARMATURE'); a2.object = ao
        vo.modifiers.move(1, 0)
        s2 = vo.modifiers.new('sub', 'SUBSURF'); s2.levels = 1; s2.render_levels = 1
    # boots: rounded leather boot with rubber sole on each foot bone
    for side in ('L', 'R'):
        fb = ad.bones['foot.' + side]
        h = fb.head_local.copy(); t = fb.tail_local.copy()
        dirv = Vector((t.x - h.x, t.y - h.y, 0)).normalized()
        L = .30; Wd = .118
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        for v in bm.verts:
            x, y, z = v.co  # -.5..5
            zz = z + .5
            top = .095 if x > .1 else .17        # low toe box, high ankle collar
            if x > .1: top = .095 - (x - .1) * .09
            v.co = Vector(((x) * L, y * Wd * (1 - .25 * max(0, x - .2)), zz * top))
        bm.to_mesh(bpy.data.meshes.new('tmp')) if False else None
        bm_me = bpy.data.meshes.new(name + '_boot' + side); bm.to_mesh(bm_me); bm.free()
        bm_me.materials.append(simple('boot', (0.025, 0.022, 0.02, 1), .45))
        for p in bm_me.polygons: p.use_smooth = True
        bo = bpy.data.objects.new(name + '_boot' + side, bm_me); col.objects.link(bo)
        sb = bo.modifiers.new('sub', 'SUBSURF'); sb.levels = 2; sb.render_levels = 2
        # sole
        so_me = bpy.data.meshes.new(name + '_sole' + side); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector((v.co.x * (L + .012), v.co.y * (Wd + .012), (v.co.z + .5) * .028))
        bm.to_mesh(so_me); bm.free(); so_me.materials.append(simple('sole', (0.012, 0.012, 0.012, 1), .8))
        sol = bpy.data.objects.new(name + '_sole' + side, so_me); col.objects.link(sol)
        sb2 = sol.modifiers.new('bev', 'BEVEL'); sb2.width = .008; sb2.segments = 2
        ang = math.atan2(dirv.y, dirv.x)
        heel = Vector((h.x - dirv.x * .085, h.y - dirv.y * .085, 0))
        cen = heel + dirv * (L / 2)
        for o, z0 in ((bo, .022), (sol, 0)):
            o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = 'foot.' + side
            bpy.context.view_layer.update()
            o.matrix_world = Matrix.Translation(Vector((cen.x, cen.y, z0))) @ Matrix.Rotation(ang, 4, 'Z')
    # hide bare feet inside the boots
    for p in me.polygons:
        if poly_region[p.index] == 'boot': p.material_index = order.index('boot')
    # helmet on head bone
    hb = ad.bones['head']
    top = J[skel['bones']['head']['tail']] if 'head' in skel['bones'] else hb.tail_local
    hm = bpy.data.meshes.new(name + '_helmet'); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1)
    for v in list(bm.verts):
        if v.co.z < -.05: bm.verts.remove(v)
    for v in bm.verts:
        v.co.x *= .124; v.co.y *= .108; v.co.z *= .104
        if abs(v.co.y) < .012 and v.co.z > .06: v.co.z += .008  # crown ridge
    bm.to_mesh(hm); bm.free()
    hmat = simple('helmet_%02d%02d%02d' % tuple(int(c * 99) for c in helmet[:3]), helmet, .28, coat=None) if False else simple('helmet_%02d%02d%02d' % tuple(int(c * 99) for c in helmet[:3]), helmet, .3, **{'Coat Weight': .5, 'Coat Roughness': .15})
    hm.materials.append(hmat)
    for p in hm.polygons: p.use_smooth = True
    ho = bpy.data.objects.new(name + '_helmet', hm); col.objects.link(ho)
    s3 = ho.modifiers.new('sol', 'SOLIDIFY'); s3.thickness = .012
    # brim
    bmr = bpy.data.meshes.new(name + '_brim'); bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=28, radius=1)
    for v in bm.verts:
        fx = max(0.0, v.co.x)
        v.co.x = v.co.x * (.132 + .05 * fx) ; v.co.y *= .118; v.co.z = -.004 * fx
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -.02 and False], context='VERTS')
    bm.to_mesh(bmr); bm.free(); bmr.materials.append(hmat)
    bro = bpy.data.objects.new(name + '_brim', bmr); col.objects.link(bro)
    s4 = bro.modifiers.new('sol', 'SOLIDIFY'); s4.thickness = .008
    # place helmet: centre of skull
    hj = J['head____head']; crown = J['head____tail']
    c = hj.lerp(crown, .6) + Vector((-.012, 0, .005))
    bpy.context.view_layer.update()
    for o, dz in ((ho, 0), (bro, -.004)):
        o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = 'head'
        bpy.context.view_layer.update()
        o.matrix_world = Matrix.Translation(c + Vector((0, 0, dz)))
    # sole offset: lowest mesh point minus lowest foot-bone point (rest)
    fz = min(min(ao.data.bones[b].head_local.z, ao.data.bones[b].tail_local.z) for b in ao.data.bones.keys() if b.startswith(('foot', 'toe')))
    ao['sole'] = min(v.co.z for v in me.vertices) - fz
    return ao

# ---------------- posing ----------------
def _upd(): bpy.context.view_layer.update()

def reset(ao):
    for pb in ao.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

def aim(ao, bone, d, upd=True):
    """Rotate a bone (posed) so that its direction in armature space becomes d (minimal rotation)."""
    pb = ao.pose.bones[bone]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    M = pb.matrix.copy(); h = pb.head.copy()
    R = q.to_matrix().to_4x4() @ M.to_3x3().to_4x4()
    pb.matrix = Matrix.Translation(h) @ R
    if upd: _upd()

def twist(ao, bone, axis, ang):
    pb = ao.pose.bones[bone]
    pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(axis, ang)

def rot(v, axis, a): return Quaternion(axis, a) @ Vector(v)

FWD = Vector((1, 0, 0)); UP = Vector((0, 0, 1)); LEFT = Vector((0, 1, 0))
FINGERS = ['finger%d-%d' % (f, j) for f in range(2, 6) for j in (1, 2, 3)]

CURL_AXIS = [(1, 0, 0)]
def curl(ao, side, amt):
    ax = CURL_AXIS[0]
    for f in range(1, 6):
        for j in (1, 2, 3):
            n = 'finger%d-%d.%s' % (f, j, side)
            if n in ao.pose.bones:
                ao.pose.bones[n].rotation_quaternion = Quaternion(ax, amt * (.6 if f == 1 else 1) * (1 if j > 1 else .7))

def pose(ao, kind, ph=0.0, k=0.0):
    """kind: walk (ph radians), stand, work (ph cycle), drive, tablet."""
    reset(ao); _upd()
    s, c = math.sin(ph), math.cos(ph)
    def leg(side, hip, knee, ankle=0.0, spread=0.0):
        sg = 1 if side == 'L' else -1
        thigh = rot(-UP, LEFT, -hip); thigh = rot(thigh, FWD, sg * spread)
        aim(ao, 'upperleg01.' + side, thigh); aim(ao, 'upperleg02.' + side, thigh)
        shin = rot(thigh, LEFT, knee)
        aim(ao, 'lowerleg01.' + side, shin); aim(ao, 'lowerleg02.' + side, shin)
        foot = rot(FWD, LEFT, ankle + hip - knee); foot = (foot + Vector((0, 0, -.25))).normalized()
        aim(ao, 'foot.' + side, foot)
    def arm(side, flex, abd, elbow, fore_in=0.0):
        sg = 1 if side == 'L' else -1
        up = rot(-UP, LEFT, -flex); up = rot(up, FWD, sg * abd)
        aim(ao, 'upperarm01.' + side, up); aim(ao, 'upperarm02.' + side, up)
        lo = rot(up, LEFT, -elbow); lo = rot(lo, UP, -sg * fore_in)
        aim(ao, 'lowerarm01.' + side, lo); aim(ao, 'lowerarm02.' + side, lo)
        aim(ao, 'wrist.' + side, lo)
    def spine(lean=0.0, side=0.0, turn=0.0):
        for i, b in enumerate(('spine05', 'spine04', 'spine03', 'spine02', 'spine01')):
            if b in ao.pose.bones:
                d = rot(UP, LEFT, lean * (i + 1) / 5); d = rot(d, FWD, side * (i + 1) / 5)
                aim(ao, b, d)
    def head(pitch=0.0, yaw=0.0):
        for b in ('neck01', 'neck02', 'neck03', 'head'):
            if b in ao.pose.bones: aim(ao, b, rot(rot(UP, LEFT, pitch), UP, yaw))
    pb = ao.pose.bones
    if kind == 'walk':
        spine(.05, 0, 0); head(-.05)
        leg('L', .42 * s, .1 + .55 * max(0, -c) + .15, -.1 * s); leg('R', -.42 * s, .1 + .55 * max(0, c) + .15, .1 * s)
        arm('L', -.38 * s, .12, .3 + .15 * max(0, -s)); arm('R', .38 * s, .12, .3 + .15 * max(0, s))
        curl(ao, 'L', .45); curl(ao, 'R', .45)
        pb['root'].location = (0, abs(c) * .02, 0) if 'root' in pb else (0, 0, 0)
    elif kind == 'stand':
        spine(.02); head(-.02, k)
        leg('L', .02, .04, 0, .04); leg('R', -.01, .04, 0, .04)
        arm('L', .05, .1, .15); arm('R', .05, .1, .15); curl(ao, 'L', .5); curl(ao, 'R', .5)
    elif kind == 'work':
        a = .5 - .5 * math.cos(ph)
        spine(.22 + .06 * a, 0, 0); head(.28)
        leg('L', .06, .1, 0, .06); leg('R', .02, .08, 0, .06)
        arm('L', .32 + .2 * a, .1, .85 + .2 * a, .35); arm('R', .5 - .18 * a, .12, .95 - .2 * a, .4)
        curl(ao, 'L', .6); curl(ao, 'R', .7)
    elif kind == 'tablet':
        spine(.08); head(.42, .05)
        leg('L', .03, .05, 0, .05); leg('R', -.03, .05, 0, .05)
        arm('L', .3, .1, 1.3, .6); arm('R', .28, .12, 1.25, .55); curl(ao, 'L', .5); curl(ao, 'R', .9)
    elif kind == 'drive':
        spine(-.08); head(.05, k)
        leg('L', 1.45, 1.45, -.1, .12); leg('R', 1.4, 1.5, -.1, .1)
        arm('L', .9, .12, .7, .2); arm('R', .75, .15, .9, .35)
        curl(ao, 'L', .9); curl(ao, 'R', .9)
    _upd()

def ground(ao, z=0.0):
    pb = ao.pose.bones
    low = min(min(pb[b].head.z, pb[b].tail.z) for b in pb.keys() if b.startswith(('foot', 'toe')))
    ao.location.z = z - (low + ao['sole'])

def feet_z(ao):
    """lowest point of the posed feet (armature space) to ground the character"""
    z = min(ao.pose.bones['toe1-1.L'].tail.z if 'toe1-1.L' in ao.pose.bones else 0, ao.pose.bones['foot.L'].tail.z, ao.pose.bones['foot.R'].tail.z,
            ao.pose.bones['foot.L'].head.z - .08, ao.pose.bones['foot.R'].head.z - .08)
    return z
