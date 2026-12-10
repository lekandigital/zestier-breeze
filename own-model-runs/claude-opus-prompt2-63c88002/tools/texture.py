"""Texture energy of panels: reference vs render, and the detail gains that would match it.
usage: python3 -I tools/texture.py   (reads reference, wallpaper and shots/full.png)"""
import numpy as np, sys
from PIL import Image
import os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
def gblur(a, s):
    if s <= 0: return a.copy()
    r = int(np.ceil(3 * s)); x = np.arange(-r, r + 1); k = np.exp(-x * x / (2 * s * s)); k /= k.sum()
    pad = np.pad(a, ((r, r), (r, r), (0, 0)), mode='edge')
    t = np.zeros_like(pad)
    for i, w in enumerate(k): t[:, r:-r] += w * pad[:, i:i + pad.shape[1] - 2 * r]
    out = np.zeros_like(a)
    for i, w in enumerate(k): out += w * t[i:i + a.shape[0], r:-r]
    return out
def load(p): return np.asarray(Image.open(ROOT + p).convert('RGB')).astype(float)
REF = load('reference/reference-full.png'); WAL = load('assets/wallpaper.png'); REN = load('shots/full.png')
B1 = gblur(WAL, 2.5); B2 = gblur(WAL, 10)
def lev(l): return WAL * (1 - l) + B1 * l if l <= 1 else B1 * (2 - l) + B2 * (l - 1)
def hpstd(a, box, s):
    x0, y0, x1, y1 = box
    sub = a[max(y0 - 40, 0):y1 + 40, max(x0 - 40, 0):x1 + 40]
    d = sub - gblur(sub, s)
    oy, ox = y0 - max(y0 - 40, 0), x0 - max(x0 - 40, 0)
    return d[oy:oy + (y1 - y0), ox:ox + (x1 - x0)].std(axis=(0, 1))
boxes = {'feed-bottom': (430, 915, 1060, 985), 'brcard': (1130, 865, 1445, 960), 'account': (120, 905, 290, 970)}
for k, box in boxes.items():
    print(k)
    for s in (2, 6):
        print('  s', s, 'ref', hpstd(REF, box, s).round(2), 'ren', hpstd(REN, box, s).round(2))
    for l in (0.5, 1.0, 1.25, 1.5):
        D = lev(l) - B2
        h2, h6 = hpstd(D, box, 2), hpstd(D, box, 6)
        print('  detail l', l, 's2', h2.round(2), 's6', h6.round(2), 'ratio s2/s6', (h2 / h6).round(2))
    r2, r6 = hpstd(REF, box, 2), hpstd(REF, box, 6)
    print('  ref ratio s2/s6', (r2 / r6).round(2))
print('---- l = 0.75 gains')
for k, box in boxes.items():
    D = lev(0.75) - B2
    h6 = hpstd(D, box, 6); h2 = hpstd(D, box, 2)
    r6 = hpstd(REF, box, 6); n6 = hpstd(REN, box, 6)
    need = np.sqrt(np.maximum(r6 ** 2 - n6 ** 2, 0))
    print(k, 'D s6', h6.round(2), 'ratio', (h2 / h6).round(2), 'k', (need / h6).round(3))
