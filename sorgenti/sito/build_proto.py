"""Build single.html (the one-page build that mk_site.py turns into the multipage site) from src.html and (optionally) convert the Cycles renders to WebP.
usage: python3 build_proto.py [assets]"""
import json, sys, os, re
SP = '/tmp/claude-0/s/824075182483/scratchpad/'
RP = SP + 'rp/'
OUT = '/home/user/logi83-prototipo/'
ND, NM = 121, 91
KD = [round(1.5 * i) for i in range(ND)]
KM = [2 * j for j in range(NM)]
ALT = {
    'wide': "Rendering di un magazzino visto dall'alto, con scaffalature, area picking, baie di carico e camion",
    'racks': 'Rendering di un corridoio tra scaffalature porta pallet piene di colli',
    'picking': "Rendering dell'area picking: operatori in gilet ad alta visibilità preparano gli ordini lungo un nastro trasportatore",
    'forklift': "Rendering di un carrellista che trasporta un pallet nell'area picking",
    'truck': 'Rendering di un camion con il marchio Logi83 accostato alla baia di carico',
    'people': 'Rendering di un addetto al picking al banco di preparazione ordini',
}

def assets(qd=72, qm=70, qi=80):
    from PIL import Image
    os.makedirs(OUT + 'f/d', exist_ok=True); os.makedirs(OUT + 'f/m', exist_ok=True); os.makedirs(OUT + 'img', exist_ok=True)
    for i, k in enumerate(KD):
        p = RP + 'out_d/%03d.png' % k
        if os.path.exists(p): Image.open(p).convert('RGB').save(OUT + 'f/d/%03d.webp' % i, 'WEBP', quality=qd, method=6)
    for j, k in enumerate(KM):
        p = RP + 'out_m/%03d.png' % k
        if os.path.exists(p): Image.open(p).convert('RGB').save(OUT + 'f/m/%03d.webp' % j, 'WEBP', quality=qm, method=6)
    for n in ('wide', 'racks', 'picking', 'forklift'):
        Image.open(RP + 'out_lp/%s.png' % n).convert('RGB').save(OUT + 'img/%s.webp' % n, 'WEBP', quality=qi, method=6)
    if os.path.exists(RP + 'out_x/people.png'):
        Image.open(RP + 'out_x/people.png').convert('RGB').save(OUT + 'img/people.webp', 'WEBP', quality=qi, method=6)
    p = RP + 'out_d/180.png'
    if os.path.exists(p):
        im = Image.open(p).convert('RGB'); w, h = im.size; cw = h * 4 // 3
        im.crop((w - cw, 0, w, h)).resize((1200, 900), Image.LANCZOS).save(OUT + 'img/truck.webp', 'WEBP', quality=qi, method=6)

def tags(d, keys):
    p = RP + d + '/tags.json'
    T = json.load(open(p)) if os.path.exists(p) else {}
    return [[round(v, 4) for v in T[str(k)][:3]] if str(k) in T else [0, 0, -1] for k in keys]

if len(sys.argv) > 1 and sys.argv[1] == 'assets':
    assets()
src = open(OUT + 'src.html', encoding='utf-8').read()
TH = SP + 'three/package/build/three.min.js'
os.makedirs(OUT + 'js', exist_ok=True)
import shutil; shutil.copyfile(TH, OUT + 'js/three.min.js')
src = src.replace('%%THREE_SIZE%%', str(os.path.getsize(TH)))
# ---- baked 3D scene: geometry, lightmaps, textures ----
W3D = RP + 'web/'; D3 = OUT + '3d/'
shutil.rmtree(D3, ignore_errors=True); os.makedirs(D3 + 'lm'); os.makedirs(D3 + 'tex')
J = json.load(open(W3D + 'scene.json')); J['lmK'] = {k: v['K'] for k, v in json.load(open(W3D + 'lm/info.json')).items() if k in 'WEG'}
open(D3 + 'scene.json', 'w').write(json.dumps(J, separators=(',', ':')))
import gzip
raw = open(W3D + 'scene.bin', 'rb').read(); open(D3 + 'scene.bin', 'wb').write(raw)
open(D3 + 'scene.bgz', 'wb').write(gzip.compress(raw, 9, mtime=0))
LMS = {'W': (4096, 2048), 'E': (4096, 2048), 'G': (2048, 1024)}
for k, ss in LMS.items():
    for z in ss: shutil.copyfile(W3D + 'lm/%s_%d.webp' % (k, z), D3 + 'lm/%s_%d.webp' % (k, z))
for k in J['tex']: shutil.copyfile(W3D + 'tex/%s.webp' % k, D3 + 'tex/%s.webp' % k)
sz = lambda f: os.path.getsize(D3 + f)
AS = {'three': os.path.getsize(TH), 'bin': sz('scene.bin'), 'bgz': sz('scene.bgz'), 'json': sz('scene.json'),
      'lm': {k: {str(z): sz('lm/%s_%d.webp' % (k, z)) for z in ss} for k, ss in LMS.items()},
      'texAll': sum(sz('tex/%s.webp' % k) for k in J['tex'])}
src = src.replace('%%ASSETS%%', json.dumps(AS, separators=(',', ':')))
print('3d assets', AS)
L = json.load(open(SP + 'logos.json'))
for k in ['confindustria', 'bv', 'accredia', 'strategia', 'skills', 'spazio']:
    src = src.replace('%%' + k + '%%', L[k])
src = src.replace('%%ALT%%', json.dumps(ALT, ensure_ascii=False)).replace('%%ALT_wide%%', ALT['wide'])
src = src.replace('%%TAGS_D%%', json.dumps(tags('out_d', KD), separators=(',', ':'))).replace('%%TAGS_M%%', json.dumps(tags('out_m', KM), separators=(',', ':')))
left = re.findall(r'%%[A-Za-z_]+%%', src)
assert not left, left
open(SP + 'single.html', 'w', encoding='utf-8').write(src)
print('single.html (input of mk_site.py)', len(src))
