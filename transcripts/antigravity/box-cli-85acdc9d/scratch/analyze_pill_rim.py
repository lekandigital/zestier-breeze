from PIL import Image
import numpy as np

pill = np.array(Image.open('reference/reference-pill.png').convert('RGB'), dtype=np.float32)

print("=== PILL PROFILE AT DIFFERENT X POSITIONS (TOP & BOTTOM RIM) ===")
for x in [60, 120, 250, 512, 780, 920, 960]:
    # top edge (y=15..42) and bot edge (y=115..142)
    top_max_y = 15 + int(np.argmax(pill[15:30, x].mean(axis=1)))
    bot_max_y = 125 + int(np.argmax(pill[125:142, x].mean(axis=1)))
    print(f"x={x:3d}: topPeak y={top_max_y} rgb={pill[top_max_y, x].astype(int)}, inner y+8 rgb={pill[top_max_y+8, x].astype(int)} | botPeak y={bot_max_y} rgb={pill[bot_max_y, x].astype(int)}, inner y-6 rgb={pill[bot_max_y-6, x].astype(int)}")

print("\n=== FULL TOP-LEFT CORNER PROFILE (x=30..100, y=18..60) ===")
# Check diagonal at 45 deg from (89, 78) outward toward (33, 22): center of left semicircle is around x=89, y=78, r=56!
cx, cy = 89.0, 78.0
for angle_deg in [180, 150, 135, 120, 90, 45, 0, -45, -90, -135]:
    # for right cap, center is (932, 78)
    use_cx = 89.0 if abs(angle_deg) >= 90 else 932.0
    ang = np.deg2rad(angle_deg)
    vals = []
    for r in range(42, 62):
        px = int(round(use_cx + r * np.cos(ang)))
        py = int(round(cy - r * np.sin(ang)))
        if 0 <= px < 1024 and 0 <= py < 162:
            vals.append((r, int(pill[py, px].mean())))
    peak_r, peak_v = max(vals, key=lambda t: t[1])
    print(f"angle={angle_deg:4d} deg (cx={use_cx:.0f}): peak at r={peak_r} (mean={peak_v}), profile r=44..60: {[v for r,v in vals if 44<=r<=60]}")
