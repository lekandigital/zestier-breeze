#!/usr/bin/env python3
"""Measure exact panel bounding boxes, dividers, icons, droplets, flares, and bevel profiles."""

from pathlib import Path
import numpy as np
from PIL import Image

REF_PATH = Path("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png")
PILL_PATH = Path("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png")

ref = np.asarray(Image.open(REF_PATH).convert("RGB"), dtype=np.float32)
pill = np.asarray(Image.open(PILL_PATH).convert("RGB"), dtype=np.float32)
gray = ref.mean(axis=2)

print("--- Feed divider lines (x=550..950 mean) ---")
feed_col = gray[:, 550:950].mean(axis=1)
div_ys = []
for y in range(250, 1005):
    delta = feed_col[y] - 0.5 * (feed_col[y - 3] + feed_col[y + 3])
    if abs(delta) > 2.0:
        if not div_ys or y - div_ys[-1][0] > 8:
            div_ys.append((y, round(float(delta), 2)))
print("Feed dividers:", div_ys)

print("\n--- Side rows divider lines (x=1150..1420 mean) ---")
side_col = gray[:, 1150:1420].mean(axis=1)
sdiv_ys = []
for y in range(300, 840):
    delta = side_col[y] - 0.5 * (side_col[y - 3] + side_col[y + 3])
    if abs(delta) > 1.8:
        if not sdiv_ys or y - sdiv_ys[-1][0] > 8:
            sdiv_ys.append((y, round(float(delta), 2)))
print("Sidebar dividers:", sdiv_ys)

print("\n--- Exact feature card & thumbnail bounds in right panel ---")
# x=1290 slice y=150..330, y=240 slice x=1110..1460
print("Right feature card y peaks (x=1290):", [y for y in range(160, 325) if abs(gray[y, 1290] - 0.5*(gray[y-3,1290]+gray[y+3,1290])) > 6])
print("Right feature card x peaks (y=240):", [x for x in range(1115, 1455) if abs(gray[240, x] - 0.5*(gray[240,x-3]+gray[240,x+3])) > 5])

print("\n--- Audience & Post buttons in composer (y=190..240, x=800..1080) ---")
print("y=215 x peaks:", [x for x in range(800, 1085) if abs(gray[215, x] - 0.5*(gray[215,x-3]+gray[215,x+3])) > 8])
print("x=900 y peaks:", [y for y in range(185, 250) if abs(gray[y, 900] - 0.5*(gray[y-3,900]+gray[y+3,900])) > 8])
print("x=1030 y peaks:", [y for y in range(185, 250) if abs(gray[y, 1030] - 0.5*(gray[y-3,1030]+gray[y+3,1030])) > 8])

print("\n--- Nav active pill & compose button bounds (x=180, y=100..820) ---")
print("Nav pills y peaks (x=180):", [y for y in range(100, 825) if abs(gray[y, 180] - 0.5*(gray[y-3,180]+gray[y+3,180])) > 12])
print("Home pill x peaks (y=145):", [x for x in range(30, 355) if abs(gray[145, x] - 0.5*(gray[145,x-3]+gray[145,x+3])) > 12])
print("Compose pill x peaks (y=770):", [x for x in range(30, 355) if abs(gray[770, x] - 0.5*(gray[770,x-3]+gray[770,x+3])) > 12])

print("\n--- Gear button bounds (x=1400..1465, y=35..95) ---")
print("Gear x peaks (y=63):", [x for x in range(1400, 1465) if abs(gray[63, x] - 0.5*(gray[63,x-3]+gray[63,x+3])) > 10])
print("Gear y peaks (x=1432):", [y for y in range(35, 95) if abs(gray[y, 1432] - 0.5*(gray[y-3,1432]+gray[y+3,1432])) > 10])

print("\n--- Show-more circle button bounds (x=1395..1455, y=760..815) ---")
print("Show-more x peaks (y=787):", [x for x in range(1395, 1455) if abs(gray[787, x] - 0.5*(gray[787,x-3]+gray[787,x+3])) > 6])
print("Show-more y peaks (x=1423):", [y for y in range(760, 815) if abs(gray[y, 1423] - 0.5*(gray[y-3,1423]+gray[y+3,1423])) > 6])

print("\n--- e7 Pill vertical profile at x=512 (y=12..44 and y=118..148) ---")
pcol = pill[:, 512, :]
for y in list(range(14, 40)) + list(range(120, 144)):
    r, g, b = pcol[y]
    print(f"y={y:3d}: RGB=({r:3.0f},{g:3.0f},{b:3.0f}) lum={(r+g+b)/3:5.1f}")
