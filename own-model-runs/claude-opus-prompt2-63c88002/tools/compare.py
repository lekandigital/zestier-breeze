#!/usr/bin/env python3
"""Comparison sheets and metrics for one loop iteration.

  python3 -I tools/compare.py --render shots/full.png [--checker shots/checker.png]
        [--css shots/css.png] [--out loop/iter-01] [--regions pill|all] [--note "..."]

Writes into --out:
  sheet-pill.jpg     reference pill (1024x162) / render crop (same fixed box, LANCZOS) /
                     |diff| x4 / checker crop / css crop
  sheet-regions.jpg  reference | render pairs, zoomed (one row per region)
  sheet-full.jpg     reference | render at 50%, and a |diff| heat map at 50%
  metrics.json       per-region MAE at 1x (render vs reference, and wallpaper vs reference)
and appends one row to loop/history.csv.
Metrics are computed at 1x against reference-full.png; the enlarged pill is for viewing.
"""
import argparse
import csv
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REF_FULL = ROOT / "reference/reference-full.png"
REF_PILL = ROOT / "reference/reference-pill.png"
WALL = ROOT / "assets/wallpaper.png"
# Box in reference-full.png that, enlarged to 1024x162, matches reference-pill.png
# (from the benchmark harness's reference-geometry.json).
PILL_BOX = (1034.45, 34.40, 372.63464337700253, 59.10251732944196)

# name: (x, y, w, h, zoom, weight). Weights follow the brief's priorities.
REGIONS = {
    "pill":          (1034, 34, 373, 60, 3, 40),
    "gear":          (1404, 32, 62, 62, 4, 4),
    "flare":         (820, 0, 260, 110, 2, 3),
    "frame-header":  (383, 25, 660, 72, 2, 3),
    "sidebar-top":   (18, 14, 362, 230, 2, 3),
    "sidebar-mid":   (18, 240, 362, 340, 1, 2),
    "sidebar-bot":   (14, 580, 370, 260, 2, 2),
    "account":       (14, 870, 370, 140, 2, 2),
    "composer":      (388, 84, 720, 186, 2, 3),
    "feed-row1":     (388, 262, 720, 160, 2, 3),
    "feed-mid":      (388, 420, 720, 380, 1, 2),
    "feed-bottom":   (388, 780, 720, 244, 1, 2),
    "right-top":     (1098, 88, 382, 250, 2, 3),
    "right-list":    (1098, 330, 382, 420, 1, 2),
    "right-bottom":  (1096, 740, 439, 284, 2, 2),
    "right-edge":    (1380, 0, 155, 520, 1, 1),
    "left-edge":     (0, 0, 40, 1024, 1, 1),
}
PILL_PAGE = ["pill", "gear", "flare", "frame-header"]


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)


def font(size=14):
    for f in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def pill_crop(img_arr):
    im = Image.fromarray(img_arr.clip(0, 255).astype(np.uint8))
    x, y, w, h = PILL_BOX
    return im.resize((1024, 162), Image.LANCZOS, box=(x, y, x + w, y + h))


def heat(diff, gain=4.0):
    d = np.clip(np.abs(diff).mean(-1) * gain, 0, 255) / 255.0
    r = np.clip(d * 3, 0, 1)
    g = np.clip(d * 3 - 1, 0, 1)
    b = np.clip(d * 3 - 2, 0, 1)
    return Image.fromarray((np.stack([r, g, b], -1) * 255).astype(np.uint8))


def labeled(img, text, f):
    pad = 18
    out = Image.new("RGB", (img.width, img.height + pad), (30, 32, 36))
    out.paste(img, (0, pad))
    ImageDraw.Draw(out).text((6, 2), text, fill=(235, 235, 235), font=f)
    return out


def stack(imgs, gap=6, bg=(30, 32, 36)):
    W = max(i.width for i in imgs)
    H = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    out = Image.new("RGB", (W, H), bg)
    y = 0
    for i in imgs:
        out.paste(i, (0, y))
        y += i.height + gap
    return out


def side(imgs, gap=6, bg=(30, 32, 36)):
    W = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    H = max(i.height for i in imgs)
    out = Image.new("RGB", (W, H), bg)
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", required=True)
    ap.add_argument("--checker")
    ap.add_argument("--css")
    ap.add_argument("--out", default="")
    ap.add_argument("--regions", default="all")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    out = Path(a.out) if a.out else ROOT / "loop" / time.strftime("iter-%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    f = font(14)
    ref = load(REF_FULL)
    wall = load(WALL)
    ren = load(a.render)
    names = PILL_PAGE if a.regions == "pill" else list(REGIONS)

    # ---- pill sheet
    rows = [labeled(Image.open(REF_PILL).convert("RGB"), "reference pill (1024x162)", f)]
    rp = pill_crop(ren)
    rows.append(labeled(rp, "render: same box, LANCZOS", f))
    refp = np.asarray(pill_crop(ref)).astype(np.float32)
    rows.append(labeled(heat(np.asarray(rp).astype(np.float32) - refp), "|render - reference| x4 (reference enlarged the same way)", f))
    if a.checker:
        rows.append(labeled(pill_crop(load(a.checker)), "checkerboard", f))
    if a.css:
        rows.append(labeled(pill_crop(load(a.css)), "CSS fallback", f))
    stack(rows).save(out / "sheet-pill.jpg", quality=90)

    # ---- region pairs + metrics
    metrics = {}
    pairs = []
    for n in names:
        x, y, w, h, z, wt = REGIONS[n]
        rr, re_, ww = ref[y:y + h, x:x + w], ren[y:y + h, x:x + w], wall[y:y + h, x:x + w]
        mae = float(np.abs(re_ - rr).mean())
        floor = float(np.abs(ww - rr).mean())
        metrics[n] = {"mae": round(mae, 2), "wall_vs_ref": round(floor, 2), "weight": wt}
        if n == "pill":
            continue
        t1 = Image.fromarray(rr.astype(np.uint8)).resize((w * z, h * z), Image.LANCZOS)
        t2 = Image.fromarray(re_.clip(0, 255).astype(np.uint8)).resize((w * z, h * z), Image.LANCZOS)
        pair = side([t1, t2])
        if pair.width > 1600:
            s = 1600 / pair.width
            pair = pair.resize((1600, int(pair.height * s)), Image.LANCZOS)
        pairs.append(labeled(pair, f"{n}: reference | render   MAE {mae:.1f}  (wallpaper vs ref {floor:.1f})", f))
    if pairs:
        stack(pairs).save(out / "sheet-regions.jpg", quality=88)

    # ---- full frame
    half = lambda arr: Image.fromarray(arr.clip(0, 255).astype(np.uint8)).resize((768, 512), Image.LANCZOS)
    top = side([labeled(half(ref), "reference", f), labeled(half(ren), "render", f)])
    hm = heat(ren - ref).resize((768, 512), Image.LANCZOS)
    hw = heat(wall - ref).resize((768, 512), Image.LANCZOS)
    bot = side([labeled(hm, "|render - reference| x4", f), labeled(hw, "|wallpaper - reference| x4 (plate floor)", f)])
    stack([top, bot]).save(out / "sheet-full.jpg", quality=88)

    total = sum(m["mae"] * m["weight"] for m in metrics.values()) / sum(m["weight"] for m in metrics.values())
    metrics["_weighted"] = round(total, 3)
    metrics["_note"] = a.note
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1))

    hist = ROOT / "loop" / "history.csv"
    new = not hist.exists()
    with hist.open("a", newline="") as fh:
        wr = csv.writer(fh)
        if new:
            wr.writerow(["time", "out", "weighted"] + list(REGIONS) + ["note"])
        wr.writerow([time.strftime("%H:%M:%S"), out.name, metrics["_weighted"]] + [metrics.get(n, {}).get("mae", "") for n in REGIONS] + [a.note])
    print(json.dumps({k: v["mae"] if isinstance(v, dict) else v for k, v in metrics.items()}))
    print(out)


if __name__ == "__main__":
    main()
