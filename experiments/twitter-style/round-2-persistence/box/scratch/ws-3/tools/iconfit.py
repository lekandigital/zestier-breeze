# usage: iconfit.py shot.png  -> best shift/scale per icon (mine resampled to match the reference)
import sys
from PIL import Image
import numpy as np
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
from inkbox import ICONS
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
shot=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
def bilinear(img, X, Y):
    x0=np.floor(X-0.5).astype(int); y0=np.floor(Y-0.5).astype(int); fx=(X-0.5-x0)[...,None]; fy=(Y-0.5-y0)[...,None]
    x0=np.clip(x0,0,img.shape[1]-2); y0=np.clip(y0,0,img.shape[0]-2)
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
only = sys.argv[2:] if len(sys.argv) > 2 else None
for name, (x0,y0,x1,y1), mode in ICONS:
    if only and name not in only: continue
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
    cx, cy = (x0+x1)/2, (y0+y1)/2
    a = ref[y0:y1, x0:x1]
    base = np.abs(shot[y0:y1, x0:x1]-a).mean()
    best = (base, 0, 0, 1)
    for s in np.arange(0.90, 1.101, 0.02):
        for dx in np.arange(-2, 2.01, 0.25):
            for dy in np.arange(-2, 2.01, 0.25):
                # mine moved by (dx,dy) and scaled by s about the centre: sample mine at the inverse position
                X = cx + (xx - cx - dx)/s; Y = cy + (yy - cy - dy)/s
                e = np.abs(bilinear(shot, X, Y) - a).mean()
                if e < best[0]: best = (e, dx, dy, s)
    print(f'{name:10s} mae {base:5.2f} -> {best[0]:5.2f}  move dx {best[1]:+.2f} dy {best[2]:+.2f} scale {best[3]:.2f}')
