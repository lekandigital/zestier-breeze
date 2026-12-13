from PIL import Image, ImageFilter
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)
pill = np.array(Image.open('reference/reference-pill.png').convert('RGB'), dtype=np.float32)

# 1. Inspect BottomLeftCard exact outer edges at y=937
print("BottomLeftCard Left (y=937, x=20..40):", [(x, round(float(ref[937, x].mean()),1)) for x in range(20, 40)])
print("BottomLeftCard Right (y=937, x=350..370):", [(x, round(float(ref[937, x].mean()),1)) for x in range(350, 370)])

# 2. Check FeedCard & ComposeCard frosting formula: ref ≈ (1 - a) * blur(wall) + a * tint_color
wall_blur = np.array(Image.open('assets/wallpaper.png').convert('RGB').filter(ImageFilter.GaussianBlur(12)), dtype=np.float32)
for name, (y0, y1, x0, x1) in [
    ('MainShell_top', (32, 40, 600, 900)),
    ('LeftSidebar_mid', (350, 450, 150, 250)),
    ('LeftSidebar_bot', (680, 725, 160, 260)),
    ('ComposeCard', (120, 180, 500, 900)),
    ('FeedCard_row1', (300, 360, 550, 950)),
    ('FeedCard_row3', (620, 700, 550, 950)),
    ('FeedCard_row4', (840, 940, 550, 950)),
    ('RightSidebar_mid', (330, 400, 1200, 1380)),
    ('BottomRightCard', (870, 950, 1200, 1380)),
    ('BottomLeftCard', (905, 965, 150, 260)),
]:
    r_m = ref[y0:y1, x0:x1].mean(axis=(0,1))
    w_m = wall_blur[y0:y1, x0:x1].mean(axis=(0,1))
    print(f"{name:18s}: ref={r_m.round(1)} | wall={w_m.round(1)} | diff={(r_m-w_m).round(1)}")

# 3. Magnifying glass in reference-pill.png (x=80..180, y=30..130)
mg = pill[30:130, 80:180].mean(axis=2)
ys, xs = np.where(mg > 180)
print(f"\nMagnifying glass in pill-ref: x={xs.min()+80}..{xs.max()+80}, y={ys.min()+30}..{ys.max()+30}")
# Check circle center & radius
# Top-most bright of circle at x=122..126, bottom-most of circle
col_c = pill[30:120, 123].mean(axis=1)
print("  pill-ref x=123 bright y:", [30+i for i,v in enumerate(col_c) if v > 180])
row_c = pill[70, 80:160].mean(axis=1)
print("  pill-ref y=70 bright x:", [80+i for i,v in enumerate(row_c) if v > 180])

# 4. Find '...' dots in FeedCard and RightSidebar
print("\n=== '...' DOTS POSITIONS ===")
for x0, x1, y0, y1, nm in [
    (1030, 1080, 280, 320, 'FeedRow1Dots'),
    (1030, 1080, 415, 455, 'FeedRow2Dots'),
    (1030, 1080, 585, 625, 'FeedRow3Dots'),
    (1030, 1080, 795, 835, 'FeedRow4Dots'),
    (1400, 1455, 330, 750, 'RightSidebarDots'),
]:
    sub = ref[y0:y1, x0:x1]
    # dark blue dots on bright frosted card
    dark = sub.mean(axis=2)
    ys, xs = np.where(dark < 130)
    if len(xs):
        # group by y
        for yg in sorted(set(ys // 10)):
            mask = (ys // 10) == yg
            print(f"  {nm}: x={xs[mask].min()+x0}..{xs[mask].max()+x0}, y={ys[mask].min()+y0}..{ys[mask].max()+y0}")

# 5. Find star sparkles / flares (pixels > 248 in all RGB outside frosted cards)
print("\n=== BRIGHT GLINTS / FLARES (>248) ===")
bright = (ref[:,:,0] > 246) & (ref[:,:,1] > 246) & (ref[:,:,2] > 246)
# Also check top MainShell flare (y=0..60, x=880..960 and 1440..1500)
for x0, x1, y0, y1, nm in [
    (870, 960, 0, 55, 'TopCenterFlare'),
    (1440, 1500, 10, 55, 'TopRightFlare'),
    (1280, 1470, 180, 260, 'RightNestedSpecular'),
    (25, 370, 770, 1005, 'BottomLeftSparkles'),
    (1100, 1480, 825, 990, 'BottomRightSparkles'),
]:
    b = ref[y0:y1, x0:x1].mean(axis=2)
    my, mx = np.unravel_index(np.argmax(b), b.shape)
    print(f"  {nm}: peak at ({mx+x0}, {my+y0}) val={b[my,mx]:.1f}")
