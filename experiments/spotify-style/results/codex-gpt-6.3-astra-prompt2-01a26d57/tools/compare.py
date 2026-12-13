"""Reference first (top/left), screenshot second (bottom/right). All crops are native pixels."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

from capture import BAR, OUT, ROOT

# Rectangle endpoints are exclusive.
REGIONS = {
    "full": (0, 0, 2368, 1750),
    "bar": BAR,
    "bar-left": (0, 1520, 585, 1750),
    "bar-middle": (585, 1520, 1770, 1750),
    "bar-right": (1770, 1520, 2368, 1750),
    "bar-top-rim": (18, 1538, 2350, 1562),
    "bar-bottom-rim": (18, 1717, 2350, 1738),
    "header": (0, 0, 2368, 154),
    "sidebar": (25, 154, 521, 1520),
    "album": (552, 154, 2342, 847),
    "tracks": (581, 847, 2325, 1520),
}


def save(image, name):
    image.save(OUT / name, compress_level=1)


def compare():
    target = Image.open(ROOT / "targets/reference.jpeg").convert("RGB")
    bar_target = Image.open(ROOT / "targets/player-bar.png").convert("RGB")
    shot = Image.open(OUT / "full.png").convert("RGB")
    bar = shot.crop(BAR)
    if target.size != shot.size or not np.array_equal(bar_target, target.crop(BAR)):
        raise ValueError("Check full frame dimensions or player reference crop")
    save(bar, "bar.png")
    pair = Image.new("RGB", (2368, 460))
    pair.paste(bar_target)
    pair.paste(bar, (0, 230))
    save(pair, "pair.png")
    side = Image.new("RGB", (4736, 1750))
    side.paste(target)
    side.paste(shot, (2368, 0))
    save(side, "side.png")

    actual = np.asarray(shot)
    expected = np.asarray(target)
    delta = np.abs(actual.astype(np.int16) - expected)
    # Black → red → yellow → white at max channel errors of 0, 32, 64, 96.
    x = np.arange(256)[:, None] * 8
    palette = np.clip(x - np.array([0, 256, 512]), 0, 255).astype(np.uint8)
    heat = Image.fromarray(palette[delta.max(axis=2)])
    save(heat, "heat.png")
    save(heat.crop(BAR), "bar-heat.png")

    # Reuse the 7x7 RGB SSIM field. Exclude the kernel radius at each crop boundary.
    scores = np.zeros(actual.shape[:2], dtype=np.float32)
    for channel in range(3):
        _, field = structural_similarity(
            expected[:, :, channel].astype(np.float32), actual[:, :, channel].astype(np.float32),
            data_range=255, win_size=7, full=True,
        )
        scores += field / 3
    report = {}
    print(f"{'Region':18} {'RGB MAE':>8} {'RGB SSIM':>10}")
    for name, (l, t, r, b) in REGIONS.items():
        mae = float(delta[t:b, l:r].mean())
        ssim = float(scores[t+3:b-3, l+3:r-3].mean(dtype=np.float64))
        print(f"{name:18} {mae:8.3f} {ssim:10.5f}")
        report[name] = {"bounds": REGIONS[name], "mae": mae, "ssim": ssim}
    (OUT / "metrics.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    compare()
