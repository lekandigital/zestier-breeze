"""Fit rim segments (a line at depth U, Gaussian width W, that shows only near a point along the rim) over a shot.
  python3 -I tools/fitseg.py shot.png --rect x,y,w,h,r --box x0,y0,x1,y1 [--box ...] --seg x,y,rad,alpha,U,W[,r,g,b] ... [--excl x0,y0,x1,y1]
      [--colour k,k,...] [--fix k:name,...] [--it 200]
Model, in the shader's order (applied after the panel's coloured lines; the base shot already has those):
  a_k = clamp(alpha * exp(-|p - (x, y)|^2 / rad^2) * exp(-((u - U) / W)^2), 0, 1);  col = mix(col, C_k, a_k)
  u = depth inside the panel's outer edge (stage px, pixel centres), C_k white unless k is listed in --colour.
Prints rimSegs entries [x, y, rad, alpha, U, W(, [r, g, b])] and the rms over the box before/after."""
import sys, argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('shot'); ap.add_argument('--rect', required=True); ap.add_argument('--box', action='append', required=True)
ap.add_argument('--seg', action='append', default=[]); ap.add_argument('--excl', action='append', default=[])
ap.add_argument('--colour', default=''); ap.add_argument('--fix', default=''); ap.add_argument('--it', type=int, default=200)
a = ap.parse_args()
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=np.float64) / 255
bas = np.asarray(Image.open(a.shot).convert('RGB'), dtype=np.float64) / 255
x, y, w, h, r = map(float, a.rect.split(',')); r = min(r, w / 2, h / 2)
bx = [tuple(map(int, b.split(','))) for b in a.box]   # the union of the boxes
x0, y0, x1, y1 = min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)
gy, gx = np.mgrid[y0:y1, x0:x1]; px, py = gx + .5, gy + .5
m = np.zeros(px.shape, bool)
for b0, b1, b2, b3 in bx: m |= (gx >= b0) & (gx < b2) & (gy >= b1) & (gy < b3)
for e in a.excl:
    e0, e1, e2, e3 = map(float, e.split(',')); m &= ~((px >= e0) & (px < e2) & (py >= e1) & (py < e3))
qx = np.abs(px - x - w / 2) - w / 2 + r; qy = np.abs(py - y - h / 2) - h / 2 + r
u = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)
P, B, U_, PX, PY = ref[gy, gx][m], bas[gy, gx][m], u[m], px[m], py[m]
COL = [int(k) for k in a.colour.split(',') if k]
segs = []
for s in a.seg:
    v = list(map(float, s.split(',')))
    segs.append(v[:6] + ([c / 255 for c in v[6:9]] if len(v) >= 9 else [1, 1, 1]))
NAMES = ['x', 'y', 'rad', 'alpha', 'U', 'W', 'r', 'g', 'b']
v = np.array([c for sg in segs for c in sg])
free = []
fix = set(tuple(f.split(':')) for f in a.fix.split(',') if f)
for k in range(len(segs)):
    for j, n in enumerate(NAMES):
        if j >= 6 and k not in COL: continue
        if (str(k), n) in fix: continue
        free.append(k * 9 + j)
free = np.array(free)
lo = np.tile([-1e9, -1e9, 1, 0, -3, .3, 0, 0, 0], len(segs)); hi = np.tile([1e9, 1e9, 600, 4, 30, 6, 1, 1, 1], len(segs))

def model(v):
    col = B.copy()
    for k in range(len(segs)):
        sx, sy, rad, al, U, W, cr, cg, cb = v[k * 9:k * 9 + 9]
        aa = np.clip(al * np.exp(-((PX - sx) ** 2 + (PY - sy) ** 2) / rad ** 2) * np.exp(-((U_ - U) / W) ** 2), 0, 1)
        col = col + (np.array([cr, cg, cb]) - col) * aa[:, None]
    return col
def res(v): return (model(v) - P).ravel()
r0 = res(v); cost = (r0 ** 2).sum(); lam = 1e-2
print(f'pixels {m.sum()}  rms base {np.sqrt(((B - P) ** 2).mean()) * 255:.2f}  start {np.sqrt((r0 ** 2).mean()) * 255:.2f}')
step = np.tile([.05, .05, .05, 1e-3, .01, .01, 1e-3, 1e-3, 1e-3], len(segs))
for it in range(a.it):
    J = np.zeros((r0.size, len(free)))
    for j, i in enumerate(free):
        e = np.zeros(len(v)); e[i] = step[i]
        J[:, j] = (res(np.clip(v + e, lo, hi)) - res(np.clip(v - e, lo, hi))) / (2 * step[i])
    A_ = J.T @ J; g = J.T @ r0; ok = False
    for _ in range(12):
        nv = v.copy(); nv[free] = np.clip(v[free] - np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-9), g), lo[free], hi[free])
        rn = res(nv); cn = (rn ** 2).sum()
        if cn < cost: dc = cost - cn; v, r0, cost, lam, ok = nv, rn, cn, max(lam / 3, 1e-8), True; break
        lam *= 4
    if not ok or dc < 1e-7 * cost: break
print(f'final rms {np.sqrt((r0 ** 2).mean()) * 255:.2f}')
f = lambda t: ('%.2f' % t).rstrip('0').rstrip('.')
out = []
for k in range(len(segs)):
    sx, sy, rad, al, U, W, cr, cg, cb = v[k * 9:k * 9 + 9]
    e = f'[{f(sx)}, {f(sy)}, {f(rad)}, {f(al)}, {f(U)}, {f(W)}'
    if k in COL: e += f', [{round(cr * 255)}, {round(cg * 255)}, {round(cb * 255)}]'
    out.append(e + ']')
print('rimSegs: [' + ', '.join(out) + '],')
