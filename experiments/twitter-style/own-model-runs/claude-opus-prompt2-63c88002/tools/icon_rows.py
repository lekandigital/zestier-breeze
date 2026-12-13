"""Row-by-row sub-pixel edge crossings of an icon, reference vs render.

usage: python3 -I tools/icon_rows.py X Y W H [--shot shots/full.png] [--chan L|R]
Prints, per row y, the x positions where the channel crosses the midpoint
between the box's background (10th percentile) and the glyph (99th percentile).
"""
import sys, argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('x', type=int); ap.add_argument('y', type=int)
ap.add_argument('w', type=int); ap.add_argument('h', type=int)
ap.add_argument('--shot', default='shots/full.png')
ap.add_argument('--chan', default='R')
a = ap.parse_args()

def load(p):
    im = np.asarray(Image.open(p).convert('RGB')).astype(float)
    if a.chan == 'L':
        return im @ np.array([0.299, 0.587, 0.114])
    return im[..., 'RGB'.index(a.chan)]

def rows(img):
    c = img[a.y:a.y + a.h, a.x:a.x + a.w]
    lo, hi = np.percentile(c, 10), np.percentile(c, 99)
    t = (lo + hi) / 2
    out = []
    for j in range(a.h):
        r = c[j]
        xs = []
        for i in range(a.w - 1):
            if (r[i] - t) * (r[i + 1] - t) < 0:
                f = (t - r[i]) / (r[i + 1] - r[i])
                xs.append(a.x + i + 0.5 + f)   # pixel centres at +0.5
        out.append(xs)
    return out, lo, hi

R, rl, rh = rows(load('reference/reference-full.png'))
S, sl, sh = rows(load(a.shot))
print(f'ref lo/hi {rl:.0f}/{rh:.0f}   render lo/hi {sl:.0f}/{sh:.0f}')
for j in range(a.h):
    fr = ' '.join(f'{v:6.1f}' for v in R[j])
    fs = ' '.join(f'{v:6.1f}' for v in S[j])
    print(f'{a.y + j:4d} | {fr:<44s} | {fs}')
