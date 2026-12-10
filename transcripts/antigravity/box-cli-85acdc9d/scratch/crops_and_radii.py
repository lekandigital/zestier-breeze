from PIL import Image
import numpy as np
import os

os.makedirs('/home/o/.gemini/antigravity-cli/brain/85acdc9d-4a65-4fb8-859a-b4d6c0ba0f10/scratch/crops', exist_ok=True)
ref_img = Image.open('reference/reference-full.png').convert('RGB')
ref = np.array(ref_img, dtype=np.float32)

# Save zoomed crops of key regions so we can visually inspect every icon & rim detail
crops = {
    'left_top_icons': (15, 20, 375, 450),
    'left_mid_bot_icons': (15, 430, 375, 1005),
    'top_search_gear': (1020, 15, 1500, 105),
    'compose_card': (390, 90, 1100, 265),
    'feed_row1': (390, 265, 1100, 420),
    'right_sidebar_top': (1100, 95, 1475, 330),
    'right_sidebar_bot': (1100, 740, 1475, 995),
}
for name, box in crops.items():
    ref_img.crop(box).save(f'/home/o/.gemini/antigravity-cli/brain/85acdc9d-4a65-4fb8-859a-b4d6c0ba0f10/scratch/crops/{name}.png')

# Measure exact corner radii of major panels by tracing top rim vs left rim
def trace_rim(x0, x1, y0, y1, name):
    # Find bright rim pixels along horizontal center and vertical center
    ym = (y0 + y1) // 2
    xm = (x0 + x1) // 2
    # outer top rim near xm
    top_slice = ref[y0-10:y0+15, xm].mean(axis=1)
    bot_slice = ref[y1-15:y1+10, xm].mean(axis=1)
    left_slice = ref[ym, x0-10:x0+15].mean(axis=1)
    right_slice = ref[ym, x1-15:x1+10].mean(axis=1)
    ty = y0 - 10 + int(np.argmax(top_slice))
    by = y1 - 15 + int(np.argmax(bot_slice))
    lx = x0 - 10 + int(np.argmax(left_slice))
    rx = x1 - 15 + int(np.argmax(right_slice))
    print(f"{name}: L={lx}, T={ty}, R={rx}, B={by}, W={rx-lx}, H={by-ty}")
    # Trace corner radius from top-left: move down from ty until left rim is at lx
    for dy in range(0, 45):
        y = ty + dy
        row = ref[y, lx-2:lx+45].mean(axis=1)
        px = lx - 2 + int(np.argmax(row))
        if px <= lx + 1:
            print(f"   TL corner meets left edge at dy={dy} (approx radius ~{dy})")
            break

trace_rim(27, 361, 27, 832, "LeftSidebar")
trace_rim(27, 361, 886, 988, "BottomLeftCard")
trace_rim(382, 1485, 26, 1001, "MainShell")
trace_rim(397, 1093, 96, 257, "ComposeCard")
trace_rim(397, 1093, 271, 996, "FeedCard")
trace_rim(1109, 1465, 102, 833, "RightSidebarCard")
trace_rim(1109, 1465, 847, 977, "BottomRightCard")
trace_rim(1046, 1394, 42, 83, "SearchPill")
