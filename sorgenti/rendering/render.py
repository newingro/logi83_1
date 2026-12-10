import bpy, sys, json, math, time, os
sys.path.insert(0, '/tmp/claude-0/s/824075182483/scratchpad/rp')
import mhuman as H, props as PR
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
H.CURL_AXIS[0] = (0, 0, 1)
argv = sys.argv[sys.argv.index('--') + 1:]
mode = argv[0]; idxs = [int(x) for x in argv[1].split(',')] if argv[1] != 'lp' else []; outdir = argv[2]
spp = int(argv[3]) if len(argv) > 3 else 40; pct = int(argv[4]) if len(argv) > 4 else 100
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=RP + 'scene.blend')
sc0 = bpy.context.scene; sc0.view_settings.view_transform = 'Khronos PBR Neutral'; sc0.view_settings.look = 'None'; sc0.view_settings.exposure = -1.85
if 'Sun' in bpy.data.lights: bpy.data.lights['Sun'].color = (1, .985, .965)
sc = bpy.context.scene; sc.cycles.samples = spp; sc.render.use_persistent_data = True; sc.render.resolution_percentage = pct
META = json.load(open(RP + os.environ.get('META', 'meta.json')))
B3 = lambda v: Vector((v[0], -v[2], v[1]))
O = bpy.data.objects
def fk(i):
    root = O['FK%d' % i]
    wheels = []
    for n in root['wheels']:
        piv = O[n]; t = piv.children[0]
        wheels.append((piv, t, None, abs(piv.location.x + 1.12) < .01, 1 if piv.location.y > 0 else -1))
    r = {'root': root, 'inner': O['FK%d_inner' % i], 'mid': O.get('FK%d_mid' % i), 'car': O['FK%d_car' % i], 'chn': O.get('FK%d_chn' % i), 'wheels': []}
    for piv, t, _, st, side in wheels:
        r['wheels'].append((piv, t, .25 if st else .31, st, side))
    return r
FK = [fk(i) for i in range(4)]
for n in ('HERO_PAL', 'WRT', 'WRC'):
    if n in O: O[n].rotation_mode = 'XYZ'
CACHE = {}
def posed(ao, kind, ph):
    q = int(round((ph % (2 * math.pi)) / (2 * math.pi) * 40)) % 40
    key = (ao.name, kind, q)
    if key not in CACHE:
        H.pose(ao, kind, q / 40 * 2 * math.pi); H.ground(ao)
        CACHE[key] = ({pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in ao.pose.bones}, ao.location.z)
    else:
        d, z = CACHE[key]
        for pb in ao.pose.bones:
            qq, l = d[pb.name]; pb.rotation_quaternion = qq; pb.location = l
        ao.location.z = z
def apply(f):
    t = f['t']
    h = f['hero']; PR.pose_fork(FK[0], h['x'], -h['z'], h['th'], h['d'], h['steer'], h['h'])
    hp = f['hp']; O['HERO_PAL'].location = B3(hp[:3]); O['HERO_PAL'].rotation_euler = (0, 0, hp[3])
    for i, p in enumerate(f['pats']): PR.pose_fork(FK[i + 1], p['x'], -p['z'], p['th'], p['d'], p['steer'], p['h'])
    for i, w in enumerate(f['walk']):
        a = O['WALK%d' % i]; a.location.x = w['x']; a.location.y = -w['z']; a.rotation_euler = (0, 0, w['th']); posed(a, 'walk', w['ph'])
    for i in range(4): posed(O['PICK%d' % i], 'work', t * 1.3 + i * 1.7)
    CZ = META['cz']
    for i, q in enumerate(META['psz']):
        x = -.6 + ((t * 1.1 + i * 1.46) % 23.4)
        o = O['PARC%d' % i]; o.location = B3([x, .875 + q[1] / 2, CZ + (i % 3 - 1) * .06]); o.rotation_euler = (0, 0, (i % 5) * .05)
    if 'WRT' in O: O['WRT'].rotation_euler = (0, 0, t * 1.5)
    if 'WRC' in O: O['WRC'].location.z = .6 + 1.1 * (.5 - .5 * math.cos(t * .6))
def camera(f, mode):
    co = sc.camera; cd = co.data
    co.location = B3(f['cam']); d = B3(f['tgt']) - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if mode == 'd':
        sc.render.resolution_x, sc.render.resolution_y = 1440, 810; cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(36); cd.shift_x = -.16; cd.shift_y = 0
    elif mode == 'm':
        sc.render.resolution_x, sc.render.resolution_y = 720, 1280; cd.sensor_fit = 'VERTICAL'; cd.angle_y = 2 * math.atan(math.tan(math.radians(33)) / 1.5)
        u = f.get('u', 0); cy = .68 + (.34 - .68) * min(1, u / .15); cd.shift_x = 0; cd.shift_y = (cy - .5)
    else:  # lp: 4:3
        sc.render.resolution_x, sc.render.resolution_y = 1200, 900; cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(36 if mode == 'lp' else 40); cd.shift_x = 0; cd.shift_y = 0
tags = {}
jobs = [(i, META['frames'][i]) for i in idxs] if mode in ('d', 'm') else ([(k, v) for k, v in json.load(open(RP + 'extra.json')).items()] if mode == 'x' else [(k, v) for k, v in META['lps'].items()])
for key, f in jobs:
    t0 = time.time(); apply(f); camera(f, mode); bpy.context.view_layer.update()
    p = world_to_camera_view(sc, sc.camera, B3(f['hp'][:3]) + Vector((0, 0, 1.45)))
    tags[str(key)] = [round(p.x, 4), round(1 - p.y, 4), round(p.z, 2), f.get('u', 0)]
    sc.render.filepath = os.path.join(outdir, (('%03d' % key) if isinstance(key, int) else key) + '.png')
    bpy.ops.render.render(write_still=True)
    LK = os.environ.get('LOOKS')
    if LK:
        im = bpy.data.images['Render Result']
        for j, spec in enumerate(LK.split(';')):
            vt, lk, ex = spec.split('|'); sc.view_settings.view_transform = vt; sc.view_settings.look = lk; sc.view_settings.exposure = float(ex)
            im.save_render(os.path.join(outdir, '%s_%d.png' % (key, j)), scene=sc)
    print('FRAME', key, round(time.time() - t0, 1), flush=True)
    old = json.load(open(os.path.join(outdir, 'tags.json'))) if os.path.exists(os.path.join(outdir, 'tags.json')) else {}
    old.update(tags); json.dump(old, open(os.path.join(outdir, 'tags.json'), 'w'))
