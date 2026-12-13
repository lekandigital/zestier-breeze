from PIL import Image
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)
pill = np.array(Image.open('reference/reference-pill.png').convert('RGB'), dtype=np.float32)

diff = np.abs(ref - wall).mean(axis=2)

def find_edges_1d(arr, thresh=15):
    # arr is 1D brightness
    g = np.abs(np.diff(arr))
    return [(i, float(arr[i]), float(arr[i+1]), float(g[i])) for i in range(len(g)) if g[i] > thresh]

print("=== SEARCH PILL AREA IN FULL (y=25..100, x=1040..1470) ===")
# Horizontal scan at y=61 (center of search pill?)
for y in range(30, 95, 5):
    row_b = ref[y, 1040:1475].mean(axis=1)
    peaks = [x+1040 for x in range(len(row_b)) if row_b[x] > 180]
    if peaks:
        print(f"y={y}: bright (>180) x range: {min(peaks)}..{max(peaks)} (count={len(peaks)})")

print("\n=== Vertical scan through search pill at x=1220 (y=20..105) ===")
for y in range(20, 105):
    r, g, b = ref[y, 1220].astype(int)
    wr, wg, wb = wall[y, 1220].astype(int)
    print(f"y={y:3d}: ref=({r:3d},{g:3d},{b:3d}) wall=({wr:3d},{wg:3d},{wb:3d}) diff={ref[y,1220].mean()-wall[y,1220].mean():+6.1f}")

print("\n=== Horizontal scan through search pill at y=61 (x=1040..1475) ===")
for x in range(1040, 1475):
    r, g, b = ref[61, x].astype(int)
    wr, wg, wb = wall[61, x].astype(int)
    d = abs(r-wr)+abs(g-wg)+abs(b-wb)
    if x < 1085 or x > 1380:
        print(f"x={x:4d}: ref=({r:3d},{g:3d},{b:3d}) wall=({wr:3d},{wg:3d},{wb:3d})")
