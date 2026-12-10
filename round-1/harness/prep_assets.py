#!/usr/bin/env python3
"""Prepare shared benchmark assets.

1. starter/assets/checkerboard.png: 1535x1024 checkerboard with 16 px cells,
   the "supplied checkerboard" from the brief.
2. harness/reference-geometry.json: where the enlarged pill reference
   (1024x162) sits inside the full 1535x1024 reference, and where the pill
   itself sits inside that crop. capture.mjs uses it to crop every render the
   same way the reference crop was made.

Run: python3 -I harness/prep_assets.py   (from the benchmark root)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FULL = ROOT / "starter/reference/reference-full.png"
PILL = ROOT / "starter/reference/reference-pill.png"
CHECKER = ROOT / "starter/assets/checkerboard.png"
GEOM = ROOT / "harness/reference-geometry.json"

W, H, CELL = 1535, 1024, 16
LIGHT, DARK = (236, 236, 236), (60, 60, 60)


def make_checkerboard():
    yy, xx = np.mgrid[0:H, 0:W]
    on = ((xx // CELL) + (yy // CELL)) % 2 == 0
    img = np.where(on[..., None], np.array(LIGHT, np.uint8), np.array(DARK, np.uint8))
    Image.fromarray(img.astype(np.uint8), "RGB").save(CHECKER, optimize=True)
    print(f"checkerboard -> {CHECKER} ({W}x{H}, {CELL}px cells)")


def gray(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def locate_pill_crop():
    full = Image.open(FULL).convert("RGB")
    pill = Image.open(PILL).convert("RGB")
    pill_arr = np.asarray(pill, np.float32)
    pw, ph = pill.size

    # Coarse search: FFT cross-correlation of the downscaled pill over a
    # window around the search bar (top right of the frame).
    win_box = (980, 0, 1460, 130)
    win = gray(np.asarray(full.crop(win_box), np.float32))
    best = None
    for s in np.arange(2.40, 3.20, 0.01):
        tw, th = int(round(pw / s)), int(round(ph / s))
        t = gray(np.asarray(pill.resize((tw, th), Image.LANCZOS), np.float32))
        t = t - t.mean()
        iw = win - win.mean()
        F = np.fft.rfft2(iw)
        T = np.fft.rfft2(t[::-1, ::-1], s=iw.shape)
        corr = np.fft.irfft2(F * T, s=iw.shape)
        # valid region: top-left offsets where the template fits
        valid = corr[th - 1:, tw - 1:]
        # normalise by local energy to get something NCC-like
        ii = np.pad(np.cumsum(np.cumsum(iw ** 2, 0), 1), ((1, 0), (1, 0)))
        energy = (ii[th:, tw:] - ii[:-th, tw:] - ii[th:, :-tw] + ii[:-th, :-tw])
        energy = energy[: valid.shape[0], : valid.shape[1]]
        ncc = valid / np.sqrt(np.maximum(energy, 1e-6) * (t ** 2).sum())
        y, x = np.unravel_index(np.argmax(ncc), ncc.shape)
        score = ncc[y, x]
        if best is None or score > best[0]:
            best = (score, s, x + win_box[0], y + win_box[1])
    score, s, x0, y0 = best
    print(f"coarse: ncc={score:.4f} scale={s:.3f} at ({x0},{y0})")

    # Fine search: fractional box, separate x/y scale, compare in pill space.
    def err(bx, by, sx, sy):
        box = (bx, by, bx + pw / sx, by + ph / sy)
        r = np.asarray(full.resize((pw, ph), Image.BICUBIC, box=box), np.float32)
        return float(((r - pill_arr) ** 2).mean())

    cur = [float(x0), float(y0), float(s), float(s)]
    cur_err = err(*cur)
    for step_xy, step_s in ((1.0, 0.02), (0.5, 0.01), (0.25, 0.005), (0.1, 0.002), (0.05, 0.001)):
        improved = True
        while improved:
            improved = False
            for i, step in ((0, step_xy), (1, step_xy), (2, step_s), (3, step_s)):
                for d in (-step, step):
                    cand = list(cur)
                    cand[i] += d
                    e = err(*cand)
                    if e < cur_err:
                        cur, cur_err, improved = cand, e, True
    bx, by, sx, sy = cur
    crop = {"x": bx, "y": by, "w": pw / sx, "h": ph / sy}
    rmse = cur_err ** 0.5
    print(f"fine: box x={bx:.2f} y={by:.2f} w={crop['w']:.2f} h={crop['h']:.2f} "
          f"scale x={sx:.4f} y={sy:.4f} rmse={rmse:.2f}/255")

    # Pill outline inside the 1024x162 reference: the outer rim is the
    # brightest thin line. Find its extent on the middle row / middle column.
    g = gray(pill_arr)
    mid_row = g[ph // 2]
    mid_col = g[:, pw // 2]
    # rim columns: bright peaks near the ends of the middle row. The left
    # window stops before the magnifier icon (which starts near x=100).
    left = int(np.argmax(mid_row[:80]))
    right = int(pw - pw // 6 + np.argmax(mid_row[pw - pw // 6:]))
    top = int(np.argmax(mid_col[: ph // 3]))
    bottom = int(ph - ph // 3 + np.argmax(mid_col[ph - ph // 3:]))
    print(f"pill rim inside reference crop: x {left}..{right}, y {top}..{bottom}")
    return {
        "frame": {"w": W, "h": H},
        "pill_reference_size": {"w": pw, "h": ph},
        "pill_crop_in_full_frame": crop,
        "pill_crop_scale": {"x": sx, "y": sy},
        "fit_rmse_0_255": rmse,
        "pill_rim_in_reference_crop": {"left": left, "right": right, "top": top, "bottom": bottom},
        "notes": "pill_crop_in_full_frame is the box in reference-full.png that, enlarged to "
                 "1024x162, matches reference-pill.png. pill_rim_in_reference_crop is the outer "
                 "rim of the pill in reference-pill.png pixels, measured on its middle row/column.",
    }


def main():
    make_checkerboard()
    geom = locate_pill_crop()
    GEOM.write_text(json.dumps(geom, indent=2) + "\n")
    print(f"geometry -> {GEOM}")


if __name__ == "__main__":
    sys.exit(main())
