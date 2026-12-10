from PIL import Image
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)

# Print exact rim locations along horizontal and vertical slices
def find_peaks(vals, min_grad=15):
    g = np.abs(np.diff(vals))
    res = []
    for i in range(len(g)):
        if g[i] >= min_grad:
            res.append((i, float(vals[i]), float(vals[i+1]), float(g[i])))
    return res

# 1. Left panel vertical edges at y=300, y=500, y=700, horizontal edges at x=100, x=200
print("=== LEFT SIDEBAR & BOTTOM-LEFT CARD ===")
for y in [100, 300, 500]:
    row = ref[y, :390].mean(axis=1)
    edges = [p for p in find_peaks(row, 18)]
    print(f"y={y}: edges x={[e[0] for e in edges]}")
for x in [100, 200, 300]:
    col = ref[:, x].mean(axis=1)
    edges = [p for p in find_peaks(col, 18)]
    print(f"x={x}: edges y={[e[0] for e in edges]}")

print("\n=== MAIN CONTAINER & INNER CARDS (x=370..1500) ===")
for y in [62, 150, 220, 400, 600, 900]:
    row = ref[y, 370:1500].mean(axis=1)
    edges = [e[0]+370 for e in find_peaks(row, 14)]
    print(f"y={y}: edges x={edges}")

for x in [500, 750, 1000, 1250, 1400]:
    col = ref[:, x].mean(axis=1)
    edges = [e[0] for e in find_peaks(col, 14)]
    print(f"x={x}: edges y={edges}")
