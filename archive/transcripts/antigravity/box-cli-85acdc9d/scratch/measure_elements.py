from PIL import Image
import numpy as np

ref = np.array(Image.open('reference/reference-full.png').convert('RGB'), dtype=np.float32)
wall = np.array(Image.open('assets/wallpaper.png').convert('RGB'), dtype=np.float32)

# Helper to find local bright features or icon bounding boxes
def scan_boxes():
    # 1. Left sidebar icons (x=50..130, y=50..810)
    # In the upper blue sky part (y=40..550), white icons are much brighter than local surrounding!
    print("=== LEFT SIDEBAR VERTICAL ITEMS (x=45..345) ===")
    # Active Home pill & Compose pill horizontal span
    for y_test, label in [(146, 'HomePill'), (769, 'ComposePill')]:
        row = ref[y_test, 35:355]
        # blue pill has high blue and sharp edges
        g = np.abs(np.diff(row.mean(axis=1)))
        edges = [35+i for i in range(len(g)) if g[i] > 12]
        print(f"{label} (y={y_test}): edges x={edges}")

    # Find each icon in x=65..135 across y=45..700
    patch = ref[45:710, 60:145].mean(axis=2)
    # Subtract vertical/horizontal median background to isolate white icons
    bg_row = np.median(ref[45:710, 145:200].mean(axis=2), axis=1, keepdims=True)
    diff_icon = np.abs(patch - bg_row)
    row_has = (diff_icon > 35).any(axis=1)
    in_seg = False
    start = 0
    for y in range(len(row_has)):
        if row_has[y] and not in_seg:
            in_seg = True
            start = y + 45
        elif not row_has[y] and in_seg:
            in_seg = False
            end = y + 45
            if end - start > 5:
                sub = diff_icon[start-45:end-45]
                xs = np.where((sub > 35).any(axis=0))[0] + 60
                print(f"  Left icon y={start}..{end} (h={end-start}, cy={(start+end)/2:.1f}), x={xs.min()}..{xs.max()} (w={xs.max()-xs.min()}, cx={(xs.min()+xs.max())/2:.1f})")

    # Bottom-left card avatar & dots (y=890..985)
    print("\n=== BOTTOM-LEFT CARD ELEMENTS (y=886..988, x=31..355) ===")
    # Scan horizontally at y=937
    row_bl = ref[937, 35:350].mean(axis=1)
    g_bl = np.abs(np.diff(row_bl))
    print("y=937 edges x=", [35+i for i in range(len(g_bl)) if g_bl[i] > 4])
    # Dots around x=280..340, y=910..960
    dots = ref[920:955, 275:340].mean(axis=2)
    ys, xs = np.where(dots > 200)
    if len(xs):
        print(f"Bottom-left dots: x={xs.min()+275}..{xs.max()+275}, y={ys.min()+920}..{ys.max()+920}")

    # Settings circle (y=30..95, x=1400..1470)
    print("\n=== TOP RIGHT SETTINGS GEAR BUTTON ===")
    for y in [38, 40, 41, 62, 83, 84, 86]:
        row = ref[y, 1405:1465].mean(axis=1)
        peaks = [1405+i for i in range(len(row)) if row[i] > 160]
        print(f"  y={y}: bright x={peaks[:4]}..{peaks[-4:] if peaks else []}")

    # Compose card buttons & icons (y=190..240, x=410..1085)
    print("\n=== COMPOSE CARD ICONS & PILLS (y=185..245) ===")
    patch_c = ref[185:245, 420:1080]
    # Look for blue icons (high B-R) or borders
    blue_score = patch_c[:,:,2] - patch_c[:,:,0]
    col_has = (blue_score > 60).any(axis=0)
    in_s = False
    for x in range(len(col_has)):
        if col_has[x] and not in_s:
            in_s = True; s = x + 420
        elif not col_has[x] and in_s:
            in_s = False; e = x + 420
            if e - s > 2:
                ys = np.where((blue_score[:, s-420:e-420] > 60).any(axis=1))[0] + 185
                print(f"  Compose item x={s}..{e} (w={e-s}, cx={(s+e)/2:.1f}), y={ys.min()}..{ys.max()} (cy={(ys.min()+ys.max())/2:.1f})")

    # Also find Everyone pill & Post pill edges along y=215
    print("  Compose y=215 edges (x=820..1080):", [820+i for i, v in enumerate(np.abs(np.diff(ref[215, 820:1080].mean(axis=1)))) if v > 5])
    # Top/bot of Everyone pill at x=900, Post pill at x=1025
    for xp, nm in [(900, 'EveryonePill'), (1025, 'PostPill')]:
        print(f"  {nm} x={xp} edges y=", [180+i for i, v in enumerate(np.abs(np.diff(ref[180:250, xp].mean(axis=1)))) if v > 5])

    # Feed row 1 avatars, ..., action icons (y=275..410)
    print("\n=== FEED CARD ROW 1, 2, 3 ELEMENTS ===")
    for row_idx, (y0, y1) in enumerate([(280, 408), (408, 576), (576, 789), (789, 990)], 1):
        # Avatar around x=410..490
        sub_av = ref[y0:y0+95, 410:490].mean(axis=2)
        g_av = np.abs(np.diff(sub_av, axis=1))
        # Find top/bottom/left/right of avatar
        # Look horizontally at y0+45
        for dy in range(15, 75, 10):
            edges = [410+i for i, v in enumerate(np.abs(np.diff(ref[y0+dy, 410:495].mean(axis=1)))) if v > 4]
            if edges:
                print(f"  Row {row_idx} y={y0+dy}: avatar edges x={edges}")
        # Action icons at bottom of row
        if row_idx <= 3:
            sub_act = ref[y1-45:y1-10, 490:1080]
            bs = sub_act[:,:,2] - sub_act[:,:,0]
            col_a = (bs > 45).any(axis=0)
            in_a = False
            acts = []
            for x in range(len(col_a)):
                if col_a[x] and not in_a: in_a = True; s = x + 490
                elif not col_a[x] and in_a:
                    in_a = False; e = x + 490
                    if e - s > 4:
                        ys = np.where((bs[:, s-490:e-490] > 45).any(axis=1))[0] + (y1-45)
                        acts.append((s, e, int(ys.min()), int(ys.max())))
            print(f"  Row {row_idx} action icons:", acts)

scan_boxes()
