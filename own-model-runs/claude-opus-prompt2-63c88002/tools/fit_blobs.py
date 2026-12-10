#!/usr/bin/env python3
"""Signed colour blobs for a material's body: where the plane fit (bias + biasU u + biasV v) leaves a smooth,
non-planar residual over the visible part of a panel, add up to K anisotropic Gaussian blobs of signed RGB.

  python3 -I tools/fit_blobs.py [--glass frame] [--k 4] [--shot shots/full.png] [--save fit-blobs-frame.json]

The visible part of the element: inside its rounded rect, away from its own rim (--rim px), outside every later
glass element and every content box (dilated by --pad px), outside the HTML overlays listed in --skip (x0,y0,x1,y1;...).
Greedy: each step picks, from a grid of centres and sigmas, the blob that best explains the current residual (matching
pursuit on the three channels), then all amplitudes are re-solved by least squares. Prints the blobs in page px and
the MAE over the visible part after each step. The renderer adds them to the body after the band mix, before the rims.
"""
import argparse
import json

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--glass", default="frame")
ap.add_argument("--k", type=int, default=4)
ap.add_argument("--shot", default="shots/full.png")
ap.add_argument("--ref", default="reference/reference-full.png")
ap.add_argument("--rim", type=float, default=7)
ap.add_argument("--pad", type=int, default=5)
ap.add_argument("--skip", default="414,26,1260,34")
ap.add_argument("--save", default="")
ap.add_argument("--weight-box", default="", help="x0,y0,x1,y1,w: pixels in this box count w times (e.g. the pill crop)")
a = ap.parse_args()

ROOT_BOX = json.load(open("tools/boxes.json"))
ref = np.asarray(Image.open(a.ref).convert("RGB")).astype(np.float64)
ren = np.asarray(Image.open(a.shot).convert("RGB")).astype(np.float64)
H, W = ref.shape[:2]
yy, xx = np.mgrid[0:H, 0:W] + 0.5

glass = ROOT_BOX["glass"]
me = next(g for g in glass if g["glass"] == a.glass)
mi = glass.index(me)
x, y, w, h = me["rect"]
r = float(me["radius"].rstrip("px") or 0)


def sd_rrect(x, y, w, h, r):
    qx = np.abs(xx - (x + w / 2)) - (w / 2 - r)
    qy = np.abs(yy - (y + h / 2)) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


mask = sd_rrect(x, y, w, h, r) < -a.rim
for g in glass[mi + 1:]:
    gx, gy, gw, gh = g["rect"]
    mask &= ~((xx > gx - a.pad) & (xx < gx + gw + a.pad) & (yy > gy - a.pad) & (yy < gy + gh + a.pad))
for c in ROOT_BOX["content"]:
    gx, gy, gw, gh = c["rect"]
    if gw * gh == 0:
        continue
    mask &= ~((xx > gx - 3) & (xx < gx + gw + 3) & (yy > gy - 3) & (yy < gy + gh + 3))
for s in filter(None, a.skip.split(";")):
    x0, y0, x1, y1 = (float(v) for v in s.split(","))
    mask &= ~((xx > x0) & (xx < x1) & (yy > y0) & (yy < y1))

R = ref[mask] - ren[mask]          # residual to explain, N x 3
X, Y = xx[mask], yy[mask]
Wt = np.ones(len(X))
if a.weight_box:
    bx0, by0, bx1, by1, bw = (float(v) for v in a.weight_box.split(","))
    Wt[(X > bx0) & (X < bx1) & (Y > by0) & (Y < by1)] = bw
sw = np.sqrt(Wt)[:, None]
print(f"{a.glass}: {mask.sum()} visible px; MAE {np.abs(R).mean():.3f}; mean residual {R.mean(0).round(1)}")

# centres only on visible pixels (a blob acts where it is seen, not through the tail of one hidden under a panel)
cands = []
for cy in np.arange(y + 4, y + h, 12):
    for cx in np.arange(x + 4, x + w, 25):
        if not mask[int(cy), int(cx)]:
            continue
        for sx in (20, 40, 80, 160):
            for sy in (10, 20, 40, 80):
                cands.append((float(cx), float(cy), sx, sy))
print(f"{len(cands)} candidate blobs")


def basis(b):
    cx, cy, sx, sy = b
    return np.exp(-0.5 * (((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2))


chosen, amps = [], np.zeros((0, 3))
res = R.copy()
for step in range(a.k):
    best, best_gain = None, 0
    for b in cands:
        g = basis(b)
        gg = (g * g).sum()
        if gg < 50:
            continue
        gain = (((g * Wt) @ res) ** 2).sum() / max((g * g * Wt).sum(), 1e-9)
        if gain > best_gain:
            best, best_gain = b, gain
    chosen.append(best)
    G = np.stack([basis(b) for b in chosen], 1)
    amps, *_ = np.linalg.lstsq(G * sw, R * sw, rcond=None)
    res = R - G @ amps
    wb = Wt > 1
    extra = f"; weighted box {np.abs(res[wb]).mean():.3f} (was {np.abs(R[wb]).mean():.3f})" if wb.any() else ""
    print(f"step {step + 1}: blob centre ({best[0]:.0f}, {best[1]:.0f}) sigma ({best[2]}, {best[3]}) -> MAE {np.abs(res).mean():.3f}{extra}")
ecx, ecy, ehx, ehy = x + w / 2, y + h / 2, w / 2, h / 2
out = []
for b, A in zip(chosen, amps):
    u, v = (b[0] - ecx) / ehx, (b[1] - ecy) / ehy
    out.append([round(u, 4), round(v, 4), b[2], b[3], *[round(float(t), 1) for t in A]])
    print(f"  blob ({b[0]:.0f}, {b[1]:.0f}) sigma ({b[2]}, {b[3]}) rgb {A.round(1)}  -> element coords {out[-1]}")
if a.save:
    json.dump({"glass": a.glass, "blobs": out}, open(a.save, "w"), indent=1)
    print("saved", a.save)
