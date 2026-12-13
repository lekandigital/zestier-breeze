import os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
REFS = os.path.join(ROOT, 'refs')
SHOTS = os.path.join(ROOT, 'screenshots')

def rmse(a, b):
    return float(np.sqrt(np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2)))

def mae(a, b):
    return float(np.mean(np.abs(a.astype(np.float32) - b.astype(np.float32))))

def make_diff_viz(a, b, gain=3.0):
    d = np.abs(a.astype(np.float32) - b.astype(np.float32)) * gain
    return np.clip(d, 0, 255).astype(np.uint8)

ref_full = np.array(Image.open(os.path.join(REFS, 'reference.png')).convert('RGB'))
ref_pill = np.array(Image.open(os.path.join(REFS, 'e7-glass-pill-search-bar.png')).convert('RGB'))

full_path = os.path.join(SHOTS, 'full.png')
if os.path.exists(full_path):
    ren_full_im = Image.open(full_path).convert('RGB')
    ren_full = np.array(ren_full_im)

    # Crop exact search pill region (1034, 34, w=373, h=59) and enlarge to 1024x162
    crop_im = ren_full_im.crop((1034, 34, 1034 + 373, 34 + 59)).resize((1024, 162), Image.BICUBIC)
    crop_im.save(os.path.join(SHOTS, 'pill_crop_1024x162.png'))
    ren_pill = np.array(crop_im)

    pill_rmse = rmse(ren_pill, ref_pill)
    pill_mae = mae(ren_pill, ref_pill)
    print(f"[PILL CROP 1024x162] RMSE={pill_rmse:.2f} MAE={pill_mae:.2f}")

    # Stack Reference Pill (top), Rendered Pill (middle), 3x Diff (bottom)
    diff_pill = make_diff_viz(ren_pill, ref_pill, gain=3.0)
    comp_pill = np.vstack([ref_pill, ren_pill, diff_pill])
    Image.fromarray(comp_pill).save(os.path.join(SHOTS, 'compare_pill.png'))

    # Full frame comparison
    full_rmse = rmse(ren_full, ref_full)
    full_mae = mae(ren_full, ref_full)
    print(f"[FULL 1535x1024] RMSE={full_rmse:.2f} MAE={full_mae:.2f}")

    # Region-by-region RMSE
    regions = {
        "left_nav": (25, 835, 25, 365),
        "bottom_left": (880, 990, 25, 365),
        "main_header": (25, 95, 380, 1485),
        "search_pill_box": (34, 93, 1034, 1407),
        "composer": (95, 260, 395, 1095),
        "feed": (270, 1000, 395, 1095),
        "right_main": (100, 835, 1105, 1470),
        "right_bottom": (845, 980, 1105, 1470),
    }
    for name, (y0, y1, x0, x1) in regions.items():
        r = rmse(ren_full[y0:y1, x0:x1], ref_full[y0:y1, x0:x1])
        print(f"  region {name:16s}: RMSE={r:.2f}")

    # Side-by-side full compare (scaled 0.5x for compact quick look + 3x diff)
    diff_full = make_diff_viz(ren_full, ref_full, gain=2.5)
    half_ref = Image.fromarray(ref_full).resize((768, 512), Image.BICUBIC)
    half_ren = Image.fromarray(ren_full).resize((768, 512), Image.BICUBIC)
    half_dif = Image.fromarray(diff_full).resize((768, 512), Image.BICUBIC)
    canvas = Image.new('RGB', (1536, 1024))
    canvas.paste(half_ref, (0, 0))
    canvas.paste(half_ren, (768, 0))
    canvas.paste(half_dif, (0, 512))
    # Also paste 1:1 pill crop compare in bottom right quadrant
    p_top = Image.fromarray(ref_pill).resize((768, 122), Image.BICUBIC)
    p_mid = Image.fromarray(ren_pill).resize((768, 122), Image.BICUBIC)
    p_dif = Image.fromarray(diff_pill).resize((768, 122), Image.BICUBIC)
    canvas.paste(p_top, (768, 520))
    canvas.paste(p_mid, (768, 650))
    canvas.paste(p_dif, (768, 780))
    canvas.save(os.path.join(SHOTS, 'compare_full.png'))

for src_name, dst_name in [
    ('full_checker.png', 'pill_checker_crop.png'),
    ('full_css.png', 'pill_css_crop.png'),
]:
    sp = os.path.join(SHOTS, src_name)
    if os.path.exists(sp):
        im = Image.open(sp).convert('RGB')
        im.crop((1034, 34, 1034 + 373, 34 + 59)).resize((1024, 162), Image.BICUBIC).save(os.path.join(SHOTS, dst_name))
