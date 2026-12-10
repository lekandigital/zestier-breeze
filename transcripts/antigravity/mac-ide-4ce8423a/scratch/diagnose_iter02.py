#!/usr/bin/env python3
"""Measure exact pixel differences in iter-02 across search pill, top frame, nav top, and profile."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-02/wallpaper.png").convert("RGB"), dtype=np.float32)

e7 = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png").convert("RGB"), dtype=np.float32)
e7_cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-02/wallpaper-pill.png").convert("RGB"), dtype=np.float32)

print("=== e7 Pill 2D grid (y=top_out, upper_face, mid_face, lower_face, bot_out) x (left_out, left_cap, mid_L, mid, mid_R, right_cap) ===")
for y_name, y in [("above_bg", 10), ("upper_rim", 22), ("upper_face", 44), ("mid_face", 81), ("lower_face", 118), ("lower_rim", 134), ("below_bg", 150)]:
    vals = []
    for x in [12, 65, 220, 512, 760, 955]:
        r = e7[y-2:y+3, x-4:x+5].mean(axis=(0, 1)).astype(int)
        c = e7_cap[y-2:y+3, x-4:x+5].mean(axis=(0, 1)).astype(int)
        vals.append(f"x{x}:R{tuple(int(v) for v in r)}/C{tuple(int(v) for v in c)}")
    print(f"{y_name:10s} | " + " | ".join(vals))

print("\n=== Top frame (y=36..88) horizontal RGB profile ===")
for x in [420, 550, 700, 840, 932, 1010, 1150, 1300]:
    r = ref[36:88, x-15:x+15].mean(axis=(0, 1)).astype(int)
    c = cap[36:88, x-15:x+15].mean(axis=(0, 1)).astype(int)
    print(f"x={x:4d}: Ref={r} | Cap={c}")

print("\n=== Nav top (y=35..115) horizontal RGB profile ===")
for x in [60, 140, 220, 315]:
    r = ref[35:110, x-15:x+15].mean(axis=(0, 1)).astype(int)
    c = cap[35:110, x-15:x+15].mean(axis=(0, 1)).astype(int)
    print(f"x={x:4d}: Ref={r} | Cap={c}")

print("\n=== Home gel pill (y=128..162) horizontal RGB profile ===")
for x in [120, 180, 240, 310]:
    r = ref[128:162, x-10:x+10].mean(axis=(0, 1)).astype(int)
    c = cap[128:162, x-10:x+10].mean(axis=(0, 1)).astype(int)
    print(f"x={x:4d}: Ref={r} | Cap={c}")
