#!/usr/bin/env python3
"""Fit each panel's frost against the clean wallpaper.

Model per horizontal band of a panel's interior:  ref = g * blur_sigma(wallpaper) + k,  k = (1-g) * fill
g is shared by the three channels; sigma is shared by the whole panel (grid search).
Prints sigma, then per band: y range, g, fill (RGB) and the RMSE. Measurement only: the page gets a
handful of these numbers, never pixels.

  fit.py [panel ...]       (default: all panels)
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import json
import numpy as np
from imgmath import load, gblur

ROOT = __file__.rsplit('/', 2)[0]
R = load(f'{ROOT}/targets/reference.png')
W = load(f'{ROOT}/background.png')

# interior boxes (x0, y0, x1, y1) and boxes to leave out (icons, pills, droplets, dividers)
PANELS = {
    'leftnav': ((120, 42, 348, 822), [(295, 240, 330, 275), (262, 620, 300, 660), (312, 592, 335, 615),
                                     (40, 112, 348, 182), (40, 730, 348, 810), (270, 680, 330, 730)]),
    'account': ((128, 898, 296, 976), []),
    'shelltop': ((400, 33, 1030, 90), [(860, 25, 1010, 95)]),
    'compose': ((410, 108, 1080, 186), []),
    'feed': ((500, 282, 1030, 990), [(480, 360, 1070, 398), (480, 530, 1070, 568), (480, 744, 1070, 782),
                                    (400, 402, 1090, 414), (400, 571, 1090, 583), (400, 784, 1090, 796)]),
    'rightcol': ((1122, 318, 1400, 820), [(1110, 318, 1460, 328), (1110, 417, 1460, 427), (1110, 525, 1460, 535),
                                          (1110, 631, 1460, 641), (1110, 760, 1460, 770)]),
    'rightcol_top': ((1122, 114, 1420, 170), []),
    'bottomright': ((1122, 860, 1452, 965), []),
    'trend': ((1258, 192, 1430, 296), [(1380, 180, 1445, 240)]),
    'thumb': ((1152, 202, 1236, 288), []),
    'pill': ((1104, 50, 1380, 77), []),
}
SIGMAS = [0, 1, 2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40]
_blur_cache = {}


def blurred(s):
    if s not in _blur_cache:
        _blur_cache[s] = gblur(W, s) if s else W
    return _blur_cache[s]


def band_fit(ref, bg):
    # ref, bg: N x 3. Unknowns: g, kR, kG, kB.  ref_c = g*bg_c + k_c
    n = len(ref)
    A = np.zeros((3 * n, 4))
    y = np.zeros(3 * n)
    for c in range(3):
        A[c * n:(c + 1) * n, 0] = bg[:, c]
        A[c * n:(c + 1) * n, 1 + c] = 1
        y[c * n:(c + 1) * n] = ref[:, c]
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ coef
    rmse = float(np.sqrt(((pred - y) ** 2).mean()))
    g = float(coef[0])
    k = coef[1:]
    fill = k / max(1e-6, 1 - g)
    return g, fill, rmse


def fit_panel(name, nb=None):
    """One g per panel (pooled within-band regression), one tint k per band and channel."""
    (x0, y0, x1, y1), excl = PANELS[name]
    mask = np.zeros(R.shape[:2], bool)
    mask[y0:y1, x0:x1] = True
    for ex0, ey0, ex1, ey1 in excl:
        mask[ey0:ey1, ex0:ex1] = False
    h = y1 - y0
    nb = nb or max(1, min(10, h // 40))
    edges = np.linspace(y0, y1, nb + 1).astype(int)
    best = None
    for s in SIGMAS:
        B = blurred(s)
        num = den = 0.0
        parts = []
        for i in range(nb):
            m = np.zeros_like(mask)
            m[edges[i]:edges[i + 1]] = mask[edges[i]:edges[i + 1]]
            if m.sum() < 50:
                continue
            r, b = R[m], B[m]
            rc, bc = r - r.mean(0), b - b.mean(0)
            num += (rc * bc).sum(); den += (bc * bc).sum()
            parts.append((int(edges[i]), int(edges[i + 1]), r, b))
        g = num / den if den > 0 else 0.0
        g = min(max(g, 0.0), 1.0)
        tot = 0.0; rows = []
        for a, bb, r, b in parts:
            k = r.mean(0) - g * b.mean(0)
            res = r - (g * b + k)
            rmse = float(np.sqrt((res ** 2).mean()))
            tot += (res ** 2).sum()
            fill = k / max(1e-6, 1 - g)
            rows.append((a, bb, g, fill, rmse, r.mean(0), b.mean(0)))
        if best is None or tot < best[0]:
            best = (tot, s, g, rows)
    _, s, g, rows = best
    n = sum(1 for _ in rows)
    print(f'== {name}: sigma {s}  g {g:.2f}')
    for a, b, g_, fill, rmse, rm, bm in rows:
        print(f'   y {a:4d}-{b:4d}  fill {fill.round(0)}  rmse {rmse:5.1f}   ref {rm.round(0)}  bg {bm.round(0)}')
    return {'sigma': s, 'g': round(g, 3), 'bands': [{'y0': a, 'y1': b, 'fill': [round(float(v), 1) for v in fill],
            'rmse': round(rmse, 2), 'ref': [round(float(v), 1) for v in rm], 'bg': [round(float(v), 1) for v in bm]}
            for a, b, g_, fill, rmse, rm, bm in rows]}


if __name__ == '__main__':
    names = sys.argv[1:] or list(PANELS)
    out = {n: fit_panel(n) for n in names}
    if not sys.argv[1:]:
        json.dump(out, open(f'{ROOT}/analysis/fits.json', 'w'), indent=1)
