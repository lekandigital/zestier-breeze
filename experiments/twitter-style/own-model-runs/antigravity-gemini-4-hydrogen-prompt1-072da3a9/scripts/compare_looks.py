import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from skimage.metrics import structural_similarity as ssim

WORKDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REF_PATH = "/home/o/aero-twitter-glass-lab/public/reference.png"
E7_PATH = "/home/o/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png"
OUT_PATH = os.path.join(WORKDIR, "renders", "out_dpr1.png")
RENDERS = os.path.join(WORKDIR, "renders")

ref = np.array(Image.open(REF_PATH).convert("RGB"))
out = np.array(Image.open(OUT_PATH).convert("RGB"))
e7 = np.array(Image.open(E7_PATH).convert("RGB"))

diff = np.abs(ref.astype(np.float32) - out.astype(np.float32))
mae = float(diff.mean())
rmse = float(np.sqrt((diff ** 2).mean()))
ssim_val = float(ssim(ref, out, channel_axis=2, data_range=255))

print(f"Full-frame MAE={mae:.2f}, RMSE={rmse:.2f}, SSIM={ssim_val:.4f}")

# Side-by-side full frame + 3x amplified diff heatmap
h, w, _ = ref.shape
sbs = np.zeros((h, w * 2, 3), dtype=np.uint8)
sbs[:, :w] = ref
sbs[:, w:] = out
Image.fromarray(sbs).save(os.path.join(RENDERS, "cmp_full_sbs.png"))

heat = np.clip(diff * 3.5, 0, 255).astype(np.uint8)
Image.fromarray(heat).save(os.path.join(RENDERS, "cmp_diff_heat.png"))

# Enlarged 3x side-by-side region crops (ref left, out right)
CROPS = [
    ("crop_search_gear", 1030, 25, 1480, 96, 3),
    ("crop_sidebar_top", 20, 20, 368, 400, 2),
    ("crop_sidebar_bot", 20, 400, 368, 840, 2),
    ("crop_composer", 386, 86, 1104, 266, 2),
    ("crop_feed_top", 386, 266, 1104, 600, 2),
    ("crop_right_card", 1100, 92, 1476, 440, 2),
    ("crop_bottom_grass", 0, 790, 1535, 1024, 1),
    ("crop_right_edge_drops", 1455, 180, 1535, 580, 3),
]

for name, x0, y0, x1, y1, scale in CROPS:
    r_crop = Image.fromarray(ref[y0:y1, x0:x1])
    o_crop = Image.fromarray(out[y0:y1, x0:x1])
    cw, ch = r_crop.size
    if scale > 1:
        r_crop = r_crop.resize((cw * scale, ch * scale), Image.Resampling.NEAREST)
        o_crop = o_crop.resize((cw * scale, ch * scale), Image.Resampling.NEAREST)
    sw, sh = r_crop.size
    combo = Image.new("RGB", (sw * 2 + 8, sh), (40, 40, 40))
    combo.paste(r_crop, (0, 0))
    combo.paste(o_crop, (sw + 8, 0))
    combo.save(os.path.join(RENDERS, f"{name}.png"))

# Search pill vs e7-glass-pill-search-bar.png (crop search pill 1038..1401, 34..90 resized to 1024x162)
sp_out = Image.fromarray(out[34:90, 1038:1401]).resize((1024, 162), Image.Resampling.LANCZOS)
sp_ref = Image.fromarray(ref[34:90, 1038:1401]).resize((1024, 162), Image.Resampling.LANCZOS)
e7_im = Image.fromarray(e7)
sp_stack = Image.new("RGB", (1024, 162 * 3 + 12), (20, 20, 20))
sp_stack.paste(e7_im, (0, 0))
sp_stack.paste(sp_ref, (0, 168))
sp_stack.paste(sp_out, (0, 336))
sp_stack.save(os.path.join(RENDERS, "crop_search_vs_e7.png"))

# Region MAE breakdown
for name, x0, y0, x1, y1, _ in CROPS:
    rmae = float(diff[y0:y1, x0:x1].mean())
    print(f"  {name}: MAE={rmae:.2f}")
