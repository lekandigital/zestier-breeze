#!/usr/bin/env python3
"""Fit CSS box-shadows (outer, clipped to outside the element) that darken or tint the glass around an element,
against the reference, starting from a WebGL render.

  python3 -I tools/fit_shade.py --rect 1131,178,312,131 --radius 21.5 --roi 1118,112,1456,345 \
      [--skip-rows 316:327] [--eval 1116,106,1458,830] [--shot shots/full.png] [--n 1|2] \
      [--grid0 "blurs;dxs;dys;spreads"] [--max-blur B]

Model: each shadow k paints colour C_k at alpha A_k * S_k(x), where S_k is the element's rounded rect moved by
(dx, dy), grown by spread, blurred with sigma = blur / 2 (the CSS definition) and cut away inside the element.
Composited over the render (later shadows underneath), ref - render ~= sum_k S_k * (A_k C_k - A_k render) is
linear in (A_k C_k, A_k) for fixed geometry: least squares per geometry, coordinate descent over the geometry
grids, then the exact composite is evaluated (colours clipped to 0..255, alphas to 0..1). --eval reports the
MAE over a second, larger region with the fitted shadows, to show what they do outside the fit region.
Prints the box-shadow list, first shadow on top.
"""
import argparse
import itertools

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--rect", required=True)
ap.add_argument("--radius", type=float, required=True)
ap.add_argument("--roi", required=True, help="x0,y0,x1,y1 (exclusive)")
ap.add_argument("--eval", default="", help="x0,y0,x1,y1: also report MAE here")
ap.add_argument("--skip-rows", default="", help="y0:y1[,y0:y1] rows left out of the fit and the eval")
ap.add_argument("--shot", default="shots/full.png")
ap.add_argument("--ref", default="reference/reference-full.png")
ap.add_argument("--n", type=int, default=2)
ap.add_argument("--grid0", default="16,24,32,44,60,80;-16,-12,-8,-4,0;0,4,8,12,16;-8,0,8")
ap.add_argument("--grid1", default="2,3,4,6,8;-3,-1.5,0,1.5;-1,0,1,2,3;-1,0,1,2")
a = ap.parse_args()

ref = np.asarray(Image.open(a.ref).convert("RGB")).astype(np.float64)
ren = np.asarray(Image.open(a.shot).convert("RGB")).astype(np.float64)
ex, ey, ew, eh = (float(v) for v in a.rect.split(","))
roi = [int(v) for v in a.roi.split(",")]
ev = [int(v) for v in a.eval.split(",")] if a.eval else roi
PAD = 130
cx0, cy0 = min(roi[0], ev[0]) - PAD, min(roi[1], ev[1]) - PAD
cx1, cy1 = max(roi[2], ev[2]) + PAD, max(roi[3], ev[3]) + PAD
yy, xx = np.mgrid[cy0:cy1, cx0:cx1] + 0.5


def rrect_cov(rx, ry, rw, rh, r):
    r = max(min(r, rw / 2, rh / 2), 0.0)
    c = np.array([rx + rw / 2, ry + rh / 2])
    qx = np.abs(xx - c[0]) - (rw / 2 - r)
    qy = np.abs(yy - c[1]) - (rh / 2 - r)
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return np.clip(0.5 - sd, 0, 1)


def gblur(m, s):
    if s <= 0.05:
        return m
    k = np.arange(-int(3 * s + 1), int(3 * s + 1) + 1)
    w = np.exp(-0.5 * (k / s) ** 2)
    w /= w.sum()
    m = np.apply_along_axis(lambda v: np.convolve(v, w, mode="same"), 0, m)
    return np.apply_along_axis(lambda v: np.convolve(v, w, mode="same"), 1, m)


def box_mask(b):
    m = np.zeros(xx.shape, bool)
    m[b[1] - cy0:b[3] - cy0, b[0] - cx0:b[2] - cx0] = True
    return m


inside = rrect_cov(ex, ey, ew, eh, a.radius)
skip = np.zeros(xx.shape, bool)
for span in filter(None, a.skip_rows.split(",")):
    s0, s1 = (int(v) for v in span.split(":"))
    skip[max(s0 - cy0, 0):max(s1 - cy0, 0), :] = True
keep = box_mask(roi) & ~skip & (inside < 0.01)
evm = box_mask(ev) & ~skip & (inside < 0.01)
# pad the images so the canvas may run past the page edge (those pixels are never fitted)
refp = np.pad(ref, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge")[cy0 + PAD:cy1 + PAD, cx0 + PAD:cx1 + PAD]
renp = np.pad(ren, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge")[cy0 + PAD:cy1 + PAD, cx0 + PAD:cx1 + PAD]
R, B = refp[keep], renp[keep]
_cache = {}


def shape_full(g):
    if g not in _cache:
        blur, dx, dy, spread = g
        m = rrect_cov(ex + dx - spread, ey + dy - spread, ew + 2 * spread, eh + 2 * spread, a.radius + spread)
        _cache[g] = gblur(m, blur / 2) * (1 - inside)
    return _cache[g]


def solve(geoms):
    """least squares for (A_k C_k [3], A_k) given the geometries"""
    n = len(geoms)
    S = [shape_full(g)[keep] for g in geoms]
    rows = []
    for c in range(3):
        blocks = []
        for k in range(n):
            pk = np.zeros((len(R), 3))
            pk[:, c] = S[k]
            blocks.append(pk)
        ak = np.stack([-S[k] * B[:, c] for k in range(n)], 1)
        rows.append(np.concatenate(blocks + [ak], 1))
    M = np.concatenate(rows, 0)
    y = np.concatenate([R[:, c] - B[:, c] for c in range(3)])
    sol, *_ = np.linalg.lstsq(M, y, rcond=None)
    return sol[:3 * n].reshape(n, 3), sol[3 * n:]


def composite(geoms, P, A, mask, base):
    out = base.copy()
    for k in reversed(range(len(geoms))):  # the first shadow paints on top
        al = np.clip(A[k], 0, 1) * shape_full(geoms[k])[mask]
        col = np.clip(P[k] / max(A[k], 1e-6), 0, 255)
        out = out * (1 - al[:, None]) + col[None, :] * al[:, None]
    return out


def err(geoms):
    P, A = solve(geoms)
    if np.any(A <= 0):
        return 1e9, P, A
    return np.abs(composite(geoms, P, A, keep, B) - R).mean(), P, A


def grid(spec):
    return list(itertools.product(*[[float(v) for v in part.split(",")] for part in spec.split(";")]))


GRIDS = [grid(a.grid0), grid(a.grid1)]
print(f"fit pixels {len(R)}; MAE without shadows {np.abs(B - R).mean():.3f}")
geoms = [min(GRIDS[0], key=lambda g: err([g])[0])]
print(f"wide alone: blur {geoms[0][0]} dx {geoms[0][1]} dy {geoms[0][2]} spread {geoms[0][3]} -> {err(geoms)[0]:.3f}")
if a.n > 1:
    geoms.append(GRIDS[1][len(GRIDS[1]) // 2])
    for rnd in range(2):
        for k in range(2):
            geoms[k] = min(GRIDS[k], key=lambda g: err(geoms[:k] + [g] + geoms[k + 1:])[0])
            g = geoms[k]
            print(f"round {rnd} shadow {k}: blur {g[0]} dx {g[1]} dy {g[2]} spread {g[3]} -> {err(geoms)[0]:.3f}")
e, P, A = err(geoms)
for k, g in enumerate(geoms):
    lim = [v for v in GRIDS[k][0]] if False else None
    edges = [i for i, (v, vals) in enumerate(zip(g, zip(*GRIDS[k]))) if v in (min(vals), max(vals))]
    if edges:
        print(f"  note: shadow {k} sits on the grid edge in {[('blur', 'dx', 'dy', 'spread')[i] for i in edges]}")
print(f"final MAE {e:.3f} over the fit region")
Re, Be = refp[evm], renp[evm]
print(f"eval region {ev}: MAE {np.abs(Be - Re).mean():.3f} -> {np.abs(composite(geoms, P, A, evm, Be) - Re).mean():.3f}")
css = []
for k, g in enumerate(geoms):
    col = np.clip(P[k] / A[k], 0, 255)
    css.append(f"{g[1]:g}px {g[2]:g}px {g[0]:g}px {g[3]:g}px rgba({col[0]:.0f}, {col[1]:.0f}, {col[2]:.0f}, {A[k]:.3f})")
    print(f"  shadow {k}: colour {col.round(1)} alpha {A[k]:.3f} (unclipped {(P[k] / A[k]).round(1)})")
print("box-shadow: " + ", ".join(css) + ";")
