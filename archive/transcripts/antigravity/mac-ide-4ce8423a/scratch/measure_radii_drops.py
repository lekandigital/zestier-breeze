#!/usr/bin/env python3
"""Measure exact droplet centers/radii, flare locations, and panel corner radii."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
gray = ref.mean(axis=2)

# Find corner radius by tracing bright rim from straight top edge around top-left corner
# For a rounded rect at (x0, y0) with radius R, along diagonal or along top edge x where y shifts down by >2px
def measure_radius(name, x0, y0, max_r=60):
    # scan x from x0+max_r down toward x0, finding y peak near y0..y0+max_r
    # Specifically check at x = x0 + 2 (near left edge) where the top-left arc hits y = y0 + R - sqrt(R^2 - (R-2)^2)
    ys = []
    for dx in range(2, max_r):
        col = gray[y0-3:y0+max_r, x0+dx]
        pk = np.argmax(col) + y0 - 3
        ys.append((dx, int(pk - y0)))
    # R is approximately where dy drops to <= 1
    r_est = next((dx for dx, dy in ys if dy <= 1), max_r)
    print(f"{name:10s}: corner radius ~ {r_est} px (profile sample: {ys[:12]})")

measure_radius("shell", 383, 25, 55)
measure_radius("nav", 33, 27, 55)
measure_radius("profile", 31, 886, 55)
measure_radius("composer", 398, 96, 45)
measure_radius("feed", 398, 271, 45)
measure_radius("sidebar", 1109, 102, 45)
measure_radius("footer", 1109, 847, 45)
measure_radius("feat_card", 1128, 177, 40)
measure_radius("feat_thumb", 1141, 189, 35)

# Locate droplet bounding boxes in known search windows
print("\n=== Droplets (local contrast circles) ===")
windows = [
    ("nav_blue_dot", 285, 330, 240, 285),
    ("nav_mid_drop", 260, 310, 625, 675),
    ("nav_small_drop", 315, 345, 665, 695),
    ("grass_drop_1", 120, 170, 835, 880),
    ("grass_drop_2", 220, 260, 845, 885),
    ("right_drop_top", 1495, 1530, 200, 240),
    ("right_drop_mid", 1485, 1534, 345, 395),
    ("right_drop_tiny", 1492, 1515, 440, 465),
    ("right_drop_low", 1490, 1534, 845, 895),
    ("side_top_drop1", 1418, 1445, 118, 145),
    ("side_top_drop2", 1438, 1465, 140, 170),
    ("top_left_drop", 5, 35, 18, 48),
]
for name, x0, x1, y0, y1 in windows:
    p = gray[y0:y1, x0:x1]
    gx = np.abs(np.diff(p, axis=1, prepend=p[:,:1]))
    gy = np.abs(np.diff(p, axis=0, prepend=p[:1,:]))
    g = np.hypot(gx, gy)
    ys, xs = np.where(g > np.percentile(g, 82))
    print(f"{name:16s}: cx={x0+(xs.min()+xs.max())/2:6.1f}, cy={y0+(ys.min()+ys.max())/2:6.1f}, w={xs.max()-xs.min()+1:2d}, h={ys.max()-ys.min()+1:2d}")
