"""rimavg.py shot.png panel [--ch L|R|G|B] [--from .1 --to .9] [--u0 -4 --u1 12]
Across-edge profile per side, averaged along the straight part of the side (fraction --from..--to of it, 60 samples),
reference vs shot, at u = depth inside the edge (stage px, 0.5 steps). Measurement only."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import bilinear
P = {'leftnav': (26.5, 26.2, 336.4, 807.5, 30), 'shell': (382.1, 24, 1104.1, 978.8, 31), 'account': (30.4, 885.2, 332.1, 104.6, 26),
     'compose': (396.6, 95.6, 698, 163, 25), 'feed': (396.5, 270.4, 697.9, 731.65, 25), 'rightcol': (1108.3, 101.2, 358.3, 732.9, 25),
     'botright': (1108.2, 846.3, 358.5, 132.7, 25), 'pill': (1045.04, 41.12, 350.6, 43.7, 21.85),
     'home': (54.01, 121.24, 284.86, 49.82, 24.91), 'tweet': (53.8, 740.12, 0, 0, 0)}
a = sys.argv[1:]
shot, name = a[0], a[1]
def opt(n, d): return a[a.index(n) + 1] if n in a else d
ch = opt('--ch', 'L'); f0 = float(opt('--from', .1)); f1 = float(opt('--to', .9))
u0 = float(opt('--u0', -4)); u1 = float(opt('--u1', 12))
R = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
M = np.asarray(Image.open(shot).convert('RGB'), dtype=float)
def chan(v): return v.mean(-1) if ch == 'L' else v[..., 'RGB'.index(ch)]
x, y, w, h, r = P[name]
us = np.arange(u0, u1 + .01, .5)
sides = {'T': [(x + r + t * (w - 2 * r), y, 0, -1) for t in np.linspace(f0, f1, 60)],
         'B': [(x + r + t * (w - 2 * r), y + h, 0, 1) for t in np.linspace(f0, f1, 60)],
         'L': [(x, y + r + t * (h - 2 * r), -1, 0) for t in np.linspace(f0, f1, 60)],
         'R': [(x + w, y + r + t * (h - 2 * r), 1, 0) for t in np.linspace(f0, f1, 60)]}
print('%s ch %s   u: ' % (name, ch) + ' '.join('%5.1f' % u for u in us))
for s, pts in sides.items():
    if (s in 'TB' and w - 2 * r < 4) or (s in 'LR' and h - 2 * r < 4): continue
    pr = np.zeros(len(us)); pm = np.zeros(len(us))
    for (px, py, nx, ny) in pts:
        xs = px - nx * us - .5; ys = py - ny * us - .5
        pr += chan(bilinear(R, xs, ys)); pm += chan(bilinear(M, xs, ys))
    pr /= len(pts); pm /= len(pts)
    print('%s ref        ' % s + ' '.join('%5.0f' % v for v in pr))
    print('%s mine       ' % s + ' '.join('%5.0f' % v for v in pm))
    print('%s ref-mine   ' % s + ' '.join('%+5.0f' % v for v in pr - pm))
