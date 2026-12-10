"""lensfit.py x0,y0,x1,y1 [scales]: find the shift (and scale about the box centre) that best maps the wallpaper onto the
reference inside a box (normalized cross-correlation of band-passed luminance)."""
import sys
import numpy as np
from PIL import Image
def g1(a, s, ax):
    r = int(3*s+1); k = np.exp(-0.5*(np.arange(-r, r+1)/s)**2); k /= k.sum()
    pad = [(0,0)]*a.ndim; pad[ax] = (r, r); p = np.pad(a, pad, mode='edge'); out = np.zeros_like(a)
    for i, w in enumerate(k):
        sl = [slice(None)]*a.ndim; sl[ax] = slice(i, i + a.shape[ax]); out += w * p[tuple(sl)]
    return out
def blur(a, s): return g1(g1(a, s, 0), s, 1)
L = lambda f: np.asarray(Image.open(f).convert('L')).astype(float)
ref, bg = L('targets/reference.png'), L('background.png')
bp = lambda a: blur(a, 1.5) - blur(a, 12)
R, B = bp(ref), bp(bg)
x0, y0, x1, y1 = map(int, sys.argv[1].split(','))
scales = [float(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1.0]
yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
r = R[y0:y1, x0:x1].ravel(); r = (r - r.mean()) / r.std()
def sample(img, X, Y):
    X0 = np.clip(np.floor(X).astype(int), 0, img.shape[1] - 2); Y0 = np.clip(np.floor(Y).astype(int), 0, img.shape[0] - 2)
    fx, fy = np.clip(X - X0, 0, 1), np.clip(Y - Y0, 0, 1)
    return img[Y0, X0] * (1 - fx) * (1 - fy) + img[Y0, X0 + 1] * fx * (1 - fy) + img[Y0 + 1, X0] * (1 - fx) * fy + img[Y0 + 1, X0 + 1] * fx * fy
best = []
for s in scales:
    for dy in range(-60, 61, 2):
        for dx in range(-60, 61, 2):
            X = cx + (xx - cx) / s + dx; Y = cy + (yy - cy) / s + dy
            b = sample(B, X, Y).ravel(); b = (b - b.mean()) / (b.std() + 1e-9)
            best.append((float((r * b).mean()), s, dx, dy))
best.sort(reverse=True)
print('box', (x0, y0, x1, y1), 'no shift corr %.3f' % [c for c in best if c[1] == 1.0 and c[2] == 0 and c[3] == 0][0][0] if 1.0 in scales else '')
for c in best[:6]: print('  corr %.3f  scale %.2f  shift (%d, %d)  (the reference shows the wallpaper from x+dx, y+dy)' % c)
