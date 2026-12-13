"""Measure a panel's corner radii against the reference, with its straight sides held where they are.
  python3 -I tools/cornerfit.py shot.png x,y,w,h,r [--name n]
For each corner, rays from the page's own corner centre at 2..88 degrees (step 4) find the outer edge as the steepest
outward fall of luminance (sub-pixel, parabola through the gradient minimum) within r-5 .. r+3, in the reference and
in the shot. The shot is drawn with radius r, so (ref edge - shot edge) cancels the bias of the edge criterion; the
radius r' whose arc moves the edge by that much on each ray is found by a 1-D search (median over rays, robust).
Prints per corner: r' and the ray-by-ray offsets."""
import sys
import numpy as np
from PIL import Image

shot = sys.argv[1]; x, y, w, h, r = map(float, sys.argv[2].split(','))
REF = np.asarray(Image.open('targets/reference.png').convert('L'), dtype=float)
SH = np.asarray(Image.open(shot).convert('L'), dtype=float)

def samp(A, px, py):
    x0, y0 = np.floor(px - .5).astype(int), np.floor(py - .5).astype(int); fx, fy = px - .5 - x0, py - .5 - y0
    return A[y0, x0] * (1 - fx) * (1 - fy) + A[y0, x0 + 1] * fx * (1 - fy) + A[y0 + 1, x0] * (1 - fx) * fy + A[y0 + 1, x0 + 1] * fx * fy

def edge(A, cx, cy, dx, dy):
    ds = np.arange(r - 5, r + 3.01, .25)
    v = samp(A, cx + dx * ds, cy + dy * ds)
    g = np.gradient(v, ds)
    i = int(np.argmin(g[1:-1])) + 1
    a_, b_, c_ = g[i - 1], g[i], g[i + 1]; den = a_ - 2 * b_ + c_
    off = .5 * (a_ - c_) / den if abs(den) > 1e-9 else 0
    return ds[i] + off * .25, -g[i]

def arc_dist(rp, th):
    # distance from the page's corner centre C along direction th (0 = along the horizontal side, 90 = vertical) to an
    # arc of radius rp whose centre sits at C + (rp - r)(1, 1) in the corner's inward frame
    o = rp - r
    ux, uy = np.cos(th), np.sin(th)
    # solve |d u - (-o, -o)| = rp, i.e. |d u + (o, o)| = rp, take the positive root
    bq = 2 * o * (ux + uy); cq = 2 * o * o - rp * rp
    disc = bq * bq - 4 * cq
    return np.where(disc >= 0, (-bq + np.sqrt(np.maximum(disc, 0))) / 2, np.nan)

for name, sx, sy in (('TL', -1, -1), ('TR', 1, -1), ('BL', -1, 1), ('BR', 1, 1)):
    cx = x + r if sx < 0 else x + w - r
    cy = y + r if sy < 0 else y + h - r
    offs, ths = [], []
    for deg in range(2, 90, 4):
        th = np.radians(deg)
        dx, dy = sx * np.cos(th), sy * np.sin(th)
        er, sr = edge(REF, cx, cy, dx, dy); es, ss = edge(SH, cx, cy, dx, dy)
        if sr < 8 or ss < 8: continue    # no clear edge (occluded or flat)
        offs.append(er - es); ths.append(th)
    offs, ths = np.array(offs), np.array(ths)
    if len(offs) < 5: print(name, 'too few rays'); continue
    best = None
    for rp in np.arange(max(r - 12, 2), r + 16, .1):
        pred = arc_dist(rp, ths) - r
        if np.isnan(pred).any(): continue
        e = np.median(np.abs(offs - pred))
        if best is None or e < best[1]: best = (rp, e)
    side = np.median(np.r_[offs[ths < np.radians(10)], offs[ths > np.radians(80)]]) if ((ths < np.radians(10)) | (ths > np.radians(80))).any() else np.nan
    print(f"{name}: r' {best[0]:.1f} (page {r:g}; median |resid| {best[1]:.2f} px; rays {len(offs)}; side offset {side:+.2f})  offsets by angle: " +
          ' '.join(f'{np.degrees(t):.0f}:{o:+.1f}' for t, o in zip(ths, offs)))
