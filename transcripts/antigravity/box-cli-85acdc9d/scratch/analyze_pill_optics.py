from PIL import Image
import numpy as np

ref_img = Image.open('reference/reference-full.png').convert('RGB')
wall_img = Image.open('assets/wallpaper.png').convert('RGB')
pill_img = Image.open('reference/reference-pill.png').convert('RGB')

ref = np.array(ref_img, dtype=np.float32)
wall = np.array(wall_img, dtype=np.float32)
pill = np.array(pill_img, dtype=np.float32)

# Find exact outer rim of search pill in ref
# Check top/bottom outer rim across x=1120..1320
top_ys = [41 - 3 + int(np.argmax(ref[41-3:41+5, x].mean(axis=1))) for x in range(1120, 1320)]
bot_ys = [83 - 5 + int(np.argmax(ref[83-5:83+4, x].mean(axis=1))) for x in range(1120, 1320)]
print("Pill top rim y median:", np.median(top_ys), "min/max:", min(top_ys), max(top_ys))
print("Pill bot rim y median:", np.median(bot_ys), "min/max:", min(bot_ys), max(bot_ys))

# Check left/right outer rim around y=62
for y in range(56, 69):
    lx = 1040 + int(np.argmax(ref[y, 1040:1054].mean(axis=1)))
    rx = 1388 + int(np.argmax(ref[y, 1388:1402].mean(axis=1)))
    print(f"y={y}: left rim x={lx}, right rim x={rx}, width={rx-lx}")

# Compare reference-pill with upscaled crop from wallpaper and ref
# Using RIM = { left: 33, right: 988, top: 22, bottom: 134 } from shoot.mjs:
# Suppose pill box in full is x0=1046, y0=42, w=348, h=41 (let's test exact alignment!)
k = 348.0 / (988 - 33)
crop_x = 1046 - 33 * k
crop_y = 42 + 41/2 - ((22 + 134)/2) * k
crop_w = 1024 * k
crop_h = 162 * k
print(f"Crop from full: x={crop_x:.2f}, y={crop_y:.2f}, w={crop_w:.2f}, h={crop_h:.2f}, k={k:.4f}")

wall_crop = np.array(wall_img.transform((1024, 162), Image.Transform.EXTENT, (crop_x, crop_y, crop_x+crop_w, crop_y+crop_h), resample=Image.Resampling.BICUBIC), dtype=np.float32)
ref_crop = np.array(ref_img.transform((1024, 162), Image.Transform.EXTENT, (crop_x, crop_y, crop_x+crop_w, crop_y+crop_h), resample=Image.Resampling.BICUBIC), dtype=np.float32)

print("Diff between reference-pill.png and upscaled crop of reference-full.png:", np.abs(pill - ref_crop).mean())
# Compare center of pill (x=300..700, y=60..95) between pill and wall_crop
c_pill = pill[60:95, 300:700]
c_wall = wall_crop[60:95, 300:700]
print("Center RGB mean: pill=", c_pill.mean(axis=(0,1)).round(1), "wall=", c_wall.mean(axis=(0,1)).round(1))
print("Center diff (pill - wall):", (c_pill - c_wall).mean(axis=(0,1)).round(1))

# Compare right half inside pill (x=700..940, y=55..100) where the diagonal cloud/ray exists in wallpaper!
for x in range(700, 960, 40):
    p_rgb = pill[78, x].round(0).astype(int)
    w_rgb = wall_crop[78, x].round(0).astype(int)
    print(f"x={x:3d}, y=78: pill={p_rgb} vs wall={w_rgb} diff={p_rgb - w_rgb}")

# Check vertical profile at x=512 (pill - wall_crop) to see bevel brightening & refraction!
print("\nVertical profile at x=512 (pill vs wall_crop):")
for y in range(15, 145, 2):
    p = pill[y, 512].astype(int)
    w = wall_crop[y, 512].astype(int)
    print(f"y={y:3d}: pill=({p[0]:3d},{p[1]:3d},{p[2]:3d}) wall=({w[0]:3d},{w[1]:3d},{w[2]:3d}) delta=({p[0]-w[0]:+4d},{p[1]-w[1]:+4d},{p[2]-w[2]:+4d})")
