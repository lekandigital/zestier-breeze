#!/usr/bin/env python3
"""Fit up to four specular spots (the shader's spots: Gaussians mixed toward spotCol) for one element over the
current render (which has none there): ref = mix(render, spotCol, clamp(sum a exp(-d^2 / rad^2), 0, 1)).

    python3 -I tools/fit_spots.py X0 Y0 X1 Y1 ELEM_X ELEM_Y ELEM_W ELEM_H "x,y,r,a; x,y,r,a; ..." [--render shots/full.png]

Prints the material fields (spots in element coords, radius as a fraction of the smaller half-size; spotCol).
"""
import sys
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
x0, y0, x1, y1, ex, ey, ew, eh = map(float, sys.argv[1:9])
seeds = [list(map(float, t.split(','))) for t in sys.argv[9].split(';') if t.strip()]
render = sys.argv[sys.argv.index('--render') + 1] if '--render' in sys.argv else f'{ROOT}/shots/full.png'
R = np.asarray(Image.open(f'{ROOT}/reference/reference-full.png').convert('RGB')).astype(float)[int(y0):int(y1), int(x0):int(x1)]
S = np.asarray(Image.open(render).convert('RGB')).astype(float)[int(y0):int(y1), int(x0):int(x1)]
ys, xs = np.mgrid[int(y0):int(y1), int(x0):int(x1)].astype(float) + 0.5
P = np.array(seeds).ravel()
n = len(seeds)


def model(P):
    w = np.zeros_like(xs)
    for i in range(n):
        x, y, r, a = P[4 * i:4 * i + 4]
        w += a * np.exp(-((xs - x) ** 2 + (ys - y) ** 2) / max(r * r, 1e-3))
    w = np.clip(w, 0, 1)[..., None]
    # spot colour by least squares: ref - S = w (C - S)
    C = np.array([np.sum(w[..., 0] * (R[..., c] - S[..., c] + w[..., 0] * S[..., c])) / max(np.sum(w * w), 1e-9) for c in range(3)])
    C = np.clip(C, 0, 255)
    return S + w * (C - S), C


def loss(P):
    out, _ = model(P)
    return np.mean(np.abs(out - R))


best = loss(P)
print('start', round(best, 3), 'none', round(np.mean(np.abs(S - R)), 3))
step = np.tile([0.5, 0.5, 0.5, 0.05], n)
lo = np.tile([-1e9, -1e9, 0.5, 0.0], n)
hi = np.tile([1e9, 1e9, 60, 3.0], n)
for it in range(60):
    imp = 0
    for k in range(len(P)):
        for sg in (1, -1):
            q = P.copy()
            q[k] = np.clip(q[k] + sg * step[k], lo[k], hi[k])
            l = loss(q)
            if l < best - 1e-4:
                P, best, imp = q, l, imp + 1
                break
    if not imp:
        step *= 0.5
        if step.max() < 0.02:
            break
out, C = model(P)
print('fit', round(best, 3), 'spotCol', C.round(1).tolist())
cx, cy, hx, hy = ex + ew / 2, ey + eh / 2, ew / 2, eh / 2
spots = []
for i in range(n):
    x, y, r, a = P[4 * i:4 * i + 4]
    spots += [round((x - cx) / hx, 4), round((y - cy) / hy, 4), round(r / min(hx, hy), 4), round(a, 3)]
    print(f'  spot {i}: page ({x:.1f}, {y:.1f}) r {r:.2f} px amp {a:.2f}')
spots += [0, 0, 0.2, 0] * (4 - n)
print('spots:', spots, 'spotCol:', [round(v, 1) for v in C])
