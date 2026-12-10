#!/usr/bin/env python3
"""Glyph bounding boxes: reference vs render, for every content box in tools/boxes.json.

  python3 -I tools/icon_boxes.py [shots/full.png]

A pixel belongs to the glyph when its colour differs from the local background (median of the
search window's border) by more than a threshold; the box is the extent of those pixels.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REF = np.asarray(Image.open(ROOT / "reference/reference-full.png").convert("RGB")).astype(float)
REN = np.asarray(Image.open(ROOT / (sys.argv[1] if len(sys.argv) > 1 else "shots/full.png")).convert("RGB")).astype(float)
BOX = json.loads((ROOT / "tools/boxes.json").read_text())


def glyph_box(img, x, y, w, h, pad=7, thr=45):
    x0, y0 = int(x - pad), int(y - pad)
    x1, y1 = int(x + w + pad), int(y + h + pad)
    win = img[y0:y1, x0:x1]
    border = np.concatenate([win[0], win[-1], win[:, 0], win[:, -1]])
    bg = np.median(border, 0)
    d = np.sqrt(((win - bg) ** 2).sum(-1))
    m = d > thr
    if m.sum() < 4:
        return None
    ys, xs = np.nonzero(m)
    # centroid weighted by contrast, box from the 1st..99th percentile of glyph pixels
    wgt = d[m]
    cx, cy = (xs * wgt).sum() / wgt.sum() + x0 + 0.5, (ys * wgt).sum() / wgt.sum() + y0 + 0.5
    return (xs.min() + x0, ys.min() + y0, xs.max() - xs.min() + 1, ys.max() - ys.min() + 1, cx, cy)


rows = []
for c in BOX["content"]:
    if c["tag"] not in ("svg",):
        continue
    x, y, w, h = c["rect"]
    a, b = glyph_box(REF, x, y, w, h), glyph_box(REN, x, y, w, h)
    if a is None or b is None:
        print(f"{c['cls']:<16} {x:6.0f} {y:6.0f}  (no glyph found: ref {a is not None}, render {b is not None})")
        continue
    print(f"{str(c['cls'])[:16]:<16} box ({x:.0f},{y:.0f},{w:.0f}x{h:.0f})  ref {a[2]:3d}x{a[3]:<3d} c({a[4]:7.1f},{a[5]:6.1f})"
          f"  render {b[2]:3d}x{b[3]:<3d} c({b[4]:7.1f},{b[5]:6.1f})  scale {a[2] / b[2]:.2f},{a[3] / b[3]:.2f}"
          f"  shift {a[4] - b[4]:+.1f},{a[5] - b[5]:+.1f}")
