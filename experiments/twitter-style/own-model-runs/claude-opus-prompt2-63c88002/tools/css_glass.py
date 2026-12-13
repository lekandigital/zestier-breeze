#!/usr/bin/env python3
"""Generate the CSS-glass fallback from the WebGL materials, so the two modes share one set of
numbers. Rewrites the block between  /* <css-glass:generated> */  and  /* </css-glass:generated> */
in css/aero.css.

  python3 -I tools/css_glass.py

Mapping (WebGL -> CSS; refraction has no CSS equivalent and is left out):
  body  bg*gain + bias(u,v)   -> backdrop-filter blur()/brightness() under one tinted gradient layer.
        The layer (alpha a, colours C_top, C_bottom) and the brightness k are solved so that, over
        the wallpaper's mean colour under the element's top and bottom quarters,
        k*(1-a)*bg + a*C = bg*gain + bias  exactly; when a negative bias would need C < 0 the
        effective transmission k*(1-a) is lowered instead.
  haze  mix(body, haze, ah)   -> haze-coloured layers (lobes as radial gradients, the linear part as a gradient)
  outer line, top sheen, bottom glow, dark ring, outer glow (additive -> white), drop shadow -> box-shadow
  inner line, second line     -> ::before / ::after rings (border on an inset box, radius reduced by the inset)
"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
WALL = np.asarray(Image.open(ROOT / "assets/wallpaper.png").convert("RGB")).astype(np.float64)
BOXES = json.loads((ROOT / "tools/boxes.json").read_text())
_JS = json.loads(subprocess.run(
    ["node", "-e", "import('./js/materials.js').then(m => process.stdout.write(JSON.stringify("
                   "{light: m.MATERIALS, dark: m.MATERIALS_DARK, grade: m.BG_GRADE_DARK})))"],
    cwd=ROOT, capture_output=True, text=True, check=True).stdout)
MATS = _JS["light"]
WALL_LIGHT = WALL
# the dark theme's plate: the wallpaper graded as the renderer's background pass does (mul, add)
WALL_DARK = np.clip(WALL * np.array(_JS["grade"]["mul"]) + 255 * np.array(_JS["grade"]["add"]), 0, 255)


def n(v, d=3):
    r = round(float(v), d)
    return int(r) if r == int(r) else r


def rgba(c, a):
    c = [int(round(min(255, max(0, x)))) for x in c]
    return f"rgba({c[0]}, {c[1]}, {c[2]}, {n(min(1, max(0, a)))})"


def bg_mean(els, v0, v1):
    """Mean wallpaper colour over the elements' rows between v0..v1 (element coords -1..1)."""
    acc, cnt = np.zeros(3), 0
    for g in els:
        x, y, w, h = g["rect"]
        ya, yb = int(y + (v0 + 1) / 2 * h), int(y + (v1 + 1) / 2 * h)
        xa, xb = int(max(x, 0)), int(min(x + w, WALL.shape[1]))
        ya, yb = max(ya, 0), min(max(yb, ya + 1), WALL.shape[0])
        if xb <= xa or yb <= ya:
            continue
        blk = WALL[ya:yb, xa:xb].reshape(-1, 3)
        acc += blk.sum(0)
        cnt += len(blk)
    return acc / max(cnt, 1)


def body(m, els):
    """Per end (top and bottom quarters): target T = bg*(gain + gainV*v) + bias + biasV*v. CSS gives
    k*(1-a_e)*bg + a_e*C_e, one brightness k for the element and a gradient layer whose colour AND alpha change
    from top to bottom, so the transmission can follow gainV (a frosted feed showing more grass at its foot)."""
    g0 = np.array(m["gain"], float)
    gV = np.array(m.get("gainV", [0, 0, 0]), float)
    bias = lambda v: np.array(m["bias"]) + np.array(m["biasV"]) * v
    ends = []
    for v0, v1, v in ((-1, -0.5, -0.75), (0.5, 1, 0.75)):
        bg = bg_mean(els, v0, v1)
        gv = g0 + gV * v
        T = bg * gv + bias(v)
        # effective transmission: as close to the mean gain as non-negative colours allow
        # (channels with little background light, e.g. red in the blue sky, cannot bound it reliably:
        #  they only get their colour clamped at 0)
        t = float(np.mean(np.maximum(gv, 0)))
        ok = bg > 40
        if ok.any():
            t = min(t, float(np.min(np.maximum(T[ok], 0) / bg[ok])))
        t = max(t, 0.0)
        need = float(np.max(T - bg * t))
        ends.append((bg, T, t, need))
    k = max(t / (1 - min(max(need / 255, 0.02), 0.97)) for bg, T, t, need in ends)
    k = min(max(k, 1e-3), 1.2)          # keep brightness() <= 1.2 (no clipped backdrop)
    stops = []
    for bg, T, t, need in ends:
        a = min(max(1 - t / k, need / 255, 0.02), 0.97)
        te = k * (1 - a)
        stops.append(rgba(np.clip((T - bg * te) / a, 0, 255), a))
    layer = f"linear-gradient(180deg, {stops[0]}, {stops[1]})"
    return [layer], k


def haze(m):
    out = []
    for L in (m["lobe"], m["lobe2"]):
        if L[3] > 0.02:
            out.append(f"radial-gradient(circle {n(L[2], 1)}px at {n(50 + 50 * L[0], 1)}% {n(50 + 50 * L[1], 1)}%, "
                       f"{rgba(m['haze'], L[3])}, {rgba(m['haze'], 0)})")
    a0, ax, ay = m["hazeA"], m["hazeAx"], m["hazeAy"]
    cl = lambda v: min(1, max(0, v))
    if abs(ax) > 0.02 or abs(ay) > 0.02:
        if abs(ax) >= abs(ay):
            out.append(f"linear-gradient(90deg, {rgba(m['haze'], cl(a0 - ax))}, {rgba(m['haze'], cl(a0 + ax))})")
        else:
            out.append(f"linear-gradient(180deg, {rgba(m['haze'], cl(a0 - ay))}, {rgba(m['haze'], cl(a0 + ay))})")
    elif a0 > 0.02:
        out.append(f"linear-gradient({rgba(m['haze'], cl(a0))}, {rgba(m['haze'], cl(a0))})")
    return out


def shadows(m):
    sh = [f"inset 0 0 0 {n(max(m['outerB'], 0.6), 2)}px {rgba(m['outer'], min(max(m['outerAmp'], 0), 1))}"]
    if m["glow2Amp"] > 0.02:
        d = max(m["glow2Decay"], 1)
        sh.append(f"inset 0 {n(m['glow2Offset'] + d * 0.6, 1)}px {n(d * 1.4, 1)}px -{n(d * 0.6, 1)}px "
                  f"{rgba(m['glow2'], min(m['glow2Amp'], 1) * 0.8)}")
    if m["glowAmp"] > 0.02:
        d = max(m["glowDecay"], 1)
        sh.append(f"inset 0 -{n(m['glowOffset'] + d * 0.6, 1)}px {n(d * 1.4, 1)}px -{n(d * 0.6, 1)}px "
                  f"{rgba(m['glow'], min(m['glowAmp'], 1) * 0.8)}")
    if m["dark"] > 0.005:
        sh.append(f"0 0 0 {n(m['darkStart'] + m['darkW'], 2)}px rgba(0, 20, 60, {n(m['dark'])})")
    og = float(np.mean(m["oglow"])) * m["oglowAmp"]
    if og > 4:     # additive outer glow: a white glow of the same strength
        sh.append(f"0 0 {n(2 * m['oglowDecay'], 1)}px rgba(255, 255, 255, {n(min(og / 255, 0.6))})")
    if m["shadow"][0] > 0:
        sh.append(f"0 {n(m['shadow'][1], 1)}px {n(m['shadow'][2], 1)}px rgba(0, 20, 60, {n(m['shadow'][0])})")
    return sh


def ring(sel, pos, sigma, color, amp, radius_for):
    w = min(max(2 * sigma, 0.8), 3)
    inset = max(pos - w / 2, 0)
    return (f"{sel} {{ content: \"\"; position: absolute; inset: {n(inset, 2)}px; pointer-events: none;\n"
            f"  border: {n(w, 2)}px solid {rgba(color, min(max(amp, 0), 1) * 0.85)}; border-radius: {radius_for(inset)}; }}")


def main():
    global WALL
    out = ["/* <css-glass:generated> by tools/css_glass.py from js/materials.js: do not edit by hand */"]
    used = []
    for g in BOXES["glass"]:
        if g["glass"] not in used:
            used.append(g["glass"])
    for theme, mats, prefix, wall in (("light", _JS["light"], "html", WALL_LIGHT), ("dark", _JS["dark"], "html.theme-dark", WALL_DARK)):
        WALL = wall
        out.append(f"/* {theme} */")
        emit(out, used, mats, prefix)
    out.append("/* </css-glass:generated> */")
    p = ROOT / "css/aero.css"
    css = p.read_text()
    block = "\n".join(out)
    pat = re.compile(r"/\* <css-glass:generated>.*?</css-glass:generated> \*/", re.S)
    if pat.search(css):
        css = pat.sub(lambda _: block, css)
    else:
        anchor = "html.webgl-glass .glass {"
        css = css.replace(anchor, block + "\n" + anchor, 1)
    p.write_text(css)
    print(f"css-glass: {len(used)} materials x 2 themes -> css/aero.css")


def emit(out, used, mats, prefix):
    for name in used:
        m = mats.get(name)
        if not m:
            continue
        els = [g for g in BOXES["glass"] if g["glass"] == name]
        sel = f'{prefix}:not(.webgl-glass) [data-glass="{name}"]'
        layers, k = body(m, els)
        blur = 0 if m["blur"] <= 0 else 2.5 * m["blur"] if m["blur"] <= 1 else 2.5 + 7.5 * min(m["blur"] - 1, 1)
        filt = f"blur({n(blur, 1)}px) brightness({n(k)})" + (f" saturate({n(m['sat'])})" if m["sat"] != 1 else "")
        out.append(f"{sel} {{")
        out.append("  background: " + ",\n    ".join(haze(m) + layers) + ";")
        out.append(f"  -webkit-backdrop-filter: {filt}; backdrop-filter: {filt};")
        out.append("  box-shadow: " + ",\n    ".join(shadows(m)) + ";")
        out.append("}")
        radii = {g["radius"] for g in els}
        r0 = next(iter(radii))

        def radius_for(inset, radii=radii, r0=r0):
            if len(radii) == 1 and r0.endswith("px"):
                return f"{n(max(float(r0[:-2]) - inset, 0), 2)}px"
            return "50%"
        if m["innerAmp"] > 0.04:
            out.append(ring(f"{sel}::before", m["innerPos"], m["innerSigma"], m["inner"], m["innerAmp"], radius_for))
        if m["line2Amp"] > 0.04:
            out.append(ring(f"{sel}::after", m["line2Pos"], m["line2Sigma"], m["line2"], m["line2Amp"], radius_for))


if __name__ == "__main__":
    main()
