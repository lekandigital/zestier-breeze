#!/usr/bin/env python3
"""Compare the Aero browser captures with the full-frame and search pill references."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


REFERENCES = Path(__file__).resolve().parents[1] / "starter" / "references"

FULL_REGIONS = {
    "left wallpaper edge": (0, 0, 25, 1024),
    "right wallpaper edge": (1488, 0, 1535, 1024),
    "navigation": (28, 26, 363, 833),
    "profile": (29, 884, 364, 991),
    "top frame": (382, 24, 1488, 96),
    "search pill": (1046, 42, 1395, 85),
    "composer": (397, 96, 1095, 259),
    "feed": (397, 271, 1096, 1001),
    "lower feed": (398, 792, 1094, 1000),
    "right panel": (1108, 101, 1467, 834),
    "right panel card": (1129, 177, 1445, 311),
    "right footer": (1108, 847, 1467, 979),
}

PILL_REGIONS = {
    "upper rim": (66, 18, 958, 36),
    "lower rim": (66, 120, 958, 142),
    "left cap": (26, 28, 97, 128),
    "right cap": (929, 28, 994, 128),
    "face": (168, 42, 909, 117),
    "magnifier": (94, 45, 162, 111),
}

# Max-channel errors use the same color scale in every capture. At 64 and
# above the map saturates so small differences remain visible.
HEATMAP_COLORS = {
    0: (9, 12, 23),
    2: (20, 29, 69),
    10: (53, 60, 153),
    24: (184, 56, 147),
    40: (248, 119, 94),
    64: (255, 236, 159),
}


def read_rgb(path):
    with Image.open(path) as image:
        return image.convert("RGB")


def measure(delta, max_delta):
    return {
        "mean_absolute_rgb_error": round(float(delta.mean()), 4),
        "p95_max_rgb_error": round(float(np.percentile(max_delta, 95)), 4),
        "percent_pixels_max_rgb_error_over_2": round(100 * float((max_delta > 2).mean()), 4),
        "percent_pixels_max_rgb_error_over_10": round(100 * float((max_delta > 10).mean()), 4),
    }


def save_comparison(reference, actual, path):
    width, height = reference.size
    header = 36
    gutter = 12
    background = (14, 22, 33)
    sheet = Image.new("RGB", (width * 2 + gutter, height + header), background)
    labels = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    labels.text((12, 12), "Reference", fill="white", font=font)
    labels.text((width + gutter + 12, 12), "Browser capture", fill="white", font=font)
    sheet.paste(reference, (0, header))
    sheet.paste(actual, (width + gutter, header))
    sheet.save(path)


def save_heatmap(max_delta, path):
    levels = tuple(HEATMAP_COLORS)
    rgb_colors = tuple(HEATMAP_COLORS.values())
    palette = np.column_stack([
        np.interp(np.arange(256), levels, channel) for channel in zip(*rgb_colors)
    ])
    heatmap = palette.round().astype(np.uint8)[max_delta]
    Image.fromarray(heatmap).save(path)


def compare(reference_path, capture_path, dimensions, regions, output, name):
    reference = read_rgb(reference_path)
    actual = read_rgb(capture_path)
    if reference.size != dimensions or actual.size != dimensions:
        raise ValueError(
            f"{name} expects {dimensions[0]} × {dimensions[1]} images. "
            f"Reference is {reference.size[0]} × {reference.size[1]} and "
            f"capture is {actual.size[0]} × {actual.size[1]}."
        )

    delta = np.abs(np.asarray(reference, dtype=np.int16) - np.asarray(actual, dtype=np.int16))
    max_delta = delta.max(axis=2)
    save_comparison(reference, actual, output / f"{name}-comparison.png")
    save_heatmap(max_delta, output / f"{name}-diff.png")

    regional_metrics = {}
    for region, bounds in regions.items():
        left, top, right, bottom = bounds
        pixels = np.s_[top:bottom, left:right]
        regional_metrics[region] = {"bounds": bounds, **measure(delta[pixels], max_delta[pixels])}

    return {
        "reference": str(reference_path.resolve()),
        "capture": str(capture_path.resolve()),
        "size": dimensions,
        **measure(delta, max_delta),
        "regions": regional_metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture_dir", type=Path, help="Directory produced by capture.mjs")
    parser.add_argument("output_dir", type=Path, help="Destination for comparisons and metrics")
    parser.add_argument("--reference", type=Path, default=REFERENCES / "reference.png")
    parser.add_argument("--pill-reference", type=Path, default=REFERENCES / "e7-glass-pill-search-bar.png")
    args = parser.parse_args()

    try:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        full = compare(args.reference, args.capture_dir / "wallpaper.png", (1535, 1024),
                       FULL_REGIONS, args.output_dir, "full")
        pill = compare(args.pill_reference, args.capture_dir / "wallpaper-pill.png", (1024, 162),
                       PILL_REGIONS, args.output_dir, "pill")
        metrics = {"heatmap_rgb_by_max_error": HEATMAP_COLORS, "full": full, "pill": pill}
        metrics_path = args.output_dir / "metrics.json"
        metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Full-frame RGB MAE {full['mean_absolute_rgb_error']:.2f}/255")
    print(f"Search pill RGB MAE {pill['mean_absolute_rgb_error']:.2f}/255")
    print(f"Comparisons and metrics saved to {args.output_dir}")


if __name__ == "__main__":
    main()
