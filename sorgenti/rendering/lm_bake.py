"""Bake Cycles lighting (diffuse direct + indirect, albedo divided out) into the 'LM' atlases.
usage: bvenv/bin/python lm_bake.py -- OBJ RES SPP OUTPREFIX
writes OUTPREFIX_lm.npy (float16 RGB) and OUTPREFIX_n.npy (world normals, alpha = coverage)"""
import bpy, json, sys, time, numpy as np
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
argv = sys.argv[sys.argv.index('--') + 1:]
OBJ, RES, SPP, OUT = argv[0], int(argv[1]), int(argv[2]), argv[3]
T0 = time.time()
def log(*a): print('BK', round(time.time() - T0, 1), *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=RP + 'lm.blend')
sc = bpy.context.scene; O = bpy.data.objects
for n in json.load(open(RP + 'lm_hero.json')):
    if n in O: O[n].hide_render = True
c = sc.cycles; sc.render.engine = 'CYCLES'; c.device = 'CPU'; c.samples = SPP
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 6
c.sample_clamp_indirect = 8.0
ob = O[OBJ]
mats = [m for m in ob.data.materials if m]
for m in mats:
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']
    for bs in b:
        for k in ('Normal', 'Metallic', 'Coat Normal'):
            s = bs.inputs.get(k)
            if s is None: continue
            for l in list(s.links): nt.links.remove(l)
        bs.inputs['Metallic'].default_value = 0.0
    im = nt.nodes.new('ShaderNodeTexImage'); im.name = 'LMIMG'; nt.nodes.active = im
def target(img):
    for m in mats:
        nd = m.node_tree.nodes['LMIMG']; nd.image = img; m.node_tree.nodes.active = nd
bpy.ops.object.select_all(action='DESELECT'); ob.hide_render = False; ob.select_set(True); bpy.context.view_layer.objects.active = ob
def grab(img):
    a = np.empty(RES * RES * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(RES, RES, 4)
# coverage + normals (cheap)
imn = bpy.data.images.new('N_' + OBJ, RES, RES, alpha=True, float_buffer=True); imn.generated_color = (0, 0, 0, 0)
target(imn)
bpy.ops.object.bake(type='NORMAL', normal_space='OBJECT', margin=0, use_clear=True, target='IMAGE_TEXTURES', uv_layer='LM')
n = grab(imn); np.save(OUT + '_n.npy', n.astype(np.float16)); log('normal', 'coverage', round(float((n[..., 3] > .5).mean()), 3))
iml = bpy.data.images.new('L_' + OBJ, RES, RES, alpha=True, float_buffer=True); iml.generated_color = (0, 0, 0, 0)
target(iml)
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, target='IMAGE_TEXTURES', uv_layer='LM')
l = grab(iml); np.save(OUT + '_lm.npy', l[..., :3].astype(np.float16))
m = n[..., 3] > .5
log('diffuse', 'mean', float(l[..., :3][m].mean()), 'p99.7', float(np.percentile(l[..., :3][m].max(-1), 99.7)), 'max', float(l[..., :3][m].max()))
