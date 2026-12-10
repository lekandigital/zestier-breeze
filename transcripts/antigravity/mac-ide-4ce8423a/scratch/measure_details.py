#!/usr/bin/env python3
"""Measure exact centers of all icons, avatars, droplets, and lens flares in reference.png."""

from pathlib import Path
import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
gray = ref.mean(axis=2)

# 1. Left nav icons (x=50..120, y=40..730)
print("=== Nav Icons (x=50..130) ===")
col = gray[:, 60:115].max(axis=1)
nav_ys = []
for y in range(40, 730):
    if col[y] > 215 and (not nav_ys or y - nav_ys[-1][-1] > 18):
        # find connected bright blob y-range and x-range
        y0, y1 = y, y
        while y1 < 735 and gray[y1, 60:115].max() > 195:
            y1 += 1
        patch = gray[y0:y1, 55:125]
        ys, xs = np.where(patch > 200)
        cx = 55 + (xs.min() + xs.max()) / 2
        cy = y0 + (ys.min() + ys.max()) / 2
        w = xs.max() - xs.min() + 1
        h = ys.max() - ys.min() + 1
        nav_ys.append((round(cx, 1), round(cy, 1), int(w), int(h), y0, y1))
for i, item in enumerate(nav_ys):
    print(f"Nav {i:2d}: cx={item[0]:5.1f}, cy={item[1]:5.1f}, size={item[2]}x{item[3]} (y={item[4]}..{item[5]})")

# 2. Feather inside Compose button (x=120..220, y=740..795)
patch = gray[740:795, 120:220]
ys, xs = np.where(patch > 220)
print(f"\nFeather: cx={120 + (xs.min()+xs.max())/2:.1f}, cy={740 + (ys.min()+ys.max())/2:.1f}, size={xs.max()-xs.min()+1}x{ys.max()-ys.min()+1}")

# 3. Composer toolbar icons (y=198..232, x=495..820)
print("\n=== Composer 6 Toolbar Icons (dark on light) ===")
row_min = gray[198:232, :].min(axis=0)
# find x-clusters where intensity < 175
cx_list = []
x = 490
while x < 825:
    if row_min[x] < 175:
        x0 = x
        while x < 825 and row_min[x] < 185:
            x += 1
        if x - x0 > 6:
            p = gray[195:235, x0:x]
            ys, xs = np.where(p < 185)
            cx_list.append((round(x0 + (xs.min()+xs.max())/2, 1), round(195 + (ys.min()+ys.max())/2, 1), int(xs.max()-xs.min()+1), int(ys.max()-ys.min()+1)))
    x += 1
print("Composer icons:", cx_list)

# 4. Feed post action icons (5 icons along y=365..385, 535..555, 745..765)
print("\n=== Feed Action Icons ===")
for row_i, (y0, y1) in enumerate([(360, 390), (532, 562), (745, 775)]):
    rmin = gray[y0:y1, :].min(axis=0)
    icons = []
    x = 460
    while x < 1070:
        if rmin[x] < 175:
            x0 = x
            while x < 1070 and rmin[x] < 188:
                x += 1
            if x - x0 > 5:
                p = gray[y0:y1, x0:x]
                ys, xs = np.where(p < 185)
                icons.append((round(x0 + (xs.min()+xs.max())/2, 1), round(y0 + (ys.min()+ys.max())/2, 1), int(xs.max()-xs.min()+1), int(ys.max()-ys.min()+1)))
        x += 1
    print(f"Row {row_i}: {icons}")

# 5. Feed avatars (x=415..485)
print("\n=== Feed Avatars (x=415..485) ===")
for row_i, (y0, y1) in enumerate([(285, 360), (420, 495), (585, 660)]):
    p = gray[y0:y1, 415:485]
    # edge detection via gradient
    gx = np.abs(np.diff(p, axis=1, prepend=p[:, :1]))
    gy = np.abs(np.diff(p, axis=0, prepend=p[:1, :]))
    g = np.hypot(gx, gy)
    ys, xs = np.where(g > 5)
    print(f"Avatar {row_i}: x={415+xs.min()}..{415+xs.max()} (cx={415+(xs.min()+xs.max())/2:.1f}, w={xs.max()-xs.min()+1}), y={y0+ys.min()}..{y0+ys.max()} (cy={y0+(ys.min()+ys.max())/2:.1f}, h={ys.max()-ys.min()+1})")

# 6. Top shell starburst flare peaks (y=0..60)
print("\n=== Top Starburst Flares (y=0..60) ===")
top = gray[0:60, :]
max_cols = np.where(top.max(axis=0) > 248)[0]
clusters = []
for c in max_cols:
    if not clusters or c - clusters[-1][-1] > 15:
        clusters.append([c])
    else:
        clusters[-1].append(c)
for cl in clusters:
    sub = top[:, cl[0]:cl[-1]+1]
    ys, xs = np.where(sub == sub.max())
    print(f"Flare cluster x={cl[0]}..{cl[-1]}: peak=({cl[0]+xs.mean():.1f}, {ys.mean():.1f}) max={sub.max():.1f}")
