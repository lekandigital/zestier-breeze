"""fitarc.py base.png x0,y0,x1,y1 --arc 16-numbers [--arc ...] [--free k:name,name ...] [--ring cx,cy,R,band ...] [--excl-rims] [--it 300]
Fit white arcs drawn over everything (soap-bubble rims and their inner highlight crescents) to the reference.
Base = the current page shot without these arcs. One arc, 16 numbers (angles in degrees, y down):
  [cx, cy, R, A, from, to, soft, P, thp, sigp, tha, thb, d0a, d0b, wa, wb]
  theta = atan2(y - cy, x - cx), d = |p - c| - R
  alpha(theta) = A * smoothstep(from - soft, from + soft, theta) * (1 - smoothstep(to - soft, to + soft, theta))
               + P * exp(-((theta - thp) / sigp)^2)
  profile(d)   = exp(-((d - d0) / w)^2), d0 and w linear in theta from tha to thb (clamped)
  out = mix(out, white, clamp(alpha * profile, 0, 1))      (arcs applied in order)
--free k:names lists the free parameters of arc k (default for every arc: A,P,thp,sigp,d0a,d0b,wa,wb); d0a free with d0b
  fixed (or wa without wb) makes it one constant along the arc.
--ring cx,cy,R,band keeps only pixels within band px of these circles (any number).
--excl-rims leaves out the pixels on the bottom-right card's and the shell's rims (their own misfit is not the arc's).
Levenberg-Marquardt on RGB over the window. Prints the page entries."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), float) / 255
BAS = np.asarray(Image.open(a[0]).convert('RGB'), float) / 255
x0, y0, x1, y1 = map(int, a[1].split(','))
NAMES = ['cx', 'cy', 'R', 'A', 'from', 'to', 'soft', 'P', 'thp', 'sigp', 'tha', 'thb', 'd0a', 'd0b', 'wa', 'wb']
arcs, free, its = [], {}, 300
i = 2
while i < len(a):
    if a[i] == '--arc': arcs.append([float(t) for t in a[i + 1].split(',')]); i += 2; continue
    if a[i] == '--free': k, ns = a[i + 1].split(':'); free[int(k)] = ns.split(','); i += 2; continue
    if a[i] == '--it': its = int(a[i + 1]); i += 2; continue
    i += 1
gy, gx = np.mgrid[y0:y1, x0:x1]
X, Y = (gx + .5).ravel(), (gy + .5).ravel()
keep = np.ones(X.size, bool)
if '--excl-rims' in a:
    def sdbox(px, py, x, y, w, h, r):
        cx, cy = x + w / 2, y + h / 2
        qx = np.maximum(np.abs(px - cx) - (w / 2 - r), 0); qy = np.maximum(np.abs(py - cy) - (h / 2 - r), 0)
        return np.hypot(qx, qy) - r
    keep &= np.abs(sdbox(X, Y, 1108.2, 846.3, 358.5, 132.7, 22) + 4) > 6
    keep &= np.abs(sdbox(X, Y, 382.1, 24, 1104.1, 978.8, 31) + 5) > 7
rings = [[float(t) for t in a[j + 1].split(',')] for j in range(len(a) - 1) if a[j] == '--ring']   # cx,cy,R,band: keep only these annuli
if rings: keep &= np.any([np.abs(np.hypot(X - r[0], Y - r[1]) - r[2]) < r[3] for r in rings], 0)
ref = REF[gy, gx].reshape(-1, 3)[keep]; base = BAS[gy, gx].reshape(-1, 3)[keep]; X, Y = X[keep], Y[keep]
slots = [(k, NAMES.index(n)) for k in range(len(arcs)) for n in free.get(k, ['A', 'P', 'thp', 'sigp', 'd0a', 'd0b', 'wa', 'wb'])]
LO = dict(A=0, P=0, sigp=1, soft=.5, wa=.3, wb=.3, R=5)
HI = dict(A=1.5, P=3, sigp=120, soft=40, wa=40, wb=40)
def sstep(e0, e1, t): t = np.clip((t - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def unpack(v):
    P = [list(p) for p in arcs]
    for (k, j), x in zip(slots, v): P[k][j] = x
    for k, p in enumerate(P):   # a free a-end with a fixed b-end: the b-end follows (a constant along the arc)
        fr_ = free.get(k, ['A', 'P', 'thp', 'sigp', 'd0a', 'd0b', 'wa', 'wb'])
        if 'd0a' in fr_ and 'd0b' not in fr_: p[13] = p[12]
        if 'wa' in fr_ and 'wb' not in fr_: p[15] = p[14]
    return P
def clampv(v):
    v = v.copy()
    for n, ((k, j), x) in enumerate(zip(slots, v)):
        nm = NAMES[j]
        if nm in LO: v[n] = max(v[n], LO[nm])
        if nm in HI: v[n] = min(v[n], HI[nm])
    return v
def model(v):
    out = base.copy()
    for p in unpack(v):
        cx, cy, R, A, fr, to, so, Pk, thp, sgp, tha, thb, d0a, d0b, wa, wb = p
        th = np.degrees(np.arctan2(Y - cy, X - cx)); d = np.hypot(X - cx, Y - cy) - R
        al = A * sstep(fr - so, fr + so, th) * (1 - sstep(to - so, to + so, th)) + Pk * np.exp(-((th - thp) / sgp) ** 2)
        t = np.clip((th - tha) / (thb - tha), 0, 1); d0 = d0a + (d0b - d0a) * t; w = wa + (wb - wa) * t
        m = np.clip(al * np.exp(-((d - d0) / w) ** 2), 0, 1)[:, None]
        out = out * (1 - m) + m
    return out
def res(v): return (model(v) - ref).ravel()
v = np.array([arcs[k][j] for k, j in slots])
R0 = res(v); cost = (R0 ** 2).sum(); lam = 1e-2
print('pixels %d  base rms %.2f  start rms %.2f' % (len(X), 255 * np.sqrt(((base - ref) ** 2).mean()), 255 * np.sqrt(cost / R0.size)))
for it in range(its):
    J = np.zeros((R0.size, len(v)))
    for k in range(len(v)):
        e = np.zeros_like(v); e[k] = 1e-3 * max(1, abs(v[k]))
        J[:, k] = (res(clampv(v + e)) - res(clampv(v - e))) / (2 * e[k])
    A_ = J.T @ J; g = J.T @ R0; ok = False
    for _ in range(12):
        nv = clampv(v - np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-9), g)); Rn = res(nv); cn = (Rn ** 2).sum()
        if cn < cost: dc = cost - cn; v, R0, cost, lam, ok = nv, Rn, cn, max(lam / 3, 1e-8), True; break
        lam *= 4
    if not ok or dc < 1e-7 * cost: break
print('fit rms %.2f (%d it)' % (255 * np.sqrt(cost / R0.size), it + 1))
f = lambda x: ('%.2f' % x).rstrip('0').rstrip('.') if abs(x) < 100 else ('%.1f' % x).rstrip('0').rstrip('.')
for p in unpack(v): print('  [' + ', '.join(f(x) for x in p) + '],')
