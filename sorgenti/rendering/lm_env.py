"""Equirectangular HDR light probe inside the warehouse (sun disc off: the sun is a separate light in three.js).
usage: bvenv/bin/python lm_env.py -> bake/env.npy (float16, 512x1024x3)"""
import bpy, json, math, numpy as np
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
bpy.ops.wm.open_mainfile(filepath=RP + 'lm.blend')
sc = bpy.context.scene; O = bpy.data.objects
for n in json.load(open(RP + 'lm_hero.json')):
    if n in O: O[n].hide_render = True
for n in sc.world.node_tree.nodes:
    if n.type == 'TEX_SKY': n.sun_disc = False
cd = bpy.data.cameras.new('pano'); cd.type = 'PANO'
try: cd.panorama_type = 'EQUIRECTANGULAR'
except Exception: cd.cycles.panorama_type = 'EQUIRECTANGULAR'
co = bpy.data.objects.new('pano', cd); sc.collection.objects.link(co)
co.location = (6, -3, 1.6); co.rotation_euler = (math.pi / 2, 0, -math.pi / 2); sc.camera = co
r = sc.render; r.resolution_x, r.resolution_y = 1024, 512; r.resolution_percentage = 100
sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
r.image_settings.file_format = 'OPEN_EXR'; r.filepath = RP + 'bake/env.exr'
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(RP + 'bake/env.exr'); a = np.empty(1024 * 512 * 4, np.float32); im.pixels.foreach_get(a)
np.save(RP + 'bake/env.npy', a.reshape(512, 1024, 4)[::-1, :, :3].astype(np.float16))
print('ENV mean', a.reshape(-1, 4)[:, :3].mean(0), 'max', a.max())
