#!/usr/bin/env python3
"""Fit a stroked icon's geometry (ring + handle, or other primitives) against the reference.

  python3 -I tools/fit_icon.py search      # the magnifier in the search pill

The icon is rasterised analytically with 8x8 supersampling: white strokes over a smooth
background (a 2-D quadratic fitted to the reference around the icon), with an optional dark
halo band either side of the stroke. Coordinate descent on the geometry; prints the result
in page px and in the SVG's own coordinates. Only numbers come out.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fit import descend  # noqa: E402

REF = np.asarray(Image.open(ROOT / "reference/reference-full.png").convert("RGB")).astype(np.float64)
SS = 8


def seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
    return np.hypot(px - ax - t * vx, py - ay - t * vy)


def raster(P, box):
    x0, y0, x1, y1 = box
    ys, xs = np.mgrid[y0 * SS:y1 * SS, x0 * SS:x1 * SS]
    px, py = (xs + 0.5) / SS, (ys + 0.5) / SS
    d_ring = np.abs(np.hypot(px - P["cx"], py - P["cy"]) - P["r"])
    d_h = seg_dist(px, py, P["hx0"], P["hy0"], P["hx1"], P["hy1"])
    stroke = (d_ring <= P["w"] / 2) | (d_h <= P["hw"] / 2)
    dmin = np.minimum(d_ring - P["w"] / 2, d_h - P["hw"] / 2)
    halo = (~stroke) & (dmin <= P["halo_w"])
    inner = np.hypot(px - P["cx"], py - P["cy"]) < P["r"] - P["w"] / 2
    def down(a):
        a = a.astype(np.float64)
        return a.reshape(y1 - y0, SS, x1 - x0, SS).mean((1, 3))
    return down(stroke), down(halo), down(inner & ~stroke & ~halo)


def background(box, P0):
    """Smooth background under the icon: quadratic fit to reference pixels away from the icon."""
    x0, y0, x1, y1 = box
    st, ha, _ = raster(dict(P0, w=P0["w"] + 3, hw=P0["hw"] + 3, halo_w=1.5), box)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    m = (st + ha) < 0.01
    X = np.stack([np.ones(m.sum()), xs[m], ys[m], xs[m] ** 2, ys[m] ** 2, xs[m] * ys[m]], 1).astype(float)
    X[:, 1:] -= 0
    out = np.zeros((y1 - y0, x1 - x0, 3))
    Xa = np.stack([np.ones(xs.size), xs.ravel(), ys.ravel(), xs.ravel() ** 2, ys.ravel() ** 2, (xs * ys).ravel()], 1).astype(float)
    for c in range(3):
        co, *_ = np.linalg.lstsq(X, REF[y0:y1, x0:x1, c][m], rcond=None)
        out[..., c] = (Xa @ co).reshape(y1 - y0, x1 - x0)
    return out


def gauss_shift(a, sigma, dx, dy):
    """Gaussian blur (sigma, px) + shift (dx, dy, px) of a 2-D array, zero outside, on a 1x grid."""
    h, w = a.shape
    pad = int(np.ceil(3 * max(sigma, 0.3) + abs(dx) + abs(dy))) + 2
    b = np.pad(a, pad)
    ys, xs = np.mgrid[0:h, 0:w]
    out = np.zeros_like(a)
    # direct sum of shifted copies (small kernels): sample b at (x - dx + i, y - dy + j)
    rng = np.arange(-pad + 1, pad)
    wts = []
    for j in rng:
        for i in rng:
            wv = np.exp(-(i * i + j * j) / (2 * max(sigma, 0.3) ** 2))
            wts.append((i, j, wv))
    tot = sum(w_ for *_, w_ in wts)
    for i, j, wv in wts:
        sx, sy = xs - dx + i + pad, ys - dy + j + pad
        x0f, y0f = np.floor(sx).astype(int), np.floor(sy).astype(int)
        fx, fy = sx - x0f, sy - y0f
        x0c, y0c = np.clip(x0f, 0, b.shape[1] - 2), np.clip(y0f, 0, b.shape[0] - 2)
        v = (b[y0c, x0c] * (1 - fx) * (1 - fy) + b[y0c, x0c + 1] * fx * (1 - fy)
             + b[y0c + 1, x0c] * (1 - fx) * fy + b[y0c + 1, x0c + 1] * fx * fy)
        out += v * wv
    return out / tot


def fit_search():
    box = (1066, 47, 1096, 77)
    P0 = dict(cx=1080.1, cy=61.1, r=7.25, w=1.95, hx0=1085.4, hy0=66.3, hx1=1089.65, hy1=70.8, hw=2.2,
              halo_w=0.0, halo_a=0.0, inner_a=0.03, sh_a=0.165, sh_s=1.09, sh_dx=0.33, sh_dy=2.0, ol_a=0.4, ol_s=0.5)
    bg = background(box, P0)
    ref = REF[box[1]:box[3], box[0]:box[2]]
    shadow_col = np.array([0.0, 30.0, 90.0])

    def model(P):
        st, ha, inn = raster(P, box)
        col = np.array([250.0, 252.0, 255.0])
        sh = np.clip(P["sh_a"] * gauss_shift(st, P["sh_s"], P["sh_dx"], P["sh_dy"]), 0, 1)
        ol = np.clip(P["ol_a"] * gauss_shift(st, P["ol_s"], 0.0, 0.0), 0, 1)
        sh = 1 - (1 - sh) * (1 - ol)
        base = bg * (1 - P["inner_a"] * inn[..., None])
        base = base * (1 - sh[..., None]) + shadow_col * sh[..., None]
        return base * (1 - st[..., None]) + col * st[..., None]

    def loss(P):
        return float(np.mean((model(P) - ref) ** 2))

    steps = dict(cx=0.2, cy=0.2, r=0.2, w=0.15, hx0=0.3, hy0=0.3, hx1=0.3, hy1=0.3, hw=0.2,
                 inner_a=0.03, sh_a=0.05, sh_s=0.2, sh_dx=0.25, sh_dy=0.25, ol_a=0.05, ol_s=0.1)
    bounds = dict(sh_s=(0.3, 3), sh_a=(0, 1), inner_a=(0, 0.5), ol_a=(0, 2), ol_s=(0.3, 1.5))
    P, best = descend(P0, steps, loss, rounds=40, bounds=bounds)
    print("rmse", round(np.sqrt(best), 2), "mae", round(float(np.abs(model(P) - ref).mean()), 2))
    print({k: round(v, 3) for k, v in P.items()})
    ox, oy = 1066, 47
    svg = dict(cx=P["cx"] - ox, cy=P["cy"] - oy, r=P["r"], w=P["w"], x0=P["hx0"] - ox, y0=P["hy0"] - oy,
               x1=P["hx1"] - ox, y1=P["hy1"] - oy, hw=P["hw"],
               css_drop_shadow=f"drop-shadow(0 0 {2 * P['ol_s']:.2f}px rgba(0,30,90,{min(1, P['ol_a']):.2f})) drop-shadow({P['sh_dx']:.2f}px {P['sh_dy']:.2f}px {2 * P['sh_s']:.2f}px rgba(0,30,90,{min(1, P['sh_a']):.2f}))")
    print("svg", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in svg.items()})
    (ROOT / "tools/fit-icon-search.json").write_text(json.dumps({"page": P, "svg": svg}, indent=1))
    z = 10
    a = Image.fromarray(np.clip(ref, 0, 255).astype(np.uint8)).resize((30 * z, 30 * z), Image.NEAREST)
    b = Image.fromarray(np.clip(model(P), 0, 255).astype(np.uint8)).resize((30 * z, 30 * z), Image.NEAREST)
    s = Image.new("RGB", (a.width * 2 + 6, a.height), (255, 0, 255))
    s.paste(a, (0, 0))
    s.paste(b, (a.width + 6, 0))
    s.save(ROOT / "loop/measure/fit-icon-search.png")


if __name__ == "__main__":
    {"search": fit_search}[sys.argv[1] if len(sys.argv) > 1 else "search"]()
