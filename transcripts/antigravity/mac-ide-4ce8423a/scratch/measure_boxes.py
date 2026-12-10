#!/usr/bin/env python3
"""Measure exact panel bounding boxes and water droplets / flares across reference.png."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
bg = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png").convert("RGB"), dtype=np.float32)
gray = ref.mean(axis=2)

def find_edge(arr_1d, start, end):
    # Find subpixel peak of bright rim or strong gradient
    seg = arr_1d[start:end]
    # Use bright rim peak relative to neighbors
    scores = np.array([seg[i] - 0.5*(seg[max(0,i-3)] + seg[min(len(seg)-1,i+3)]) for i in range(len(seg))])
    idx = int(np.argmax(scores))
    return start + idx, float(scores[idx])

panels = {
    "shell":    {"y_slice": 500, "x0": (375, 395), "x1": (1475, 1495), "x_slice": 750, "y0": (18, 34), "y1": (990, 1012)},
    "nav":      {"y_slice": 500, "x0": (20, 40),   "x1": (350, 370),   "x_slice": 200, "y0": (20, 36), "y1": (820, 842)},
    "profile":  {"y_slice": 935, "x0": (20, 42),   "x1": (352, 372),   "x_slice": 200, "y0": (878, 896), "y1": (980, 1000)},
    "composer": {"y_slice": 180, "x0": (390, 408), "x1": (1085, 1105), "x_slice": 750, "y0": (88, 108), "y1": (248, 268)},
    "feed":     {"y_slice": 500, "x0": (390, 408), "x1": (1085, 1105), "x_slice": 750, "y0": (264, 282), "y1": (990, 1010)},
    "sidebar":  {"y_slice": 500, "x0": (1100, 1120),"x1": (1455, 1475), "x_slice": 1290,"y0": (95, 112), "y1": (824, 842)},
    "footer":   {"y_slice": 910, "x0": (1100, 1120),"x1": (1455, 1475), "x_slice": 1290,"y0": (840, 858), "y1": (970, 990)},
}

print("=== Exact Panel Bounding Boxes ===")
for name, p in panels.items():
    x0, _ = find_edge(gray[p["y_slice"]], *p["x0"])
    x1, _ = find_edge(gray[p["y_slice"]], *p["x1"])
    y0, _ = find_edge(gray[:, p["x_slice"]], *p["y0"])
    y1, _ = find_edge(gray[:, p["x_slice"]], *p["y1"])
    print(f"{name:10s}: x={x0}..{x1} (w={x1-x0}), y={y0}..{y1} (h={y1-y0})")

# Find droplets/bubbles & flares via visual grid scan of high-contrast small circles
# Let's crop candidate regions into a droplet_check.png so we can verify every droplet visually!
ref_img = Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB")
crops = [
    ("nav_mid", (250, 210, 355, 315)),
    ("nav_low", (240, 620, 355, 725)),
    ("grass_left", (15, 750, 380, 1020)),
    ("right_margin", (1460, 180, 1535, 920)),
    ("right_top_card", (1390, 105, 1468, 220)),
    ("bottom_feed", (600, 920, 1020, 1024)),
]
sheet = Image.new("RGB", (900, 760), (15, 23, 42))
sheet.paste(ref_img.crop((250, 210, 355, 315)), (10, 10))
sheet.paste(ref_img.crop((240, 620, 355, 725)), (130, 10))
sheet.paste(ref_img.crop((1390, 105, 1468, 220)), (260, 10))
sheet.paste(ref_img.crop((15, 750, 380, 1020)), (10, 130))
sheet.paste(ref_img.crop((1460, 180, 1535, 920)), (400, 10))
sheet.paste(ref_img.crop((380, 920, 1095, 1024)), (10, 420))
sheet.save("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/droplets_check.png")
print("Saved droplets_check.png")
