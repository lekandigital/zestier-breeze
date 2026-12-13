from PIL import Image
import numpy as np

wall_img = Image.open('assets/wallpaper.png').convert('RGB')
pill = np.array(Image.open('reference/reference-pill.png').convert('RGB'), dtype=np.float32)

k = 348.0 / (988 - 33)
crop_x = 1046 - 33 * k
crop_y = 42 + 41/2 - ((22 + 134)/2) * k
crop_w = 1024 * k
crop_h = 162 * k
wall_crop = np.array(wall_img.transform((1024, 162), Image.Transform.EXTENT, (crop_x, crop_y, crop_x+crop_w, crop_y+crop_h), resample=Image.Resampling.BICUBIC), dtype=np.float32)

# Save visual diff map to inspect where refraction vs additive highlight occurs
delta = pill - wall_crop
# Magnifying glass details
print("=== MAGNIFYING GLASS EXACT GEOMETRY IN PILL-REF ===")
# Center of circle: check y=32..80, x=95..155
ys, xs = np.where(pill[30:115, 85:175].mean(axis=2) > 205)
ys += 30; xs += 85
print(f"Pixels >205 in icon area: x={xs.min()}..{xs.max()}, y={ys.min()}..{ys.max()}")
# Find circle bounds (top/bottom/left/right before handle)
for y in [34, 40, 50, 62, 75, 84]:
    r_xs = [x for x in range(95, 160) if pill[y, x].mean() > 190]
    print(f"  y={y}: bright x={r_xs}")

# Check horizontal gradient of pill luminance along y=40, 78, 120 (x=40..980)
print("\n=== HORIZONTAL BRIGHTNESS VARIATION IN PILL ===")
for y in [22, 31, 50, 78, 115, 128, 134]:
    vals = [round(float(pill[y, x].mean()), 0) for x in [60, 120, 250, 400, 550, 700, 850, 930, 970]]
    print(f"y={y:3d}: {vals}")

# Check vertical slice on LEFT CAP (x=55) and RIGHT CAP (x=965)
print("\n=== LEFT CAP (x=55) vs RIGHT CAP (x=965) ===")
for y in range(25, 135, 5):
    print(f"y={y:3d}: L={pill[y, 55].astype(int)} | R={pill[y, 965].astype(int)}")
