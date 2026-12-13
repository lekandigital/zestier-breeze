#!/usr/bin/env python3
"""Locate each panel's outer and inner bright rim lines in an image (sub-pixel).

  edges.py [img] [--uo 1.4]

For every side of every panel it scans perpendicular profiles at many positions,
takes the brightest pixel in a window around the expected edge (outer line) and the
brightest pixel 3..13 px further in (inner line), refines both with a parabola, and
prints the medians in stage px plus the edge implied by an outer line at depth uo.
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load

ROOT = __file__.rsplit('/', 2)[0]

P = {  # x, y, w, h, sides: (range along the side to sample)
    'shell': (382.5, 24, 1103, 977.5, dict(T=(420, 1030), L=(40, 980), R=(120, 980), B=(1120, 1460))),
    'leftnav': (26.5, 26.5, 337, 807.5, dict(T=(70, 330), L=(70, 800), R=(70, 800), B=(70, 330))),
    'account': (30.5, 885.5, 331.5, 103, dict(T=(70, 330), L=(915, 960), R=(915, 960), B=(70, 330))),
    'compose': (396.5, 95.5, 697, 163.5, dict(T=(440, 1050), L=(125, 230), R=(125, 230), B=(440, 1050))),
    'feed': (396.5, 270.5, 697, 728, dict(T=(440, 1050), L=(300, 960), R=(300, 960), B=(440, 1050))),
    'rightcol': (1108, 101.5, 358.5, 731, dict(T=(1150, 1420), L=(140, 800), R=(140, 800), B=(1150, 1420))),
    'botright': (1108.5, 846.5, 357, 131, dict(T=(1150, 1420), L=(880, 945), R=(880, 945), B=(1150, 1420))),
    'pill': (1045.5, 41.5, 349, 42, dict(T=(1110, 1370), L=(58, 68), R=(58, 68), B=(1110, 1370))),
    'gear': (1412, 40, 45, 45, dict(T=(1430, 1440), L=(58, 68), R=(58, 68), B=(1430, 1440))),
    'home': (54.5, 121.5, 283, 48.5, dict(T=(110, 320), L=(140, 152), R=(140, 152), B=(110, 320))),
    'tweet': (54.5, 740.5, 274.5, 58.5, dict(T=(110, 300), L=(764, 776), R=(764, 776), B=(110, 300))),
    'audience': (834.5, 192.5, 135, 43, dict(T=(860, 940), L=(209, 219), R=(209, 219), B=(860, 940))),
    'post': (983.5, 192.5, 88, 43, dict(T=(1000, 1055), L=(209, 219), R=(209, 219), B=(1000, 1055))),
    'trend': (1130.5, 176.5, 313, 132.5, dict(T=(1260, 1420), L=(200, 290), R=(200, 290), B=(1260, 1420))),
    'thumb': (1140.5, 189.5, 106, 108, dict(T=(1160, 1225), L=(210, 280), R=(210, 280), B=(1160, 1225))),
    'chev': (1400.5, 768, 40, 40, dict(T=(1416, 1426), L=(783, 793), R=(783, 793), B=(1416, 1426))),
}
import re as _re
_only = [a for a in sys.argv[1:] if a.startswith('--only=')]
if _only:
    keep = _only[0].split('=', 1)[1].split(',')
    P = {k: v for k, v in P.items() if k in keep}
    sys.argv = [a for a in sys.argv if not a.startswith('--only=')]


def lum(img):
    return img.mean(-1)


def peak(prof, lo, hi):
    """index (float) of the max of prof[lo:hi] refined by a parabola"""
    seg = prof[lo:hi]
    i = int(np.argmax(seg))
    j = lo + i
    if 0 < j < len(prof) - 1:
        a, b, c = prof[j - 1], prof[j], prof[j + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den != 0 else 0.0
        off = float(np.clip(off, -0.5, 0.5))
    else:
        off = 0.0
    return j + off, prof[j]


def main():
    args = sys.argv[1:]
    path = f'{ROOT}/targets/reference.png'; uo = 1.4
    i = 0
    while i < len(args):
        if args[i] == '--uo': uo = float(args[i + 1]); i += 2; continue
        path = args[i]; i += 1
    L = lum(load(path))
    H, W = L.shape
    print(f'{path}: outer line depth uo={uo}')
    for name, (x, y, w, h, sides) in P.items():
        out = []
        for side, (a, b) in sides.items():
            outs, ins, aO, aI, bands = [], [], [], [], []
            for pos in range(int(a), int(b), 3):
                if side in 'TB':
                    prof = L[:, pos]
                    e = y if side == 'T' else y + h
                else:
                    prof = L[pos, :]
                    e = x if side == 'L' else x + w
                ei = int(round(e))
                if side in 'TL':
                    j, v = peak(prof, ei - 3, ei + 4)          # outer line near the edge
                    k, vk = peak(prof, int(j) + 3, int(j) + 14)   # inner line further in
                    outs.append(j + 0.5); ins.append(k + 0.5)     # pixel centre coordinates
                    jj, kk = int(round(j)), int(round(k))
                    band = prof[jj + 2:kk - 1] if kk - 1 > jj + 2 else prof[jj + 2:jj + 3]
                    inte = prof[kk + 2:kk + 5]
                else:
                    j, v = peak(prof, ei - 4, ei + 3)
                    k, vk = peak(prof, int(j) - 13, int(j) - 2)
                    outs.append(j + 0.5); ins.append(k + 0.5)
                    jj, kk = int(round(j)), int(round(k))
                    band = prof[kk + 2:jj - 1] if jj - 1 > kk + 2 else prof[jj - 2:jj - 1]
                    inte = prof[kk - 4:kk - 1]
                b = float(np.median(band)); it = float(np.mean(inte))
                bands.append((b, it))
                aO.append((v - b) / max(255 - b, 1)); base_i = 0.5 * (b + it); aI.append((vk - base_i) / max(255 - base_i, 1))
            o = float(np.median(outs)); n = float(np.median(ins))
            if side in 'TL':
                edge = o - uo; inset = n - edge
            else:
                edge = o + uo; inset = edge - n
            cur = {'T': y, 'L': x, 'B': y + h, 'R': x + w}[side]
            bb = np.median(np.array(bands), 0)
            out.append(f'{side}: outer {o:7.2f} (iqr {np.subtract(*np.percentile(outs, [75, 25])):.1f}) edge {edge:7.2f} (now {cur:7.2f}) inset {inset:4.1f} | aO {np.median(aO):.2f} aI {np.median(aI):.2f} band {bb[0]:.0f} int {bb[1]:.0f}')
        print(name)
        for s in out:
            print('   ', s)


main()
