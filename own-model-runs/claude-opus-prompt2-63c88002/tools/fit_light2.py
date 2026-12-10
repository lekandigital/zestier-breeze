#!/usr/bin/env python3
"""Fit the corner light (second light field, under the corner bloom) on the frame body.

Model, per pixel of the frame body near the top-right corner (rims, gear, pill, right column and the
bloom core masked):   ref = mix(render, C2, clamp(A * exp(-r^gamma), 0, 1)),
r = |((x - xc) / lx, (y - yc) / ly)|, measured against the current render (which has no corner light).
C2 is solved linearly for each trial; A, xc, yc, lx, ly, gamma by coordinate descent.

    python3 -I tools/fit_light2.py [render.png]
"""
import sys
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
R = np.asarray(Image.open(f'{ROOT}/reference/reference-full.png').convert('RGB')).astype(float)
S = np.asarray(Image.open(sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/shots/full.png').convert('RGB')).astype(float)
ys, xs = np.mgrid[0:1024, 0:1535].astype(float)


def sd_rr(x, y, w, h, r):
    cx, cy = x + w / 2, y + h / 2
    qx, qy = abs(xs + 0.5 - cx) - (w / 2 - r), abs(ys + 0.5 - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


sf = sd_rr(383, 25, 1102, 977, 31)
m = (sf < -7) & (xs > 1300) & (ys < 230)
m &= np.hypot(xs - 1435, ys - 63) > 27                     # gear
m &= np.hypot(xs - 1471, ys - 31) > 16                     # bloom core
m &= ~((xs < 1398) & (ys > 36) & (ys < 90))                # pill
m &= ~((xs < 1470) & (ys > 97))                            # right column (and its outer glow)
m &= ~((xs > 1440) & (ys > 125) & (ys < 200) & (xs < 1485))  # lens arc crossing the strip
idx = np.nonzero(m)
X, Y = xs[idx], ys[idx]
ref, ren = R[idx], S[idx]
print('pixels', len(X))


def model(p):
    A, xc, yc, lx, ly, g = p
    r = np.hypot((X - xc) / lx, (Y - yc) / ly)
    w = np.clip(A * np.exp(-np.power(np.maximum(r, 1e-6), g)), 0, 1)
    # C2 per channel (least squares): ref - ren = w (C2 - ren)
    C = np.array([np.sum(w * (ref[:, c] - ren[:, c] + w * ren[:, c])) / max(np.sum(w * w), 1e-9) for c in range(3)])
    C = np.clip(C, 0, 255)
    pred = ren + w[:, None] * (C - ren)
    return pred, C, w


def loss(p):
    pred, _, _ = model(p)
    return np.mean(np.abs(pred - ref))


p = np.array([0.7, 1484.0, 70.0, 30.0, 60.0, 1.0])
step = np.array([0.1, 4.0, 8.0, 6.0, 10.0, 0.2])
lo = np.array([0.0, 1430, 20, 4, 8, 0.4])
hi = np.array([1.0, 1530, 200, 200, 300, 4.0])
best = loss(p)
print('start', round(best, 3), 'baseline (no light)', round(np.mean(np.abs(ren - ref)), 3))
for it in range(60):
    improved = False
    for k in range(len(p)):
        for sgn in (1, -1):
            q = p.copy()
            q[k] = np.clip(q[k] + sgn * step[k], lo[k], hi[k])
            l = loss(q)
            if l < best - 1e-4:
                p, best, improved = q, l, True
                break
    if not improved:
        step *= 0.5
        if np.all(step < np.array([0.005, 0.25, 0.25, 0.25, 0.25, 0.01])):
            break
pred, C, w = model(p)
print('fit', dict(zip(['A', 'xc', 'yc', 'lx', 'ly', 'gamma'], np.round(p, 3))), 'C2', C.round(1), 'MAE', round(best, 3))
# per-band residual check
for name, z in [('right band x>1460', X > 1460), ('top rows y<40', Y < 40), ('x<1420', X < 1420)]:
    if z.any():
        print(f'{name:18s} n={z.sum():5d} before {np.mean(np.abs(ren[z]-ref[z])):6.2f} after {np.mean(np.abs(pred[z]-ref[z])):6.2f}')
