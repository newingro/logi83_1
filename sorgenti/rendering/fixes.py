"""Scene fixes applied by build.py after the glTF import (Blender coords: X forward along the trucks, Z up).
- sign_panel(): the LOGI83 sign was a transparent plane 40 cm off the wall, so its letters threw a second,
  offset copy of themselves on the wall in the baked light. It becomes an opaque sign board fixed to the columns.
- truck_cabs(): the two tractor cabs were plain boxes. They become cab-over tractors with a raked windscreen,
  roof deflector, grille, bumper with headlights, steps, side windows, doors, mirrors and wheel arches."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
import props as PR


def _faces_out(o, keep):
    """Delete the faces of o whose world-space centre fails keep(centre)."""
    mw = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [f for f in bm.faces if not keep(mw @ f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); o.data.update(); bm.free()
    return len(kill)


# ---------------------------------------------------------------- sign
def sign_panel(coll=None):
    O = bpy.data.objects; s = O['Mesh_10']; m0 = s.data.materials[0]
    tn = next(n for n in m0.node_tree.nodes if n.type == 'TEX_IMAGE'); src = tn.image
    w, h = src.size
    px = np.empty(w * h * 4, np.float32); src.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    a = px[..., 3]
    cols = np.where(a.max(0) > .2)[0]; rows = np.where(a.max(1) > .2)[0]
    # board around the lettering, with a margin; plane spans x -16..8, z 3.9..6.9
    X0, X1, Z0, Z1 = -16.0, 8.0, 3.9, 6.9
    mu, mv = 40, 34
    u0, u1 = max(0, cols[0] - mu), min(w - 1, cols[-1] + mu); v0, v1 = max(0, rows[0] - mv), min(h - 1, rows[-1] + mv)
    crop = px[v0:v1 + 1, u0:u1 + 1].copy()
    bg = np.array([.955, .965, .972], np.float32)
    rgb = crop[..., :3] * crop[..., 3:4] + bg * (1 - crop[..., 3:4])
    stripe = max(3, int(round(crop.shape[0] * .07)))     # brand-blue band along the bottom edge (rows are stored top-down)
    rgb[-stripe:] = np.array([.06, .49, .76], np.float32)
    out = np.concatenate([rgb, np.ones(rgb.shape[:2] + (1,), np.float32)], -1)
    im = bpy.data.images.new('sign_board', out.shape[1], out.shape[0], alpha=False)
    im.pixels.foreach_set(out.astype(np.float32).ravel()); im.pack()
    mb = m0.copy(); mb.name = 'signB'
    nt = mb.node_tree; tb = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); tb.image = im
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for l in list(b.inputs['Alpha'].links): nt.links.remove(l)
    b.inputs['Alpha'].default_value = 1.0; b.inputs['Roughness'].default_value = .55
    try: mb.blend_method = 'OPAQUE'
    except Exception: pass
    try: mb.surface_render_method = 'DITHERED'
    except Exception: pass
    x0 = X0 + (X1 - X0) * u0 / w; x1 = X0 + (X1 - X0) * (u1 + 1) / w
    z0 = Z0 + (Z1 - Z0) * v0 / h; z1 = Z0 + (Z1 - Z0) * (v1 + 1) / h
    yf, yb = 21.615, 21.675          # front face; back face touches the columns (front at 21.68)
    frame = bpy.data.materials.get('steel')
    me = bpy.data.meshes.new('SIGN_BOARD'); bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    V = lambda x, y, z: bm.verts.new((x, y, z))
    f0 = [V(x0, yf, z0), V(x1, yf, z0), V(x1, yf, z1), V(x0, yf, z1)]
    b0 = [V(x0, yb, z0), V(x1, yb, z0), V(x1, yb, z1), V(x0, yb, z1)]
    front = bm.faces.new(f0)
    if front.normal.y > 0: front.normal_flip()
    for lp in front.loops:
        x, _, z = lp.vert.co; lp[uv].uv = ((x - x0) / (x1 - x0), 1 - (z - z0) / (z1 - z0))
    front.material_index = 0
    for i in range(4):
        f = bm.faces.new((f0[i], b0[i], b0[(i + 1) % 4], f0[(i + 1) % 4])); f.material_index = 1
    bk = bm.faces.new(b0[::-1]); bk.material_index = 1
    bm.normal_update()
    for f in bm.faces:   # outward normals
        c = f.calc_center_median(); mid = Vector(((x0 + x1) / 2, (yf + yb) / 2, (z0 + z1) / 2))
        if f.normal.dot(c - mid) < 0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    me.materials.append(mb); me.materials.append(frame)
    ob = bpy.data.objects.new('SIGN_BOARD', me); (coll or bpy.context.scene.collection).objects.link(ob)
    s.hide_render = True; s.hide_viewport = True
    bpy.data.objects.remove(s, do_unlink=True)
    print('SIGN board x %.2f..%.2f z %.2f..%.2f' % (x0, x1, z0, z1))


# ---------------------------------------------------------------- truck cabs
def _arch(name, cx, cz, r0, r1, ya, yb, m, coll):
    """Wheel arch: half ring over a wheel, between y=ya and y=yb."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); n = 14
    ring = []
    for i in range(n + 1):
        t = math.pi * i / n
        c, s_ = math.cos(t), math.sin(t)
        ring.append([bm.verts.new((cx + r * c, y, cz + r * s_)) for (r, y) in ((r0, ya), (r1, ya), (r1, yb), (r0, yb))])
    for i in range(n):
        for k in range(4):
            bm.faces.new((ring[i][k], ring[i + 1][k], ring[i + 1][(k + 1) % 4], ring[i][(k + 1) % 4]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    return ob


def _quad(name, pts, m, coll):
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [list(range(len(pts)))]); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); return ob


def cab(name, yc, col, coll, front=48.30, back=46.05, wheel_x=47.15, wheel_z=-.575):
    M = bpy.data.materials
    glass, grille, dk, lamp, chrome, steel = (M.get(k) for k in ('glass', 'grille', 'dk', 'lamp', 'chrome', 'steel'))
    black = M.get('fk_black') or dk
    W = 1.25
    # shell: raked windscreen, rounded edges
    PR.prism(name + '_shell', [(back, .05), (front, .05), (front + .02, 1.0), (front - .12, 2.53), (back, 2.53)], yc - W, yc + W, col, None, .07, coll)
    # roof deflector
    PR.prism(name + '_roof', [(back + .05, 2.5), (front - .55, 2.5), (front - .7, 2.72), (front - 1.1, 2.95), (back + .55, 3.03), (back + .05, 3.03)],
             yc - W + .07, yc + W - .07, col, None, .06, coll)
    # windscreen: dark rubber frame, then the glass, both following the rake
    def rake(z): return front + .02 - (z - 1.0) * (.14 / 1.53)
    off = .012
    _quad(name + '_wsframe', [(rake(.98) + off, yc - W + .08, .98), (rake(.98) + off, yc + W - .08, .98), (rake(2.40) + off, yc + W - .08, 2.40), (rake(2.40) + off, yc - W + .08, 2.40)], dk, coll)
    _quad(name + '_wsglass', [(rake(1.05) + 2 * off, yc - W + .13, 1.05), (rake(1.05) + 2 * off, yc + W - .13, 1.05), (rake(2.33) + 2 * off, yc + W - .13, 2.33), (rake(2.33) + 2 * off, yc - W + .13, 2.33)], glass, coll)
    PR.box(name + '_visor', (.22, 2 * W - .1, .07), (front - .08, yc, 2.47), dk, None, .02, (0, -.12, 0), coll)
    # grille with chrome bars
    PR.box(name + '_grille', (.03, 1.9, .66), (front + .02, yc, .6), grille, None, .01, (0, 0, 0), coll)
    for k in range(5): PR.box(name + '_gbar%d' % k, (.035, 1.84, .035), (front + .045, yc, .36 + k * .12), chrome, None, .006, (0, 0, 0), coll)
    PR.box(name + '_badge', (.02, .34, .08), (front + .06, yc, .9), chrome, None, .008, (0, 0, 0), coll)
    # bumper block with headlights and steps
    PR.box(name + '_bumper', (.62, 2 * W + .02, .62), (front - .23, yc, -.2), dk, None, .05, (0, 0, 0), coll)
    for sgn in (-1, 1):
        PR.box(name + '_hl%d' % sgn, (.03, .36, .16), (front + .085, yc + sgn * .86, .0), lamp, None, .02, (0, 0, 0), coll)
        PR.box(name + '_ind%d' % sgn, (.03, .1, .1), (front + .085, yc + sgn * 1.14, .0), M.get('fk_beacon') or lamp, None, .01, (0, 0, 0), coll)
        PR.box(name + '_fog%d' % sgn, (.03, .14, .08), (front + .085, yc + sgn * .86, -.3), lamp, None, .01, (0, 0, 0), coll)
        y = yc + sgn * (W + .015)
        for z in (-.36, -.02):
            PR.box(name + '_step%d_%.2f' % (sgn, z), (.42, .12, .035), (front - .3, y, z), steel, None, .008, (0, 0, 0), coll)
        # side window, door seams and handle
        _quad(name + '_sw%d' % sgn, [(47.12, y, 1.12), (48.08, y, 1.12), (48.12 - .02, y, 2.1), (47.12, y, 2.1)], glass, coll)
        for x in (47.02, 48.2): PR.box(name + '_seam%d_%.1f' % (sgn, x), (.014, .012, 2.0), (x, y, 1.1), dk, None, 0, (0, 0, 0), coll)
        PR.box(name + '_handle%d' % sgn, (.16, .03, .035), (47.25, y + sgn * .01, .98), chrome, None, .008, (0, 0, 0), coll)
        # mirror on its arm
        PR.tube(name + '_marm%d' % sgn, (front - .1, yc + sgn * (W - .02), 2.05), (front + .14, yc + sgn * (W + .26), 1.98), .022, dk, None, coll=coll)
        PR.box(name + '_mirror%d' % sgn, (.07, .14, .46), (front + .16, yc + sgn * (W + .3), 1.72), dk, None, .02, (0, 0, 0), coll)
        PR.box(name + '_mglass%d' % sgn, (.01, .11, .4), (front + .12, yc + sgn * (W + .3), 1.72), glass, None, 0, (0, 0, 0), coll)
        # wheel arch over the steer axle
        ya, yb = (yc + sgn * (W - .34), yc + sgn * (W + .02))
        _arch(name + '_arch%d' % sgn, wheel_x, wheel_z, .6, .65, min(ya, yb), max(ya, yb), black, coll)
    # fuel tank and air intake behind the cab
    PR.cyl(name + '_tank', .27, .95, (back - .62, yc - .92, -.48), steel, None, axis='X', seg=28, coll=coll)
    PR.box(name + '_intake', (.18, .3, 2.1), (back - .1, yc + .95, 1.3), dk, None, .03, (0, 0, 0), coll)


def truck_cabs(coll=None):
    O = bpy.data.objects; coll = coll or bpy.context.scene.collection
    cabs = [(-16.0, 'cabW'), (6.0, 'cabB')]
    near = lambda c: any(45.9 < c.x < 48.7 and abs(c.y - yc) < 1.7 and -1.1 < c.z < 3.3 for yc, _ in cabs)
    n = 0
    for name, keep_far in (('Mesh_41', True), ('Mesh_45', True), ('Mesh_42', True), ('Mesh_43', True), ('Mesh_20', True), ('Mesh_14', True)):
        if name in O: n += _faces_out(O[name], lambda c: not near(c))
    print('CABS removed faces', n)
    for yc, mn in cabs:
        cab('CAB%d' % int(yc), yc, bpy.data.materials[mn], coll)
