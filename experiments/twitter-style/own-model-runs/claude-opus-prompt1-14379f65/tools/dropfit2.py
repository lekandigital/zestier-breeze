"""Fit an individual look to one water drop (sharp model), Levenberg-Marquardt, numpy only.
  python3 -I tools/dropfit2.py ref.png nodrops.png cx,cy,R [--it 150] [--init look.json] [--out look.json] [--nspots 6]
Background under the drop = the ?drops=0 shot, offset-calibrated on a ring outside the drop (rho 1.3R..1.5R).
Model, drop-local px (q = p - c, rho = |q|, th = atan2(qy, qx), y down; pixel i covers [i, i+1]):
  cov   = clamp(R - rho + .5, 0, 1)
  tint  : col = mix(bg, T, clamp(k0 + ky * qy / R, 0, 1) * cov)
  white : W = spots (rotated Gaussians) + 2 crescents (radial Gaussian x exp(kappa (cos(th - th0) - 1)))
              + veil (v0 + (v1 - v0) (rho / R)^2);   col = mix(col, 1, clamp(W, 0, 1) * cov)
  lines : 3 rings at rho = R + d + dc cos th + ds sin th (an off-centre ring), width w, colour C,
          alpha a0 + a1c cos th + a1s sin th + a2c cos 2th + a2s sin 2th + a3c cos 3th + a3s sin 3th (clamped 0..1);
          col = mix(col, C, alpha exp(-((rho - R - d(th)) / w)^2) (1 - smoothstep(R + 1.2, R + 2.7, rho))), in order
          (the fade keeps the drop's own outline: nothing of it paints the background beyond R + 2.7; ring centres stay within R + 1.8)
Prints the page entry for DROP_INDIV (see index.html) and per-drop rms before/after."""
import sys, json, argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('ref'); ap.add_argument('bg'); ap.add_argument('drop')
ap.add_argument('--it', type=int, default=150)
ap.add_argument('--init'); ap.add_argument('--out')
ap.add_argument('--nspots', type=int, default=6)
ap.add_argument('--pad', type=float, default=5)
ap.add_argument('--fix', default='', help='comma list of parameter names held fixed')
ap.add_argument('--png', help='write ref | model | no-drop | 3x diff at 8x')
ap.add_argument('--keepgeo', action='store_true', help='with --init: keep its centre and radius')
ap.add_argument('--nooffset', action='store_true', help='no ring offset on the background (to check against a page shot)')
ap.add_argument('--shot', help='page shot with the drop drawn: print the rms between it and the model (use with --it 0 --nooffset)')
a = ap.parse_args()

ref = np.asarray(Image.open(a.ref).convert('RGB'), dtype=np.float64) / 255
bgi = np.asarray(Image.open(a.bg).convert('RGB'), dtype=np.float64) / 255
cx0, cy0, R0 = map(float, a.drop.split(','))
h = int(np.ceil(R0 * 1.55)) + 2
ys, xs = slice(max(int(cy0) - h, 0), min(int(cy0) + h + 1, ref.shape[0])), slice(max(int(cx0) - h, 0), min(int(cx0) + h + 1, ref.shape[1]))
P = ref[ys, xs]; B = bgi[ys, xs].copy()
Y, X = np.mgrid[ys, xs].astype(np.float64); X += .5; Y += .5
d0 = np.hypot(X - cx0, Y - cy0)
ring = (d0 >= 1.3 * R0) & (d0 <= 1.5 * R0)
if not a.nooffset: B += (P[ring] - B[ring]).mean(0)
M = d0 <= R0 + a.pad
Pm, Bm, Xm, Ym = P[M], B[M], X[M], Y[M]

NS = a.nspots
names = ['cx', 'cy', 'R', 'Tr', 'Tg', 'Tb', 'k0', 'ky', 'v0', 'v1']
LN = ('d', 'dc', 'ds', 'w', 'r', 'g', 'b', 'a0', 'a1c', 'a1s', 'a2c', 'a2s', 'a3c', 'a3s')
for k in range(3): names += [f'l{k}{n}' for n in LN]
for k in range(2): names += [f'c{k}{n}' for n in ('rc', 'wc', 'th0', 'kap', 'a')]
for k in range(NS): names += [f's{k}{n}' for n in ('x', 'y', 'sx', 'sy', 'rot', 'a')]
IDX = {n: i for i, n in enumerate(names)}

def model(v, X=Xm, Y=Ym, Bg=Bm):
    g = lambda n: v[IDX[n]]
    qx, qy = X - g('cx'), Y - g('cy'); rho = np.hypot(qx, qy); th = np.arctan2(qy, qx); R = g('R')
    cov = np.clip(R - rho + .5, 0, 1)
    T = np.array([g('Tr'), g('Tg'), g('Tb')])
    kt = np.clip(g('k0') + g('ky') * qy / R, 0, 1) * cov
    col = Bg + (T - Bg) * kt[:, None]
    W = g('v0') + (g('v1') - g('v0')) * np.clip(rho / R, 0, 1) ** 2
    for k in range(2):
        p = lambda n: g(f'c{k}{n}')
        W = W + p('a') * np.exp(-((rho - p('rc')) / max(p('wc'), .3)) ** 2) * np.exp(p('kap') * (np.cos(th - np.radians(p('th0'))) - 1))
    for k in range(NS):
        p = lambda n: g(f's{k}{n}')
        c, s = np.cos(np.radians(p('rot'))), np.sin(np.radians(p('rot')))
        dx, dy = qx - p('x'), qy - p('y'); u, w_ = c * dx + s * dy, -s * dx + c * dy
        W = W + p('a') * np.exp(-.5 * ((u / max(p('sx'), .3)) ** 2 + (w_ / max(p('sy'), .3)) ** 2))
    W = np.clip(W, 0, 1) * cov
    col = col + (1 - col) * W[:, None]
    for k in range(3):
        p = lambda n: g(f'l{k}{n}')
        al = np.clip(p('a0') + p('a1c') * np.cos(th) + p('a1s') * np.sin(th) + p('a2c') * np.cos(2 * th) + p('a2s') * np.sin(2 * th)
                     + p('a3c') * np.cos(3 * th) + p('a3s') * np.sin(3 * th), 0, 1)
        al = al * np.exp(-((rho - R - p('d') - p('dc') * np.cos(th) - p('ds') * np.sin(th)) / max(p('w'), .25)) ** 2)
        tw = np.clip((rho - R - 1.2) / 1.5, 0, 1); al = al * (1 - tw * tw * (3 - 2 * tw))   # rings fade out between R + 1.2 and R + 2.7
        C = np.array([p('r'), p('g'), p('b')])
        col = col + (C - col) * al[:, None]
    return col

LO, HI = {}, {}
def bound(n, lo, hi): LO[n], HI[n] = lo, hi
bound('cx', cx0 - 3, cx0 + 3); bound('cy', cy0 - 3, cy0 + 3); bound('R', R0 * .85, R0 * 1.15)
for n in ('Tr', 'Tg', 'Tb'): bound(n, 0, 1)
bound('k0', -1, 1.5); bound('ky', -2, 2); bound('v0', -.5, 1); bound('v1', -.5, 1)
for k in range(3):
    bound(f'l{k}d', -R0 * .8, .8); bound(f'l{k}w', .25, R0 * .5)   # a ring's centre stays within R + .8 + 1 (the drop's own outline)
    for n in 'rgb': bound(f'l{k}{n}', 0, 1)
    for n in ('a0', 'a1c', 'a1s', 'a2c', 'a2s', 'a3c', 'a3s'): bound(f'l{k}{n}', -2, 2)
    bound(f'l{k}dc', -.7, .7); bound(f'l{k}ds', -.7, .7)
for k in range(2):
    bound(f'c{k}rc', 0, R0 * 1.1); bound(f'c{k}wc', .3, R0); bound(f'c{k}th0', -1e4, 1e4); bound(f'c{k}kap', 0, 30); bound(f'c{k}a', 0, 2)
for k in range(NS):
    bound(f's{k}x', -R0, R0); bound(f's{k}y', -R0, R0); bound(f's{k}sx', .3, R0 * .6); bound(f's{k}sy', .3, R0 * .6)
    bound(f's{k}rot', -1e4, 1e4); bound(f's{k}a', 0, 2)
lo = np.array([LO[n] for n in names]); hi = np.array([HI[n] for n in names])

v = np.zeros(len(names))
def put(n, x): v[IDX[n]] = x
if a.init:
    J0 = json.load(open(a.init))
    sc = R0 / J0['params']['R']   # px-valued parameters scale with the radius
    for n, x in J0['params'].items():
        if n in IDX: put(n, x * sc if (n[0] in 'lcs' and n[2:] in ('d', 'dc', 'ds', 'w', 'rc', 'wc', 'x', 'y', 'sx', 'sy')) else x)
    put('cx', cx0); put('cy', cy0); put('R', R0)
    if a.keepgeo: put('cx', J0['params']['cx']); put('cy', J0['params']['cy']); put('R', J0['params']['R'])
else:
    put('cx', cx0); put('cy', cy0); put('R', R0)
    inner = d0[M] <= .5 * R0
    T = Pm[inner].mean(0); put('Tr', T[0]); put('Tg', T[1]); put('Tb', T[2]); put('k0', .3)
    for k, (d, w, C, a0) in enumerate([(1, .8, (.5, .65, .85), .3), (0, .7, (.05, .3, .65), .4), (-3, 2, (.3, .8, 1), .15)]):
        put(f'l{k}d', d); put(f'l{k}w', w); put(f'l{k}r', C[0]); put(f'l{k}g', C[1]); put(f'l{k}b', C[2]); put(f'l{k}a0', a0)
    for k, th0 in enumerate((-90, 90)):
        put(f'c{k}rc', .6 * R0); put(f'c{k}wc', .3 * R0); put(f'c{k}th0', th0); put(f'c{k}kap', 2); put(f'c{k}a', .25)
    # spots at the brightest local maxima of the white mix estimate
    Wd = ((Pm - Bm) / np.maximum(1 - Bm, .05)).mean(1)
    Wd[(d0[M] > .95 * R0)] = -1
    order = np.argsort(-Wd); picked = []
    for i in order:
        if len(picked) == NS: break
        if all(np.hypot(Xm[i] - Xm[j], Ym[i] - Ym[j]) > 3.5 for j in picked): picked.append(i)
    for k, i in enumerate(picked):
        put(f's{k}x', Xm[i] - cx0); put(f's{k}y', Ym[i] - cy0); put(f's{k}sx', 1.2); put(f's{k}sy', 1.2); put(f's{k}a', max(Wd[i] * .5, .05))
v = np.clip(v, lo, hi)
FIX = [IDX[n] for n in a.fix.split(',') if n]
free = np.array([i for i in range(len(names)) if i not in FIX])

def res(v): return (model(v) - Pm).ravel()
r0 = res(v); cost = (r0 ** 2).sum(); lam = 1e-2
nb = np.sqrt(((Bm - Pm) ** 2).mean()) * 255
print(f'pixels {M.sum()}  no-drop rms {nb:.1f}  start rms {np.sqrt((r0 ** 2).mean()) * 255:.2f}', flush=True)
step = np.full(len(names), 1e-3); step[[IDX[n] for n in names if n.endswith(('th0', 'rot'))]] = .05
step[[IDX[n] for n in ('cx', 'cy', 'R')]] = .01
for it in range(a.it):
    J = np.zeros((r0.size, len(free)))
    for j, i in enumerate(free):
        e = np.zeros(len(names)); e[i] = step[i]
        J[:, j] = (res(np.clip(v + e, lo, hi)) - res(np.clip(v - e, lo, hi))) / (2 * step[i])
    A_ = J.T @ J; gr = J.T @ r0; ok = False
    for _ in range(12):
        dv = np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-9), gr)
        nv = v.copy(); nv[free] = np.clip(v[free] - dv, lo[free], hi[free])
        rn = res(nv); cn = (rn ** 2).sum()
        if cn < cost: dc = cost - cn; v, r0, cost, lam, ok = nv, rn, cn, max(lam / 3, 1e-8), True; break
        lam *= 4
    if not ok or dc < 1e-7 * cost: break
    if it % 10 == 9: print(f'it {it + 1} rms {np.sqrt((r0 ** 2).mean()) * 255:.2f} lam {lam:.1e}', flush=True)
print(f'final rms {np.sqrt((r0 ** 2).mean()) * 255:.2f} (pixels within R + {a.pad})')
p = {n: float(v[IDX[n]]) for n in names}
for k in range(NS): p[f's{k}rot'] = (p[f's{k}rot'] + 90) % 180 - 90       # an ellipse repeats every 180 degrees
for k in range(2): p[f'c{k}th0'] = (p[f'c{k}th0'] + 180) % 360 - 180
# rms inside 1.15 R, as the per-drop check measures it
Mi = np.hypot(X - p['cx'], Y - p['cy']) <= R0 * 1.15
full = model(v, X[Mi], Y[Mi], B[Mi])
print(f'rms within 1.15 R: model {np.sqrt(((full - P[Mi]) ** 2).mean()) * 255:.1f}  no-drop {np.sqrt(((B[Mi] - P[Mi]) ** 2).mean()) * 255:.1f}')
if a.shot:
    sh = np.asarray(Image.open(a.shot).convert('RGB'), dtype=np.float64)[ys, xs] / 255
    Mw = np.hypot(X - p['cx'], Y - p['cy']) <= p['R'] + 5
    mm = model(v, X[Mw], Y[Mw], B[Mw])
    e = (mm - sh[Mw]) * 255
    print(f'model vs shot: rms {np.sqrt((e ** 2).mean()):.2f}  max {np.abs(e).max():.1f}   shot vs ref rms {np.sqrt(((sh[Mi] - P[Mi]) ** 2).mean()) * 255:.1f} (1.15 R)')
if a.png:
    Mw = np.ones(X.shape, bool)
    full = model(v, X[Mw], Y[Mw], B[Mw]).reshape(P.shape)
    tiles = [P, full, B, np.clip(.5 + 3 * (full - P), 0, 1)]
    im = np.concatenate([np.pad(t, ((0, 0), (0, 2), (0, 0)), constant_values=1) for t in tiles], 1)
    Image.fromarray((im * 255).round().astype(np.uint8)).resize((im.shape[1] * 8, im.shape[0] * 8), Image.NEAREST).save(a.png)
if a.out: json.dump(dict(params=p, drop=[cx0, cy0, R0]), open(a.out, 'w'), indent=1)
f = lambda x: ('%.3f' % x).rstrip('0').rstrip('.') if abs(x) < 10 else ('%.2f' % x).rstrip('0').rstrip('.')
g = lambda n: f(p[n])
L = []
for k in range(3):
    L.append(f"[[{g(f'l{k}d')}, {g(f'l{k}dc')}, {g(f'l{k}ds')}], {g(f'l{k}w')}, [{', '.join(str(round(p[f'l{k}{c}'] * 255)) for c in 'rgb')}], [{', '.join(g(f'l{k}{n}') for n in ('a0', 'a1c', 'a1s', 'a2c', 'a2s', 'a3c', 'a3s'))}]]")
Cr = [f"[{', '.join(g(f'c{k}{n}') for n in ('rc', 'wc', 'th0', 'kap', 'a'))}]" for k in range(2)]
Sp = [f"[{', '.join(g(f's{k}{n}') for n in ('x', 'y', 'sx', 'sy', 'rot', 'a'))}]" for k in range(NS)]
print(f"[{g('cx')}, {g('cy')}, {g('R')}, 10 + i]  // DROPS entry")
print('{ tint: [[%s], %s, %s], veil: [%s, %s],' % (', '.join(str(round(p['T' + c] * 255)) for c in 'rgb'), g('k0'), g('ky'), g('v0'), g('v1')))
print('  lines: [' + ', '.join(L) + '],')
print('  cres: [' + ', '.join(Cr) + '],')
print('  spots: [' + ', '.join(Sp) + '] }')
