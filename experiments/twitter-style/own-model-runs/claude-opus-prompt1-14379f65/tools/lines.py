#!/usr/bin/env python3
"""Find thin bright (rim) and dark lines along a row or column.
  lines.py img h <y> <x0> <x1> [thr]   |   lines.py img v <x> <y0> <y1> [thr]
A pixel is a line pixel when its luminance differs from the median of ±5 px by more than thr (default 10)."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load
img = load(sys.argv[1]); mode = sys.argv[2]; k = int(sys.argv[3]); a = int(sys.argv[4]); b = int(sys.argv[5])
thr = float(sys.argv[6]) if len(sys.argv) > 6 else 10
px = img[k, a:b + 1] if mode == 'h' else img[a:b + 1, k]
L = px @ np.array([0.2126, 0.7152, 0.0722])
out = []
for i in range(len(L)):
    lo, hi = max(0, i - 5), min(len(L), i + 6)
    med = np.median(L[lo:hi])
    d = L[i] - med
    if abs(d) > thr:
        out.append(f'{a+i}:{"+" if d>0 else "-"}{abs(d):.0f}(L{L[i]:.0f})')
print(' '.join(out))
