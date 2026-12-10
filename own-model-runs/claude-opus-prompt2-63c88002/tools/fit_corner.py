#!/usr/bin/env python3
"""Joint fit of the corner bloom (mix-mode glint) and the corner light (two elliptical lobes, frame-clipped)
over the probe render without either (index.html?debug=nocorner).

    node tools/shoot.mjs --query debug=nocorner --out shots/probe-nocorner.png
    python3 -I tools/fit_corner.py [--rounds 40]

Model (all in 0..1):
  inside the frame: under = mix(base, C2, clamp(wA + wB, 0, 1)), then the outer line (s < 1.2 px) is pushed
                    toward its colour by clamp(kR * (wA + wB), 0, 1)
  outside:          under = base
  bloom over it:    t1 = A1 exp(-r^2 / 2 s1^2); c2 = clamp(A2 exp(-r / D2)); t2 = c2 + (1 - c2) rayA rays smooth
                    out = C1 t1 (1 - t2) + t2 + under (1 - alpha), alpha = 1 - (1 - t1)(1 - t2)
C1 and C2 are linear (least squares per channel); the rest by coordinate descent.
"""
import json
import sys
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
X0, Y0, X1, Y1 = 1380, 0, 1535, 200
R = np.asarray(Image.open(f'{ROOT}/reference/reference-full.png').convert('RGB')).astype(float)[Y0:Y1, X0:X1] / 255
B = np.asarray(Image.open(f'{ROOT}/shots/probe-nocorner.png').convert('RGB')).astype(float)[Y0:Y1, X0:X1] / 255
ys, xs = np.mgrid[Y0:Y1, X0:X1].astype(float) + 0.5


def sd_rr(x, y, w, h, r):
    cx, cy = x + w / 2, y + h / 2
    qx, qy = abs(xs - cx) - (w / 2 - r), abs(ys - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


sf = sd_rr(383, 25, 1102, 977, 31)
clip = np.clip(0.5 - sf, 0, 1)
rimband = np.clip(np.minimum(-sf + 0.5, 1.2) - np.maximum(-sf - 0.5, 0.0), 0, 1)   # outer line coverage
m = np.ones_like(xs, bool)
m &= np.hypot(xs - 1435, ys - 63) > 26.5          # gear (its own material)
m &= ~((xs < 1398) & (ys > 36) & (ys < 90))        # pill
m &= ~((xs < 1468) & (ys > 97))                    # right column
m &= np.hypot(xs - 1519, ys - 36) > 6              # far sparkle
m &= np.hypot(xs - 1511.25, ys - 219.75) > 10       # drop b9
m &= ~((sf > 0) & (np.hypot(xs - 1471.6, ys - 33) > 45) & (np.abs(np.abs(((np.degrees(np.arctan2(ys - 33, xs - 1471.6)) - 48.5) % 90) - 45) - 45) > 8))
# far sky off the rays: the reference sky is darker than the wallpaper over the whole top-right (a plate difference)
m &= np.hypot(xs - 1510.25, ys - 370) > 18
m &= np.hypot(xs - 1430, ys - 139) > 8             # faint drops
idx = np.nonzero(m)
Rf, Bf, Xf, Yf, CL, RB = R[idx], B[idx], xs[idx], ys[idx], clip[idx], rimband[idx]
OC = np.array([246, 254, 255]) / 255.0
print('pixels', len(Xf))

NAMES = ['cx', 'cy', 'A1', 's1', 'A2', 'D2', 'rayW', 'size', 'fall', 'rot', 'wid', 'arm1', 'arm2', 'arm3', 'arm4',
         'aA', 'xA', 'yA', 'lxA', 'lyA', 'gA', 'aB', 'xB', 'yB', 'lxB', 'lyB', 'gB', 'kR']
P0 = dict(cx=1471.05, cy=31.4, A1=0.45, s1=16, A2=1.8, D2=8, rayA=1.0, rayW=2.7, size=28, fall=1.0, rot=45, wid=0.1,
          arm1=0.5, arm2=0.45, arm3=0.35, arm4=0.35,
          aA=1.0, xA=1495.4, yA=77.0, lxA=35.4, lyA=35.0, gA=1.46, aB=0.6, xB=1460, yB=24, lxB=35, lyB=10, gB=1.2, kR=0.5)
STEP = dict(cx=0.5, cy=0.5, A1=0.05, s1=2, A2=0.2, D2=1, rayA=0.05, rayW=0.5, size=5, fall=0.2, rot=2, wid=0.03,
            arm1=0.05, arm2=0.05, arm3=0.05, arm4=0.05,
            aA=0.1, xA=3, yA=4, lxA=4, lyA=4, gA=0.15, aB=0.1, xB=4, yB=2, lxB=5, lyB=2, gB=0.15, kR=0.2)
LO = dict(cx=1465, cy=26, A1=0, s1=3, A2=0.5, D2=1, rayA=0, rayW=0.5, size=5, fall=0.5, rot=30, wid=0,
          arm1=0, arm2=0, arm3=0, arm4=0,
          aA=0, xA=1440, yA=20, lxA=5, lyA=5, gA=0.5, aB=0, xB=1400, yB=10, lxB=5, lyB=2, gB=0.5, kR=0)
HI = dict(cx=1477, cy=37, A1=1, s1=25, A2=4, D2=30, rayA=1, rayW=8, size=150, fall=4, rot=60, wid=0.5,
          arm1=1.5, arm2=1.5, arm3=1.5, arm4=1.5,
          aA=1.5, xA=1530, yA=160, lxA=150, lyA=200, gA=4, aB=1.5, xB=1490, yB=60, lxB=150, lyB=60, gB=4, kR=3)


def lobe(a, x, y, lx, ly, g):
    r = np.hypot((Xf - x) / lx, (Yf - y) / ly)
    return a * np.exp(-np.power(np.maximum(r, 1e-6), g))


FIXED_C = None    # (C1, C2) in 0..255 to evaluate a stored fit instead of solving the colours


def predict(P, want=False):
    d = np.stack([Xf - P['cx'], Yf - P['cy']], 1)
    a = np.radians(P['rot'])
    cs, sn = np.cos(a), np.sin(a)
    dx, dy = cs * d[:, 0] + sn * d[:, 1], -sn * d[:, 0] + cs * d[:, 1]
    rr = np.hypot(dx, dy)
    sm = lambda v: np.clip((v + 2) / 4, 0, 1) ** 2 * (3 - 2 * np.clip((v + 2) / 4, 0, 1))
    ax = P['arm2'] + (P['arm1'] - P['arm2']) * sm(dx)
    ay = P['arm4'] + (P['arm3'] - P['arm4']) * sm(dy)
    lx = P['size'] * (P['len2'] + (P['len1'] - P['len2']) * sm(dx))
    ly = P['size'] * (P['len4'] + (P['len3'] - P['len4']) * sm(dy))
    wx, wy = P['rayW'] + P['wid'] * np.abs(dx), P['rayW'] + P['wid'] * np.abs(dy)
    rays = (ax * np.exp(-np.abs(dy) / wx) * np.exp(-np.power(np.abs(dx) / lx, P['fall']))
            + ay * np.exp(-np.abs(dx) / wy) * np.exp(-np.power(np.abs(dy) / ly, P['fall'])))
    e = np.clip(rr / P['core'], 0, 1)
    smooth = e * e * (3 - 2 * e)
    t1 = np.clip(P['A1'] * np.exp(-rr * rr / (2 * P['s1'] ** 2)), 0, 1)
    c2 = np.clip(P['A2'] * np.exp(-rr / P['D2']), 0, 1)
    t2 = np.clip(c2 + (1 - c2) * P['rayA'] * rays * smooth, 0, 1)
    alpha = 1 - (1 - t1) * (1 - t2)
    L = (lobe(P['aA'], P['xA'], P['yA'], P['lxA'], P['lyA'], P['gA'])
         + lobe(P['aB'], P['xB'], P['yB'], P['lxB'], P['lyB'], P['gB'])) * CL
    w = np.clip(L, 0, 1)
    rr_ = np.clip(P['kR'] * L * RB, 0, 1)
    # out = C1 * k1 + C2 * k2 + k0 (per channel)
    k1 = t1 * (1 - t2)
    k2 = (1 - alpha) * (1 - rr_) * w
    k0 = t2[:, None] + (1 - alpha)[:, None] * ((1 - rr_)[:, None] * (1 - w)[:, None] * Bf + rr_[:, None] * OC[None, :])
    out = np.empty_like(Rf)
    C1, C2 = np.zeros(3), np.zeros(3)
    A = np.stack([k1, k2], 1)
    for c in range(3):
        if FIXED_C is not None:
            co = np.array([FIXED_C[0][c], FIXED_C[1][c]]) / 255.0
        else:
            co, *_ = np.linalg.lstsq(A, Rf[:, c] - k0[:, c], rcond=None)
        co = np.clip(co, 0, 1)
        C1[c], C2[c] = co
        out[:, c] = np.clip(k0[:, c] + A @ co, 0, 1)
    if want:
        return out, C1, C2
    return out


# the rays are thin but salient: pixels on a ray axis (8..90 px out) weigh 4x
def _rayw():
    a = np.radians(P0['rot'])
    dx0, dy0 = Xf - P0['cx'], Yf - P0['cy']
    u, v = np.cos(a) * dx0 + np.sin(a) * dy0, -np.sin(a) * dx0 + np.cos(a) * dy0
    on = ((np.abs(v) < 5) & (np.abs(u) > 8) & (np.abs(u) < 90)) | ((np.abs(u) < 5) & (np.abs(v) > 8) & (np.abs(v) < 90))
    return np.where(on, 4.0, 1.0)


WT = _rayw()
if '--core-only' in sys.argv:
    WT = np.where(np.hypot(Xf - P0['cx'], Yf - P0['cy']) < 16, 1.0, 0.0)
if '--bloom-only' in sys.argv:
    WT = WT * (np.hypot(Xf - P0['cx'], Yf - P0['cy']) < 50)


def loss(P):
    return np.sum(WT[:, None] * np.abs(predict(P) - Rf)) / (3 * WT.sum()) * 255


P0.update(core=3.0, len1=1, len2=1, len3=1, len4=1)
for k in ('len1', 'len2', 'len3', 'len4'):
    STEP[k], LO[k], HI[k] = 0.1, 0.2, 4.0
for k in ('arm1', 'arm2', 'arm3', 'arm4'):
    HI[k] = 3.0
# arm opacity t2 = lift / (255 - local level) from angular profiles of (reference - probe) at radii 14..45;
# width from the arc FWHM (2.7 px at 14 px out, ~7 px from 30 px): W = 0.3 + 0.16 t
RAYS = dict(rot=48.5, rayW=0.3, wid=0.16, size=14.0, fall=1.0, core=3.0, rayA=1.0,
            arm1=1.2, arm2=0.78, arm3=2.3, arm4=1.07, len1=1.0, len2=1.25, len3=0.43, len4=1.0)
if '--fix-rays' in sys.argv:
    NAMES = [k for k in NAMES if k not in RAYS]
if '--core-only' in sys.argv:          # core + halo on the pixels near the centre; rays and light held
    NAMES = ['cx', 'cy', 'A1', 's1', 'A2', 'D2']
if '--bloom-only' in sys.argv:         # core, halo and the arms' amps/lengths within 50 px; angle, widths and light held
    NAMES = ['cx', 'cy', 'A1', 's1', 'A2', 'D2', 'arm1', 'arm2', 'arm3', 'arm4', 'len1', 'len2', 'len3', 'len4']
P = dict(P0)
if '--warm' in sys.argv:
    prev = json.load(open(f'{ROOT}/tools/fit-corner.json'))
    P.update({k: v for k, v in prev.items() if k in P and k not in ('rayA', 'size', 'fall', 'rayW')})
    P = {k: float(np.clip(v, LO.get(k, -1e9), HI.get(k, 1e9))) for k, v in P.items()}
    if '--halo' in sys.argv:
        P.update(A1=0.15, s1=21.0)
if '--fix-rays' in sys.argv:
    P.update(RAYS)
best = loss(P)
step = dict(STEP)
print('start', round(best, 3), 'base (no corner)', round(np.mean(np.abs(Bf - Rf)) * 255, 3))
rounds = int(sys.argv[sys.argv.index('--rounds') + 1]) if '--rounds' in sys.argv else 40
for it in range(rounds):
    improved = 0
    for k in NAMES:
        for sgn in (1, -1):
            q = dict(P)
            q[k] = float(np.clip(q[k] + sgn * step[k], LO[k], HI[k]))
            l = loss(q)
            if l < best - 1e-4:
                P, best = q, l
                improved += 1
                break
    if not improved:
        step = {k: v * 0.5 for k, v in step.items()}
    print(f'round {it:2d} loss {best:.3f} improved {improved}', flush=True)
out, C1, C2 = predict(P, True)
res = {k: round(v, 3) for k, v in P.items()}
res['C1'] = (C1 * 255).round(1).tolist()
res['C2'] = (C2 * 255).round(1).tolist()
print(json.dumps(res))
json.dump(res, open(f'{ROOT}/tools/fit-corner.json', 'w'), indent=1)
for name, z in [('bloom r<20', np.hypot(Xf - P['cx'], Yf - P['cy']) < 20), ('right band', (Xf > 1458) & (Xf < 1485) & (Yf > 45)),
                ('top band', (Yf < 45) & (Xf < 1455) & (Yf > 24)), ('outside', sf[idx] > 1)]:
    print(f'{name:12s} n={z.sum():5d} base {np.mean(np.abs(Bf[z]-Rf[z]))*255:6.2f} fit {np.mean(np.abs(out[z]-Rf[z]))*255:6.2f}')
