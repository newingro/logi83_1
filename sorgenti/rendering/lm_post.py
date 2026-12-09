"""Lightmap post-process: fill the gutters, denoise (OpenImageDenoise RTLightmap), re-fill, encode 8-bit sRGB WebP.
usage: python3 lm_post.py PREFIX NAME [sizes...]   e.g. lm_post.py bake/W W 4096 2048"""
import sys, ctypes, json, os, numpy as np
from PIL import Image
LIB = '/tmp/claude-0/s/824075182483/scratchpad/bvenv/lib/python3.13/site-packages/bpy/lib/'
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
pre, name = sys.argv[1], sys.argv[2]; sizes = [int(x) for x in sys.argv[3:]]
os.makedirs(RP + 'web/lm', exist_ok=True)
c_p, c_s = ctypes.c_void_p, ctypes.c_size_t
ctypes.CDLL(LIB + 'libtbb.so.12', mode=ctypes.RTLD_GLOBAL)
D = ctypes.CDLL(LIB + 'libOpenImageDenoise.so.2')
D.oidnNewDevice.restype = c_p; D.oidnNewDevice.argtypes = [ctypes.c_int]
D.oidnCommitDevice.argtypes = [c_p]
D.oidnNewFilter.restype = c_p; D.oidnNewFilter.argtypes = [c_p, ctypes.c_char_p]
D.oidnSetSharedFilterImage.argtypes = [c_p, ctypes.c_char_p, c_p, ctypes.c_int, c_s, c_s, c_s, c_s, c_s]
D.oidnSetFilterBool.argtypes = [c_p, ctypes.c_char_p, ctypes.c_bool]
D.oidnCommitFilter.argtypes = [c_p]; D.oidnExecuteFilter.argtypes = [c_p]
D.oidnGetDeviceError.argtypes = [c_p, ctypes.POINTER(ctypes.c_char_p)]; D.oidnGetDeviceError.restype = ctypes.c_int
def denoise(img, nrm):
    img = np.ascontiguousarray(img, np.float32); out = np.empty_like(img); h, w, _ = img.shape
    alb = np.ones_like(img); nrm = np.ascontiguousarray(nrm, np.float32)
    dev = D.oidnNewDevice(1); D.oidnCommitDevice(dev); f = D.oidnNewFilter(dev, b'RT')
    D.oidnSetSharedFilterImage(f, b'color', img.ctypes.data, 3, w, h, 0, 0, 0)
    D.oidnSetSharedFilterImage(f, b'albedo', alb.ctypes.data, 3, w, h, 0, 0, 0)
    D.oidnSetSharedFilterImage(f, b'normal', nrm.ctypes.data, 3, w, h, 0, 0, 0)
    D.oidnSetFilterBool(f, b'hdr', True)
    D.oidnSetSharedFilterImage(f, b'output', out.ctypes.data, 3, w, h, 0, 0, 0)
    D.oidnCommitFilter(f); D.oidnExecuteFilter(f)
    msg = ctypes.c_char_p(); e = D.oidnGetDeviceError(dev, ctypes.byref(msg))
    if e: raise RuntimeError(msg.value)
    return out
def box(a):
    p = np.pad(a, [(1, 1), (1, 1)] + [(0, 0)] * (a.ndim - 2), mode='edge'); h, w = a.shape[:2]
    return sum(p[i:i + h, j:j + w] for i in range(3) for j in range(3))
def fill(img, m, iters):
    img = img * m[..., None]; w = m.astype(np.float32)
    for _ in range(iters):
        s = box(img); ws = box(w); new = (ws > 0) & (w == 0)
        if not new.any(): break
        img[new] = s[new] / ws[new][:, None]; w[new] = 1
    rest = w == 0
    if rest.any(): img[rest] = img[w > 0].mean(0)
    return img
L = np.load(pre + '_lm.npy').astype(np.float32); N = np.load(pre + '_n.npy').astype(np.float32)
m = N[..., 3] > .5
print('PP', name, L.shape, 'coverage', round(float(m.mean()), 3), flush=True)
a = fill(L, m, 24)
nr = fill(N[..., :3] * 2 - 1, m, 24)
d = denoise(a, nr)
d = np.maximum(d, 0)
d = fill(d, m, 64)
v = d[m].max(-1); K = float(np.percentile(v, 99.85)); print('PP K', K, 'mean', float(d[m].mean()), flush=True)
t = np.clip(d / K, 0, 1); s = np.where(t <= .0031308, t * 12.92, 1.055 * t ** (1 / 2.4) - .055)
im = Image.fromarray((s[::-1] * 255 + .5).astype(np.uint8))  # blender rows are bottom-up
for S in sizes:
    o = im if S == im.width else im.resize((S, S), Image.LANCZOS)
    fn = RP + 'web/lm/%s_%d.webp' % (name, S); o.save(fn, 'WEBP', quality=90, method=6)
    print('PP wrote', fn, os.path.getsize(fn), flush=True)
info = json.load(open(RP + 'web/lm/info.json')) if os.path.exists(RP + 'web/lm/info.json') else {}
info[name] = {'K': K}; json.dump(info, open(RP + 'web/lm/info.json', 'w'))
# preview
pv = Image.fromarray((np.clip(L / K, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).resize((1024, 1024)); pv.save(pre + '_raw.png')
im.resize((1024, 1024)).save(pre + '_out.png')
