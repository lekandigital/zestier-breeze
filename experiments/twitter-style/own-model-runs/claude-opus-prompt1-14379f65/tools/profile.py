#!/usr/bin/env python3
"""Print luminance along a horizontal or vertical line of an image.
  profile.py img h <y> <x0> <x1>     (row y, columns x0..x1)
  profile.py img v <x> <y0> <y1>
Marks local maxima ('^') to spot rim lines."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load
img = load(sys.argv[1]); mode = sys.argv[2]; k = int(sys.argv[3]); a = int(sys.argv[4]); b = int(sys.argv[5])
if mode == 'h':
    px = img[k, a:b + 1]
else:
    px = img[a:b + 1, k]
L = px @ np.array([0.2126, 0.7152, 0.0722])
for i, (p, l) in enumerate(zip(px, L)):
    pos = a + i
    mark = ''
    if 0 < i < len(L) - 1 and l > L[i - 1] and l >= L[i + 1]:
        mark = ' ^'
    print(f'{pos:5d}  {int(p[0]):3d} {int(p[1]):3d} {int(p[2]):3d}  L={l:6.1f} ' + '#' * int(l / 8) + mark)
