#!/usr/bin/env python3
"""Measure exact remaining positional & color offsets in iter-04."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-04/wallpaper.png").convert("RGB"), dtype=np.float32)

e7 = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png").convert("RGB"), dtype=np.float32)
e7_cap = np.asarray(Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-04/wallpaper-pill.png").convert("RGB"), dtype=np.float32)

# 1. Magnifier in e7
for lbl, img in [("Ref", e7), ("Cap", e7_cap)]:
    g = img[35:125, 80:180].mean(axis=2)
    ys, xs = np.where(g > 218)
    print(f"{lbl} magnifier: x={80+xs.min()}..{80+xs.max()} (cx={80+(xs.min()+xs.max())/2:.1f}, w={xs.max()-xs.min()+1}), y={35+ys.min()}..{35+ys.max()} (cy={35+(ys.min()+ys.max())/2:.1f}, h={ys.max()-ys.min()+1})")

# 2. Feather in Ref vs Cap
for lbl, img in [("Ref", ref), ("Cap", cap)]:
    p = img[738:786, 120:200].mean(axis=2)
    bg_m = np.median(p[:, :15])
    ys, xs = np.where(p - bg_m > 45)
    print(f"{lbl} feather: x={120+xs.min()}..{120+xs.max()} (cx={120+(xs.min()+xs.max())/2:.1f}, w={xs.max()-xs.min()+1}), y={738+ys.min()}..{738+ys.max()} (cy={738+(ys.min()+ys.max())/2:.1f}, h={ys.max()-ys.min()+1})")

# 3. Composer icons + Globe + Chevron (Ref vs Cap)
print("\n=== Composer Bar Icons (x=500..965, y=198..232) ===")
for lbl, img in [("Ref", ref), ("Cap", cap)]:
    g = img[198:232, :].mean(axis=2)
    rmin = g.min(axis=0)
    res = []
    x = 500
    while x < 968:
        if rmin[x] < 185:
            x0 = x
            while x < 968 and rmin[x] < 192:
                x += 1
            if x - x0 > 5:
                p = g[:, x0:x]
                ys, xs = np.where(p < 192)
                res.append((round(x0+(xs.min()+xs.max())/2, 1), round(198+(ys.min()+ys.max())/2, 1), int(xs.max()-xs.min()+1), int(ys.max()-ys.min()+1)))
        x += 1
    print(f"{lbl}: {res}")

# 4. Feed Row 0 action icons
print("\n=== Feed Row 0 Icons (y=362..394) ===")
for lbl, img in [("Ref", ref), ("Cap", cap)]:
    g = img[362:394, :].mean(axis=2)
    rmin = g.min(axis=0)
    res = []
    x = 485
    while x < 1065:
        if rmin[x] < 208:
            x0 = x
            while x < 1065 and rmin[x] < 214:
                x += 1
            if x - x0 > 6:
                p = g[:, x0:x]
                ys, xs = np.where(p < 214)
                res.append((round(x0+(xs.min()+xs.max())/2, 1), round(362+(ys.min()+ys.max())/2, 1), int(xs.max()-xs.min()+1), int(ys.max()-ys.min()+1)))
        x += 1
    print(f"{lbl}: {res}")

# 5. Profile RGB slices
print("\n=== Profile Pill RGB ===")
for name, xs in [("avatar_left", slice(62, 110)), ("mid", slice(150, 260)), ("right", slice(280, 345))]:
    print(f"{name:12s}: Ref={ref[910:965, xs].mean(axis=(0,1)).astype(int)} | Cap={cap[910:965, xs].mean(axis=(0,1)).astype(int)}")
