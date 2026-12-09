"""Assemble scene_baked.out.js from baked_scene.js: the hero path (MV, heroState) and the camera script (CK ... story)
come unchanged from the previous real-time scene (new_scene.js); the meshopt decoder is inlined."""
SP = '/tmp/claude-0/s/824075182483/scratchpad/'
old = open(SP + 'new_scene.js', encoding='utf-8').read()
src = open(SP + 'baked_scene.js', encoding='utf-8').read()
def between(a, b):
    i = old.index(a); j = old.index(b, i); return old[i:j]
mv = between('const MV=[', 'function applyHero(st)')
ck = between('const CK=[', 'function tick(t,dt)')
ck = ck.replace('cam.lookAt(cT);shadowAt(cT,cP.distanceTo(cT)*.8)}', 'cam.lookAt(cT)}')
assert 'shadowAt' not in ck
ck = ck.replace('function story(s,dt,snap){', 'let sGoal=0;\nfunction story(s,dt,snap){sGoal=s;')
ck += 'const settled=()=>camInit&&Math.abs(sS-sGoal)<2e-5&&cP.distanceToSquared(gP)<1e-6&&cT.distanceToSquared(gT)<1e-6;\n'
src = src.replace('%%MV%%\n', mv).replace('%%CK%%\n', ck)
src = src.replace('Object.assign(W3,{R,scene,cam,sun,story,', 'Object.assign(W3,{R,scene,cam,sun,story,settled,')
dec = open(SP + 'three/package/examples/jsm/libs/meshopt_decoder.module.js', encoding='utf-8').read()
dec = dec.replace('export { MeshoptDecoder };', '').strip()
dec = '\n'.join(l for l in dec.split('\n') if not l.startswith('//'))
src = src.replace('%%MESHOPT%%', '/* meshoptimizer decoder (MIT License, Copyright (C) 2016-2022 Arseny Kapoulkine) */\n' + dec)
for k in ('%%MV%%', '%%CK%%', '%%MESHOPT%%'): assert k not in src, k
open(SP + 'scene_baked.out.js', 'w', encoding='utf-8').write(src)
print('scene_baked.out.js', len(src))
