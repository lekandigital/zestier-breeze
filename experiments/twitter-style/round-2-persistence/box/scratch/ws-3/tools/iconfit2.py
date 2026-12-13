# usage: iconfit2.py shot.png noicons.png [names...]
# Moves/scales only the icon's own contribution (shot - noicons) to best match the reference.
import sys
from PIL import Image
import numpy as np
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    sys_argv = sys.argv; sys.argv = [sys.argv[0], sys.argv[1]]
    from inkbox import ICONS
    sys.argv = sys_argv
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
import os
ref=np.asarray(Image.open(os.environ.get('REF', R+'reference/reference-full.png')).convert('RGB')).astype(float)
shot=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
bg=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
D=shot-bg
def bilinear(img, X, Y):
    x0=np.floor(X-0.5).astype(int); y0=np.floor(Y-0.5).astype(int); fx=(X-0.5-x0)[...,None]; fy=(Y-0.5-y0)[...,None]
    x0=np.clip(x0,0,img.shape[1]-2); y0=np.clip(y0,0,img.shape[0]-2)
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
only = sys.argv[3:] or None
for name, (x0,y0,x1,y1), mode in ICONS:
    if only and name not in only: continue
    x0-=3; y0-=3; x1+=3; y1+=3
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
    w = np.abs(D[y0:y1, x0:x1]).mean(2)
    cx = (xx*w).sum()/w.sum(); cy = (yy*w).sum()/w.sum()
    a = ref[y0:y1, x0:x1]; b = bg[y0:y1, x0:x1]
    def err(dx, dy, s):
        X = cx + (xx - cx - dx)/s; Y = cy + (yy - cy - dy)/s
        return np.abs(b + bilinear(D, X, Y) - a).mean()
    base = err(0, 0, 1); best = (base, 0.0, 0.0, 1.0)
    for step, rng, srng in ((0.5, 3.0, 0.12), (0.125, 0.5, 0.03)):
        e0, bx, by, bs = best
        for s in np.arange(bs - srng, bs + srng + 1e-9, 0.02 if step > 0.2 else 0.01):
            for dx in np.arange(bx - rng, bx + rng + 1e-9, step):
                for dy in np.arange(by - rng, by + rng + 1e-9, step):
                    e = err(dx, dy, s)
                    if e < best[0]: best = (e, dx, dy, s)
    print(f'{name:10s} centre ({cx:7.1f},{cy:6.1f}) mae {base:5.2f} -> {best[0]:5.2f}  move dx {best[1]:+.2f} dy {best[2]:+.2f} scale {best[3]:.2f}')
