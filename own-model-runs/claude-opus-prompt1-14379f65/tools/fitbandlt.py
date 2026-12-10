"""fitbandlt.py shot.png x0,y0,x1,y1 --rect x,y,w,h,r --inset T,R,B,L --init cx,cy,rad,alpha
Fit one band light (white glow confined to the band between a panel's outer edge and its inner rim) in a box,
against the reference, on top of the shot. Prints [cx, cy, radius, alpha] for the panel's bandLights."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
shot = a[0]; x0, y0, x1, y1 = map(int, a[1].split(','))
x, y, w, h, R = map(float, opt('--rect').split(','))
ins = list(map(float, opt('--inset').split(',')))
p = np.array(list(map(float, opt('--init').split(','))))
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), float)[y0:y1, x0:x1] / 255
SH = np.asarray(Image.open(shot).convert('RGB'), float)[y0:y1, x0:x1] / 255
yy, xx = np.mgrid[y0:y1, x0:x1] + .5
def sd(px, py, cx, cy, bx, by, r):
    qx = np.abs(px - cx) - bx + r; qy = np.abs(py - cy) - by + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
R = min(R, w / 2, h / 2)
d = sd(xx, yy, x + w / 2, y + h / 2, w / 2, h / 2, R)
i0x, i0y = x + ins[3], y + ins[0]; i1x, i1y = x + w - ins[1], y + h - ins[2]
ri = max(R - sum(ins) / 4, 1)
di = sd(xx, yy, (i0x + i1x) / 2, (i0y + i1y) / 2, (i1x - i0x) / 2, (i1y - i0y) / 2, ri)
mask = (np.clip(.5 + di, 0, 1) * np.clip(.5 - d, 0, 1))[..., None]
def model(p):
    cx, cy, rad, al = p
    g = np.clip(al * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / rad ** 2), 0, 1)[..., None] * mask
    return SH * (1 - g) + g
def res(p): return ((model(p) - REF) * 255).ravel()
LO = np.array([x0, y0, .5, 0]); HI = np.array([x1, y1, 80, 1])
r0 = res(p); c0 = (r0 ** 2).sum(); lam = 1
print('start rms %.2f' % np.sqrt(c0 / r0.size))
for it in range(100):
    J = np.stack([(res(np.clip(p + e, LO, HI)) - res(np.clip(p - e, LO, HI))) / (2 * e.max()) for e in np.eye(4) * 1e-3], 1)
    A = J.T @ J; g = J.T @ r0; ok = False
    for _ in range(12):
        npar = np.clip(p - np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), g), LO, HI); rn = res(npar); cn = (rn ** 2).sum()
        if cn < c0: dc = c0 - cn; p, r0, c0, lam, ok = npar, rn, cn, lam / 3, True; break
        lam *= 4
    if not ok or dc < 1e-7 * c0: break
print('fit rms %.2f' % np.sqrt(c0 / r0.size))
print('bandLight: [%.1f, %.1f, %.1f, %.3f]' % tuple(p))
