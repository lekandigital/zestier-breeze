#!/usr/bin/env python3
"""Fit the bevel band (between the outer rim line and the inner rim line) of a panel.

  fitband.py name x y w h r iT iR iB iL [--sigma S] [--uo 1.4]

Model: band(t) = g(t) * blur_S(wallpaper) + (1 - g(t)) * F(t), with g and F linear in
t = (y - top) / h. Grid search over g0, g1; least squares for F0, F1 per channel.
Prints g0, g1, F0, F1 and the RMS residual (also for the constant model).
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from imgmath import load, gblur

ROOT = __file__.rsplit('/', 2)[0]
REF = load(f'{ROOT}/targets/reference.png')
BG = load(f'{ROOT}/background.png')


def sdbox(px, py, cx, cy, bx, by, r):
    qx = np.abs(px - cx) - bx + r; qy = np.abs(py - cy) - by + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def main():
    a = sys.argv[1:]
    name = a[0]; x, y, w, h, r, iT, iR, iB, iL = (float(v) for v in a[1:10])
    sigma = 8.0; uo = 1.4
    i = 10
    while i < len(a):
        if a[i] == '--sigma': sigma = float(a[i + 1]); i += 2; continue
        if a[i] == '--uo': uo = float(a[i + 1]); i += 2; continue
        i += 1
    Hh, Ww = REF.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww] + 0.5
    d = sdbox(xx, yy, x + w / 2, y + h / 2, w / 2, h / 2, r)
    ix, iy, iw, ih = x + iL, y + iT, w - iL - iR, h - iT - iB
    ri = max(r - (iT + iR + iB + iL) / 4, 1.0)
    di = sdbox(xx, yy, ix + iw / 2, iy + ih / 2, iw / 2, ih / 2, ri)
    m = (-d > uo + 1.2) & (di > 1.2)
    ys, xs = np.nonzero(m)
    t = np.clip((ys + 0.5 - y) / h, 0, 1)
    bgb = gblur(BG, sigma) if sigma > 0 else BG
    Bv = bgb[ys, xs]; Rv = REF[ys, xs]
    n = len(ys)
    best = None
    grid = np.round(np.arange(0, 1.0001, 0.05), 2)
    for g0 in grid:
        for g1 in grid:
            g = (g0 + (g1 - g0) * t)[:, None]
            # Rv - g*Bv = (1-g) * (F0 + (F1-F0) t) -> linear in F0, F1
            Y = Rv - g * Bv
            A = np.stack([(1 - g[:, 0]) * (1 - t), (1 - g[:, 0]) * t], 1)
            F, *_ = np.linalg.lstsq(A, Y, rcond=None)
            F = np.clip(F, 0, 255)
            pred = g * Bv + A @ F
            e = float(np.sqrt(((pred - Rv) ** 2).mean()))
            if best is None or e < best[0]:
                best = (e, g0, g1, F)
    e, g0, g1, F = best
    # constant model
    bestc = None
    for g0c in grid:
        Y = Rv - g0c * Bv
        F0 = np.clip(Y.mean(0) / max(1 - g0c, 1e-3), 0, 255)
        pred = g0c * Bv + (1 - g0c) * F0
        ec = float(np.sqrt(((pred - Rv) ** 2).mean()))
        if bestc is None or ec < bestc[0]:
            bestc = (ec, g0c, F0)
    print(f'{name}: band pixels {n}, sigma {sigma}')
    print(f'  linear: g {g0:.2f}->{g1:.2f}  F0 {np.rint(F[0]).astype(int).tolist()}  F1 {np.rint(F[1]).astype(int).tolist()}  rms {e:.1f}')
    print(f'  const : g {bestc[1]:.2f}  F {np.rint(bestc[2]).astype(int).tolist()}  rms {bestc[0]:.1f}')
    print(f'  ref band mean {np.rint(Rv.mean(0)).astype(int).tolist()}  bg mean {np.rint(Bv.mean(0)).astype(int).tolist()}')


main()
