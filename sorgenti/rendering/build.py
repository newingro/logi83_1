import bpy, sys, json, math, random
sys.path.insert(0, '/tmp/claude-0/s/824075182483/scratchpad/rp')
import mhuman as H, props as PR
from mathutils import Vector, Matrix
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
H.CURL_AXIS[0] = (0, 0, 1)
bpy.ops.wm.open_mainfile(filepath=RP + 'static.blend')
sc = bpy.context.scene
META = json.load(open(RP + 'meta.json'))
B3 = lambda v: Vector((v[0], -v[2], v[1]))
random.seed(4)
# ---------- props glb ----------
before = set(bpy.data.objects.keys())
bpy.ops.import_scene.gltf(filepath=RP + 'props.glb')
# ---------- material upgrades ----------
def bsdf(m): return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None
def img(m): return next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'), None)
def add_bump(m, strength, dist=.002, invert=False):
    b = bsdf(m); t = img(m)
    if not b or not t: return
    nt = m.node_tree; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist; bp.invert = invert
    nt.links.new(t.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
for m in bpy.data.materials:
    n = m.name.split('.')[0]; b = bsdf(m)
    if not b: continue
    if n == 'floor':
        add_bump(m, .25, .003, True); b.inputs['Roughness'].default_value = .36; b.inputs['Base Color'].default_value = (.62, .62, .6, 1) if not b.inputs['Base Color'].is_linked else b.inputs['Base Color'].default_value
        tn = img(m)
        if tn and b.inputs['Base Color'].is_linked:
            mul = m.node_tree.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1; mul.inputs['B'].default_value = (.7, .7, .68, 1)
            m.node_tree.links.new(tn.outputs['Color'], mul.inputs['A']); m.node_tree.links.new(mul.outputs['Result'], b.inputs['Base Color'])
        b.inputs['Coat Weight'].default_value = .15; b.inputs['Coat Roughness'].default_value = .25
    elif n in ('cSA', 'cSB', 'cTop', 'kraftP'): add_bump(m, .08, .001); b.inputs['Roughness'].default_value = .78
    elif n == 'wood': add_bump(m, .25, .002); b.inputs['Roughness'].default_value = .82
    elif n == 'asph': add_bump(m, .35, .004); b.inputs['Roughness'].default_value = .9
    elif n == 'clad': add_bump(m, .3, .004)
    elif n in ('green', 'red'): b.inputs['Emission Strength'].default_value = 6
    elif n == 'screen': b.inputs['Emission Strength'].default_value = 1.5
    elif n == 'lamp': b.inputs['Emission Strength'].default_value = 4
    elif n in ('film', 'filmB'):
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy')
        gl.inputs['Roughness'].default_value = .1; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
        tr.inputs['Color'].default_value = (.93, .95, .97, 1) if n == 'film' else (.30, .58, 1.0, 1)
        if n == 'filmB': gl.inputs['Color'].default_value = (.55, .75, 1.0, 1)
        nz = nt.nodes.new('ShaderNodeTexWave'); nz.wave_type = 'BANDS'; nz.bands_direction = 'Z'; nz.inputs['Scale'].default_value = 9; nz.inputs['Distortion'].default_value = 6
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .25; nt.links.new(nz.outputs['Fac'], mx.inputs[0])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(lw.outputs['Fresnel'], ad.inputs[0]); nt.links.new(mx.outputs[0], ad.inputs[1])
        mx.inputs[2].default_value = .02 if n == 'film' else .12
        cl = nt.nodes.new('ShaderNodeClamp'); nt.links.new(ad.outputs[0], cl.inputs[0])
        ms = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(cl.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(gl.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs[0])
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
# ---------- world ----------
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
SUN = B3([.36, .82, .45]).normalized()
sky.sun_elevation = math.asin(SUN.z); sky.sun_rotation = math.atan2(SUN.y, SUN.x) - math.pi / 2
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = .2; out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 2.4; sd.angle = math.radians(1.5); sd.color = (1, .985, .965)
so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so); so.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler()
# ---------- truck wheels ----------
tc = bpy.data.collections.new('trucks'); sc.collection.children.link(tc)
for i, (x, y, z, r, wd) in enumerate(META['whl']):
    cz = min((16, -6, -16), key=lambda c: abs(c - z)); outer = -1 if z > cz else 1
    PR.truck_wheel('TW%d' % i, B3([x, y, z]), r, wd, outer, tc)
# ---------- forklifts + drivers ----------
fc = bpy.data.collections.new('forklifts'); sc.collection.children.link(fc)
FK = []
DRV = [dict(sex='m', tone=(.62, .4, .29, 1), helmet=(.92, .92, .9, 1)), dict(sex='m', tone=(.33, .2, .13, 1), helmet=(.95, .72, .02, 1)),
       dict(sex='m', tone=(.75, .55, .42, 1), helmet=(.92, .92, .9, 1)), dict(sex='f', tone=(.5, .33, .22, 1), helmet=(.1, .33, .72, 1))]
for i in range(4):
    F = PR.forklift('FK%d' % i, fc); FK.append(F)
    d = H.make_human('DRV%d' % i, collection=fc, **DRV[i]); H.pose(d, 'drive', 0, .0)
    bpy.context.view_layer.update()
    hip = (d.pose.bones['upperleg01.L'].head + d.pose.bones['upperleg01.R'].head) / 2
    d.location = Vector((-.6, 0, 1.13)) - hip; d.parent = F['root']
pal = bpy.data.objects['HERO_PAL']
for i in range(3):
    p = bpy.data.objects['PAT_PAL_%d' % i]; p.parent = FK[i + 1]['car']; p.location = (1.6, 0, 0); p.rotation_euler = (0, 0, 0)
# ---------- people ----------
pc = bpy.data.collections.new('people'); sc.collection.children.link(pc)
TONES = [(.62, .4, .29, 1), (.33, .2, .13, 1), (.5, .32, .22, 1), (.72, .52, .4, 1), (.42, .26, .18, 1)]
HEL = [(.92, .92, .9, 1), (.95, .72, .02, 1), (.92, .92, .9, 1), (.1, .33, .72, 1)]
for i, (pos, th) in enumerate(META['pick']):
    a = H.make_human('PICK%d' % i, sex='f' if i == 2 else 'm', tone=TONES[i], helmet=HEL[i], collection=pc)
    a.location = (pos[0] - .05, -pos[2] - .05, 0); a.rotation_euler = (0, 0, th)
for i, (pos, th) in enumerate(META['idle']):
    a = H.make_human('IDLE%d' % i, sex='m', tone=TONES[3 + i], helmet=HEL[1 - i], collection=pc)
    a.location = (pos[0], -pos[2], 0); a.rotation_euler = (0, 0, th)
    H.pose(a, 'tablet' if i == 0 else 'stand', 0, .2); H.ground(a)
    if i == 0:
        t = PR.box('TABLET', (.2, .28, .012), (0, 0, 0), PR.M()['dark'], None, .004, coll=pc)
        bpy.context.view_layer.update()
        hl = a.matrix_world @ a.pose.bones['wrist.L'].tail; hr = a.matrix_world @ a.pose.bones['wrist.R'].tail
        t.location = (hl + hr) / 2 + Vector((0, 0, .02)); t.rotation_euler = (0, -.6, th)
for i in range(2):
    a = H.make_human('WALK%d' % i, sex='m' if i == 0 else 'f', tone=TONES[(i + 2) % 5], helmet=HEL[(i + 1) % 4], collection=pc)
# ---------- parcels ----------
cs = bpy.data.materials.get('cSA'); ct = bpy.data.materials.get('cTop')
for i, q in enumerate(META['psz']):
    o = PR.box('PARC%d' % i, (q[0], q[2], q[1]), (0, 0, 0), cs, None, .006)
    o.data.materials.append(ct)
    for p in o.data.polygons:
        if p.normal.z > .5: p.material_index = 1

# ---------- open dock doors: replace the floating raised panel with a roll-up coil ----------
import bmesh
open_y = set()
for o in [o for o in sc.objects if o.type == 'MESH']:
    slots = [(s.material.name.split('.')[0] if s.material else '') for s in o.material_slots]
    if not any(n in ('door', 'steel') for n in slots): continue
    mw = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); kill = []
    for f in bm.faces:
        n = slots[f.material_index] if f.material_index < len(slots) else ''
        P = [mw @ v.co for v in f.verts]; xs = [p.x for p in P]; zs = [p.z for p in P]
        if n == 'door' and min(xs) > 28.05 and max(xs) < 28.35 and min(zs) > 1.9:
            kill.append(f); open_y.add(round(sum(p.y for p in P) / len(P)))
        elif n == 'steel' and min(zs) > 3.67 and max(zs) < 3.77 and min(xs) > 26.3 and max(xs) < 30.06 and (max(xs) - min(xs) > 3 or max(xs) < 26.5):
            kill.append(f)
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); o.data.update(); print('DOORFIX', o.name, len(kill))
    bm.free()
ys = sorted(open_y); groups = []
for y in ys:
    if groups and abs(y - groups[-1][-1]) < 2.5: groups[-1].append(y)
    else: groups.append([y])
dm = bpy.data.materials.get('door'); stm = bpy.data.materials.get('steel')
for g in groups:
    cy = sum(g) / len(g)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.21, depth=3.25, location=(29.74, cy, 3.68), rotation=(math.pi / 2, 0, 0))
    c = bpy.context.object; c.name = 'COIL'; c.data.materials.append(dm); bpy.ops.object.shade_smooth()
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(29.78, cy + s * 1.66, 3.62)); e = bpy.context.object; e.scale = (.36, .05, .5); e.data.materials.append(stm)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(29.9, cy, 3.47)); e = bpy.context.object; e.scale = (.06, 3.2, .05); e.data.materials.append(stm)
print('COILS', groups)
# ---------- sign board on the columns, detailed tractor cabs ----------
import fixes as FX
FX.sign_panel(); FX.truck_cabs()
# ---------- camera ----------
cd = bpy.data.cameras.new('Cam'); co = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(co); sc.camera = co
cd.sensor_fit = 'VERTICAL'; cd.clip_start = .1; cd.clip_end = 900
# ---------- render settings ----------
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .025
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 12
sc.cycles.sample_clamp_indirect = 6; sc.cycles.light_sampling_threshold = .01
r.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'
for lk in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try: sc.view_settings.look = lk; break
    except Exception: pass
print('LOOK', sc.view_settings.look)
sc.view_settings.exposure = -1.85
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'
bpy.ops.wm.save_as_mainfile(filepath=RP + 'scene.blend')
print('BUILD OK', len(bpy.data.objects))
