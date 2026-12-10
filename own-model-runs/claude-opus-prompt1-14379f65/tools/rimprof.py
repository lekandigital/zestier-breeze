#!/usr/bin/env python3
"""Rim profiles across panel edges: reference vs a shot (vs bare wallpaper).

  rimprof.py [shot.png] [--panels a,b] [--ch L|R|G|B]

For each panel side (top/bottom/left/right at a few positions), prints the value at
depths u = -3 .. +14 stage px (u > 0 is inside the panel, u = 0 is the edge).
Rows: ref, mine (if a shot is given), bg (wallpaper).
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load

ROOT = __file__.rsplit('/', 2)[0]
REF = load(f'{ROOT}/targets/reference.png')
BG = load(f'{ROOT}/background.png')

P = {  # x, y, w, h (stage px, edges), sample positions along each side
    'shell': (382.5, 24, 1103, 977.5, dict(T=[600, 1250], L=[60], R=[60, 900], B=[1300])),
    'leftnav': (26.5, 26.5, 337, 807.5, dict(T=[150, 280], L=[300, 600], R=[300, 600], B=[150])),
    'account': (30.5, 885.5, 331.5, 103, dict(T=[200], L=[935], R=[935], B=[200])),
    'compose': (396.5, 95.5, 697, 163.5, dict(T=[600, 900], L=[180], R=[180], B=[700])),
    'feed': (396.5, 270.5, 697, 728, dict(T=[700], L=[600], R=[600], B=[700])),
    'rightcol': (1108, 101.5, 358.5, 731, dict(T=[1250], L=[400], R=[400], B=[1250])),
    'botright': (1108.5, 846.5, 357, 131, dict(T=[1250], L=[910], R=[910], B=[1250])),
    'home': (54.01, 121.24, 284.86, 49.82, dict(T=[200, 300], L=[146], R=[146], B=[200])),
    'tweet': (54.12, 740.13, 279.28, 59.59, dict(T=[220, 300], L=[770], R=[770], B=[220])),
}


def val(img, x, y, ch):
    x = int(np.floor(x)); y = int(np.floor(y))
    x = min(max(x, 0), img.shape[1] - 1); y = min(max(y, 0), img.shape[0] - 1)
    p = img[y, x]
    return {'L': p.mean(), 'R': p[0], 'G': p[1], 'B': p[2]}[ch]


def main():
    args = sys.argv[1:]
    shot = None; names = list(P); ch = 'L'
    i = 0
    while i < len(args):
        a = args[i]
        if a == '--panels': names = args[i + 1].split(','); i += 2; continue
        if a == '--ch': ch = args[i + 1]; i += 2; continue
        shot = load(a); i += 1
    us = list(range(-3, 15))
    print(f'channel {ch}; u (px inside edge): ' + ' '.join(f'{u:4d}' for u in us))
    for n in names:
        x, y, w, h, sides = P[n]
        for side, poss in sides.items():
            for pos in poss:
                rows = [('ref', REF)] + ([('mine', shot)] if shot is not None else []) + [('bg', BG)]
                for lab, img in rows:
                    vals = []
                    for u in us:
                        # pixel centre at depth u+0.5 from the edge (pixels [edge+u, edge+u+1))
                        if side == 'T': px, py = pos, y + u
                        elif side == 'B': px, py = pos, y + h - 1 - u
                        elif side == 'L': px, py = x + u, pos
                        else: px, py = x + w - 1 - u, pos
                        vals.append(val(img, px, py, ch))
                    print(f'{n:9s} {side}{pos:<5d} {lab:4s} ' + ' '.join(f'{v:4.0f}' for v in vals))
        print()


main()
