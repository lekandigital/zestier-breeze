#!/usr/bin/env python3
"""Fit circles to bright (or --dark) rings: circfit.py img cx cy r [--band 6] [--dark] -> centre, radius of the outer ring,
plus any second ring inside it. Radial profiles every 5 degrees; the peak within r +- band."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load
a = sys.argv[1:]
img = load(a[0]).mean(-1); cx, cy, r = (float(v) for v in a[1:4])
band = float(a[a.index('--band') + 1]) if '--band' in a else 6.0
dark = '--dark' in a
def at(x, y):
    x -= 0.5; y -= 0.5; x0, y0 = int(np.floor(x)), int(np.floor(y)); fx, fy = x - x0, y - y0
    return img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy
def ring(cx, cy, r0, r1):
    pts = []
    for ang in range(0, 360, 5):
        t = np.radians(ang); rs = np.arange(r0, r1, 0.25)
        prof = np.array([at(cx + q * np.cos(t), cy + q * np.sin(t)) for q in rs])
        i = int(np.argmin(prof) if dark else np.argmax(prof)); pts.append((cx + rs[i] * np.cos(t), cy + rs[i] * np.sin(t), prof[i]))
    P = np.array(pts)
    # algebraic circle fit, then drop outliers and refit
    for _ in range(3):
        A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; bb = (P[:, :2] ** 2).sum(1)
        c, *_ = np.linalg.lstsq(A, bb, rcond=None); x0, y0 = c[0], c[1]; rr = np.sqrt(c[2] + x0 ** 2 + y0 ** 2)
        res = np.abs(np.hypot(P[:, 0] - x0, P[:, 1] - y0) - rr)
        keep = res < max(1.0, 2.5 * np.median(res))
        P = P[keep]
    return x0, y0, rr, len(P), float(np.median(P[:, 2]))
x0, y0, rr, n, v = ring(cx, cy, r - band, r + band)
print(f'outer ring: centre ({x0:.2f}, {y0:.2f}) r {rr:.2f}  (n={n}, peak {v:.0f})')
x1, y1, r1, n1, v1 = ring(x0, y0, max(rr - 9, 1), rr - 1.6)
print(f'inner ring: centre ({x1:.2f}, {y1:.2f}) r {r1:.2f}  (n={n1}, peak {v1:.0f})  inset {rr - r1:.2f}')
