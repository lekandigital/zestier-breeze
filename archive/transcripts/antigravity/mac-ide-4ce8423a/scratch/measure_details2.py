#!/usr/bin/env python3
"""Measure remaining exact icon positions, panel boundaries, corner radii, droplets, and color values."""

import numpy as np
from PIL import Image

ref = np.asarray(Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB"), dtype=np.float32)
gray = ref.mean(axis=2)

# Save a zoomed reference guide of key icon/feature patches for direct visual inspection
strips = Image.new("RGB", (600, 900), (15, 23, 42))
# 1. Nav column (x=20..370, y=20..840) scaled or cropped: top half & bottom half
ref_img = Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB")
strips.paste(ref_img.crop((50, 40, 130, 725)), (10, 10))        # Nav icons
strips.paste(ref_img.crop((30, 118, 355, 175)), (110, 10))      # Home pill
strips.paste(ref_img.crop((30, 735, 355, 805)), (110, 80))      # Compose pill
strips.paste(ref_img.crop((25, 880, 365, 995)), (110, 165))     # Profile pill
strips.paste(ref_img.crop((490, 185, 1085, 245)), (10, 720))    # Composer bottom bar
strips.paste(ref_img.crop((1395, 32, 1468, 92)), (110, 300))    # Gear button
strips.paste(ref_img.crop((1390, 755, 1455, 820)), (200, 300))  # Show-more button
strips.paste(ref_img.crop((485, 360, 1070, 400)), (10, 790))    # Feed actions
strips.paste(ref_img.crop((1120, 170, 1455, 320)), (110, 380))  # Right feature card
strips.save("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/ref_details.png")

# Measure nav icon vertical slices precisely around x=65..112
print("=== Precise Nav Icons vertical bounds (x=65..112) ===")
for name, y0, y1 in [
    ("Bird", 55, 98), ("Home", 128, 162), ("Search", 185, 220), ("Bell", 240, 272),
    ("Mail", 295, 330), ("Grok", 352, 388), ("Bookmark", 408, 446), ("List", 464, 500),
    ("People", 520, 560), ("X", 575, 610), ("User", 630, 668), ("More", 682, 722)
]:
    p = gray[y0:y1, 65:112]
    # subtract local median background per row
    bg_est = np.percentile(gray[y0:y1, 118:135], 50)
    mask = (p - bg_est) > 35
    if mask.any():
        ys, xs = np.where(mask)
        print(f"{name:10s}: cx={65+(xs.min()+xs.max())/2:5.1f}, cy={y0+(ys.min()+ys.max())/2:5.1f}, w={xs.max()-xs.min()+1:2d}, h={ys.max()-ys.min()+1:2d}")
    else:
        print(f"{name:10s}: not found above bg {bg_est:.1f}")

# Measure Bars icon in Feed Row 0 (x=870..935, y=365..395)
p = gray[365:395, 870:935]
ys, xs = np.where(p < 205)
print(f"\nFeed Bars icon: cx={870+(xs.min()+xs.max())/2:.1f}, cy={365+(ys.min()+ys.max())/2:.1f}, w={xs.max()-xs.min()+1}, h={ys.max()-ys.min()+1}")

# Measure ... dots in feed rows and sidebar and profile
print("\n=== Dots (...) centers ===")
for name, x0, x1, y0, y1, dark in [
    ("Feed 0", 1045, 1085, 290, 315, True),
    ("Feed 1", 1045, 1085, 425, 450, True),
    ("Feed 2", 1045, 1085, 590, 615, True),
    ("Feed 3", 1045, 1085, 800, 825, True),
    ("Side 0", 1410, 1455, 330, 355, True),
    ("Side 1", 1410, 1455, 430, 458, True),
    ("Side 2", 1410, 1455, 535, 565, True),
    ("Side 3", 1410, 1455, 645, 675, True),
    ("Profile", 300, 345, 920, 955, False),
]:
    p = gray[y0:y1, x0:x1]
    if dark:
        ys, xs = np.where(p < p.mean() - 25)
    else:
        ys, xs = np.where(p > p.mean() + 45)
    if len(xs):
        print(f"{name:8s}: cx={x0+(xs.min()+xs.max())/2:6.1f}, cy={y0+(ys.min()+ys.max())/2:6.1f}, w={xs.max()-xs.min()+1}")

# Measure bottom-left profile avatar
p = gray[898:976, 48:128]
gx = np.abs(np.diff(p, axis=1, prepend=p[:,:1]))
gy = np.abs(np.diff(p, axis=0, prepend=p[:1,:]))
ys, xs = np.where(np.hypot(gx, gy) > 8)
print(f"\nProfile avatar: cx={48+(xs.min()+xs.max())/2:.1f}, cy={898+(ys.min()+ys.max())/2:.1f}, w={xs.max()-xs.min()+1}, h={ys.max()-ys.min()+1}")
