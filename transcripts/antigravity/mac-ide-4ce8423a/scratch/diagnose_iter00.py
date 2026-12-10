#!/usr/bin/env python3
"""Compare iter-00 RGB profiles directly against reference.png and e7-glass-pill-search-bar.png."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
bg = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/aero-bg.png").convert("RGB"), dtype=np.float32)
cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-00/wallpaper.png").convert("RGB"), dtype=np.float32)

e7 = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png").convert("RGB"), dtype=np.float32)
e7_cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-00/wallpaper-pill.png").convert("RGB"), dtype=np.float32)

print("=== Mean RGB comparison by region (Ref vs Cap vs RawBg) ===")
regions = {
    "shell_top_left": (slice(35, 85), slice(420, 620)),
    "shell_top_mid": (slice(35, 85), slice(800, 1000)),
    "search_bg_above": (slice(26, 38), slice(1060, 1380)),
    "search_pill_center": (slice(52, 74), slice(1150, 1320)),
    "composer_top": (slice(110, 160), slice(430, 1050)),
    "composer_bot": (slice(195, 245), slice(430, 820)),
    "feed_row0": (slice(290, 380), slice(500, 1000)),
    "feed_row2": (slice(600, 740), slice(500, 1000)),
    "feed_lower": (slice(840, 980), slice(450, 1040)),
    "sidebar_mid": (slice(360, 620), slice(1140, 1420)),
    "feature_card": (slice(195, 295), slice(1260, 1420)),
    "feature_thumb": (slice(200, 285), slice(1155, 1235)),
    "footer": (slice(870, 960), slice(1140, 1430)),
    "profile": (slice(905, 970), slice(140, 280)),
    "nav_mid": (slice(220, 420), slice(140, 320)),
    "nav_bot": (slice(620, 710), slice(140, 320)),
}
for name, (ys, xs) in regions.items():
    r = ref[ys, xs].mean(axis=(0, 1)).round(1)
    c = cap[ys, xs].mean(axis=(0, 1)).round(1)
    b = bg[ys, xs].mean(axis=(0, 1)).round(1)
    print(f"{name:18s} | Ref={r} | Cap={c} | RawBg={b}")

print("\n=== e7 Pill face horizontal RGB profile (y=70..92 mean) ===")
for x in [80, 200, 350, 512, 700, 860, 955]:
    r = e7[70:92, x-5:x+5].mean(axis=(0, 1)).round(1)
    c = e7_cap[70:92, x-5:x+5].mean(axis=(0, 1)).round(1)
    print(f"x={x:3d}: Ref={r} | Cap={c}")

print("\n=== e7 Magnifier ring geometry ===")
# Check bright pixels (>215) in magnifier box x=80..180, y=35..125
g_ref = e7[35:125, 80:180].mean(axis=2)
g_cap = e7_cap[35:125, 80:180].mean(axis=2)
yr, xr = np.where(g_ref > 215)
yc, xc = np.where(g_cap > 215)
print(f"Ref magnifier: x={80+xr.min()}..{80+xr.max()} (cx={80+(xr.min()+xr.max())/2:.1f}, w={xr.max()-xr.min()+1}), y={35+yr.min()}..{35+yr.max()} (cy={35+(yr.min()+yr.max())/2:.1f}, h={yr.max()-yr.min()+1})")
print(f"Cap magnifier: x={80+xc.min()}..{80+xc.max()} (cx={80+(xc.min()+xc.max())/2:.1f}, w={xc.max()-xc.min()+1}), y={35+yc.min()}..{35+yc.max()} (cy={35+(yc.min()+yc.max())/2:.1f}, h={yc.max()-yc.min()+1})")
