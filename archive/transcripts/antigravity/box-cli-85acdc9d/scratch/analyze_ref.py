from PIL import Image
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)
pill = np.array(Image.open('reference/reference-pill.png').convert('RGB'), dtype=np.float32)

diff = np.abs(ref - wall).mean(axis=2)

# Find outer bounding boxes of the 4 main panels + sub-elements using horizontal/vertical edge & diff projections
def scan_line_peaks(arr_1d, thresh=20):
    return np.where(arr_1d > thresh)[0]

# Left sidebar: x in 0..380, y in 0..1024
print("--- Scan along x=180 (inside left sidebar) ---")
col180 = np.abs(ref[:, 180] - wall[:, 180]).mean(axis=1)
grad_y_180 = np.abs(np.diff(ref[:, 180].mean(axis=1)))
for y in range(1023):
    if grad_y_180[y] > 12 or (col180[y] > 20 and col180[y-1] <= 20) or (col180[y] <= 20 and col180[y-1] > 20):
        print(f"y={y}: ref={ref[y,180].astype(int)} wall={wall[y,180].astype(int)} grad={grad_y_180[y]:.1f} diff={col180[y]:.1f}")

print("\n--- Scan along y=500 (horizontal cross-section) ---")
row500 = ref[500, :].mean(axis=1)
grad_x_500 = np.abs(np.diff(row500))
for x in range(1534):
    if grad_x_500[x] > 10:
        print(f"x={x}: ref={ref[500,x].astype(int)} -> {ref[500,x+1].astype(int)} grad={grad_x_500[x]:.1f}")
