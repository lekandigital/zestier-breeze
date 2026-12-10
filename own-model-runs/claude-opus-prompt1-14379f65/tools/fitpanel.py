#!/usr/bin/env python3
"""Fit my shader's frost model to the reference, per panel.

Model (same as the page): t = (y - top) / height;  g(t), fill(t) piecewise linear through stops at t = 0, .5, 1;
  out = g(t) * blur_sigma(wallpaper) + (1 - g(t)) * fill(t)
For each sigma in a list and each g-stop triple on a grid, the fill stops are solved exactly (least squares, per channel).
Rows are aggregated first, so the grid search is cheap. Measurement only: prints a few numbers per panel.

  fitpanel.py name x y w h [--excl x0,y0,x1,y1 ...] [--sigmas 4,8,16] [--inset 12] [--gmax 0.95] [--back img]
  --back: backdrop image instead of the wallpaper (e.g. a ?layers=0 shot, for nested panels)
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import itertools
import numpy as np
from imgmath import load, gblur

ROOT = __file__.rsplit('/', 2)[0]
a = sys.argv[1:]
name = a[0]; X, Y, Wd, Ht = map(float, a[1:5])
back = None; gfix = None; excl = []; sigmas = [0, 2, 4, 8, 12, 16, 24, 32]; inset = 12; gmax = 0.95; stops = [0, 0.25, 0.5, 0.75, 1.0]; gmin = 0.0
i = 5
while i < len(a):
    if a[i] == '--excl':
        i += 1
        while i < len(a) and not a[i].startswith('--'):
            excl.append(tuple(map(int, a[i].split(',')))); i += 1
        continue
    if a[i] == '--sigmas': sigmas = [float(v) for v in a[i + 1].split(',')]; i += 2; continue
    if a[i] == '--inset': inset = int(a[i + 1]); i += 2; continue
    if a[i] == '--gmax': gmax = float(a[i + 1]); i += 2; continue
    if a[i] == '--gmin': gmin = float(a[i + 1]); i += 2; continue
    if a[i] == '--g': gfix = [float(v) for v in a[i + 1].split(',')]; i += 2; continue
    if a[i] == '--stops': stops = [float(v) for v in a[i + 1].split(',')]; i += 2; continue
    if a[i] == '--back': back = a[i + 1]; i += 2; continue
    raise SystemExit('bad arg ' + a[i])

R = load(f'{ROOT}/targets/reference.png'); WP = load(back or f'{ROOT}/background.png')
x0, y0, x1, y1 = int(X + inset), int(Y + inset), int(X + Wd - inset), int(Y + Ht - inset)
mask = np.zeros(R.shape[:2], bool); mask[y0:y1, x0:x1] = True
for ex0, ey0, ex1, ey1 in excl: mask[ey0:ey1, ex0:ex1] = False
rows = [y for y in range(y0, y1) if mask[y].any()]
t = np.array([(y + 0.5 - Y) / Ht for y in rows])
K = len(stops)
Wt = np.zeros((len(t), K))
for j in range(K - 1):
    a0, a1 = stops[j], stops[j + 1]
    m = (t >= a0) & (t <= a1) if j == K - 2 else (t >= a0) & (t < a1)
    u = (t[m] - a0) / (a1 - a0)
    Wt[m, j] += 1 - u; Wt[m, j + 1] += u
Wt[t < stops[0], 0] = 1; Wt[t > stops[-1], -1] = 1
G = np.round(np.arange(gmin, gmax + 1e-9, 0.05), 3)


def evaluate(gs, n, SB, SR, SBB, SRB, SRR):
    g = Wt @ np.array(gs); h = 1 - g
    A = (Wt * (h * h * n)[:, None]).T @ Wt
    tot = 0.0; F = []
    for c in range(3):
        rhs = Wt.T @ (h * (SR[:, c] - g * SB[:, c]))
        f = np.clip(np.linalg.solve(A + 1e-3 * np.eye(K), rhs), 0, 255)
        F.append(f)
        fw = Wt @ f
        e2 = (SRR[:, c] - 2 * g * SRB[:, c] + g * g * SBB[:, c]) - 2 * h * fw * (SR[:, c] - g * SB[:, c]) + h * h * n * fw * fw
        tot += e2.sum()
    return tot, np.array(F).T


best = None
for s in sigmas:
    B = gblur(WP, s) if s else WP
    n = np.array([mask[y].sum() for y in rows], float)
    SB = np.array([B[y][mask[y]].sum(0) for y in rows])
    SR = np.array([R[y][mask[y]].sum(0) for y in rows])
    SBB = np.array([(B[y][mask[y]] ** 2).sum(0) for y in rows])
    SRB = np.array([(R[y][mask[y]] * B[y][mask[y]]).sum(0) for y in rows])
    SRR = np.array([(R[y][mask[y]] ** 2).sum(0) for y in rows])
    gs = list(gfix) if gfix else [float(np.clip(0.5, gmin, gmax))] * K
    cur = evaluate(gs, n, SB, SR, SBB, SRB, SRR)[0]
    for sweep in range(0 if gfix else 4):
        for j in range(K):
            for gv in G:
                trial = list(gs); trial[j] = float(gv)
                v = evaluate(trial, n, SB, SR, SBB, SRB, SRR)[0]
                if v < cur: cur, gs = v, trial
    tot, F = evaluate(gs, n, SB, SR, SBB, SRB, SRR)
    print(f'   sigma {s:g}: rmse {np.sqrt(tot / (mask.sum() * 3)):.2f}')
    if best is None or tot < best[0]:
        best = (tot, s, gs, F)
tot, s, gs, F = best
rmse = np.sqrt(tot / (mask.sum() * 3))
print(f'{name}: sigma {s:g} stops {stops}  rmse {rmse:.1f}')
print('  g    = ' + str([round(v, 2) for v in gs]))
print('  fill = ' + str([[int(round(c)) for c in f] for f in F]))
