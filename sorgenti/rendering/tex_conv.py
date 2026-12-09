import numpy as np, glob, os
from PIL import Image
RP = '/tmp/claude-0/s/824075182483/scratchpad/rp/web/'
for f in sorted(glob.glob(RP + 'tex/*.npy')):
    a = np.load(f); alpha = (a[..., 3] < 250).any()
    im = Image.fromarray(a if alpha else a[..., :3]); fn = f[:-4] + '.webp'
    im.save(fn, 'WEBP', quality=92, method=6); print(os.path.basename(fn), im.size, os.path.getsize(fn))
