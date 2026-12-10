#!/usr/bin/env python3
"""Check exact border alignments, nav cloud vs aero-bg, feather pixels, and e7 pill details in iter-03."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
bg = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png").convert("RGB"), dtype=np.float32)
cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-03/wallpaper.png").convert("RGB"), dtype=np.float32)

def edge_x(img, y, x0, x1):
    g = img[y, x0:x1].mean(axis=1)
    return x0 + int(np.argmax(g - 0.5*(np.roll(g, 2) + np.roll(g, -2))))

def edge_y(img, x, y0, y1):
    g = img[y0:y1, x].mean(axis=1)
    return y0 + int(np.argmax(g - 0.5*(np.roll(g, 2) + np.roll(g, -2))))

print("=== Border Peak Alignment (Ref vs Cap) ===")
checks = [
    ("shell L (y=500)", edge_x, 500, 375, 392),
    ("shell R (y=500)", edge_x, 500, 1476, 1495),
    ("shell T (x=750)", edge_y, 750, 18, 35),
    ("shell B (x=750)", edge_y, 750, 992, 1012),
    ("nav L (y=500)", edge_x, 500, 22, 38),
    ("nav R (y=500)", edge_x, 500, 352, 370),
    ("nav T (x=200)", edge_y, 200, 20, 38),
    ("nav B (x=200)", edge_y, 200, 822, 842),
    ("profile L (y=935)", edge_x, 935, 22, 38),
    ("profile R (y=935)", edge_x, 935, 352, 370),
    ("profile T (x=200)", edge_y, 200, 878, 896),
    ("profile B (x=200)", edge_y, 200, 980, 1000),
    ("comp L (y=180)", edge_x, 180, 390, 408),
    ("comp R (y=180)", edge_x, 180, 1085, 1105),
    ("comp T (x=750)", edge_y, 750, 88, 108),
    ("comp B (x=750)", edge_y, 750, 248, 268),
    ("feed L (y=500)", edge_x, 500, 390, 408),
    ("feed R (y=500)", edge_x, 500, 1085, 1105),
    ("feed T (x=750)", edge_y, 750, 264, 282),
    ("feed B (x=750)", edge_y, 750, 990, 1010),
    ("side L (y=500)", edge_x, 500, 1100, 1120),
    ("side R (y=500)", edge_x, 500, 1455, 1475),
    ("side T (x=1290)", edge_y, 1290, 95, 112),
    ("side B (x=1290)", edge_y, 1290, 824, 842),
]
for name, fn, a, b, c in checks:
    print(f"{name:18s}: Ref={fn(ref, a, b, c):4d} | Cap={fn(cap, a, b, c):4d}")

# Check why nav cloud differs (Ref vs RawBg inside nav x=120..300, y=180..500)
print("\n=== Nav cloud check (Ref vs RawBg at x=120..260) ===")
for y in [180, 260, 340, 420, 500]:
    r = ref[y-15:y+15, 120:260].mean(axis=(0, 1)).astype(int)
    b = bg[y-15:y+15, 120:260].mean(axis=(0, 1)).astype(int)
    print(f"y={y:3d}: Ref={r} | RawBg={b} | Diff={(r-b)}")

# Check feather zoomed pixels
ref_img = Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB")
cap_img = Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-03/wallpaper.png").convert("RGB")
cmp = Image.new("RGB", (400, 160), (15, 23, 42))
cmp.paste(ref_img.crop((50, 730, 335, 800)), (10, 5))
cmp.paste(cap_img.crop((50, 730, 335, 800)), (10, 82))
cmp.save("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/feather_cmp.png")
print("Saved feather_cmp.png")
