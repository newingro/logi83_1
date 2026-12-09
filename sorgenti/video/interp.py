import cv2, numpy as np, sys
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(a, b, sc=0.5):
    ga = cv2.cvtColor(cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(cv2.resize(b, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    f = dis.calc(ga, gb, None)
    return cv2.resize(f, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR) / sc
def warp(img, fl):
    h, w = fl.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(img, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def mids(a, b, ts):
    f01 = flow(a, b); f10 = flow(b, a)
    # forward-backward consistency -> occlusion weights
    c0 = np.linalg.norm(f01 + warp(f10, f01), axis=2); c1 = np.linalg.norm(f10 + warp(f01, f10), axis=2)
    v0 = np.exp(-c0 / 2.0); v1 = np.exp(-c1 / 2.0)
    out = []
    for t in ts:
        ft0 = -(1 - t) * t * f01 + t * t * f10
        ft1 = (1 - t) * (1 - t) * f01 - t * (1 - t) * f10
        w0 = (1 - t) * (warp(v0, ft0) + 1e-3); w1 = t * (warp(v1, ft1) + 1e-3)
        i0 = warp(a.astype(np.float32), ft0); i1 = warp(b.astype(np.float32), ft1)
        out.append(np.clip((w0[..., None] * i0 + w1[..., None] * i1) / (w0 + w1)[..., None], 0, 255).astype(np.uint8))
    return out
if __name__ == '__main__':
    import time
    d = sys.argv[1]
    def psnr(x, y): return cv2.PSNR(x, y)
    for k0, k1, km in [(2, 4, 3), (134, 136, 135), (140, 142, 141), (98, 100, 99)]:
        a = cv2.imread(f'{d}/{k0:03d}.png'); b = cv2.imread(f'{d}/{k1:03d}.png'); g = cv2.imread(f'{d}/{km:03d}.png')
        t0 = time.time(); m = mids(a, b, [.5])[0]; dt = time.time() - t0
        x = cv2.addWeighted(a, .5, b, .5, 0)
        mag = np.linalg.norm(flow(a, b), axis=2)
        print(k0, k1, 'interp %.2f  xfade %.2f  motion p50 %.1f p95 %.1f  %.2fs' % (psnr(m, g), psnr(x, g), np.percentile(mag, 50), np.percentile(mag, 95), dt))
        cv2.imwrite(f'/tmp/claude-0/s/824075182483/scratchpad/vid/t_{km}.png', np.hstack([m, g]))
