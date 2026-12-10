#!/usr/bin/env python3
"""Bounding boxes of icons: pixels whose luminance differs from the window's border median by > frac*max."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load
img = load(sys.argv[1]); half = int(sys.argv[2]); frac = float(sys.argv[3])
L = img @ np.array([0.2126, 0.7152, 0.0722])
for spec in sys.argv[4:]:
    name, x, y = spec.split(':'); x = int(x); y = int(y)
    w = L[y - half:y + half + 1, x - half:x + half + 1]
    border = np.concatenate([w[0], w[-1], w[:, 0], w[:, -1]])
    d = np.abs(w - np.median(border))
    m = d > frac * d.max()
    ys, xs = np.nonzero(m)
    x0, x1 = xs.min() + x - half, xs.max() + x - half
    y0, y1 = ys.min() + y - half, ys.max() + y - half
    sign = '+' if (w - np.median(border))[m].mean() > 0 else '-'
    print(f'{name:10s} box x {x0}-{x1} y {y0}-{y1}  size {x1-x0+1}x{y1-y0+1}  center ({(x0+x1)/2:.1f},{(y0+y1)/2:.1f}) {sign}  bgL {np.median(border):.0f} peak {d.max():.0f}')
