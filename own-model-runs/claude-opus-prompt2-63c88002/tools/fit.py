#!/usr/bin/env python3
"""Fit glass material scalars against reference-full.png at 1x, using a numpy mirror of
the shader in js/glass-renderer.js (same SDF, flare field, rim weights and compositing).

  python3 -I tools/fit.py frame            # flare light + frame body around the pill
  python3 -I tools/fit.py pill             # pill body + rims (uses the frame fit)
  python3 -I tools/fit.py orb              # gear button (hold-out check of the pill's rims)

Colours and body coefficients enter the composite linearly once the weights are known, so
they are solved by least squares inside every evaluation; coordinate descent searches the
nonlinear scalars (widths, decays, amplitudes, angular terms). Results go to
tools/fit-<name>.json. Only scalars come out of this; no pixel data reaches the page.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REF = np.asarray(Image.open(ROOT / "reference/reference-full.png").convert("RGB")).astype(np.float64) / 255
WALL_SHARP = np.asarray(Image.open(ROOT / "assets/wallpaper.png").convert("RGB")).astype(np.float64) / 255
# The renderer's wallpaper plate has a depth of field (js/materials.js LIGHT.dof): sigma = slope * max(0, y - y0)
# wallpaper px. Mirrored here by interpolating, row by row, between Gaussian blurs of the plate.
DOF = dict(slope=0.0037, y0=520)


def dof_plate(a, slope=DOF["slope"], y0=DOF["y0"]):
    from PIL import ImageFilter
    levels = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
    im = Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
    stack = [a] + [np.asarray(im.filter(ImageFilter.GaussianBlur(s))).astype(np.float64) / 255 for s in levels[1:]]
    sig = slope * np.clip(np.arange(a.shape[0]) + 0.5 - y0, 0, None)
    out = np.empty_like(a)
    for y in range(a.shape[0]):
        i = min(int(sig[y] / 0.5), len(levels) - 2)
        t = min(1.0, (sig[y] - levels[i]) / 0.5)
        out[y] = stack[i][y] * (1 - t) + stack[i + 1][y] * t
    return out


WALL = dof_plate(WALL_SHARP)
H, W = REF.shape[:2]

FRAME = (383, 25, 1102, 977, 30)
PILL = (1046, 42, 348, 42, 21)
GEAR = (1412, 41, 46, 44, -1)        # radius -1: box-filling ellipse (border-radius 50%)
GEAR_ICON = (1424, 52, 1447, 75)
CAPW = 4.0                            # extra fit weight on cap pixels (x part of the normal)
ICON = (1066, 47, 1096, 77)          # magnifier + its halo: masked out of the pill fit

# Mirror of BASE in js/materials.js (only the fields the mirror uses).
BASE = dict(
    shape=0, bevel=10, refract=6, ior=1.5, dispersion=0.03, flare=1.0,
    hazeA=0.0, hazeAx=0.0, hazeAy=0.0, lobe=(0, 0, 1, 0), lobe2=(0, 0, 1, 0),
    spots=(0, 0, 0.2, 0) * 4,
    outerAmp=0.7, outerA=0.0, outerB=1.1, outerBx=0.0, outerAng=(0, 0, 0, 0), outerFlare=0.0, outerU=0.0, outerUN=0.0,
    innerU=0.0, innerUN=0.0, glowU=0.0, innerPosX=0.0, innerPosY=0.0, line2PosY=0.0,
    line2Amp=0.0, line2Pos=2.0, line2Sigma=0.7, line2Ang=(0, 0, 0, 0), line2Flare=0.0,
    blob1=(0, 0, 1, 0), blob2=(0, 0, 1, 0),
    innerAmp=0.08, innerPos=4.5, innerSigma=1.5, innerAng=(0, 0, 0, 0), innerFlare=0.0,
    glowAmp=0.0, glowOffset=1.5, glowDecay=4.0, glowPower=2.0, glowShape=1.0, glowRise=0.0, glowDir=90.0, glowFlare=0.0,
    glow2Amp=0.0, glow2Offset=0.0, glow2Decay=8.0, glow2Power=2.0, glow2Shape=2.0, glow2Rise=0.0, glow2Dir=-90.0,
    glow2Flare=0.0, glow2U=0.0,
    dark=0.06, darkStart=0.0, darkW=2.0, oglowAmp=0.0, oglowDecay=6.0,
    bandK=1.0, bandEnd=0.0, bandSoft=0.5, glowVert=0.0, light2=0.0, light2Rim=0.0,
)

# Light, as in js/materials.js LIGHT (flare x/y in design px, frame at 383,25).
LIGHT = dict(fx=904.0, fy=16.0, lx=190.0, ly=75.0, gamma=3.4, amp=0.85, rang=67.0, rw=39.0, rl=135.0, ramp=0.2)
FLARE_COLOR = np.array([231, 251, 255]) / 255


# ---------------------------------------------------------------- shader mirror
def sd_ellipse(px, py, rect):
    x0, y0, w, h, _ = rect
    cx, cy, hx, hy = x0 + w / 2, y0 + h / 2, w / 2, h / 2
    dx, dy = px - cx, py - cy
    gx, gy = dx / (hx * hx), dy / (hy * hy)
    gl = np.hypot(gx, gy)
    k = np.hypot(dx / hx, dy / hy)
    ok = gl > 1e-6
    gls = np.where(ok, gl, 1.0)
    nx = np.where(ok, gx / gls, 0.0)
    ny = np.where(ok, gy / gls, -1.0)
    sd = np.where(ok, (k - 1) * k / gls, -min(hx, hy))
    return sd, nx, ny, dx / hx, dy / hy


def sd_rr(px, py, rect):
    if rect[4] < 0:
        return sd_ellipse(px, py, rect)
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
    return sd, nx, ny, dx / hx, dy / hy


def band(s, a, b):
    return np.clip(np.minimum(s + 0.5, b) - np.maximum(s - 0.5, a), 0, 1)


def flare_raw(px, py, L=None):
    L = L or LIGHT
    dx, dy = (px - L["fx"]) / L["lx"], (py - L["fy"]) / L["ly"]
    e1 = L["amp"] * np.exp(-np.power(np.maximum(np.hypot(dx, dy), 1e-4), L["gamma"]))
    a = np.deg2rad(L["rang"])
    rx, ry = np.cos(a), np.sin(a)
    vx, vy = px - L["fx"], py - L["fy"]
    along = vx * rx + vy * ry
    perp = -vx * ry + vy * rx
    e2 = np.where(along > 0, L["ramp"] * np.exp(-(perp * perp) / (L["rw"] ** 2)) * np.exp(-np.maximum(along, 0) / L["rl"]), 0.0)
    sd, *_ = sd_rr(px, py, FRAME)
    return (e1 + e2) * np.clip(0.5 - sd, 0, 1)


def bilinear(img, x, y):
    """Sample img (H,W,3) at pixel-centre coordinates x, y (top-left origin, centres at +0.5)."""
    fx, fy = x - 0.5, y - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, W - 1)
    y0 = np.clip(np.floor(fy).astype(int), 0, H - 1)
    x1, y1 = np.clip(x0 + 1, 0, W - 1), np.clip(y0 + 1, 0, H - 1)
    ax, ay = np.clip(fx - x0, 0, 1)[..., None], np.clip(fy - y0, 0, 1)[..., None]
    return img[y0, x0] * (1 - ax) * (1 - ay) + img[y0, x1] * ax * (1 - ay) + img[y1, x0] * (1 - ax) * ay + img[y1, x1] * ax * ay


def refracted(px, py, s, nx, ny, M, img=WALL):
    B, A, ior, disp = M["bevel"], M["refract"], M["ior"], M["dispersion"]
    t = np.clip(1 - s / max(B, 1e-3), 0, 0.995)
    ph = np.arcsin(t) - np.arcsin(t / ior)
    phm = np.arcsin(0.995) - np.arcsin(0.995 / ior)
    D = A * ph / phm
    ox, oy = -nx * D, -ny * D
    out = np.empty(px.shape + (3,))
    for c, k in enumerate((1 - disp, 1.0, 1 + disp)):
        out[..., c] = bilinear(img, px + ox * k, py + oy * k)[..., c]
    return out


def ang(k, th):
    return k[0] * np.cos(th) + k[1] * np.sin(th) + k[2] * np.cos(2 * th) + k[3] * np.sin(2 * th)


def blob(b, u, v, hs):
    dx, dy = (u - b[0]) * hs[0], (v - b[1]) * hs[1]
    return b[3] * np.exp(-(dx * dx + dy * dy) / max(b[2] ** 2, 1e-4))


def glow_profile(s, off, decay, shape, rise):
    d = s - off
    up = np.exp(-(d * d) / (rise * rise)) if rise > 0 else np.ones_like(s)
    down = np.exp(-np.power(np.maximum(d, 0) / max(decay, 1e-3), shape))
    return np.where(d < 0, up, down)


def dir_w(nx, ny, deg, pw):
    a = np.deg2rad(deg)
    return np.power(np.maximum(nx * np.cos(a) + ny * np.sin(a), 0), pw)


def geometry(px, py, rect):
    sd, nx, ny, u, v = sd_rr(px, py, rect)
    return dict(px=px, py=py, sd=sd, s=-sd, nx=nx, ny=ny, u=u, v=v, th=np.arctan2(ny, nx),
                cov=np.clip(-sd + 0.5, 0, 1), hs=(rect[2] / 2, rect[3] / 2), F=flare_raw(px, py), L2=light2_raw(px, py),
                cx=rect[0] + rect[2] / 2, cy=rect[1] + rect[3] / 2, r=rect[4])


def vert_dist(g, sign):
    """As the shader's vertDist: px below the top boundary (sign < 0) / above the bottom one."""
    hx, hy = g["hs"]
    rr = min(hx, hy) if g["r"] < 0 else min(g["r"], hx, hy)
    ex = np.abs(g["px"] - g["cx"]) - (hx - rr)
    lift = np.where(ex > 0, rr - np.sqrt(np.maximum(rr * rr - ex * ex, 0)), 0.0)
    hh = hy - lift
    return g["py"] - (g["cy"] - hh) if sign < 0 else (g["cy"] + hh) - g["py"]


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def weights(M, g):
    s, u, v, F, hs, nx, ny, th = g["s"], g["u"], g["v"], g["F"], g["hs"], g["nx"], g["ny"], g["th"]
    Io = (M["outerAmp"] + ang(M["outerAng"], th) + M["outerFlare"] * F + blob(M["blob1"], u, v, hs) + blob(M["blob2"], u, v, hs)
          + M["outerU"] * u + M["outerUN"] * u * ny + M.get("light2Rim", 0.0) * g.get("L2", 0.0))
    wo = np.clip(Io * band(s, M["outerA"], M["outerB"] + M["outerBx"] * nx * nx), 0, 1)
    I2 = M["line2Amp"] + ang(M["line2Ang"], th) + M["line2Flare"] * F
    d2 = (s - M["line2Pos"] - M.get("line2PosY", 0.0) * ny) / max(M["line2Sigma"], 1e-3)
    wl2 = np.clip(I2 * np.exp(-0.5 * d2 * d2), 0, 1)
    Ii = M["innerAmp"] + ang(M["innerAng"], th) + M["innerFlare"] * F + M["innerU"] * u + M["innerUN"] * u * ny
    di = (s - M["innerPos"] - M["innerPosX"] * nx * nx - M.get("innerPosY", 0.0) * ny) / max(M["innerSigma"], 1e-3)
    wi = np.clip(Ii * np.exp(-0.5 * di * di), 0, 1)
    hmin = min(hs)
    t = np.clip((s - 0.55 * hmin) / (0.43 * hmin), 0, 1)
    mid_fade = 1 - t * t * (3 - 2 * t)
    if M.get("glowVert", 0) > 0.5:
        hy = hs[1]
        sG = vert_dist(g, np.sin(np.deg2rad(M["glowDir"])))
        sG2 = vert_dist(g, np.sin(np.deg2rad(M["glow2Dir"])))
        dG, dG2 = 1.0, 1.0
        fG = 1 - smooth01((sG - 0.55 * hy) / (0.43 * hy))
        fG2 = 1 - smooth01((sG2 - 0.55 * hy) / (0.43 * hy))
    else:
        sG, sG2, fG, fG2 = s, s, mid_fade, mid_fade
        dG, dG2 = dir_w(nx, ny, M["glowDir"], M["glowPower"]), dir_w(nx, ny, M["glow2Dir"], M["glow2Power"])
    gb = glow_profile(sG, M["glowOffset"], M["glowDecay"], M["glowShape"], M["glowRise"]) * dG * fG
    wg = np.clip((M["glowAmp"] + M["glowFlare"] * F + M["glowU"] * u) * gb, 0, 1)
    gb2 = glow_profile(sG2, M["glow2Offset"], M["glow2Decay"], M["glow2Shape"], M["glow2Rise"]) * dG2 * fG2
    w2 = np.clip((M["glow2Amp"] + M["glow2Flare"] * F + M["glow2U"] * u) * gb2, 0, 1)
    ah = np.clip(M["hazeA"] + M["hazeAx"] * u + M["hazeAy"] * v + blob(M["lobe"], u, v, hs) + blob(M["lobe2"], u, v, hs), 0, 1)
    kF = np.clip(M["flare"] * F, 0, 1)
    kL = np.clip(M.get("light2", 0.0) * g.get("L2", 0.0), 0, 1) * np.ones_like(s)
    so = g["sd"]
    darkA = M["dark"] * band(so, M["darkStart"], M["darkW"])
    og = M["oglowAmp"] * np.exp(-np.maximum(so, 0) / max(M["oglowDecay"], 1e-3))
    bs = max(M.get("bandSoft", 0.5), 0.05)
    tb = np.clip((s - (M.get("bandEnd", 0.0) - bs)) / (2 * bs), 0, 1)
    kb = M.get("bandK", 1.0) + (1 - M.get("bandK", 1.0)) * tb * tb * (3 - 2 * tb)
    sp = M.get("spots", (0, 0, 0.2, 0) * 4)
    wsp = np.zeros_like(s)
    for i in range(4):
        su, sv, sr, sa = sp[4 * i:4 * i + 4]
        if sa != 0:
            dx, dy = (u - su) * hs[0], (v - sv) * hs[1]
            rad = max(sr * min(hs), 0.05)
            wsp = wsp + sa * np.exp(-(dx * dx + dy * dy) / (rad * rad))
    wsp = np.clip(wsp, 0, 1)
    return dict(wo=wo, wi=wi, wl2=wl2, wg=wg, w2=w2, ah=ah, kF=kF, kL=kL, darkA=darkA, og=og, kb=kb, wsp=wsp)


COLS = ["g", "gu", "gv", "b", "bu", "bv", "haze", "glow2", "glow", "line2", "inner", "outer", "oglow", "spotCol"]


def design(M, g, bg, dst, c):
    """Columns for channel c: composite = A @ theta + const (see the shader's mix order)."""
    w = weights(M, g)
    cov, u, v = g["cov"], g["u"], g["v"]
    Po = 1 - w["wo"]
    Pi = Po * (1 - w["wi"])
    Pl = Pi * (1 - w["wl2"])
    Pg = Pl * (1 - w["wg"])
    P2 = Pg * (1 - w["w2"])
    P2s = P2 * (1 - w["wsp"])        # spots sit over the body (after the flare mix)
    kb = w["kb"]
    nL = 1 - w["kL"]                 # the corner light mixes in after the flare
    body = cov * P2s * nL * (1 - w["kF"]) * (1 - w["ah"]) * kb
    cols = {
        "g": body * bg[:, c], "gu": body * bg[:, c] * u, "gv": body * bg[:, c] * v,
        "b": body, "bu": body * u, "bv": body * v,
        "haze": cov * P2s * nL * (1 - w["kF"]) * w["ah"] * kb,
        "spotCol": cov * P2 * w["wsp"],
        "glow2": cov * Pg * w["w2"], "glow": cov * Pl * w["wg"], "line2": cov * Pi * w["wl2"],
        "inner": cov * Po * w["wi"], "outer": cov * w["wo"],
        "oglow": (1 - cov) * np.exp(-np.maximum(g["sd"], 0) / max(M["oglowDecay"], 1e-3)),
    }
    const = (cov * P2s * nL * w["kF"] * FLARE_COLOR[c] + cov * P2s * nL * (1 - w["kF"]) * (1 - kb) * bg[:, c]
             + cov * P2s * w["kL"] * light2_color()[c]
             + (1 - cov) * dst[:, c] * (1 - np.clip(w["darkA"], 0, 1)))
    return cols, const


def solve(M, g, bg, dst, ref, wts, free, fixed):
    """free: list of COLS solved per channel; fixed: {col: (r,g,b)} held constant."""
    theta, err = [], 0.0
    for c in range(3):
        cols, const = design(M, g, bg, dst, c)
        y = ref[:, c] - const
        for k, val in fixed.items():
            y = y - cols[k] * val[c]
        A = np.stack([cols[k] for k in free], 1)
        sw = np.sqrt(wts)
        co, *_ = np.linalg.lstsq(A * sw[:, None], y * sw, rcond=None)
        r = A @ co - y
        err += np.sum(wts * r * r) / np.sum(wts)
        theta.append(co)
    return err / 3, np.array(theta).T   # (len(free), 3)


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
                if q[k] == p[k]:
                    continue
                v = loss(q)
                if v < best - 1e-10:
                    best, p, improved = v, q, True
                    break
        if verbose:
            print(f"  round {rd}: rmse {np.sqrt(best) * 255:.3f}", flush=True)
        if not improved:
            steps = {k: s / 2 for k, s in steps.items()}
            if max(steps.values()) < 1e-3:
                break
    return p, best


def flat_params(M, keys):
    """Expand tuple-valued fields into name[i] scalars for the descent."""
    out = {}
    for k in keys:
        if "[" in k:
            base, i = k[:-1].split("[")
            out[k] = float(M[base][int(i)])
        else:
            out[k] = float(M[k])
    return out


def apply_params(M, P):
    M = dict(M)
    for k, val in P.items():
        if "[" in k:
            base, i = k[:-1].split("[")
            t = list(M[base])
            t[int(i)] = val
            M[base] = tuple(t)
        else:
            M[k] = val
    return M


def project_dst(g, d_out=5.0):
    """Frame colour under the rim: the reference sampled outward along the normal at d_out px."""
    k = np.maximum(d_out - g["sd"], 0)
    qx = np.clip((g["px"] + g["nx"] * k).astype(int), 0, W - 1)
    qy = np.clip((g["py"] + g["ny"] * k).astype(int), 0, H - 1)
    return REF[qy, qx]


def region(x0, y0, x1, y1):
    ys, xs = np.mgrid[y0:y1, x0:x1]
    return xs.ravel() + 0.5, ys.ravel() + 0.5, xs.ravel(), ys.ravel()


def report(M, theta, free, fixed, extra):
    cols = {k: [float(x * 255) for x in theta[i]] for i, k in enumerate(free)}
    for k, val in fixed.items():
        cols[k] = [float(x * 255) for x in val]
    return {"material": {k: (list(v) if isinstance(v, tuple) else v) for k, v in M.items()}, "linear_0_255": cols, **extra}


# ---------------------------------------------------------------- frame + flare
def fit_frame(variant="global"):
    """Frame body + flare light over the header strip (y 27..86, away from the panels' glows
    below), minus the pill and gear (+6 px) and the right-edge highlight. The frame's top
    sheen is glow2 (direction up) with an amplitude ramp in u."""
    x0, x1 = (395, 1450) if variant == "global" else (990, 1440)
    px, py, xs, ys = region(x0, 27, x1, 86)
    m = np.ones_like(px, bool)
    for (a0, b0, w, h, _) in (PILL, GEAR):
        m &= ~((xs >= a0 - 6) & (xs < a0 + w + 6) & (ys >= b0 - 6) & (ys < b0 + h + 6))
    sd0, *_ = sd_rr(px, py, FRAME)
    m &= sd0 < -1.5
    px, py, xs, ys = px[m], py[m], xs[m], ys[m]
    ref = REF[ys, xs]
    M0 = dict(BASE, bevel=10, refract=8, outerAmp=0, innerAmp=0, dark=0,
              glow2Amp=0.2, glow2U=-0.1, glow2Offset=0, glow2Decay=10, glow2Shape=1.5, glow2Power=2,
              hazeA=0.0, hazeAx=-0.3)
    L0 = dict(LIGHT)
    keys_m = ["glow2Amp", "glow2U", "glow2Offset", "glow2Decay", "glow2Shape", "hazeA", "hazeAx"]
    keys_l = ["fx", "fy", "lx", "ly", "gamma", "amp", "rang", "rw", "rl", "ramp"]
    free = ["b", "haze", "glow2"] if "--haze" in sys.argv else ["b", "bu", "glow2"]
    fixed = {"g": np.ones(3)}
    # the pill's surroundings are part of the pill crop (40% of the brief): weight them up
    wts = np.where((px > 1000) & (px < 1440), 4.0, 1.0)

    def evalp(P):
        global LIGHT
        L = dict(L0)
        L.update({k: P[k] for k in keys_l})
        LIGHT = L
        M = apply_params(M0, {k: P[k] for k in keys_m})
        g = geometry(px, py, FRAME)
        bg = refracted(px, py, g["s"], g["nx"], g["ny"], M)
        return M, L, g, bg

    def loss(P):
        M, L, g, bg = evalp(P)
        e, th = solve(M, g, bg, ref, ref, wts, free, fixed)
        pen = 0.0
        for k in ("glow2", "haze"):
            if k in free:
                t = th[free.index(k)]
                pen += np.sum(np.maximum(t - 1, 0) ** 2 + np.maximum(-t, 0) ** 2)
        return e + 1e-2 * pen

    P0 = {**flat_params(M0, keys_m), **{k: L0[k] for k in keys_l}}
    steps = {"hazeA": 0.05, "hazeAx": 0.05, "glow2Amp": 0.05, "glow2U": 0.05, "glow2Offset": 1, "glow2Decay": 2, "glow2Shape": 0.2,
             "fx": 6, "fy": 4, "lx": 20, "ly": 15, "gamma": 0.3, "amp": 0.05, "rang": 6, "rw": 4, "rl": 20, "ramp": 0.05}
    bounds = {"lx": (40, 600), "ly": (20, 400), "gamma": (0.8, 6.0), "rw": (2, 80), "rl": (10, 400), "fy": (0, 40),
              "amp": (0.05, 1.0), "ramp": (0.0, 1.0), "glow2Amp": (-1, 1.5), "glow2Offset": (0, 10),
              "glow2Decay": (1, 40), "glow2Shape": (0.5, 3)}
    P, best = descend(P0, steps, loss, rounds=40, bounds=bounds, verbose=False)
    M, L, g, bg = evalp(P)
    e, theta = solve(M, g, bg, ref, ref, wts, free, fixed)
    out = report(M, theta, free, fixed, {"rmse": float(np.sqrt(e) * 255), "light": L, "variant": variant})
    (ROOT / "tools/fit-frame-header.json").write_text(json.dumps(out, indent=1))
    (ROOT / "tools/light.json").write_text(json.dumps({"light": L, "source": "tools/fit.py frame (header strip)"}, indent=1))
    print(json.dumps({"rmse": out["rmse"], "light": L, "lin": out["linear_0_255"],
                      "glow2": {k: M[k] for k in keys_m}}, indent=1))
    # residual image for inspection
    model = np.zeros_like(ref)
    for c in range(3):
        cols, const = design(M, g, bg, ref, c)
        model[:, c] = const + sum(cols[k] * (theta[free.index(k)][c] if k in free else fixed[k][c]) for k in free + list(fixed))
    img = np.zeros((86 - 27, x1 - x0, 3))
    img[ys - 27, xs - x0] = np.clip(128 + (ref - model) * 255 * 2, 0, 255)
    Image.fromarray(img.astype(np.uint8)).resize(((x1 - x0), (86 - 27) * 2), Image.NEAREST).save(ROOT / "loop/measure/frame-resid.png")


def load_light():
    """The flare light lives in tools/light.json (written by the header-strip frame fit); the corner light
    (LIGHT.light2 in js/materials.js) in tools/fit-corner.json (tools/fit_corner.py)."""
    global LIGHT, LIGHT2
    f = ROOT / "tools/light.json"
    if f.exists():
        LIGHT = json.loads(f.read_text())["light"]
    f = ROOT / "tools/fit-corner.json"
    if f.exists():
        LIGHT2 = json.loads(f.read_text())


LIGHT2 = None


def light2_raw(px, py):
    """As the shader's light2Raw: two elliptical lobes exp(-r^gamma), clipped to the frame."""
    if LIGHT2 is None:
        return np.zeros_like(px)
    L = LIGHT2
    out = np.zeros_like(px)
    for a, x, y, lx, ly, gm in ((L['aA'], L['xA'], L['yA'], L['lxA'], L['lyA'], L['gA']),
                                (L['aB'], L['xB'], L['yB'], L['lxB'], L['lyB'], L['gB'])):
        out = out + a * np.exp(-np.power(np.maximum(np.hypot((px - x) / lx, (py - y) / ly), 1e-4), gm))
    sd, *_ = sd_rr(px, py, FRAME)
    return out * np.clip(0.5 - sd, 0, 1)


def light2_color():
    return np.array(LIGHT2['C2']) / 255 if LIGHT2 is not None else np.ones(3)


# ---------------------------------------------------------------- pill rims + body
RIM_KEYS = ["flare", "bevel", "refract",
            "outerAmp", "outerB", "outerBx", "outerFlare", "outerAng[0]", "outerAng[1]", "outerAng[2]", "outerAng[3]",
            "outerU", "outerUN", "innerU", "innerUN", "glowU",
            "blob1[0]", "blob1[1]", "blob1[2]", "blob1[3]", "blob2[0]", "blob2[1]", "blob2[2]", "blob2[3]",
            "innerAmp", "innerPos", "innerPosX", "innerSigma", "innerFlare", "innerAng[0]", "innerAng[1]", "innerAng[2]", "innerAng[3]",
            "line2Amp", "line2Pos", "line2Sigma", "line2Flare", "line2Ang[0]", "line2Ang[1]", "line2Ang[2]",
            "glowAmp", "glowOffset", "glowDecay", "glowPower", "glowShape", "glowRise", "glowFlare",
            "glow2Amp", "glow2Offset", "glow2Decay", "glow2Power", "glow2Shape", "glow2Flare", "glow2U",
            "dark", "darkStart", "darkW", "oglowDecay"]
STEPS = {"flare": 0.1, "bevel": 2, "refract": 2, "outerAmp": 0.08, "outerB": 0.15, "outerBx": 0.2, "outerFlare": 0.1,
         "innerAmp": 0.05, "innerPos": 0.4, "innerPosX": 0.3, "innerPosY": 0.2, "line2PosY": 0.2, "innerSigma": 0.2, "innerFlare": 0.1,
         "line2Amp": 0.05, "line2Pos": 0.3, "line2Sigma": 0.2, "line2Flare": 0.1,
         "glowAmp": 0.08, "glowOffset": 0.4, "glowDecay": 0.6, "glowPower": 0.4, "glowShape": 0.2, "glowRise": 0.3,
         "glowFlare": 0.1, "glow2Amp": 0.05, "glow2Offset": 0.5, "glow2Decay": 1.0, "glow2Power": 0.4,
         "glow2Shape": 0.2, "glow2Flare": 0.1, "glow2U": 0.03, "dark": 0.03, "darkStart": 0.3, "darkW": 0.3,
         "oglowDecay": 0.2, "outerU": 0.05, "outerUN": 0.05, "innerU": 0.05, "innerUN": 0.05, "glowU": 0.05,
         "blob1": 0.05, "blob2": 0.05, "rx0": 0.25, "rx1": 0.25, "ry0": 0.25, "ry1": 0.25}
BOUNDS = {"flare": (0, 3), "bevel": (3, 30), "refract": (-15, 15), "outerAmp": (0, 2), "outerB": (0.5, 2.5),
          "outerBx": (-1, 2), "innerAmp": (-0.5, 1.5), "innerPos": (2.0, 3.8), "innerPosX": (-1, 2.5), "innerPosY": (-3, 3), "line2PosY": (-3, 3), "innerSigma": (0.35, 0.9),
          "line2Amp": (0, 1), "line2Pos": (1.0, 2.4), "line2Sigma": (0.3, 0.9),
          "glowAmp": (0, 1.5), "glowOffset": (0, 6), "glowDecay": (0.5, 15), "glowPower": (0.5, 8), "glowShape": (0.5, 3),
          "glowRise": (0, 3), "glow2Amp": (-0.5, 1.5), "glow2Offset": (0, 6), "glow2Decay": (1, 25), "glow2Power": (0.5, 8),
          "glow2Shape": (0.5, 3), "dark": (0, 0.6), "darkStart": (0, 2), "darkW": (0.3, 5), "oglowDecay": (0.2, 3)}


def fit_rimmed(name, rect, M0, mask_boxes, box, keys, geo_keys=(), rounds=30, free=None, keep=None):
    load_light()
    x0, y0, x1, y1 = box
    px, py, xs, ys = region(x0, y0, x1, y1)
    sd0, *_ = sd_rr(px, py, rect)
    m = sd0 < 4.0
    for (a0, b0, a1, b1) in mask_boxes:
        m &= ~((xs >= a0) & (xs < a1) & (ys >= b0) & (ys < b1))
    if keep is not None:
        m &= keep(px, py)
    px, py, xs, ys = px[m], py[m], xs[m], ys[m]
    ref = REF[ys, xs]
    free = free or ["b", "bu", "bv", "glow2", "glow", "line2", "inner", "outer", "oglow"]
    fixed = {"g": np.ones(3)}      # clear glass: neutral full transmission, tint via bias
    cache = {}

    def geo(P):
        r = (rect[0] + P.get("rx0", 0), rect[1] + P.get("ry0", 0),
             rect[2] - P.get("rx0", 0) + P.get("rx1", 0), rect[3] - P.get("ry0", 0) + P.get("ry1", 0), rect[4])
        if r not in cache:
            g = geometry(px, py, r)
            cache.clear()
            cache[r] = (g, project_dst(g))
        return cache[r]

    def run(P):
        g, dst = geo(P)
        M = apply_params(M0, {k: v for k, v in P.items() if k not in ("rx0", "rx1", "ry0", "ry1")})
        bg = refracted(px, py, g["s"], g["nx"], g["ny"], M)
        wts = (1 + 3 * np.exp(-np.abs(g["s"]) / 3)) * (1 + CAPW * g["nx"] ** 2)   # rims, and the caps most
        e, theta = solve(M, g, bg, dst, ref, wts, free, fixed)
        return M, g, dst, bg, e, theta

    def loss(P):
        *_, e, theta = run(P)
        pen = 0.0
        for k in ("glow2", "glow", "inner", "outer", "line2", "haze"):
            if k in free:
                t = theta[free.index(k)]
                pen += np.sum(np.maximum(t - 1, 0) ** 2 + np.maximum(-t, 0) ** 2)
        return e + 1e-3 * pen

    P0 = {**flat_params(M0, keys), **{k: 0.0 for k in geo_keys}}
    steps = {k: STEPS.get(k.split("[")[0], 0.05) for k in P0}
    steps.update({k: 3.0 for k in P0 if k.startswith(("blob", "lobe")) and k.endswith("[2]")})
    bounds = {k: BOUNDS[k] for k in P0 if k in BOUNDS}
    bounds.update({k: (2.0, 300.0) for k in P0 if k.startswith(("blob", "lobe")) and k.endswith("[2]")})
    bounds.update({k: (0.0, 0.3) for k in P0 if k.startswith("lobe") and k.endswith("[3]")})
    bounds.update({k: (-1.5, 1.5) for k in geo_keys})
    P, best = descend(P0, steps, loss, rounds=rounds, bounds=bounds, verbose=False)
    M, g, dst, bg, e, theta = run(P)
    model = np.zeros_like(ref)
    for c in range(3):
        cols, const = design(M, g, bg, dst, c)
        model[:, c] = const + sum(cols[k] * (theta[free.index(k)][c] if k in free else fixed[k][c]) for k in free + list(fixed))
    err = np.abs(model - ref).mean(1) * 255
    zones = {"outside": g["s"] < 0, "rim0-3": (g["s"] >= 0) & (g["s"] < 3), "rim3-8": (g["s"] >= 3) & (g["s"] < 8), "body": g["s"] >= 8}
    zmae = {k: round(float(err[z].mean()), 2) for k, z in zones.items()}
    print("zone MAE", zmae, "all", round(float(err.mean()), 2))
    img = np.full((y1 - y0, x1 - x0, 3), 128.0)
    img[ys - y0, xs - x0] = np.clip(128 + (ref - model) * 255 * 3, 0, 255)
    z = 3
    a = Image.fromarray(np.clip(REF[y0:y1, x0:x1] * 255, 0, 255).astype(np.uint8)).resize(((x1 - x0) * z, (y1 - y0) * z), Image.NEAREST)
    mimg = REF[y0:y1, x0:x1].copy()
    mimg[ys - y0, xs - x0] = model
    b = Image.fromarray(np.clip(mimg * 255, 0, 255).astype(np.uint8)).resize(a.size, Image.NEAREST)
    r = Image.fromarray(img.astype(np.uint8)).resize(a.size, Image.NEAREST)
    sheet = Image.new("RGB", (a.width, a.height * 3 + 8), (255, 0, 255))
    for i, im in enumerate((a, b, r)):
        sheet.paste(im, (0, i * (a.height + 4)))
    sheet.save(ROOT / f"loop/measure/fit-{name}.png")
    np.save(ROOT / f"loop/measure/fit-{name}-model.npy", mimg)
    out = report(M, theta, free, fixed, {"rmse_w": float(np.sqrt(e) * 255), "zone_mae": zmae,
                                         "geometry": {k: P[k] for k in geo_keys}})
    (ROOT / f"tools/fit-{name}.json").write_text(json.dumps(out, indent=1))
    print("rmse_w", round(out["rmse_w"], 2))
    print({k: round(v, 3) for k, v in P.items()})
    print({k: [round(x, 1) for x in v] for k, v in out["linear_0_255"].items()})
    return out


def pill_start():
    f = ROOT / "tools/fit-pill.json"
    M0 = dict(BASE, bevel=12, refract=9, flare=1.0,
              outerAmp=0.8, outerB=1.0, outerBx=0.6, outerFlare=0.5, innerAmp=0.15, innerPos=3.5, innerSigma=0.8,
              line2Amp=0.2, line2Pos=2.0, line2Sigma=0.6,
              glowAmp=0.5, glowOffset=2.5, glowDecay=4, glowPower=2, glowShape=1, glowRise=0.7,
              glow2Amp=0.2, glow2Flare=0.8, glow2Offset=1, glow2Decay=9, glow2Power=2, glow2Shape=2,
              dark=0.08, darkStart=1.0, darkW=2.0, oglowAmp=1.0, oglowDecay=0.6,
              blob1=(0.6, -1.0, 15.0, 0.1), blob2=(0.5, 1.0, 40.0, 0.0))
    if f.exists() and "--fresh" not in sys.argv:
        prev = json.loads(f.read_text())["material"]
        for k, v in prev.items():
            if k in M0:
                M0[k] = tuple(v) if isinstance(v, list) else v
    return M0


def fit_pill():
    x0, y0, w, h, _ = PILL
    M0 = pill_start()
    if "--reinner" in sys.argv:   # restart the inner/second lines as thin lines
        M0.update(innerAmp=0.3, innerPos=3.0, innerSigma=0.6, innerAng=(0, 0, 0.2, 0), innerFlare=0.0, innerU=0.0,
                  innerUN=0.0, line2Amp=0.2, line2Pos=1.7, line2Sigma=0.5, line2Ang=(0, 0, 0, 0), line2Flare=0.0,
                  lobe=(0.95, 0.0, 12.0, 0.1), innerPosX=0.8)
    keys = RIM_KEYS + ["lobe[0]", "lobe[1]", "lobe[2]", "lobe[3]"]
    free = ["b", "bu", "bv", "haze", "glow2", "glow", "line2", "inner", "outer", "oglow"]
    keep = None
    if "--caps" in sys.argv:      # rim structure only: the two caps, rim params only
        keys = ["outerAmp", "outerB", "outerBx", "outerAng[0]", "outerAng[2]", "innerAmp", "innerPos", "innerPosX",
                "innerSigma", "innerAng[0]", "innerAng[2]", "line2Amp", "line2Pos", "line2Sigma", "line2Ang[0]",
                "line2Ang[2]", "dark", "darkStart", "darkW"]
        keep = lambda px, py: (px < x0 + 21) | (px > x0 + w - 21)
    fit_rimmed("pill", PILL, M0, [ICON], (x0 - 5, y0 - 5, x0 + w + 5, y0 + h + 5), keys,
               geo_keys=("rx0", "rx1"), free=free, keep=keep)


def fit_orb():
    """The gear button. Starts from the pill's material (hold-out check), then fits its own."""
    x0, y0, w, h, _ = GEAR
    f = ROOT / "tools/fit-orb.json"
    src = f if f.exists() and "--from-pill" not in sys.argv else ROOT / "tools/fit-pill.json"
    M0 = dict(BASE)
    for k, v in json.loads(src.read_text())["material"].items():
        M0[k] = tuple(v) if isinstance(v, list) else v
    M0["oglowAmp"] = 1.0
    keys = RIM_KEYS + ["lobe[0]", "lobe[1]", "lobe[2]", "lobe[3]"]
    keys = [k for k in keys if k not in ("outerU", "outerUN", "innerU", "innerUN", "glowU", "glow2U")] + \
        ["outerU", "outerUN", "innerU", "innerUN"]
    free = ["b", "bu", "bv", "haze", "glow2", "glow", "line2", "inner", "outer", "oglow"]
    rounds = 0 if "--holdout" in sys.argv else 30
    fit_rimmed("orb", GEAR, M0, [GEAR_ICON], (x0 - 5, y0 - 5, x0 + w + 5, y0 + h + 5), keys,
               geo_keys=("rx0", "rx1", "ry0", "ry1"), free=free, rounds=rounds)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "frame"
    {"frame": fit_frame, "frame-local": lambda: fit_frame("local"), "pill": fit_pill, "orb": fit_orb}[cmd]()
