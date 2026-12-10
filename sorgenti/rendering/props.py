"""Procedural, render-quality props: counterbalance electric forklift and truck wheels (Blender: X fwd, Y left, Z up)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

def mat(name, col, rough=.5, metal=0.0, emit=None, estr=0.0, coat=0.0, bump=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if emit: b.inputs['Emission Color'].default_value = emit; b.inputs['Emission Strength'].default_value = estr
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump[0]; n.inputs['Detail'].default_value = 6
        bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = bump[1]; bm.inputs['Distance'].default_value = .002
        nt.links.new(n.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
        # wear: roughness variation
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough * .8; r.inputs['To Max'].default_value = min(1, rough * 1.3)
        nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    return m

def M():
    return dict(
        yel=mat('fk_yellow', (0.80, 0.42, 0.0, 1), .32, coat=.6, bump=(60, .03)),
        dark=mat('fk_dark', (0.022, 0.024, 0.027, 1), .45, .2, bump=(80, .05)),
        black=mat('fk_black', (0.012, 0.012, 0.013, 1), .55),
        rub=mat('rubber', (0.018, 0.018, 0.019, 1), .82),
        chrome=mat('chrome', (0.85, 0.86, 0.88, 1), .08, 1.0),
        steel=mat('fk_steel', (0.12, 0.12, 0.13, 1), .42, .9, bump=(120, .1)),
        rim=mat('fk_rim', (0.78, 0.45, 0.0, 1), .38, .2),
        seat=mat('fk_seat', (0.02, 0.02, 0.022, 1), .6, bump=(300, .15)),
        glass=mat('fk_lens', (0.9, 0.9, 0.9, 1), .05, emit=(1, .95, .85, 1), estr=6),
        red=mat('fk_tail', (0.4, 0.01, 0.01, 1), .2, emit=(1, .05, .02, 1), estr=2.5),
        beacon=mat('fk_beacon', (1, .4, 0, 1), .2, emit=(1, .35, 0, 1), estr=8),
        grey=mat('fk_grey', (0.18, 0.19, 0.2, 1), .5, .3),
        screen=mat('fk_screen', (0.01, 0.02, 0.03, 1), .1, emit=(.2, .55, .9, 1), estr=1.5),
    )

def obj(name, me, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, coll=None):
    if isinstance(m, list):
        for x in m: me.materials.append(x)
    else: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def bevel(o, w=.02, seg=3, ang=45):
    b = o.modifiers.new('bev', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(ang)
    b.harden_normals = False
    return o

def box(name, size, loc, m, parent=None, bev=.015, rot=(0, 0, 0), coll=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = obj(name, me, m, parent, loc, rot, smooth=False, coll=coll)
    if bev: bevel(o, bev); [setattr(p, 'use_smooth', True) for p in me.polygons]; o.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    return o

def prism(name, pts2d, y0, y1, m, parent=None, bev=.02, coll=None):
    """Extrude a side profile (x,z points) across Y from y0 to y1."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts2d]; b = [bm.verts.new((x, y1, z)) for x, z in pts2d]
    n = len(pts2d); bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = obj(name, me, m, parent, smooth=False, coll=coll)
    if bev: bevel(o, bev); [setattr(p, 'use_smooth', True) for p in me.polygons]; o.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    return o

def cyl(name, r, depth, loc, m, parent=None, axis='Y', seg=32, bev=.004, coll=None, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    if axis == 'Y': bmesh.ops.rotate(bm, verts=bm.verts[:], matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    elif axis == 'X': bmesh.ops.rotate(bm, verts=bm.verts[:], matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    bm.to_mesh(me); bm.free()
    o = obj(name, me, m, parent, loc, smooth=True, coll=coll)
    if bev: bevel(o, bev, 2, 40)
    return o

def tube(name, a, b, r, m, parent=None, seg=16, sq=False, coll=None):
    a, b = Vector(a), Vector(b); d = b - a
    if sq: o = box(name, (r * 2, r * 2, d.length), (0, 0, 0), m, parent, bev=r * .25, coll=coll)
    else: o = cyl(name, r, d.length, (0, 0, 0), m, parent, axis='Z', seg=seg, bev=0, coll=coll)
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    return o

def lathe(name, prof, m, parent=None, seg=48, coll=None):
    """prof: list of (radius, y) around the Y axis (wheel axle)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for k in range(seg):
        a = 2 * math.pi * k / seg; c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * c, y, r * s)) for r, y in prof])
    for k in range(seg):
        r0, r1 = rings[k], rings[(k + 1) % seg]
        for i in range(len(prof) - 1):
            bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    return obj(name, me, m, parent, coll=coll)

def tread_mat(name, r, lugs=24):
    """rubber with tread blocks via bump from the angle around the axle"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.017, 0.017, 0.018, 1); b.inputs['Roughness'].default_value = .85
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; nt.links.new(sp.outputs['Z'], at.inputs[0]); nt.links.new(sp.outputs['X'], at.inputs[1])
    ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = lugs / (2 * math.pi) * 1.0; nt.links.new(at.outputs[0], ml.inputs[0])
    # chevron: add |y| offset
    ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(sp.outputs['Y'], ab.inputs[0])
    ab2 = nt.nodes.new('ShaderNodeMath'); ab2.operation = 'MULTIPLY'; ab2.inputs[1].default_value = 6; nt.links.new(ab.outputs[0], ab2.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(ml.outputs[0], ad.inputs[0]); nt.links.new(ab2.outputs[0], ad.inputs[1])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(ad.outputs[0], fr.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = .42; nt.links.new(fr.outputs[0], st.inputs[0])
    # only on the tread band (radius close to r)
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    cx = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sp.outputs['X'], cx.inputs['X']); nt.links.new(sp.outputs['Z'], cx.inputs['Z']); nt.links.new(cx.outputs[0], ln.inputs[0])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = r * .955; nt.links.new(ln.outputs['Value'], gt.inputs[0])
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(st.outputs[0], mm.inputs[0]); nt.links.new(gt.outputs[0], mm.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .012
    nt.links.new(mm.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def tire(name, r, w, parent, m_rim, coll=None, truck=False):
    g = bpy.data.objects.new(name, None); (coll or bpy.context.scene.collection).objects.link(g); g.parent = parent
    ri = r * (.6 if truck else .58)
    prof = [(ri, w * .5), (r * .9, w * .52), (r * .975, w * .46), (r, w * .34), (r, -w * .34), (r * .975, -w * .46), (r * .9, -w * .52), (ri, -w * .5)]
    lathe(name + '_tire', prof, tread_mat('tread_%d' % int(r * 100), r, 30 if truck else 22), g, coll=coll)
    # sidewall shoulders: smoother look through subdivision of the lathe
    t = g.children[-1]; s = t.modifiers.new('sub', 'SUBSURF'); s.levels = 1; s.render_levels = 1
    # rim: dished disc
    if truck:
        rp = [(0, w * .3), (ri * .35, w * .3), (ri * .42, w * .26), (ri * .78, w * .2), (ri * .98, w * .34), (ri, w * .42), (ri * .99, -w * .42), (ri * .97, -w * .38), (0, -w * .38)]
    else:
        rp = [(0, w * .36), (ri * .3, w * .36), (ri * .45, w * .28), (ri * .85, w * .28), (ri, w * .46), (ri, -w * .46), (0, -w * .46)]
    lathe(name + '_rim', rp, m_rim, g, coll=coll)
    hub = cyl(name + '_hub', ri * .28, w * .2, (0, w * .33, 0), bpy.data.materials['fk_grey'] if not truck else bpy.data.materials['chrome'], g, coll=coll)
    nn = 10 if truck else 5
    for k in range(nn):
        a = 2 * math.pi * k / nn
        cyl(name + '_nut%d' % k, ri * .055, w * .08, (math.cos(a) * ri * .4, w * .31, math.sin(a) * ri * .4), bpy.data.materials['chrome'], g, seg=6, bev=0, coll=coll)
    if truck:  # hand holes in the disc
        for k in range(8):
            a = 2 * math.pi * (k + .5) / 8
            cyl(name + '_hole%d' % k, ri * .1, w * .05, (math.cos(a) * ri * .66, w * .235, math.sin(a) * ri * .66), bpy.data.materials['fk_black'], g, seg=16, bev=0, coll=coll)
    return g

def forklift(name, coll=None):
    m = M()
    root = bpy.data.objects.new(name, None); (coll or bpy.context.scene.collection).objects.link(root)
    P = lambda *a, **k: k.setdefault('coll', coll) and None
    def B(n, size, loc, mm, bev=.015, rot=(0, 0, 0), par=root): return box(name + '_' + n, size, loc, mm, par, bev, rot, coll)
    # ---- chassis & body (side profile extruded) ----
    prism(name + '_body', [(-1.0, .13), (-.18, .13), (-.18, .66), (-1.0, .66)], -.5, .5, m['yel'], root, .03, coll)
    prism(name + '_nose', [(-.2, .13), (.40, .13), (.46, .2), (.46, .58), (.34, .66), (-.2, .66)], -.33, .33, m['yel'], root, .03, coll)
    prism(name + '_hood', [(-.98, .66), (-.16, .66), (-.16, .9), (-.3, .95), (-.98, .95)], -.47, .47, m['yel'], root, .035, coll)
    prism(name + '_cowl', [(-.16, .66), (.34, .66), (.3, .86), (.02, 1.0), (-.16, 1.0)], -.44, .44, m['yel'], root, .03, coll)
    # counterweight with rounded tail
    cw = prism(name + '_cw', [(-1.62, .16), (-.96, .16), (-.96, 1.08), (-1.5, 1.12), (-1.6, 1.0), (-1.66, .7), (-1.66, .32)], -.53, .53, m['yel'], root, .07, coll)
    B('bumper', (.12, 1.08, .18), (-1.63, 0, .25), m['dark'], .03)
    B('cw_slot', (.02, .3, .08), (-1.665, 0, .5), m['black'], .005)
    for s in (1, -1):
        B('tail%d' % s, (.02, .1, .07), (-1.655, s * .4, .82), m['red'], .006)
        B('step%d' % s, (.32, .1, .03), (-.12, s * .52, .3), m['dark'], .008)
        # front fenders: flat plate over the drive wheels with turned-down lips
        B('fender%d' % s, (.7, .27, .025), (.2, s * .47, .665), m['dark'], .008)
        B('flip%d' % s, (.025, .27, .12), (.55, s * .47, .61), m['dark'], .006)
        B('blip%d' % s, (.025, .27, .2), (-.15, s * .47, .57), m['dark'], .006)
        # side panel vents
        for k in range(5): B('vent%d_%d' % (s, k), (.22, .01, .014), (-.6, s * .505, .36 + k * .045), m['dark'], .003)
    # trim the fenders to upper half: cut with a boolean-free trick -> scale nothing; keep full ring hidden under body (lower half inside tyre)
    # dashboard & steering
    B('dash', (.12, .5, .05), (-.05, 0, 1.02), m['dark'], .01, (0, -.5, 0))
    cyl(name + '_scr', .055, .01, (.0, 0, 1.06), m['screen'], root, axis='X', seg=24, coll=coll).rotation_euler = (0, -.5, 0)
    tube(name + '_col', (.04, 0, .98), (-.17, 0, 1.2), .03, m['dark'], root, coll=coll)
    sw = bpy.data.meshes.new(name + '_wheel'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=.17, radius2=.17, depth=.001); bm.free()
    tw = bpy.data.objects.new(name + '_swheel', bpy.data.meshes.new('t'));
    bpy.data.objects.remove(tw)
    tor = bpy.data.meshes.new(name + '_torus'); bm = bmesh.new()
    R, rr, S1, S2 = .165, .016, 36, 10
    rings = []
    for i in range(S1):
        a = 2 * math.pi * i / S1
        rings.append([bm.verts.new(((R + rr * math.cos(b)) * math.cos(a), (R + rr * math.cos(b)) * math.sin(a), rr * math.sin(b))) for b in [2 * math.pi * j / S2 for j in range(S2)]])
    for i in range(S1):
        for j in range(S2):
            bm.faces.new((rings[i][j], rings[(i + 1) % S1][j], rings[(i + 1) % S1][(j + 1) % S2], rings[i][(j + 1) % S2]))
    bm.to_mesh(tor); bm.free()
    to = obj(name + '_steer', tor, m['black'], root, (-.2, 0, 1.22), (0, -.62, 0), coll=coll)
    tube(name + '_spoke', (-.2, 0, 1.22), (-.2 - .14 * math.cos(.62), 0, 1.22 + .14 * math.sin(.62) * 0 - .09), .012, m['black'], root, coll=coll)
    cyl(name + '_knob', .02, .06, (-.28, -.11, 1.29), m['black'], root, axis='Z', coll=coll)
    # seat
    B('seatbase', (.46, .5, .1), (-.6, 0, 1.0), m['seat'], .04)
    B('seatback', (.1, .48, .48), (-.86, 0, 1.27), m['seat'], .04, (0, -.18, 0))
    B('armrest', (.3, .08, .05), (-.55, -.3, 1.15), m['dark'], .015)
    for k in range(4): tube(name + '_lever%d' % k, (-.42 + k * .035, -.3, 1.17), (-.42 + k * .035, -.3, 1.26), .007, m['black'], root, coll=coll)
    # overhead guard
    for s in (1, -1):
        tube(name + '_fpost%d' % s, (.33, s * .47, .62), (.04, s * .47, 2.13), .035, m['dark'], root, sq=True, coll=coll)
        tube(name + '_rpost%d' % s, (-1.0, s * .47, .95), (-1.03, s * .47, 2.13), .035, m['dark'], root, sq=True, coll=coll)
        B('rail%d' % s, (1.17, .07, .07), (-.5, s * .47, 2.15), m['dark'], .01)
        B('wl%d' % s, (.06, .1, .08), (.08, s * .47, 2.05), m['dark'], .01)
        B('wlg%d' % s, (.01, .08, .06), (.115, s * .47, 2.05), m['glass'], .002)
        B('mirror%d' % s, (.02, .16, .1), (.07, s * .58, 2.0), m['black'], .01)
        tube(name + '_mstem%d' % s, (.06, s * .48, 2.0), (.07, s * .55, 2.0), .008, m['black'], root, coll=coll)
    for x in (.04, -1.03): B('cross%.1f' % x, (.07, 1.0, .07), (x, 0, 2.15), m['dark'], .01)
    for k in range(5): B('slat%d' % k, (.04, .95, .025), (-.82 + k * .19, 0, 2.165), m['dark'], .005)
    cyl(name + '_beaconbase', .05, .03, (-.95, .32, 2.2), m['dark'], root, axis='Z', coll=coll)
    cyl(name + '_beacon', .04, .07, (-.95, .32, 2.25), m['beacon'], root, axis='Z', coll=coll)
    # ---- mast: three telescopic stages (outer fixed, middle and inner slide) so it stays in one piece up to 3.5 m ----
    def stage(nm, par, x0, x1, y0, y1, z0, z1, bars):
        for s in (1, -1):
            prism(name + '_%s%d' % (nm, s), [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], s * y0, s * y1, m['dark'], par, .006, coll)
        for z in bars: B('%sx%.2f' % (nm, z), (x1 - x0 + .012, 2 * y1, .075 if z > 1 else .045), ((x0 + x1) / 2, 0, z), m['dark'], .008, par=par)
    stage('mo', root, .55, .65, .33, .41, .10, 2.28, (.18, 2.24))
    for s in (1, -1):
        tube(name + '_tilt%d' % s, (.3, s * .45, .55), (.56, s * .42, .92), .035, m['dark'], root, coll=coll)
        tube(name + '_tiltrod%d' % s, (.45, s * .435, .74), (.56, s * .42, .92), .02, m['chrome'], root, coll=coll)
    cyl(name + '_liftcyl', .05, 1.9, (.5, 0, 1.12), m['dark'], root, axis='Z', coll=coll)
    mid = bpy.data.objects.new(name + '_mid', None); (coll or bpy.context.scene.collection).objects.link(mid); mid.parent = root
    stage('mm', mid, .59, .69, .27, .33, .12, 2.30, (.20, 2.26))
    cyl(name + '_rod', .03, 1.98, (.5, 0, 1.29), m['chrome'], mid, axis='Z', coll=coll)
    B('rodcap', (.1, .14, .05), (.52, 0, 2.3), m['dark'], .01, par=mid)
    inner = bpy.data.objects.new(name + '_inner', None); (coll or bpy.context.scene.collection).objects.link(inner); inner.parent = root
    stage('mi', inner, .63, .73, .21, .27, .14, 2.32, (.22, 2.28))
    for s in (1, -1):
        cyl(name + '_pul%d' % s, .06, .045, (.725, s * .13, 2.3), m['grey'], inner, axis='Y', coll=coll)
    # ---- carriage (moves) ----
    car = bpy.data.objects.new(name + '_car', None); (coll or bpy.context.scene.collection).objects.link(car); car.parent = root
    B('plate', (.06, .9, .42), (.79, 0, .3), m['dark'], .01, par=car)
    for k in range(6): B('lbr%d' % k, (.035, .035, .78), (.79, -.4 + k * .16, .9), m['dark'], .005, par=car)
    B('lbrt', (.04, .9, .04), (.79, 0, 1.3), m['dark'], .008, par=car)
    B('chanc', (.05, .22, .5), (.75, 0, .5), m['dark'], .006, par=car)   # rollers into the inner stage
    for s in (1, -1):
        B('shank%d' % s, (.045, .11, .52), (.845, s * .26, .27), m['steel'], .006, par=car)
        prism(name + '_blade%d' % s, [(.82, .005), (1.98, .005), (2.0, .028), (1.9, .05), (.82, .05)], s * .26 - .05, s * .26 + .05, m['steel'], car, .006, coll)
    # ---- lift chains: from the carriage over the inner-stage pulleys; their visible length follows the lift ----
    chn = bpy.data.objects.new(name + '_chn', None); (coll or bpy.context.scene.collection).objects.link(chn); chn.parent = root
    for s in (1, -1): B('chain%d' % s, (.02, .035, 1.0), (.75, s * .13, .5), m['black'], 0, par=chn)
    # ---- wheels ----
    wheels = []
    for (x, y, r, w, steer, side) in ((.2, .47, .31, .24, False, 1), (.2, -.47, .31, .24, False, -1), (-1.12, .4, .25, .2, True, 1), (-1.12, -.4, .25, .2, True, -1)):
        piv = bpy.data.objects.new(name + '_piv%.0f%d' % (x * 10, side), None); (coll or bpy.context.scene.collection).objects.link(piv); piv.parent = root; piv.location = (x, y, r)
        t = tire(name + '_w%.0f%d' % (x * 10, side), r, w, piv, m['rim'], coll)
        if side < 0: t.rotation_euler = (0, 0, math.pi)  # outer face out
        wheels.append((piv, t, r, steer, side))
    # blue safety spot projected ahead on the floor
    ld = bpy.data.lights.new(name + '_bluespot', 'SPOT'); ld.color = (.15, .45, 1.0); ld.energy = 60; ld.spot_size = math.radians(9); ld.spot_blend = .6; ld.shadow_soft_size = .02
    lo = bpy.data.objects.new(name + '_bluespot', ld); (coll or bpy.context.scene.collection).objects.link(lo); lo.parent = root
    lo.location = (.12, 0, 2.08); lo.rotation_euler = (0, math.atan2(4.0, 2.08) + math.pi / 2 - math.pi / 2, 0)
    lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector((4.1, 0, -2.08)))
    root['wheels'] = [w[0].name for w in wheels]
    return dict(root=root, inner=inner, mid=mid, car=car, chn=chn, wheels=wheels)

def pose_fork(F, x, y, th, d, steer, h):
    F['root'].location = (x, y, 0); F['root'].rotation_euler = (0, 0, th)
    lift = max(0.0, h - .95)
    F['car'].location = (0, 0, h); F['inner'].location = (0, 0, lift)
    if F.get('mid'): F['mid'].location = (0, 0, lift / 2)
    if F.get('chn'): F['chn'].location = (0, 0, h + .55); F['chn'].scale = (1, 1, 1.75 - min(h, .95))
    for piv, t, r, st, side in F['wheels']:
        piv.rotation_euler = (0, 0, steer if st else 0)
        t.rotation_euler = (0, d / r * side, 0 if side > 0 else math.pi)

def truck_wheel(name, loc, r, w, outer, coll=None):
    """loc in Blender coords; outer = +1 if the outer face points +Y."""
    m = M()
    m_rim = mat('truck_rim', (0.62, 0.64, 0.66, 1), .3, .85, bump=(200, .05))
    piv = bpy.data.objects.new(name, None); (coll or bpy.context.scene.collection).objects.link(piv); piv.location = loc
    t = tire(name + '_t', r, w, piv, m_rim, coll, truck=True)
    if outer < 0: t.rotation_euler = (0, 0, math.pi)
    return piv
