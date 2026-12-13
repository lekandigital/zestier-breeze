from PIL import Image
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)

print("=== EXACT PANEL DOUBLE-RIM COORDINATES (outer peak -> inner peak) ===")
def find_double_rim(arr1d, center_approx, search=18):
    s = max(0, center_approx - search)
    e = min(len(arr1d), center_approx + search)
    vals = arr1d[s:e]
    # print raw brightness around edge
    return [(s+i, round(float(vals[i]), 1)) for i in range(len(vals))]

print("LeftSidebar Left edge (y=400, x=20..42):", find_double_rim(ref[400, :, :].mean(axis=1), 31, 12))
print("LeftSidebar Right edge (y=400, x=350..370):", find_double_rim(ref[400, :, :].mean(axis=1), 360, 12))
print("LeftSidebar Top edge (x=200, y=20..40):", find_double_rim(ref[:, 200, :].mean(axis=1), 30, 10))
print("LeftSidebar Bot edge (x=200, y=820..840):", find_double_rim(ref[:, 200, :].mean(axis=1), 830, 10))

print("MainShell Left edge (y=400, x=375..395):", find_double_rim(ref[400, :, :].mean(axis=1), 385, 10))
print("MainShell Right edge (y=400, x=1475..1495):", find_double_rim(ref[400, :, :].mean(axis=1), 1485, 10))
print("MainShell Top edge (x=700, y=20..38):", find_double_rim(ref[:, 700, :].mean(axis=1), 28, 10))
print("MainShell Bot edge (x=700, y=990..1010):", find_double_rim(ref[:, 700, :].mean(axis=1), 1000, 10))

print("ComposeCard Left (y=150, x=392..410):", find_double_rim(ref[150, :, :].mean(axis=1), 400, 10))
print("ComposeCard Right (y=150, x=1085..1102):", find_double_rim(ref[150, :, :].mean(axis=1), 1093, 10))
print("ComposeCard Top (x=700, y=92..108):", find_double_rim(ref[:, 700, :].mean(axis=1), 100, 10))
print("ComposeCard Bot (x=700, y=250..265):", find_double_rim(ref[:, 700, :].mean(axis=1), 257, 10))

print("FeedCard Top (x=700, y=265..282):", find_double_rim(ref[:, 700, :].mean(axis=1), 273, 10))
print("FeedCard Bot (x=700, y=990..1005):", find_double_rim(ref[:, 700, :].mean(axis=1), 997, 10))

print("RightSidebar Left (y=400, x=1103..1122):", find_double_rim(ref[400, :, :].mean(axis=1), 1112, 10))
print("RightSidebar Right (y=400, x=1455..1472):", find_double_rim(ref[400, :, :].mean(axis=1), 1463, 10))
print("RightSidebar Top (x=1280, y=98..115):", find_double_rim(ref[:, 1280, :].mean(axis=1), 106, 10))
print("RightSidebar Bot (x=1280, y=820..840):", find_double_rim(ref[:, 1280, :].mean(axis=1), 830, 10))

print("\n=== RIGHT SIDEBAR NESTED CARDS & CHEVRON ===")
print("Nested Outer Top/Bot (x=1300):", [165+i for i,v in enumerate(np.abs(np.diff(ref[165:320, 1300].mean(axis=1)))) if v>6])
print("Nested Outer L/R (y=240):", [1120+i for i,v in enumerate(np.abs(np.diff(ref[240, 1120:1455].mean(axis=1)))) if v>6])
print("Nested Inner L/R (y=240):", [1130+i for i,v in enumerate(np.abs(np.diff(ref[240, 1130:1270].mean(axis=1)))) if v>4])
print("Nested Inner T/B (x=1195):", [180+i for i,v in enumerate(np.abs(np.diff(ref[180:305, 1195].mean(axis=1)))) if v>4])

# Chevron circle button in right sidebar (x=1395..1450, y=770..820)
print("Chevron edges at x=1423:", [765+i for i,v in enumerate(np.abs(np.diff(ref[765:825, 1423].mean(axis=1)))) if v>8])
print("Chevron edges at y=794:", [1395+i for i,v in enumerate(np.abs(np.diff(ref[794, 1395:1455].mean(axis=1)))) if v>8])

# More (...) in left sidebar (y=675..730, x=60..115)
dots = ref[680:730, 60:115].mean(axis=2)
ys, xs = np.where(dots > 210)
if len(xs):
    print(f"Left sidebar More(...) bright: x={xs.min()+60}..{xs.max()+60}, y={ys.min()+680}..{ys.max()+680}")

# Notification blue bead (x=280..325, y=235..280)
bead = np.abs(ref[235:280, 280:325] - wall[235:280, 280:325]).mean(axis=2)
ys, xs = np.where(bead > 40)
if len(xs):
    print(f"Blue bead: x={xs.min()+280}..{xs.max()+280}, y={ys.min()+235}..{ys.max()+235}")
