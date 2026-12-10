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


def fit_search():
    box = (1066, 47, 1096, 77)
    P0 = dict(cx=1080.0, cy=61.0, r=7.0, w=2.1, hx0=1085.0, hy0=66.0, hx1=1089.6, hy1=70.6, hw=2.2,
              halo_w=1.5, halo_a=0.2, inner_a=0.05)
    bg = background(box, P0)
    ref = REF[box[1]:box[3], box[0]:box[2]]

    def model(P):
        st, ha, inn = raster(P, box)
        col = np.array([P.get("cr", 250.0), P.get("cg", 252.0), P.get("cb", 255.0)])
        base = bg * (1 - P["halo_a"] * ha[..., None]) * (1 - P["inner_a"] * inn[..., None])
        return base * (1 - st[..., None]) + col * st[..., None]

    def loss(P):
        return float(np.mean((model(P) - ref) ** 2))

    steps = dict(cx=0.25, cy=0.25, r=0.25, w=0.2, hx0=0.3, hy0=0.3, hx1=0.3, hy1=0.3, hw=0.2, halo_w=0.3,
                 halo_a=0.05, inner_a=0.03)
    P, best = descend(P0, steps, loss, rounds=40)
    print("rmse", round(np.sqrt(best), 2), "mae", round(float(np.abs(model(P) - ref).mean()), 2))
    print({k: round(v, 3) for k, v in P.items()})
    # SVG coords: the icon's svg sits at (pill left + 20, pill top + 5) = (1066, 47), 28x28 viewBox
    ox, oy = 1066, 47
    svg = dict(cx=P["cx"] - ox, cy=P["cy"] - oy, r=P["r"], w=P["w"], x0=P["hx0"] - ox, y0=P["hy0"] - oy,
               x1=P["hx1"] - ox, y1=P["hy1"] - oy, hw=P["hw"], halo_w=P["halo_w"], halo_a=P["halo_a"])
    print("svg", {k: round(v, 2) for k, v in svg.items()})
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
