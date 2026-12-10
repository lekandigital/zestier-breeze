#!/usr/bin/env python3
"""Fit glass material scalars against reference-full.png at 1x, using a numpy mirror of
the shader in js/glass-renderer.js (same SDF, flare field, rim weights and compositing).

  python3 -I tools/fit.py frame            # flare light shape + frame body (header strip)
  python3 -I tools/fit.py pill             # pill body + rims (needs the frame fit first)
  python3 -I tools/fit.py orb              # gear button with the pill's rim settings (hold-out check)

Linear unknowns (body coefficients, rim colours) are solved by least squares inside every
evaluation; coordinate descent searches the few nonlinear ones (widths, decays, amplitudes,
angular terms). Results are written to tools/fit-<name>.json and printed as JS.
Only scalars come out of this; no pixel data from the reference goes into the page.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REF = np.asarray(Image.open(ROOT / "reference/reference-full.png").convert("RGB")).astype(np.float64) / 255
WALL = np.asarray(Image.open(ROOT / "assets/wallpaper.png").convert("RGB")).astype(np.float64) / 255
H, W = REF.shape[:2]

FRAME = (383, 25, 1102, 977, 30)
PILL = (1046, 42, 348, 42, 21)
GEAR = (1412, 41, 46, 44, 22)


# ---------------------------------------------------------------- shader mirror
def sd_rr(px, py, rect):
    x0, y0, w, h, r = rect
    cx, cy, hx, hy = x0 + w / 2, y0 + h / 2, w / 2, h / 2
    r = min(r, hx, hy)
    dx, dy = px - cx, py - cy
    qx, qy = np.abs(dx) - (hx - r), np.abs(dy) - (hy - r)
    sgx, sgy = np.where(dx < 0, -1.0, 1.0), np.where(dy < 0, -1.0, 1.0)
    qmx, qmy = np.maximum(qx, 0), np.maximum(qy, 0)
    l = np.hypot(qmx, qmy)
    corner = (qx > 0) & (qy > 0)
    lx = np.maximum(l, 1e-4)
    nx = np.where(corner, sgx * qmx / lx, np.where(qx > qy, sgx, 0.0))
    ny = np.where(corner, sgy * qmy / lx, np.where(qx > qy, 0.0, sgy))
    sd = l + np.minimum(np.maximum(qx, qy), 0) - r
    u = dx / hx
    v = dy / hy
    return sd, nx, ny, u, v


def band(s, a, b):
    return np.clip(np.minimum(s + 0.5, b) - np.maximum(s - 0.5, a), 0, 1)


def flare_parts(px, py, L):
    """Returns (E1, E2): flare core shape and ray shape, both already clipped to the frame."""
    dx, dy = (px - L["fx"]) / L["lx"], (py - L["fy"]) / L["ly"]
    e1 = np.exp(-np.power(np.maximum(np.hypot(dx, dy), 1e-4), L["gamma"]))
    a = np.deg2rad(L["rang"])
    rx, ry = np.cos(a), np.sin(a)
    vx, vy = px - L["fx"], py - L["fy"]
    along = vx * rx + vy * ry
    perp = -vx * ry + vy * rx
    e2 = np.where(along > 0, np.exp(-(perp * perp) / (L["rw"] ** 2)) * np.exp(-np.maximum(along, 0) / L["rl"]), 0.0)
    sd, *_ = sd_rr(px, py, FRAME)
    clip = np.clip(0.5 - sd, 0, 1)
    return e1 * clip, e2 * clip


def bilinear(img, x, y):
    """Sample img (H,W,3) at pixel-centre coordinates x, y (top-left origin, centres at +0.5)."""
    fx, fy = x - 0.5, y - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, W - 1)
    y0 = np.clip(np.floor(fy).astype(int), 0, H - 1)
    x1, y1 = np.clip(x0 + 1, 0, W - 1), np.clip(y0 + 1, 0, H - 1)
    ax, ay = np.clip(fx - x0, 0, 1)[..., None], np.clip(fy - y0, 0, 1)[..., None]
    return (img[y0, x0] * (1 - ax) * (1 - ay) + img[y0, x1] * ax * (1 - ay) + img[y0, x0] * 0 + img[y1, x0] * (1 - ax) * ay + img[y1, x1] * ax * ay)


def refracted_wall(px, py, s, nx, ny, B, A, ior=1.5):
    t = np.clip(1 - s / max(B, 1e-3), 0, 0.995)
    ph = np.arcsin(t) - np.arcsin(t / ior)
    phm = np.arcsin(0.995) - np.arcsin(0.995 / ior)
    D = A * ph / phm
    return bilinear(WALL, px - nx * D, py - ny * D)


def grid(x0, y0, x1, y1):
    ys, xs = np.mgrid[y0:y1, x0:x1]
    return xs + 0.5, ys + 0.5, xs, ys


def lstsq(A, b, ridge=None, prior=None):
    if ridge is not None:
        A = np.vstack([A, np.diag(ridge)])
        b = np.concatenate([b, ridge * (prior if prior is not None else 0)])
    coef, *_ = np.linalg.lstsq(A, b, rcond=None)
    return coef


def descend(params, steps, loss, rounds=14, bounds=None, verbose=False):
    p = dict(params)
    best = loss(p)
    for rd in range(rounds):
        improved = False
        for k in list(steps):
            for sgn in (+1, -1):
                q = dict(p)
                q[k] = p[k] + sgn * steps[k]
                if bounds and k in bounds:
                    lo, hi = bounds[k]
                    q[k] = min(max(q[k], lo), hi)
                v = loss(q)
                if v < best - 1e-9:
                    best, p, improved = v, q, True
                    break
        if verbose:
            print(f"  round {rd}: loss {best:.6f}")
        if not improved:
            steps = {k: s / 2 for k, s in steps.items()}
    return p, best


# ---------------------------------------------------------------- frame + flare
def frame_mask():
    px, py, xs, ys = grid(383, 25, 1485, 95)
    sd, nx, ny, u, v = sd_rr(px, py, FRAME)
    m = sd < -9
    for rect, pad in ((PILL, 4), (GEAR, 4)):
        x0, y0, w, h, _ = rect
        m &= ~((xs >= x0 - pad) & (xs < x0 + w + pad) & (ys >= y0 - pad) & (ys < y0 + h + pad))
    return px[m], py[m], xs[m], ys[m], u[m], v[m]


def fit_frame():
    px, py, xs, ys, u, v = frame_mask()
    ref = REF[ys, xs]
    wl = WALL[ys, xs]
    L0 = {"fx": 936.0, "fy": 24.0, "lx": 175.0, "ly": 120.0, "gamma": 1.9, "rang": 103.0, "rw": 9.0, "rl": 75.0,
          "amp": 0.6, "ramp": 0.2}

    def solve(L):
        e1, e2 = flare_parts(px, py, L)
        Fp = np.clip(L["amp"] * e1 + L["ramp"] * e2, 0, 1)
        res, coefs = 0.0, []
        for c in range(3):
            # ref = (1-F)(W + b + bu*u) + F*C   ->  ref - (1-F)W = (1-F)b + (1-F)u*bu + F*C
            A = np.stack([(1 - Fp), (1 - Fp) * u, Fp], 1)
            y = ref[:, c] - (1 - Fp) * wl[:, c]
            co = lstsq(A, y)
            coefs.append(co)
            res += np.mean((A @ co - y) ** 2)
        return res / 3, coefs

    loss = lambda L: solve(L)[0]
    steps = {"fx": 4, "fy": 4, "lx": 30, "ly": 30, "gamma": 0.2, "rang": 6, "rw": 3, "rl": 20, "amp": 0.1, "ramp": 0.08}
    bounds = {"lx": (40, 600), "ly": (20, 400), "gamma": (0.8, 6.0), "rw": (2, 60), "rl": (10, 300), "fy": (10, 40),
              "amp": (0.05, 1.0), "ramp": (0.0, 1.0)}
    L, best = descend(L0, steps, loss, rounds=18, bounds=bounds, verbose=False)
    _, coefs = solve(L)
    out = {"rmse": float(np.sqrt(best) * 255), "L": L,
           "bias": [float(co[0] * 255) for co in coefs], "biasU": [float(co[1] * 255) for co in coefs],
           "flare_color": [float(co[2] * 255) for co in coefs]}
    (ROOT / "tools/fit-frame.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "frame"
    if cmd == "frame":
        fit_frame()
