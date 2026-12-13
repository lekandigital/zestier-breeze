#!/usr/bin/env python3
"""Verify exact feather, active home pill, nav icons, and panel border coordinates vs iter-01."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-01/wallpaper.png").convert("RGB"), dtype=np.float32)

# Check feather exact pixels (luminance jump above local button bg)
for label, img in [("Ref", ref), ("Cap", cap)]:
    patch = img[740:792, 130:220].mean(axis=2)
    bg_med = np.median(patch[:, :15])
    ys, xs = np.where(patch - bg_med > 45)
    print(f"{label} feather: x={130+xs.min()}..{130+xs.max()} (cx={130+(xs.min()+xs.max())/2:.1f}, w={xs.max()-xs.min()+1}), y={740+ys.min()}..{740+ys.max()} (cy={740+(ys.min()+ys.max())/2:.1f}, h={ys.max()-ys.min()+1})")

# Check all 12 nav icon centers in Ref vs Cap
print("\n=== Nav icon vertical centers (Ref vs Cap) ===")
for name, y0, y1 in [
    ("Bird", 55, 98), ("Home", 128, 162), ("Search", 185, 220), ("Bell", 240, 272),
    ("Mail", 295, 330), ("Grok", 352, 388), ("Bookmark", 408, 446), ("List", 464, 500),
    ("People", 520, 560), ("X", 575, 610), ("User", 630, 668), ("More", 682, 722)
]:
    res = []
    for img in (ref, cap):
        p = img[y0:y1, 65:115].mean(axis=2)
        bg_med = np.median(img[y0:y1, 120:135].mean(axis=2))
        ys, xs = np.where(p - bg_med > 40)
        if len(xs):
            res.append(f"cx={65+(xs.min()+xs.max())/2:5.1f},cy={y0+(ys.min()+ys.max())/2:5.1f}({xs.max()-xs.min()+1}x{ys.max()-ys.min()+1})")
        else:
            res.append("NONE")
    print(f"{name:10s}: Ref=({res[0]}) | Cap=({res[1]})")
