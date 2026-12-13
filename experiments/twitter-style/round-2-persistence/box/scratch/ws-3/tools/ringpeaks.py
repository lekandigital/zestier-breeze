# Ring geometry from the radial brightness peaks (per 30-degree sector) of an enlarged pill image.
# usage: ringpeaks.py img.png [cx cy]  -> ring centre, radius (page px)
import sys
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
import numpy as np
from PIL import Image
from pillup import K, CX, CY
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
cx, cy = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (1079.6, 60.9)
x0, y0, x1, y1 = 85, 38, 178, 122
s = img[y0:y1, x0:x1].min(2)
yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
X = CX + xx*K; Y = CY + yy*K
for it in range(4):
    d = np.hypot(X-cx, Y-cy); ang = np.degrees(np.arctan2(Y-cy, X-cx))
    pts = []
    for a0 in range(-180, 180, 30):
        if 20 <= a0 + 15 <= 70: continue          # the handle leaves the ring there
        sec = ((ang - a0) % 360) < 30
        rs = np.arange(5.0, 10.0, 0.1); prof = []
        for rr in rs:
            m = sec & (np.abs(d - rr) < 0.2)
            prof.append(s[m].mean() if m.any() else np.nan)
        prof = np.array(prof); k = int(np.nanargmax(prof))
        if 0 < k < len(rs)-1:
            a_, b_, c_ = prof[k-1], prof[k], prof[k+1]; off = 0.5*(a_-c_)/(a_-2*b_+c_) if (a_-2*b_+c_) != 0 else 0
        else: off = 0
        rp = rs[k] + off*0.1; th = np.radians(a0 + 15)
        pts.append((cx + rp*np.cos(th), cy + rp*np.sin(th), rp, a0+15, b_ if 0 < k < len(rs)-1 else prof[k]))
    P = np.array([(p[0], p[1]) for p in pts])
    A = np.c_[P[:, 0], P[:, 1], np.ones(len(P))]; b = (P**2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    cx, cy = sol[0]/2, sol[1]/2; r = np.sqrt(sol[2] + cx*cx + cy*cy)
print(f'centre ({cx:.2f}, {cy:.2f}) r {r:.2f}   peaks: ' + ' '.join(f'{p[3]:+d}:{p[2]:.2f}/{p[4]:.0f}' for p in pts))
