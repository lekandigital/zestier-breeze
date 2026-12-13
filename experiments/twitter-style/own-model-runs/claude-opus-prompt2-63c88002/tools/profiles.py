#!/usr/bin/env python3
"""Rim cross-sections, reference vs render, at 1x.

  python3 -I tools/profiles.py --render shots/full.png [--spec SPEC ...] [--plot out.png] [--rgb]

SPEC is  NAME:v:X0-X1:Y0-Y1  (vertical profile over y, averaged across x) or
         NAME:h:Y0-Y1:X0-X1  (horizontal profile over x, averaged across y).
Default specs cover the search pill: the straight top/bottom edges, both caps, the left
(flare-lit) part. Prints a table per spec and (with --plot) draws the L curves.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = [
    "mid:v:1150-1340:34-92",
    "left:v:1096-1112:34-92",
    "capL:h:60-66:1034-1080",
    "capR:h:60-66:1358-1404",
]


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)


def prof(img, spec):
    name, kind, a, b = spec.split(":")
    a0, a1 = map(int, a.split("-"))
    b0, b1 = map(int, b.split("-"))
    if kind == "v":   # a = x range (averaged), b = y range (profile)
        return name, np.arange(b0, b1), img[b0:b1, a0:a1].mean(1)
    return name, np.arange(b0, b1), img[a0:a1, b0:b1].mean(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", required=True)
    ap.add_argument("--spec", action="append")
    ap.add_argument("--plot", default="")
    ap.add_argument("--rgb", action="store_true")
    a = ap.parse_args()
    ref = load(ROOT / "reference/reference-full.png")
    ren = load(a.render)
    specs = a.spec or DEFAULT
    plots = []
    for s in specs:
        name, pos, pr = prof(ref, s)
        _, _, pn = prof(ren, s)
        Lr, Ln = pr.mean(-1), pn.mean(-1)
        print(f"== {name} ({s})  MAE {np.abs(pr - pn).mean():.2f}")
        for i, p in enumerate(pos):
            if a.rgb:
                print(f"{p:5d} ref {pr[i,0]:5.0f}{pr[i,1]:5.0f}{pr[i,2]:5.0f} | ren {pn[i,0]:5.0f}{pn[i,1]:5.0f}{pn[i,2]:5.0f} | dL {Ln[i]-Lr[i]:+6.1f}")
            else:
                print(f"{p:5d} ref L{Lr[i]:6.1f} ren L{Ln[i]:6.1f} dL {Ln[i]-Lr[i]:+6.1f}")
        plots.append((name, pos, pr, pn))
    if a.plot:
        W, H, pad = 520, 220, 30
        f = ImageFont.load_default()
        tiles = []
        for name, pos, pr, pn in plots:
            im = Image.new("RGB", (W, H), (24, 26, 30))
            d = ImageDraw.Draw(im)
            n = len(pos)
            def xy(i, v):
                return pad + i * (W - 2 * pad) / max(n - 1, 1), H - pad - (v / 255) * (H - 2 * pad)
            for c, col in ((0, (255, 90, 90)), (1, (90, 230, 90)), (2, (100, 150, 255))):
                d.line([xy(i, pr[i, c]) for i in range(n)], fill=col, width=1)
                d.line([xy(i, pn[i, c]) for i in range(n)], fill=tuple(int(v * 0.55) for v in col), width=3)
            for i in range(0, n, 5):
                x, _ = xy(i, 0)
                d.text((x - 6, H - pad + 4), str(pos[i]), fill=(160, 160, 160), font=f)
            d.text((6, 4), f"{name}: thin = reference, thick dim = render", fill=(220, 220, 220), font=f)
            tiles.append(im)
        sheet = Image.new("RGB", (W * 2 + 6, (H + 6) * ((len(tiles) + 1) // 2)), (40, 40, 40))
        for k, t in enumerate(tiles):
            sheet.paste(t, ((k % 2) * (W + 6), (k // 2) * (H + 6)))
        sheet.save(a.plot)
        print(a.plot)


if __name__ == "__main__":
    main()
