"""Export the baked scene for three.js: compact meshopt-encoded geometry, materials, the hero forklift rig,
textures (raw RGBA .npy, converted to WebP later) and a sun-visibility grid along the hero's path.
usage: bvenv/bin/python lm_export.py   -> web/scene.json, web/scene.bin, web/tex/*.npy"""
import bpy, json, sys, math, ctypes, os, numpy as np
from mathutils import Vector, Matrix
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
OUT = RP + 'web/'; os.makedirs(OUT + 'tex', exist_ok=True)
sys.path.insert(0, RP)
import props as PR
LIB = '/tmp/claude-0/s/824075182483/scratchpad/bvenv/lib/python3.13/site-packages/bpy/lib/libmeshoptimizer.so'
MO = ctypes.CDLL(LIB)
for f, rt in (('meshopt_encodeVertexBufferBound', ctypes.c_size_t), ('meshopt_encodeVertexBuffer', ctypes.c_size_t),
              ('meshopt_encodeIndexBufferBound', ctypes.c_size_t), ('meshopt_encodeIndexBuffer', ctypes.c_size_t),
              ('meshopt_optimizeVertexFetchRemap', ctypes.c_size_t)):
    getattr(MO, f).restype = rt
MO.meshopt_encodeVertexVersion(ctypes.c_int(0)); MO.meshopt_encodeIndexVersion(ctypes.c_int(1))
sz = ctypes.c_size_t
def p(a): return a.ctypes.data_as(ctypes.c_void_p)

BIN = bytearray()
def put(b):
    while len(BIN) % 4: BIN.append(0)
    o = len(BIN); BIN.extend(b); return [o, len(b)]
def enc_v(a):
    a = np.ascontiguousarray(a); n, s = a.shape[0], a.itemsize * (a.shape[1] if a.ndim > 1 else 1)
    cap = MO.meshopt_encodeVertexBufferBound(sz(n), sz(s)); buf = np.empty(cap, np.uint8)
    k = MO.meshopt_encodeVertexBuffer(p(buf), sz(cap), p(a), sz(n), sz(s)); assert k, 'vertex encode'
    return put(buf[:k].tobytes()) + [s]
def enc_i(idx, nv):
    idx = np.ascontiguousarray(idx.astype(np.uint32)); cap = MO.meshopt_encodeIndexBufferBound(sz(len(idx)), sz(nv)); buf = np.empty(cap, np.uint8)
    k = MO.meshopt_encodeIndexBuffer(p(buf), sz(cap), p(idx), sz(len(idx))); assert k, 'index encode'
    return put(buf[:k].tobytes())
def optimize(idx, nv):
    idx = np.ascontiguousarray(idx.astype(np.uint32)); dst = np.empty_like(idx)
    MO.meshopt_optimizeVertexCache(p(dst), p(idx), sz(len(idx)), sz(nv))
    remap = np.empty(nv, np.uint32); MO.meshopt_optimizeVertexFetchRemap(p(remap), p(dst), sz(len(dst)), sz(nv))
    return dst, remap  # remap[old] = new

bpy.ops.wm.open_mainfile(filepath=RP + 'lm.blend')
sc = bpy.context.scene; O = bpy.data.objects
C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # blender -> three
Ci = C.inverted()
def m3(M): return [x for col in zip(*[list(r) for r in (C @ M @ Ci)]) for x in col]  # column-major for three.js Matrix4.fromArray
def lin2srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)

# ---------- materials ----------
TEX = {}
def tex_id(img):
    if img.name not in TEX:
        w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
        a = (np.clip(a.reshape(h, w, 4)[::-1], 0, 1) * 255 + .5).astype(np.uint8)
        k = 't%d' % len(TEX); np.save(OUT + 'tex/' + k + '.npy', a)
        TEX[img.name] = {'id': k, 'w': w, 'h': h, 'alpha': bool((a[..., 3] < 250).any())}
    return TEX[img.name]['id']
def walk(sock):
    """albedo of a socket: (texture or None, mapping (S,L) or None, constant rgb, uses Color attribute)"""
    if not sock.is_linked:
        v = sock.default_value; return (None, None, np.array(v[:3], np.float64) if hasattr(v, '__len__') else np.ones(3) * v, False)
    n = sock.links[0].from_node
    if n.type == 'TEX_IMAGE':
        mp = None; vi = n.inputs['Vector']
        if vi.is_linked and vi.links[0].from_node.type == 'MAPPING':
            mn = vi.links[0].from_node; mp = (list(mn.inputs['Scale'].default_value)[:2], list(mn.inputs['Location'].default_value)[:2])
        return (n.image, mp, np.ones(3), False)
    if n.type == 'ATTRIBUTE': return (None, None, np.ones(3), True)
    if n.type == 'MIX':
        ins = [s for s in n.inputs if s.type == 'RGBA']; a = walk(ins[0]); b = walk(ins[1])
        if n.blend_type == 'MULTIPLY': return (a[0] or b[0], a[1] or b[1], a[2] * b[2], a[3] or b[3])
        return a
    return (None, None, np.ones(3) * .5, False)
MI = {}
def minfo(m):
    if m.name in MI: return MI[m.name]
    nt = m.node_tree; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']
    if not bs or m.name.startswith('film'): MI[m.name] = None; return None
    I = bs[0].inputs
    img, mp, col, attr = walk(I['Base Color'])
    if m.name.startswith('hivis'): col = np.array([.78, .95, .02])
    if m.name.startswith('trousers'): col = np.array([.018, .026, .05])
    es = I['Emission Strength'].default_value; ec = I['Emission Color']
    emit = None
    if es > 0:
        if ec.is_linked and ec.links[0].from_node.type == 'TEX_IMAGE': emit = {'map': tex_id(ec.links[0].from_node.image), 's': es}
        elif max(ec.default_value[:3]) > 0: emit = {'c': [x * es for x in ec.default_value[:3]]}
    g = lambda k, d: (I[k].default_value if not I[k].is_linked else d)
    r = {'img': img, 'mp': mp, 'col': col, 'attr': attr, 'emit': emit, 'alpha': I['Alpha'].is_linked,
         'rough': float(g('Roughness', .6)), 'metal': float(g('Metallic', 0.0))}
    MI[m.name] = r; return r

def corner_data(me, need_uv0, need_n=False):
    nl = len(me.loops); d = {}
    cv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', cv)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    d['pos'] = co[cv][:, [0, 2, 1]] * np.array([1, 1, -1], np.float32)  # three: (x, z, -y)
    if 'LM' in me.uv_layers:
        a = np.empty(nl * 2, np.float32); me.uv_layers['LM'].data.foreach_get('uv', a); d['lm'] = a.reshape(-1, 2)
    if need_uv0 and 'UVMap' in me.uv_layers:
        a = np.empty(nl * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', a); d['uv0'] = a.reshape(-1, 2)
    at = me.color_attributes.get('Color')
    if at is not None and at.domain == 'CORNER':
        a = np.empty(nl * 4, np.float32); at.data.foreach_get('color', a); d['tint'] = a.reshape(-1, 4)[:, :3]  # linear
    if need_n:
        a = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', a); d['n'] = a.reshape(-1, 3)[:, [0, 2, 1]] * np.array([1, 1, -1], np.float32)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri)
    tm = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', tm)
    return d, tri.reshape(-1, 3), tm

def q16(a, lo, hi):
    return np.clip(np.round((a - lo) / np.maximum(hi - lo, 1e-9) * 65535), 0, 65535).astype(np.uint16)
def build_group(d, tris, streams, colv=None):
    """tris: (n,3) corner ids. streams: list of attr names. returns json for the group"""
    corners = tris.reshape(-1)
    cols = {}
    P = d['pos'][corners]; lo = P.min(0); hi = P.max(0); cols['pos'] = q16(P, lo, hi)
    g = {'bmin': lo.tolist(), 'bsize': (hi - lo).tolist()}
    if 'lm' in streams:
        L = d['lm'][corners]; llo = L.min(0); lhi = L.max(0); cols['lm'] = q16(L, llo, lhi); g['lmin'] = llo.tolist(); g['lsize'] = (lhi - llo).tolist()
    if 'uv0' in streams:
        U = d['uv0'][corners]; ulo = U.min(0); uhi = U.max(0); cols['uv0'] = q16(U, ulo, uhi); g['umin'] = ulo.tolist(); g['usize'] = (uhi - ulo).tolist()
    if 'col' in streams:
        cols['col'] = (lin2srgb(colv) * 255 + .5).astype(np.uint8)
    if 'n' in streams:
        N = d['n'][corners]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        cols['n'] = np.clip(np.round(N * 127), -127, 127).astype(np.int8)
    key = np.concatenate([cols[k].view(np.uint8).reshape(len(corners), -1) for k in cols], 1)
    key = np.ascontiguousarray(key); kv = key.view(np.dtype((np.void, key.shape[1]))).reshape(-1)
    uk, inv = np.unique(kv, return_inverse=True); inv = inv.reshape(-1)
    first = np.zeros(len(uk), np.int64); first[inv[::-1]] = np.arange(len(corners))[::-1]
    nv = len(uk); idx, remap = optimize(inv.astype(np.uint32), nv)
    order = np.empty(nv, np.int64); order[remap.astype(np.int64)] = np.arange(nv)
    idx = remap[idx]; src = first[order]
    g['nv'] = int(nv); g['ni'] = int(len(idx)); g['idx'] = enc_i(idx, nv)
    pos = np.concatenate([cols['pos'][src], np.zeros((nv, 1), np.uint16)], 1); g['pos'] = enc_v(pos)
    if 'lm' in cols: g['lm'] = enc_v(cols['lm'][src])
    if 'uv0' in cols: g['uv0'] = enc_v(cols['uv0'][src])
    if 'col' in cols: g['col'] = enc_v(np.concatenate([cols['col'][src], np.full((nv, 1), 255, np.uint8)], 1))
    if 'n' in cols: g['n'] = enc_v(np.concatenate([cols['n'][src], np.zeros((nv, 1), np.int8)], 1))
    return g

def mapping_json(info):
    if info['img'] is None: return None
    S, L = info['mp'] if info['mp'] else ([1, 1], [0, 0])
    return {'tex': tex_id(info['img']), 'S': S, 'L': L}

# ---------- static, light-baked atlases ----------
GROUPS = []
for name, atlas in (('LM_W', 'W'), ('LM_E', 'E'), ('LM_G', 'G')):
    ob = O[name]; me = ob.data; me.calc_loop_triangles()
    d, tris, tm = corner_data(me, True)
    # the slab top sits 1 mm under the floor: invisible, but it z-fights with it in a 24-bit depth buffer from afar
    P3 = d['pos'][tris]; nrm = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])
    slab = np.array([m.name.startswith('slab') for m in me.materials])[tm]
    hid = slab & (nrm[:, 1] > .99 * np.linalg.norm(nrm, axis=1)) & (P3[:, :, 1].max(1) < .0006)
    if hid.any(): print('EX', name, 'dropped slab-top triangles', int(hid.sum()))
    tris, tm = tris[~hid], tm[~hid]
    mats = [minfo(m) for m in me.materials]
    nl = len(me.loops)
    # per-corner albedo tint = constant x attribute
    buckets = {}
    for mi, info in enumerate(mats):
        sel = tm == mi
        if not sel.any(): continue
        if info['emit']: key = ('emit', me.materials[mi].name)
        elif info['img'] is not None: key = ('tex', info['img'].name, json.dumps(info['mp']), info['alpha'])
        else: key = ('vc',)
        buckets.setdefault(key, []).append(mi)
    for key, mis in buckets.items():
        sel = np.isin(tm, mis); T_ = tris[sel]
        corners = T_.reshape(-1); cm = np.repeat(tm[sel], 3)
        colv = np.ones((len(corners), 3))
        for mi in mis:
            k = cm == mi; c = mats[mi]['col'].copy()
            colv[k] = c
            if mats[mi]['attr'] and 'tint' in d: colv[k] *= d['tint'][corners[k]]
        if key[0] == 'emit':
            info = mats[mis[0]]; g = build_group(d, T_, ['pos'] + (['uv0'] if 'map' in info['emit'] else []))
            g.update({'atlas': atlas, 'kind': 'emit', 'emit': info['emit'], 'name': key[1]})
        elif key[0] == 'tex':
            info = mats[mis[0]]; g = build_group(d, T_, ['pos', 'lm', 'uv0', 'col'], colv)
            g.update({'atlas': atlas, 'kind': 'tex', 'map': mapping_json(info), 'alphaTest': bool(info['alpha']), 'name': key[1]})
        else:
            g = build_group(d, T_, ['pos', 'lm', 'col'], colv); g.update({'atlas': atlas, 'kind': 'vc', 'name': 'vc'})
        GROUPS.append(g)
        print('EX', atlas, key[:2], 'tris', len(T_), 'verts', g['nv'], 'bytes', len(BIN), flush=True)

# ---------- hero rig (rest pose), physically shaded in the browser ----------
HERO = set(json.load(open(RP + 'lm_hero.json')))
r = O['FK0']; wheels = []
for n in r['wheels']:
    piv = O[n]; t = piv.children[0]; st = abs(piv.location.x + 1.12) < .01
    wheels.append((piv, t, .25 if st else .31, st, 1 if piv.location.y > 0 else -1))
F = {'root': r, 'inner': O['FK0_inner'], 'mid': O['FK0_mid'], 'car': O['FK0_car'], 'chn': O['FK0_chn'], 'wheels': wheels}
PR.pose_fork(F, 0, 0, 0, 0, 0, 0)
O['FK0_chn'].location = (0, 0, 0); O['FK0_chn'].scale = (1, 1, 1)   # the browser places and stretches the chains (pose())
O['HERO_PAL'].location = (0, 0, 0); O['HERO_PAL'].rotation_euler = (0, 0, 0)
for o in O:
    if o.name in HERO and o.type == 'MESH':
        for md in o.modifiers:
            if md.type == 'SUBSURF' and ('DRV0' in o.name): md.levels = 0 if o.name.endswith(('_body', '_vest')) else min(md.levels, 1)
bpy.context.view_layer.update()
NODES = {'root': r, 'inner': O['FK0_inner'], 'mid': O['FK0_mid'], 'car': O['FK0_car'], 'chn': O['FK0_chn'], 'pal': O['HERO_PAL']}
for i, (piv, t, rad, st, side) in enumerate(wheels): NODES['piv%d' % i] = piv; NODES['tire%d' % i] = t
def anim_node(o):
    while o is not None:
        for k, v in NODES.items():
            if v == o: return k
        o = o.parent
    return None
RIG = {}
for k, v in NODES.items():
    par = 'root' if k in ('inner', 'mid', 'car', 'chn') or k.startswith('piv') else ('piv' + k[4:] if k.startswith('tire') else None)
    W = v.matrix_world.copy()
    rest = Matrix.Identity(4)
    if k.startswith('tire'): rest = v.matrix_basis.to_3x3().to_4x4()  # rest rotation (0 or pi about z) is re-applied by the animation
    base = (NODES[par].matrix_world.inverted() if par else Matrix.Identity(4)) @ W @ rest.inverted()
    RIG[k] = {'parent': par, 'm': m3(base)}
for i, (piv, t, rad, st, side) in enumerate(wheels): RIG['tire%d' % i].update({'r': rad, 'side': side, 'steer': st})
dg = bpy.context.evaluated_depsgraph_get()
HG = {}
for o in O:
    if o.name not in HERO or o.type != 'MESH' or o.hide_render: continue
    k = anim_node(o)
    if k is None: continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(NODES[k].matrix_world.inverted() @ o.matrix_world)
    me.calc_loop_triangles()
    d, tris, tm = corner_data(me, True, True)
    for mi, m in enumerate(me.materials):
        if m is None: continue
        sel = tm == mi
        if not sel.any(): continue
        HG.setdefault((k, m.name), []).append((d, tris[sel]))
HEROG = []
for (k, mn), parts in HG.items():
    # merge parts of the same node + material
    off = 0; D = {}; TT = []
    for d, t in parts:
        for a in d: D.setdefault(a, []).append(d[a])
        TT.append(t + off); off += len(d['pos'])
    D = {a: np.concatenate(v) for a, v in D.items() if len(v) == len(parts)}
    T_ = np.concatenate(TT); info = minfo(bpy.data.materials[mn])
    if info is None: continue
    st = ['pos', 'n'] + (['uv0'] if info['img'] is not None else [])
    colv = None
    if info['attr'] and 'tint' in D:
        st.append('col'); colv = np.repeat(np.ones((1, 3)), len(T_) * 3, 0) * D['tint'][T_.reshape(-1)]
    g = build_group(D, T_, st, colv)
    g.update({'node': k, 'name': mn, 'mat': {'color': info['col'].tolist(), 'rough': info['rough'], 'metal': info['metal'],
              'map': mapping_json(info), 'emit': info['emit'], 'alphaTest': bool(info['alpha'])}})
    HEROG.append(g)
print('EX hero groups', len(HEROG), 'bytes', len(BIN), flush=True)

# ---------- floor sun visibility along the hero path (three.js x,z), sky sun disc + sun lamp share the direction ----------
sun = O['Sun']; ld = (sun.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized(); to_sun = -ld
for n in HERO:
    if n in O: O[n].hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
X0, X1, Z0, Z1, STEP = -18.0, 37.0, -14.0, 22.0, .25
nx, nz = int((X1 - X0) / STEP) + 1, int((Z1 - Z0) / STEP) + 1
vis = np.zeros((nz, nx), np.float32)
for j in range(nz):
    for i in range(nx):
        x, z = X0 + i * STEP, Z0 + j * STEP; s = 0
        for hgt in (.35, 1.1, 1.9):
            hit = sc.ray_cast(dg, Vector((x, -z, hgt)), to_sun, distance=400)[0]
            s += 0 if hit else 1
        vis[j, i] = s / 3
SV = {'x0': X0, 'z0': Z0, 'step': STEP, 'nx': nx, 'nz': nz, 'data': put((vis * 255 + .5).astype(np.uint8).tobytes())}
print('EX sun vis', vis.mean(), flush=True)

ENV = None
if os.path.exists(RP + 'bake/env.npy'):
    e = np.load(RP + 'bake/env.npy').astype(np.float32)[::-1]  # stored top-down -> bottom-up rows
    e = e.reshape(256, 2, 512, 2, 3).mean((1, 3)); mx = e.max(-1)
    ex = np.where(mx > 1e-20, np.floor(np.log2(np.maximum(mx, 1e-20))) + 1, -128)
    m = np.where(mx[..., None] > 1e-20, e / np.exp2(ex)[..., None] * 256, 0)
    rgbe = np.concatenate([np.clip(m, 0, 255).astype(np.uint8), np.clip(ex + 128, 0, 255).astype(np.uint8)[..., None]], -1)
    rgbe[mx <= 1e-20] = 0
    ENV = {'w': 512, 'h': 256, 'data': put(rgbe.tobytes())}
    print('EX env', e.mean((0, 1)), flush=True)
J = {'env': ENV, 'groups': GROUPS, 'hero': {'rig': RIG, 'groups': HEROG}, 'tex': {v['id']: {k: v[k] for k in ('w', 'h', 'alpha')} for v in TEX.values()},
     'sun': {'dir': [to_sun.x, to_sun.z, -to_sun.y], 'color': list(sun.data.color)}, 'sunvis': SV}
json.dump(J, open(OUT + 'scene.json', 'w'), separators=(',', ':'))
open(OUT + 'scene.bin', 'wb').write(bytes(BIN))
print('EX done groups', len(GROUPS), 'bin', len(BIN), flush=True)
