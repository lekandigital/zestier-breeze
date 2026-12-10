from PIL import Image
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)
pill = np.array(Image.open('reference/reference-pill.png').convert('RGB'), dtype=np.float32)

print("=== PILL REF (1024x162) vertical scan at x=512 ===")
for y in range(162):
    r, g, b = pill[y, 512].astype(int)
    if y < 45 or y > 115 or y % 4 == 0:
        print(f"y={y:3d}: ({r:3d},{g:3d},{b:3d})")

print("\n=== PILL REF horizontal scan at y=78 (left 0..150, right 870..1024) ===")
for x in list(range(0, 140)) + list(range(880, 1024)):
    r, g, b = pill[78, x].astype(int)
    if (x >= 25 and x <= 60) or (x >= 960 and x <= 1000) or (x >= 95 and x <= 165):
        print(f"x={x:4d}: ({r:3d},{g:3d},{b:3d})")

print("\n=== FULL REF horizontal scan at y=62 (x=1035..1470) ===")
for x in range(1035, 1470):
    r, g, b = ref[62, x].astype(int)
    if x < 1075 or x > 1385:
        print(f"x={x:4d}: ({r:3d},{g:3d},{b:3d})")
