#!/usr/bin/env python3
"""Per-element material fits for the full layout (index.html), on top of tools/fit.py's mirror.

  python3 -I tools/fit_panels.py ELEMENT [--rounds N] [--fresh] [--dense]

ELEMENT is a key of ELEMENTS below. Geometry comes from tools/boxes.json (node tools/boxes.mjs).
The fit writes tools/fit-<material>.json plus loop/measure/fit-<material>.png (reference /
model / residual x3); apply it with  python3 -I tools/apply_fit.py <material>.

Compared with fit.py's fit_rimmed: the gain (transmission) is free, the background can be
blurred (the shader's two blur levels: sigma 2.5 px and ~10 px), the interior is subsampled
(the rim band stays dense), content drawn above the glass is masked out (icons, separators,
child glass elements, the known bubbles), and a second pass drops leftover outliers
(sparkles, glints) before the final descent. Fitted values are scalars only.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import fit as F  # noqa: E402

BOXES = json.loads((ROOT / "tools/boxes.json").read_text())
H, W = F.REF.shape[:2]


def _blur(sigma):
    im = Image.open(ROOT / "assets/wallpaper.png").convert("RGB")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(sigma))).astype(np.float64) / 255


LEVELS = [F.WALL, _blur(2.5), _blur(10.0)]
CH = [[np.ascontiguousarray(L[..., c]) for c in range(3)] for L in LEVELS]


def bil1(img, x, y):
    fx, fy = x - 0.5, y - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, W - 1)
    y0 = np.clip(np.floor(fy).astype(int), 0, H - 1)
    x1, y1 = np.minimum(x0 + 1, W - 1), np.minimum(y0 + 1, H - 1)
    ax, ay = np.clip(fx - x0, 0, 1), np.clip(fy - y0, 0, 1)
    return (img[y0, x0] * (1 - ax) + img[y0, x1] * ax) * (1 - ay) + (img[y1, x0] * (1 - ax) + img[y1, x1] * ax) * ay


def level(c, x, y, L):
    if L <= 1e-6:
        return bil1(CH[0][c], x, y)
    if L <= 1:
        return (1 - L) * bil1(CH[0][c], x, y) + L * bil1(CH[1][c], x, y)
    t = min(L - 1, 1.0)
    return (1 - t) * bil1(CH[1][c], x, y) + t * bil1(CH[2][c], x, y)


def refracted(px, py, s, nx, ny, M, g=None):
    B, A, ior, disp = M["bevel"], M["refract"], M["ior"], M["dispersion"]
    if M.get("shape", 0) > 1.5 and g is not None:
        # sphere (bubble), as the shader: the shift grows towards the rim across the whole disc
        dx, dy = g["u"] * g["hs"][0], g["v"] * g["hs"][1]
        d = np.hypot(dx, dy)
        rr = np.clip(d / max(g["hs"][0], 1.0), 0, 0.999)
        ph = np.arcsin(rr) - np.arcsin(rr / ior)
        k = A * ph / (np.arcsin(0.999) - np.arcsin(0.999 / ior)) / np.maximum(d, 1e-3)
        ox, oy = -dx * k, -dy * k
    else:
        t = np.clip(1 - s / max(B, 1e-3), 0, 0.995)
        ph = np.arcsin(t) - np.arcsin(t / ior)
        phm = np.arcsin(0.995) - np.arcsin(0.995 / ior)
        D = A * ph / phm
        ox, oy = -nx * D, -ny * D
    L = float(M.get("blur", 0.0))
    out = np.empty(px.shape + (3,))
    for c, k in enumerate((1 - disp, 1.0, 1 + disp)):
        out[:, c] = level(c, px + ox * k, py + oy * k, L)
    return out


def radius_of(g):
    r = g["radius"]
    if r.endswith("%"):
        return -1.0 if g["rect"][2] != g["rect"][3] else g["rect"][2] / 2
    return float(r.rstrip("px"))


def glass_index(i):
    """A glass element by index, or by its data-fit name."""
    if isinstance(i, int):
        return i
    return next(g["i"] for g in BOXES["glass"] if g.get("fit") == i)


def rect_of(i):
    g = BOXES["glass"][glass_index(i)]
    x, y, w, h = g["rect"]
    return (x, y, w, h, radius_of(g))


# Known decorations over the panels (reference px): bubbles and the bokeh disc, as circles.
BUBBLES = [(18.9, 29.75, 7.5), (323.5, 603.75, 7.0), (279.0, 639.25, 14.75), (300.0, 705.0, 18.0), (141.0, 850.0, 12.75),
           (235.75, 863.5, 13.0), (1430.0, 139.0, 5.75), (1450.1, 165.95, 8.75), (1511.25, 219.75, 7.5),
           (1510.25, 370.0, 15.75), (1515.0, 866.75, 14.5)]

# element -> (glass index, material name, child glass indices)
ELEMENTS = {
    "sidebar": (3, "nav", [4, 5, 6]),
    "account": (7, "account", [8]),
    "composer": (9, "composer", [10, 11]),
    "feed": (12, "feed", [13, 14, 15]),
    "rightcol": (16, "rightcol", [17, 19]),
    "card": (17, "card-clear", [18]),
    "thumb": (18, "card-thumb", []),
    "brcard": (20, "card-grass", []),
    "home": (4, "button", []),
    "compose": (5, "compose", []),
    "chip": (10, "chip", []),
    "post": (11, "post", []),
    "avatar": (13, "avatar", []),
    "avatar-ring": (8, "avatar-ring", []),
    "chevron": (19, "orb-light", []),
    "frame": (2, "frame", [0, 1, 9, 10, 11, 12, 16, 17, 19, 20]),
    "b3": ("b3", "drop", []),
    "b11": ("b11", "drop-grass", []),
    "b8": ("b8", "drop-faint", []),
    "bokeh": ("bokeh", "bokeh", []),
    "note": (6, "bubble-blue", []),
}
# per-element options: child margin (px) and extra boxes to mask (decorations modelled separately)
OPTIONS = {
    "frame": dict(child_margin=4, step=2, boxes=[(1440, 85, 1535, 212), (1448, 8, 1496, 52), (912, 0, 960, 44)]),
}

PANEL_KEYS = F.RIM_KEYS + ["bandK", "bandEnd", "bandSoft", "blur", "hazeA", "hazeAx", "hazeAy", "lobe[0]", "lobe[1]", "lobe[2]", "lobe[3]",
                           "lobe2[0]", "lobe2[1]", "lobe2[2]", "lobe2[3]"]
PANEL_BOUNDS = dict(F.BOUNDS)
PANEL_BOUNDS.update({"innerPos": (1.0, 14.0), "innerSigma": (0.3, 4.0), "line2Pos": (0.5, 8.0), "line2Sigma": (0.3, 3.0),
                     "glow2Decay": (1, 90), "glowDecay": (0.5, 60), "glow2Offset": (0, 20), "glowOffset": (0, 20),
                     "blur": (0.0, 2.0), "hazeA": (-1, 2), "hazeAx": (-2, 2), "hazeAy": (-2, 2), "bevel": (2, 40),
                     "bandK": (0.0, 1.2), "bandEnd": (0.0, 14.0), "bandSoft": (0.1, 3.0)})
PANEL_STEPS = dict(F.STEPS)
PANEL_STEPS.update({"bandK": 0.1, "bandEnd": 0.5, "bandSoft": 0.25,
                    "blur": 0.25, "hazeA": 0.05, "hazeAx": 0.05, "hazeAy": 0.05, "glow2Decay": 3.0, "glowDecay": 1.5,
                    "innerPos": 0.6, "line2Pos": 0.4, "dr": 1.0})


# Ridge on the gain gradients (toward 0) and on the gain itself (toward 1 - opacity is carried by
# the bias and haze when the data cannot tell them apart): keeps the glass physical, so the
# checkerboard behind it reads as glass, not as a fitted picture.
RIDGE = {"gu": 2e-4, "gv": 2e-4, "g": 2e-5}
PRIOR = {"g": 0.0}
NAN_SEEN = []
GMIN = 0.15      # every glass element lets at least 15% of the background through


def solve_ridge(M, g, bg, dst, ref, wts, free):
    theta, err = [], 0.0
    sw = np.sqrt(wts)
    tot = np.sum(wts)
    for c in range(3):
        cols, const = F.design(M, g, bg, dst, c)
        y = ref[:, c] - const
        A = np.stack([cols[k] for k in free], 1)
        rows, tgt = [], []
        for k, lam in RIDGE.items():
            if k in free:
                e = np.zeros(len(free))
                e[free.index(k)] = np.sqrt(lam * tot)
                rows.append(e)
                tgt.append(np.sqrt(lam * tot) * PRIOR.get(k, 0.0))
        Aw = np.vstack([A * sw[:, None]] + ([np.array(rows)] if rows else []))
        yw = np.concatenate([y * sw] + ([np.array(tgt)] if tgt else []))
        if not (np.all(np.isfinite(Aw)) and np.all(np.isfinite(yw))):
            bad = [k for k in free if not np.all(np.isfinite(cols[k]))]
            if not NAN_SEEN:
                NAN_SEEN.append(1)
                print("non-finite columns", bad, "const finite", bool(np.all(np.isfinite(const))),
                      {k: M[k] for k in ("bevel", "refract", "blur", "glowRise", "glow2Rise", "glowShape", "glow2Shape",
                                         "glowDecay", "glow2Decay", "lobe", "lobe2", "hazeA")}, flush=True)
            return 1e9, np.zeros((len(free), 3))
        co, *_ = np.linalg.lstsq(Aw, yw, rcond=None)
        if "g" in free and co[free.index("g")] < GMIN:
            # transmission floor (active set): hold g at GMIN and re-solve the rest
            j = free.index("g")
            keep = [i for i in range(len(free)) if i != j]
            yf = yw - Aw[:, j] * GMIN
            co2, *_ = np.linalg.lstsq(Aw[:, keep], yf, rcond=None)
            co = np.insert(co2, j, GMIN)
        r = A @ co - y
        err += np.sum(wts * r * r) / tot
        theta.append(co)
    return err / 3, np.array(theta).T


def start_material(name, rect):
    f = ROOT / f"tools/fit-{name}.json"
    M0 = dict(F.BASE, bevel=10, refract=6, flare=0.5, outerAmp=0.7, outerB=1.1, innerAmp=0.25, innerPos=3.0,
              innerSigma=0.7, glowAmp=0.3, glowOffset=1.5, glowDecay=6, glowShape=1, glow2Amp=0.3, glow2Offset=0,
              glow2Decay=14, glow2Shape=1.5, dark=0.05, darkW=1.5, oglowAmp=1.0, oglowDecay=1.0, blur=1.0,
              bandK=1.0, bandEnd=0.0, bandSoft=0.5,
              hazeA=0.0, lobe=(0, -1, 60.0, 0.0), lobe2=(0, 1, 60.0, 0.0))
    if rect[4] >= 0 and rect[2] != rect[3]:
        M0["glowVert"] = 1.0           # rounded rects: sheen/glow straight from the top/bottom edge
    small = min(rect[2], rect[3]) < 70
    if small:
        M0.update(bevel=6, refract=3, glow2Decay=6, glowDecay=3, innerPos=2.5, lobe=(0, -1, 20.0, 0.0), lobe2=(0, 1, 20.0, 0.0))
    if f.exists() and "--fresh" not in sys.argv:
        for k, v in json.loads(f.read_text())["material"].items():
            if k in M0:
                M0[k] = tuple(v) if isinstance(v, list) else v
    return M0


def rim_peaks(g, ref):
    """Mean luminance profile across the straight edges (0.25 px bins of s): returns the outer
    peak position and the inner-line candidates (positions of local maxima in 2.5..12 px, best
    first) and the darkest point between the outer peak and the first inner candidate."""
    Lm = ref @ np.array([0.299, 0.587, 0.114])
    straight = (np.abs(g["nx"]) > 0.999) | (np.abs(g["ny"]) > 0.999)
    s = g["s"]
    bins = np.arange(-3, 14.01, 0.25)
    prof = np.full(len(bins), np.nan)
    for i, b in enumerate(bins):
        z = straight & (np.abs(s - b) < 0.125 + 1e-6)
        if np.count_nonzero(z) > 8:
            prof[i] = Lm[z].mean()
    ok = ~np.isnan(prof)
    if ok.sum() < 10:
        return None
    bins, prof = bins[ok], prof[ok]          # only populated bins (whole-pixel edges fill every other one)
    base = np.median(prof[(bins >= 8) & (bins <= 14)])
    outer_i = int(np.argmax(np.where((bins >= -0.75) & (bins <= 2.5), prof, -1)))
    cands = []
    for i in range(1, len(bins) - 1):
        if 2.5 <= bins[i] <= 12 and prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1]:
            cands.append((prof[i] - base, bins[i]))
    cands.sort(reverse=True)
    gap = None
    if cands:
        lo, hi = bins[outer_i], cands[0][1]
        z = (bins > lo) & (bins < hi)
        if z.any():
            j = int(np.argmin(np.where(z, prof, np.inf)))
            if prof[j] < base - 3 / 255:
                gap = bins[j]
    return dict(outer=bins[outer_i], inner=[c[1] for c in cands[:3]], gap=gap, prof=prof, bins=bins, base=base)


def fit_element(key, rounds=24):
    F.load_light()
    gi, name, children = ELEMENTS[key]
    rect = rect_of(gi)
    x, y, w, h, r = rect
    pad = 5
    x0, y0 = int(np.floor(x)) - pad, int(np.floor(y)) - pad
    x1, y1 = int(np.ceil(x + w)) + pad, int(np.ceil(y + h)) + pad
    px, py, xs, ys = F.region(max(x0, 0), max(y0, 0), min(x1, W), min(y1, H))
    sd0, *_ = F.sd_rr(px, py, rect)
    m = sd0 < 4.0
    # subsample the interior; keep the rim band dense
    opt = OPTIONS.get(key, {})
    step = 1 if "--dense" in sys.argv else opt.get("step", 4 if w * h > 60000 else 2 if w * h > 6000 else 1)
    sub = (-sd0 < 16) | ((xs % step == 0) & (ys % step == 0))
    m &= sub
    wsub = np.where(-sd0 < 16, 1.0, float(step * step))
    # content above the glass
    for c in BOXES["content"]:
        cx, cy, cw, ch = c["rect"]
        m &= ~((xs >= cx - 3) & (xs < cx + cw + 3) & (ys >= cy - 3) & (ys < cy + ch + 3))
    cm = opt.get("child_margin", 7)
    for ci in children:
        cx, cy, cw, ch, _ = rect_of(ci)
        m &= ~((xs >= cx - cm) & (xs < cx + cw + cm) & (ys >= cy - cm) & (ys < cy + ch + cm + 2))
    for (a0, b0, a1, b1) in opt.get("boxes", []):
        m &= ~((xs >= a0) & (xs < a1) & (ys >= b0) & (ys < b1))
    for (bx, by, br) in BUBBLES:
        if abs(bx - (x + w / 2)) < 1 and abs(by - (y + h / 2)) < 1:
            continue          # the element is this drop
        m &= (xs + 0.5 - bx) ** 2 + (ys + 0.5 - by) ** 2 > (br + 5) ** 2
    px, py, xs, ys, wsub = px[m], py[m], xs[m], ys[m], wsub[m]
    ref = F.REF[ys, xs]
    M0 = start_material(name, rect)
    keys = list(PANEL_KEYS)
    if "--rimonly" in sys.argv:
        keys = [k for k in keys if k not in ("blur", "hazeA", "hazeAx", "hazeAy") and not k.startswith("lobe")]
    free = ["g", "gu", "gv", "b", "bu", "bv", "haze", "glow2", "glow", "line2", "inner", "outer", "oglow"]
    fixed = {}
    geo_keys = ("rx0", "rx1", "ry0", "ry1", "dr")
    cache = {}
    sel = np.ones(len(px), bool)

    def geo(P):
        rr = r if r < 0 else max(r + P.get("dr", 0), 0.5)
        rc = (x + P.get("rx0", 0), y + P.get("ry0", 0), w - P.get("rx0", 0) + P.get("rx1", 0),
              h - P.get("ry0", 0) + P.get("ry1", 0), rr)
        if rc not in cache:
            g = F.geometry(px, py, rc)
            cache.clear()
            cache[rc] = (g, F.project_dst(g), rc)
        return cache[rc]

    def run(P, mask=None):
        g, dst, rc = geo(P)
        M = F.apply_params(M0, {k: v for k, v in P.items() if k not in geo_keys})
        bg = refracted(px, py, g["s"], g["nx"], g["ny"], M, g)
        wts = (1 + 3 * np.exp(-np.abs(g["s"]) / 3)) * wsub
        if mask is not None:
            wts = wts * mask
        e, theta = solve_ridge(M, g, bg, dst, ref, wts, free)
        return M, g, dst, bg, e, theta, rc

    def loss(P):
        *_, e, theta, _ = run(P, sel)
        pen = 0.0
        for k in ("glow2", "glow", "inner", "outer", "line2", "haze"):
            t = theta[free.index(k)]
            pen += np.sum(np.maximum(t - 1, 0) ** 2 + np.maximum(-t, 0) ** 2)
        t = theta[free.index("g")]
        pen += np.sum(np.maximum(t - 1.1, 0) ** 2 + np.maximum(-t, 0) ** 2)
        M = F.apply_params(M0, {k: v for k, v in P.items() if k not in geo_keys})
        ah = F.weights(M, geo(P)[0])["ah"]
        pen += 50 * max(float(ah.max()) - 0.7, 0) ** 2      # haze never hides the background entirely
        return e + 1e-3 * pen

    def model_of(M, g, dst, bg, theta):
        out = np.zeros_like(ref)
        for c in range(3):
            cols, const = F.design(M, g, bg, dst, c)
            out[:, c] = const + sum(cols[k] * theta[free.index(k)][c] for k in free)
        return out

    P0 = {**F.flat_params(M0, keys), **{k: 0.0 for k in geo_keys if not (r < 0 and k == "dr")}}
    steps = {k: PANEL_STEPS.get(k.split("[")[0], 0.05) for k in P0}
    steps.update({k: 6.0 for k in P0 if k.startswith(("blob", "lobe")) and k.endswith("[2]")})
    steps.update({k: 0.2 for k in P0 if k.startswith("lobe") and k[-2] in "01"})
    bounds = {k: PANEL_BOUNDS[k] for k in P0 if k in PANEL_BOUNDS}
    bounds.update({k: (2.0, 600.0) for k in P0 if k.startswith(("blob", "lobe")) and k.endswith("[2]")})
    bounds.update({k: (-1.0, 1.0) for k in P0 if k.startswith("lobe") and k.endswith("[3]")})
    bounds.update({k: (-2.0, 2.0) for k in geo_keys})
    bounds["dr"] = (-8.0, 8.0)
    fresh = "--fresh" in sys.argv or not (ROOT / f"tools/fit-{name}.json").exists()
    if fresh and M0.get("shape", 0) < 1.5:
        g0, _, _ = geo(P0)
        pk = rim_peaks(g0, ref)
        if pk and pk["inner"]:
            trials = []
            for ip in pk["inner"]:
                Q = dict(P0)
                Q.update({"innerPos": float(ip), "innerSigma": 0.55, "innerAmp": 0.6, "innerPosX": 0.0})
                if "bandK" in Q:
                    Q.update({"bandK": 0.5, "bandEnd": float(ip), "bandSoft": 0.5})
                if pk["gap"] is not None:
                    Q.update({"line2Pos": float(min(max(pk["gap"], 0.5), 8.0)), "line2Sigma": 0.6, "line2Amp": 0.3})
                trials.append((loss(Q), ip, Q))
            trials.sort(key=lambda t: t[0])
            P0 = trials[0][2]
            print(f"{key}: rim peaks outer {pk['outer']:.2f} inner {pk['inner']} gap {pk['gap']}; start innerPos {trials[0][1]}", flush=True)
    # pass 1: short descent, then drop outliers (sparkles, glints, unmodelled bits)
    P, _ = F.descend(P0, steps, loss, rounds=max(rounds // 3, 4), bounds=bounds)
    M, g, dst, bg, e, theta, rc = run(P)
    err = np.abs(model_of(M, g, dst, bg, theta) - ref).mean(1)
    med = np.median(err)
    thr = max(0.045, med + 5 * np.median(np.abs(err - med)) * 1.4826)
    bad = np.zeros((H, W), bool)
    bad[ys[err > thr], xs[err > thr]] = True
    dil = bad.copy()
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            dil |= np.roll(np.roll(bad, dy, 0), dx, 1)
    sel[:] = ~dil[ys, xs]
    print(f"{key}: pass-1 rmse {np.sqrt(e) * 255:.2f}; outliers {np.mean(~sel) * 100:.1f}% (thr {thr * 255:.1f})", flush=True)
    P, best = F.descend(P, steps, loss, rounds=rounds, bounds=bounds)
    M, g, dst, bg, e, theta, rc = run(P, sel)
    model = model_of(M, g, dst, bg, theta)
    err = np.abs(model - ref).mean(1) * 255
    zones = {"outside": g["s"] < 0, "rim0-3": (g["s"] >= 0) & (g["s"] < 3), "rim3-12": (g["s"] >= 3) & (g["s"] < 12),
             "body": g["s"] >= 12}
    zmae = {k: round(float(err[z & sel].mean()), 2) for k, z in zones.items() if np.any(z & sel)}
    print(f"{key}: zone MAE {zmae}; all {err[sel].mean():.2f} (incl. outliers {err.mean():.2f})")
    # sheet: reference / model / residual x3 (zoom so the sheet stays readable)
    bx0, by0, bx1, by1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    z = max(1, min(3, int(900 // max(bx1 - bx0, 1))))
    full = F.REF[by0:by1, bx0:bx1].copy()
    mimg = full.copy()
    rimg = np.full_like(full, 0.5)
    mimg[ys - by0, xs - bx0] = model
    rimg[ys - by0, xs - bx0] = np.clip(0.5 + (ref - model) * 3, 0, 1)
    rimg[ys[~sel] - by0, xs[~sel] - bx0] = (1, 0, 1)
    ims = [Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize(((bx1 - bx0) * z, (by1 - by0) * z), Image.NEAREST)
           for a in (full, mimg, rimg)]
    sheet = Image.new("RGB", (ims[0].width, ims[0].height * 3 + 8), (255, 0, 255))
    for i, im in enumerate(ims):
        sheet.paste(im, (0, i * (ims[0].height + 4)))
    sheet.save(ROOT / f"loop/measure/fit-{name}.png")
    geo = {k: float(P[k]) for k in geo_keys if k in P}
    out = F.report(M, theta, free, fixed, {"rmse_w": float(np.sqrt(e) * 255), "zone_mae": zmae, "geometry": geo,
                                          "element": key, "rect": list(rc)})
    out["material"]["blur"] = float(M.get("blur", 0))
    (ROOT / f"tools/fit-{name}.json").write_text(json.dumps(out, indent=1))
    print(f"{key}: rmse_w {out['rmse_w']:.2f} geometry {({k: round(v, 2) for k, v in geo.items()})}")
    print({k: [round(v, 1) for v in vv] for k, vv in out["linear_0_255"].items()})
    return out


if __name__ == "__main__":
    rounds = int(sys.argv[sys.argv.index("--rounds") + 1]) if "--rounds" in sys.argv else 24
    for key in [a for a in sys.argv[1:] if a in ELEMENTS]:
        fit_element(key, rounds)
