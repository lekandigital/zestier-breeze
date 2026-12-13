"""beadfit.py nodrops.png cx,cy,r: fit the glossy notification bead (a parametric glass sphere) to the reference.
Base = the page shot with ?drops=0 (the left nav without the bead). Model, q = (p - c) / r, rr = |q|, th = atan2(qy, qx):
  body   colour piecewise-linear in qy through stops at qy = -1, -.3, .4, 1 (C0..C3)
  ring   light line at rr0 (width wr), colour Cr, alpha ar0 + ar1 * (-sin th) + ar2 * cos 2th
  gloss  white crescent at rh (width wh) on top: ah * exp(kh * (cos(th + 90deg) - 1))
  edge   anti-aliased disc edge at rr = 1; then a dark outline straddling it: ad * exp(-((rr - rd) / wd)^2) toward Cd
Levenberg-Marquardt on RGB over a window of 1.6 r. Prints the BEAD constant for the page."""
import sys, numpy as np
from PIL import Image
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), float) / 255
BAS = np.asarray(Image.open(sys.argv[1]).convert('RGB'), float) / 255
cx0, cy0, r0 = map(float, sys.argv[2].split(','))
h = int(r0 * 1.6) + 2
gy, gx = np.mgrid[int(cy0) - h:int(cy0) + h + 1, int(cx0) - h:int(cx0) + h + 1]
X, Y = gx + .5, gy + .5
ref, base = REF[gy, gx].reshape(-1, 3), BAS[gy, gx].reshape(-1, 3)
X, Y = X.ravel(), Y.ravel()
names = ['cx', 'cy', 'r'] + ['c%d%s' % (k, ch) for k in range(4) for ch in 'rgb'] + ['rr0', 'wr', 'crr', 'crg', 'crb', 'ar0', 'ar1', 'ar2',
         'ah', 'rh', 'wh', 'kh', 'ad', 'rd', 'wd', 'cdr', 'cdg', 'cdb']
p0 = dict(cx=cx0, cy=cy0, r=r0, c0r=.4, c0g=.72, c0b=.99, c1r=.28, c1g=.62, c1b=.98, c2r=.11, c2g=.5, c2b=.96, c3r=.14, c3g=.55, c3b=.98,
          rr0=.92, wr=.06, crr=.6, crg=.8, crb=1, ar0=.4, ar1=.2, ar2=.1, ah=.9, rh=.8, wh=.07, kh=3, ad=.4, rd=1.0, wd=.07, cdr=0, cdg=.35, cdb=.7)
LO = dict(r=r0 * .8, wr=.02, wh=.02, wd=.02, kh=.2, rr0=.6, rh=.5, rd=.85)
HI = dict(r=r0 * 1.2, wr=.3, wh=.3, wd=.15, kh=30, rr0=1.05, rh=1.0, rd=1.12)
def model(v):
    p = dict(zip(names, v))
    qx, qy = (X - p['cx']) / p['r'], (Y - p['cy']) / p['r']; rr = np.hypot(qx, qy); th = np.arctan2(qy, qx)
    st = np.array([-1, -.3, .4, 1.0]); C = np.array([[p['c%d%s' % (k, ch)] for ch in 'rgb'] for k in range(4)])
    body = np.stack([np.interp(qy, st, C[:, i]) for i in range(3)], 1)
    ar = np.clip(p['ar0'] + p['ar1'] * (-np.sin(th)) + p['ar2'] * np.cos(2 * th), 0, 1) * np.exp(-((rr - p['rr0']) / p['wr']) ** 2)
    body = body * (1 - ar[:, None]) + np.array([p['crr'], p['crg'], p['crb']]) * ar[:, None]
    ah = np.clip(p['ah'] * np.exp(-((rr - p['rh']) / p['wh']) ** 2) * np.exp(p['kh'] * (np.cos(th + np.pi / 2) - 1)), 0, 1)
    body = body * (1 - ah[:, None]) + ah[:, None]
    cov = np.clip((1 - rr) * p['r'] + .5, 0, 1)[:, None]
    out = base * (1 - cov) + body * cov
    ad = np.clip(p['ad'] * np.exp(-((rr - p['rd']) / p['wd']) ** 2), 0, 1)[:, None]
    return out * (1 - ad) + np.array([p['cdr'], p['cdg'], p['cdb']]) * ad
def clampv(v):
    v = v.copy()
    for i, n in enumerate(names):
        if n in LO: v[i] = max(v[i], LO[n])
        if n in HI: v[i] = min(v[i], HI[n])
        if n[0] == 'c' and len(n) == 3 and n not in ('cx', 'cy') or n in ('crr', 'crg', 'crb', 'cdr', 'cdg', 'cdb', 'ah', 'ad'): v[i] = min(max(v[i], 0), 1)
    return v
v = np.array([p0[n] for n in names])
def res(v): return (model(v) - ref).ravel()
R0 = res(v); cost = (R0 ** 2).sum(); lam = 1e-2
print('no bead rms %.2f, start rms %.2f' % (255 * np.sqrt(((base - ref) ** 2).mean()), 255 * np.sqrt(cost / R0.size)))
for it in range(800):
    J = np.zeros((R0.size, len(v)))
    for k in range(len(v)):
        e = np.zeros_like(v); e[k] = 1e-4 * max(1, abs(v[k]))
        J[:, k] = (res(clampv(v + e)) - res(clampv(v - e))) / (2 * e[k])
    A = J.T @ J; g = J.T @ R0; ok = False
    for _ in range(12):
        nv = clampv(v - np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g)); Rn = res(nv); cn = (Rn ** 2).sum()
        if cn < cost: dc = cost - cn; v, R0, cost, lam, ok = nv, Rn, cn, max(lam / 3, 1e-8), True; break
        lam *= 4
    if not ok or dc < 1e-8 * cost: break
print('fit rms %.2f (%d it)' % (255 * np.sqrt(cost / R0.size), it + 1))
p = dict(zip(names, v))
f = lambda x: ('%.3f' % x).rstrip('0').rstrip('.')
print('BEAD centre/radius [%s, %s, %s]' % (f(p['cx']), f(p['cy']), f(p['r'])))
print('const BEAD = [' + ', '.join(f(p[n]) for n in names[3:]) + '];')
