#!/usr/bin/env python3
"""Diagnose exact pixel differences remaining in iter-01."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-01/wallpaper.png").convert("RGB"), dtype=np.float32)

e7 = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png").convert("RGB"), dtype=np.float32)
e7_cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-01/wallpaper-pill.png").convert("RGB"), dtype=np.float32)

# 1. Exact top/bottom rim row in e7 vs e7_cap at x=512
print("=== e7 vs iter-01 Pill vertical rim profile (x=512) ===")
for y in list(range(17, 36)) + list(range(122, 142)):
    r = e7[y, 512].mean()
    c = e7_cap[y, 512].mean()
    print(f"y={y:3d}: RefLum={r:5.1f} RGB={e7[y,512].astype(int)} | CapLum={c:5.1f} RGB={e7_cap[y,512].astype(int)}")

# 2. Magnifier check
g_ref = e7[35:125, 80:180].mean(axis=2)
g_cap = e7_cap[35:125, 80:180].mean(axis=2)
yr, xr = np.where(g_ref > 215)
yc, xc = np.where(g_cap > 215)
print(f"\nRef magnifier: x={80+xr.min()}..{80+xr.max()} (cx={80+(xr.min()+xr.max())/2:.1f}, w={xr.max()-xr.min()+1}), y={35+yr.min()}..{35+yr.max()} (cy={35+(yr.min()+yr.max())/2:.1f}, h={yr.max()-yr.min()+1})")
print(f"Cap magnifier: x={80+xc.min()}..{80+xc.max()} (cx={80+(xc.min()+xc.max())/2:.1f}, w={xc.max()-xc.min()+1}), y={35+yc.min()}..{35+yc.max()} (cy={35+(yc.min()+yc.max())/2:.1f}, h={yc.max()-yc.min()+1})")

# 3. Feather exact x range in ref vs cap
f_ref = ref[740:790, 100:240].mean(axis=2)
f_cap = cap[740:790, 100:240].mean(axis=2)
_, fxr = np.where(f_ref > 215)
_, fxc = np.where(f_cap > 215)
print(f"\nRef feather x: {100+fxr.min()}..{100+fxr.max()} (cx={100+(fxr.min()+fxr.max())/2:.1f})")
print(f"Cap feather x: {100+fxc.min()}..{100+fxc.max()} (cx={100+(fxc.min()+fxc.max())/2:.1f})")

# 4. Region RGB comparison
print("\n=== Region RGB check (Ref vs iter-01) ===")
for name, (ys, xs) in [
    ("search_bg_above", (slice(26, 38), slice(1060, 1380))),
    ("search_center", (slice(52, 74), slice(1150, 1320))),
    ("profile_inside", (slice(905, 970), slice(140, 280))),
    ("profile_above_grass", (slice(840, 880), slice(140, 280))),
    ("feature_card_right", (slice(195, 295), slice(1265, 1420))),
    ("feature_thumb", (slice(200, 285), slice(1155, 1235))),
    ("composer_top", (slice(110, 160), slice(430, 1050))),
    ("feed_lower", (slice(840, 980), slice(450, 1040))),
    ("footer", (slice(870, 960), slice(1140, 1430))),
]:
    print(f"{name:20s} | Ref={ref[ys,xs].mean(axis=(0,1)).round(1)} | Cap={cap[ys,xs].mean(axis=(0,1)).round(1)}")
