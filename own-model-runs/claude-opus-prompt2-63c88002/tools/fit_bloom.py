#!/usr/bin/env python3
"""Fit the corner bloom (mix-mode glint with up to three ray sets) over the probe render without the bloom
and the corner light (index.html?debug=nocorner); the corner light is held at tools/fit-corner.json.

    python3 -I tools/fit_bloom.py [--rounds 40] [--warm]      -> tools/fit-bloom.json

Ray sets (as the shader's raySet): rot, len, fall, W, widen, 4 arm amps (+x, -x, +y, -y), 4 arm length multipliers.
  set 0: the short strong arms that make the white four-point star around the core
  set 1: the long thin diagonal rays
  set 2: the faint secondary rays at 0 / 90 degrees
Loss: mean |model - reference| within 60 px of the core, ray axes weighted 3x.
"""
import json
import sys
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
X0, Y0, X1, Y1 = 1400, 0, 1535, 110
R = np.asarray(Image.open(f'{ROOT}/reference/reference-full.png').convert('RGB')).astype(float)[Y0:Y1, X0:X1] / 255
B = np.asarray(Image.open(f'{ROOT}/shots/probe-nocorner.png').convert('RGB')).astype(float)[Y0:Y1, X0:X1] / 255
ys, xs = np.mgrid[Y0:Y1, X0:X1].astype(float) + 0.5
FC = json.load(open(f'{ROOT}/tools/fit-corner.json'))


def sd_rr(x, y, w, h, r):
    cx, cy = x + w / 2, y + h / 2
    qx, qy = abs(xs - cx) - (w / 2 - r), abs(ys - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


sf = sd_rr(383, 25, 1102, 977, 31)
clip = np.clip(0.5 - sf, 0, 1)
rimband = np.clip(np.minimum(-sf + 0.5, 1.2) - np.maximum(-sf - 0.5, 0.0), 0, 1)


def lobe(a, x, y, lx, ly, g):
    r = np.hypot((xs - x) / lx, (ys - y) / ly)
    return a * np.exp(-np.power(np.maximum(r, 1e-6), g))


# the corner light (fixed): under = mix(base, C2, w), outer line pushed toward its colour by kR * L
L = (lobe(FC['aA'], FC['xA'], FC['yA'], FC['lxA'], FC['lyA'], FC['gA'])
     + lobe(FC['aB'], FC['xB'], FC['yB'], FC['lxB'], FC['lyB'], FC['gB'])) * clip
w = np.clip(L, 0, 1)
rr_ = np.clip(FC['kR'] * L * rimband, 0, 1)
C2 = np.array(FC['C2']) / 255
OC = np.array([246, 254, 255]) / 255
UNDER = (1 - rr_)[..., None] * (B + w[..., None] * (C2 - B)) + rr_[..., None] * OC

C0 = (FC['cx'], FC['cy'])
rad = np.hypot(xs - C0[0], ys - C0[1])
m = rad < 60
m &= np.hypot(xs - 1435, ys - 63) > 26.5          # gear
m &= np.hypot(xs - 1519, ys - 36) > 6             # far sparkle
idx = np.nonzero(m)
Rf, Uf, Xf, Yf = R[idx], UNDER[idx], xs[idx], ys[idx]


def axis_w():
    dx, dy = Xf - C0[0], Yf - C0[1]
    on = np.zeros(len(Xf), bool)
    for rot in (48.5, 0.0):
        a = np.radians(rot)
        u, v = np.cos(a) * dx + np.sin(a) * dy, -np.sin(a) * dx + np.cos(a) * dy
        on |= ((np.abs(v) < 4) & (np.abs(u) > 5)) | ((np.abs(u) < 4) & (np.abs(v) > 5))
    return np.where(on, 3.0, 1.0)


WT = axis_w()
SET_KEYS = ['rot', 'len', 'fall', 'W', 'wid', 'a1', 'a2', 'a3', 'a4', 'l1', 'l2', 'l3', 'l4']
P0 = dict(cx=C0[0], cy=C0[1], A1=FC['A1'], sig1=FC['s1'], A2=1.8, D2=4.0, ramp=1.5)
SETS0 = [dict(rot=48.5, len=6.0, fall=1.0, W=1.5, wid=0.0, a1=2.5, a2=2.5, a3=2.0, a4=2.5, l1=1, l2=1, l3=1, l4=1),
         dict(rot=48.5, len=20.0, fall=1.0, W=1.0, wid=0.12, a1=0.6, a2=0.6, a3=0.3, a4=0.6, l1=1, l2=1.25, l3=0.5, l4=1),
         dict(rot=0.0, len=15.0, fall=1.0, W=1.0, wid=0.1, a1=0.3, a2=0.1, a3=0.1, a4=0.3, l1=1, l2=1, l3=1, l4=1)]
for k, S in enumerate(SETS0):
    for n, v in S.items():
        P0[f's{k}{n}'] = v
STEP, LO, HI = {}, {}, {}
for n in P0:
    base = n[2:] if n[0] == 's' and n[1].isdigit() else n
    STEP[n], LO[n], HI[n] = dict(
        cx=(0.25, 1465, 1478), cy=(0.25, 26, 38), A1=(0.05, 0, 1), sig1=(1, 3, 25), A2=(0.1, 0.5, 4), D2=(0.25, 1, 12),
        ramp=(0.25, 0, 6), rot=(1, -20, 70), len=(1.5, 1, 80), fall=(0.1, 0.5, 3), W=(0.2, 0.2, 8), wid=(0.02, 0, 0.5),
        a1=(0.1, 0, 4), a2=(0.1, 0, 4), a3=(0.1, 0, 4), a4=(0.1, 0, 4),
        l1=(0.1, 0.1, 4), l2=(0.1, 0.1, 4), l3=(0.1, 0.1, 4), l4=(0.1, 0.1, 4))[base]
NAMES = [n for n in P0 if not n.endswith('rot')]


def sm(v):
    e = np.clip((v + 2) / 4, 0, 1)
    return e * e * (3 - 2 * e)


def ray_set(P, k, dx, dy):
    g = lambda n: P[f's{k}{n}']
    a = np.radians(g('rot'))
    u, v = np.cos(a) * dx + np.sin(a) * dy, -np.sin(a) * dx + np.cos(a) * dy
    sx, sy = sm(u), sm(v)
    ax, ay = g('a2') + (g('a1') - g('a2')) * sx, g('a4') + (g('a3') - g('a4')) * sy
    lx, ly = g('len') * (g('l2') + (g('l1') - g('l2')) * sx), g('len') * (g('l4') + (g('l3') - g('l4')) * sy)
    wx, wy = np.maximum(g('W') + g('wid') * np.abs(u), 0.05), np.maximum(g('W') + g('wid') * np.abs(v), 0.05)
    return (ax * np.exp(-np.abs(v) / wx) * np.exp(-np.power(np.abs(u) / np.maximum(lx, 1e-3), g('fall')))
            + ay * np.exp(-np.abs(u) / wy) * np.exp(-np.power(np.abs(v) / np.maximum(ly, 1e-3), g('fall'))))


def predict(P, X=None, Y=None, U=None, Rr=None, fixed=None):
    X = Xf if X is None else X
    Y = Yf if Y is None else Y
    U = Uf if U is None else U
    Rr = Rf if Rr is None else Rr
    dx, dy = X - P['cx'], Y - P['cy']
    r = np.hypot(dx, dy)
    t1 = np.clip(P['A1'] * np.exp(-r * r / (2 * P['sig1'] ** 2)), 0, 1)
    c2 = np.clip(P['A2'] * np.exp(-r / P['D2']), 0, 1)
    e = np.clip(r / max(P['ramp'], 1e-3), 0, 1)
    rs = sum(ray_set(P, k, dx, dy) for k in range(3))
    t2 = np.clip(c2 + (1 - c2) * np.clip(rs * e * e * (3 - 2 * e), 0, 1), 0, 1)
    alpha = 1 - (1 - t1) * (1 - t2)
    k1 = t1 * (1 - t2)
    k0 = t2[:, None] + (1 - alpha)[:, None] * U
    if fixed is not None:
        C1 = np.array(fixed) / 255
    else:
        C1 = np.array([np.clip(np.sum(k1 * (Rr[:, c] - k0[:, c])) / max(np.sum(k1 * k1), 1e-9), 0, 1) for c in range(3)])
    return np.clip(k0 + k1[:, None] * C1[None, :], 0, 1), C1


def loss(P):
    out, _ = predict(P)
    return np.sum(WT[:, None] * np.abs(out - Rf)) / (3 * WT.sum()) * 255


if __name__ == '__main__':
    P = dict(P0)
    if '--warm' in sys.argv:
        P.update({k: v for k, v in json.load(open(f'{ROOT}/tools/fit-bloom.json')).items() if k in P})
    best = loss(P)
    print('pixels', len(Xf), 'start', round(best, 3), 'under only', round(np.mean(np.abs(Uf - Rf)) * 255, 3), flush=True)
    step = dict(STEP)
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
        if it % 5 == 4:
            print(f'round {it} loss {best:.3f} improved {improved}', flush=True)
    _, C1 = predict(P)
    res = {k: round(v, 3) for k, v in P.items()}
    res['C1'] = (C1 * 255).round(1).tolist()
    json.dump(res, open(f'{ROOT}/tools/fit-bloom.json', 'w'), indent=1)
    print(json.dumps(res))
    out, _ = predict(P)
    for name, z in [('r<12', np.hypot(Xf - P['cx'], Yf - P['cy']) < 12), ('12-30', (np.hypot(Xf - P['cx'], Yf - P['cy']) >= 12) & (np.hypot(Xf - P['cx'], Yf - P['cy']) < 30)),
                    ('30-60', np.hypot(Xf - P['cx'], Yf - P['cy']) >= 30), ('axes', WT > 1)]:
        print(f'{name:6s} n={z.sum():5d} under {np.mean(np.abs(Uf[z]-Rf[z]))*255:6.2f} fit {np.mean(np.abs(out[z]-Rf[z]))*255:6.2f}')
