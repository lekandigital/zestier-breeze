#!/usr/bin/env python3
"""Measuring helpers for the reference (or any 1535x1024 frame).

  python3 -I tools/measure.py peaks row Y [X0 X1] [--prom 20] [--src ref|wall|PATH]
  python3 -I tools/measure.py peaks col X [Y0 Y1] [--prom 20] [--src ...]
  python3 -I tools/measure.py values row Y X0 X1 [--src ...]     # RGB + L per pixel
  python3 -I tools/measure.py values col X Y0 Y1 [--src ...]
  python3 -I tools/measure.py crop X Y W H [--zoom 6] [--out f.png] [--src ...] [--grid 10]
  python3 -I tools/measure.py pair X Y W H [--zoom 4] [--out f.png] [--render PATH]   # ref | render | wall

Coordinates are reference pixels (1x, origin top-left).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference/reference-full.png"
WALL = ROOT / "assets/wallpaper.png"


def load(src):
    p = {"ref": REF, "wall": WALL}.get(src, src)
    return np.asarray(Image.open(p).convert("RGB")).astype(float)


def opt(args, name, default):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return type(default)(v) if default is not None else v
    return default


def peaks(arr, prom=20, win=4):
    out = []
    for i in range(win, len(arr) - win):
        v = arr[i]
        if v == arr[i - win:i + win + 1].max():
            base = min(arr[i - win:i].min(), arr[i + 1:i + win + 1].min())
            if v - base >= prom:
                out.append((i, int(v), int(v - base)))
    merged = []
    for p in out:
        if merged and p[0] - merged[-1][0] <= 2:
            if p[1] > merged[-1][1]:
                merged[-1] = p
        else:
            merged.append(p)
    return merged


def zoom_crop(img, x, y, w, h, z, grid=0):
    c = Image.fromarray(img[y:y + h, x:x + w].clip(0, 255).astype(np.uint8))
    c = c.resize((w * z, h * z), Image.NEAREST)
    if grid:
        d = ImageDraw.Draw(c)
        for gx in range(0, w, grid):
            d.line([(gx * z, 0), (gx * z, 4)], fill=(255, 0, 255))
        for gy in range(0, h, grid):
            d.line([(0, gy * z), (4, gy * z)], fill=(255, 0, 255))
    return c


def main():
    args = sys.argv[1:]
    src = opt(args, "--src", "ref")
    prom = opt(args, "--prom", 20)
    zoom = opt(args, "--zoom", 6)
    out = opt(args, "--out", "")
    grid = opt(args, "--grid", 0)
    render = opt(args, "--render", "")
    cmd = args[0]
    if cmd in ("peaks", "values"):
        img = load(src)
        L = img.mean(-1)
        axis, k = args[1], int(args[2])
        if axis == "row":
            a0, a1 = (int(args[3]), int(args[4])) if len(args) > 4 else (0, img.shape[1])
            line, rgb = L[k, a0:a1], img[k, a0:a1]
        else:
            a0, a1 = (int(args[3]), int(args[4])) if len(args) > 4 else (0, img.shape[0])
            line, rgb = L[a0:a1, k], img[a0:a1, k]
        if cmd == "peaks":
            print(" ".join(f"{a0 + i}({v}/{p})" for i, v, p in peaks(line, prom)))
        else:
            for i in range(len(line)):
                r, g, b = rgb[i]
                print(f"{a0 + i:5d}  {int(r):3d} {int(g):3d} {int(b):3d}  L{int(line[i]):3d}")
    elif cmd == "crop":
        x, y, w, h = map(int, args[1:5])
        img = load(src)
        c = zoom_crop(img, x, y, w, h, zoom, grid)
        c.save(out or f"/tmp/crop_{x}_{y}.png")
        print(out)
    elif cmd == "pair":
        x, y, w, h = map(int, args[1:5])
        imgs = [load("ref")]
        if render:
            imgs.append(load(render))
        imgs.append(load("wall"))
        tiles = [zoom_crop(im, x, y, w, h, zoom, grid) for im in imgs]
        W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
        sheet = Image.new("RGB", (W, tiles[0].height), (40, 40, 40))
        ox = 0
        for t in tiles:
            sheet.paste(t, (ox, 0))
            ox += t.width + 8
        sheet.save(out)
        print(out)


if __name__ == "__main__":
    main()
