"""Turn the rendered frames into one scroll-scrubbed MP4 per layout.

Real frames: the original sequence (keys of meta.json, fine index 8*key) plus the in-between
renders (fine index of meta_fine.json). Between consecutive real frames, optical-flow
in-betweens are added until the image moves at most STEP css px per frame.
Writes OUT/<kind>.mp4 and OUT/<kind>.json {fps, n, u[], r[] (real frame indices), t[] (tag)}.
usage: python3 build_video.py d|m OUTDIR
"""
import cv2, numpy as np, json, os, sys, math, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interp import mids, flow

RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/'
kind, OUT = sys.argv[1], sys.argv[2]
STEP = float(os.environ.get('STEP', '10'))   # max css px of motion per output frame
CSS = 1.0 if kind == 'd' else 390 / 720      # frame px -> css px on a typical screen
FPS = 30
src_old, src_new = RP + ('out_d' if kind == 'd' else 'out_m'), RP + ('out_df' if kind == 'd' else 'out_mf')

def load_tags(d):
    p = os.path.join(d, 'tags.json')
    return json.load(open(p)) if os.path.exists(p) else {}

real = {}
for k, t in load_tags(src_old).items():
    f = os.path.join(src_old, '%03d.png' % int(k))
    if os.path.exists(f): real[8 * int(k)] = (f, t)
for k, t in load_tags(src_new).items():
    f = os.path.join(src_new, '%03d.png' % int(k))
    if os.path.exists(f): real[int(k)] = (f, t)
fine = sorted(real)
print(kind, 'real frames', len(fine))

tmp = os.path.join(OUT, 'fr_' + kind); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
U, R, T = [], [], []
n_out = 0
def emit(img, u, tag, is_real):
    global n_out
    cv2.imwrite(os.path.join(tmp, '%05d.png' % n_out), img, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    U.append(round(u, 6)); T.append([round(tag[0], 4), round(tag[1], 4), round(tag[2], 2)] if tag else 0)
    if is_real: R.append(n_out)
    n_out += 1

prev = cv2.imread(real[fine[0]][0])
for i, fa in enumerate(fine):
    a = prev; ta = real[fa][1]; ua = fa / 1440
    emit(a, ua, ta, True)
    if i == len(fine) - 1: break
    fb = fine[i + 1]; b = cv2.imread(real[fb][0]); tb = real[fb][1]; ub = fb / 1440
    m = float(np.percentile(np.linalg.norm(flow(a, b, .5), axis=2), 75)) * CSS
    n = max(1, math.ceil(m / STEP))
    if n > 1:
        ts = [j / n for j in range(1, n)]
        for t, img in zip(ts, mids(a, b, ts)):
            tag = [ta[q] + (tb[q] - ta[q]) * t for q in range(3)] if (ta[2] > 0 and tb[2] > 0) else (ta if t < .5 else tb)
            emit(img, ua + (ub - ua) * t, tag, False)
    prev = b
print(kind, 'output frames', n_out)

os.makedirs(OUT, exist_ok=True)
mp4 = os.path.join(OUT, kind + '.mp4')
VF = ['-vf', 'scale=%s:flags=lanczos' % os.environ['SCALE']] if os.environ.get('SCALE') else []
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png')] + VF + [
                '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '28'), '-g', '16', '-keyint_min', '16',
                '-sc_threshold', '0', '-bf', '2', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', mp4], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png')] + VF + [
                '-c:v', 'libvpx-vp9', '-crf', os.environ.get('VCRF', '34'), '-b:v', '0', '-g', '16', '-row-mt', '1', '-deadline', 'good',
                '-cpu-used', '4', '-pix_fmt', 'yuv420p', '-an', os.path.join(OUT, kind + '.webm')], check=True)
json.dump({'fps': FPS, 'n': n_out, 'u': U, 'r': R, 't': T}, open(os.path.join(OUT, kind + '.json'), 'w'), separators=(',', ':'))
None if os.environ.get('KEEP') else shutil.rmtree(tmp)
print(kind, 'mp4 bytes', os.path.getsize(mp4))
