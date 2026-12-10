#!/usr/bin/env python3
"""Pill crops, comparison sheets and the revision feedback bundle.

    python3 -I harness/crops.py <captureDir> [<feedbackDir>]

Reads <captureDir>/metrics.json and the PNGs from capture.mjs. Writes:
  <scenario>-pill.png        crop around the data-bench="search-pill" box, framed
                             like reference-pill.png (rim at x 33..988, y 22..134),
                             enlarged to 1024x162
  <scenario>-pill-fixed.png  crop at the reference pill's own position in the
                             1535x1024 frame, enlarged to 1024x162
  compare-pill.png           reference pill above this render's pill crops
  compare-full.png           reference-full.png and full.png side by side at 50%
  crops.json                 crop boxes, resize stability, rough RMSE numbers
If <feedbackDir> is given, it also copies the screenshots for the revision
round there and writes HARNESS.md with objective harness facts only.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
GEOM = json.loads((HARNESS / "reference-geometry.json").read_text())
REF_FULL = ROOT / "starter/reference/reference-full.png"
REF_PILL = ROOT / "starter/reference/reference-pill.png"
RIM = GEOM["pill_rim_in_reference_crop"]
FIXED = GEOM["pill_crop_in_full_frame"]
PW, PH = 1024, 162

# scenario image -> scenario whose info holds the pill box
PILL_SOURCES = {
    "full": "full", "checker": "checker", "param-css": "param-css",
    "param-css-checker": "param-css-checker", "nowebgl": "nowebgl",
    "nowebgl-checker": "nowebgl-checker", "keyboard-focus": "keyboard",
    "keyboard-typed": "keyboard", "keyboard-enter": "keyboard", "resize-back": "resize",
}


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def dom_crop_box(pill):
    k = pill["w"] / (RIM["right"] - RIM["left"])
    cy = pill["y"] + pill["h"] / 2
    x = pill["x"] - RIM["left"] * k
    y = cy - ((RIM["top"] + RIM["bottom"]) / 2) * k
    return (x, y, x + PW * k, y + PH * k)


def crop(img, box):
    return img.resize((PW, PH), Image.LANCZOS, box=box)


def pill_box_for(metrics, image_name):
    src = PILL_SOURCES.get(image_name)
    sc = metrics["scenarios"].get(src or "", {})
    if image_name == "resize-back":
        for step in sc.get("steps", []):
            if step["name"] == "resize-back":
                return (step.get("info") or {}).get("pill")
        return None
    return (sc.get("info") or {}).get("pill")


def fmt_box(b):
    if not b:
        return "missing"
    return f"x {b['x']:.0f}, y {b['y']:.0f}, {b['w']:.0f}x{b['h']:.0f}"


def rmse(a, b):
    a = np.asarray(a.convert("RGB"), np.float32)
    b = np.asarray(b.convert("RGB"), np.float32)
    return float(np.sqrt(((a - b) ** 2).mean()))


def labelled_stack(rows, width=PW):
    f = font(15)
    strip = 24
    total = sum(img.height + strip for _, img in rows) + 6 * (len(rows) - 1)
    sheet = Image.new("RGB", (width, total), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    y = 0
    for label, img in rows:
        d.text((8, y + 4), label, fill=(235, 235, 240), font=f)
        y += strip
        sheet.paste(img.convert("RGB"), (0, y))
        y += img.height + 6
    return sheet


def main():
    cap = Path(sys.argv[1]).resolve()
    fb = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
    metrics = json.loads((cap / "metrics.json").read_text())
    out = {"dom_crops": {}, "fixed_crop": FIXED, "rmse_vs_reference_pill": {}, "notes": []}
    ref_pill = Image.open(REF_PILL).convert("RGB")
    ref_full = Image.open(REF_FULL).convert("RGB")
    fixed_box = (FIXED["x"], FIXED["y"], FIXED["x"] + FIXED["w"], FIXED["y"] + FIXED["h"])

    for name in PILL_SOURCES:
        p = cap / f"{name}.png"
        if not p.exists():
            continue
        img = Image.open(p).convert("RGB")
        if img.size == (1535, 1024):
            fixed = crop(img, fixed_box)
            fixed.save(cap / f"{name}-pill-fixed.png")
            if "checker" not in name:
                out["rmse_vs_reference_pill"][f"{name}-pill-fixed"] = rmse(fixed, ref_pill)
        pill = pill_box_for(metrics, name)
        if pill and pill["w"] > 0 and pill["h"] > 0:
            box = dom_crop_box(pill)
            dom = crop(img, box)
            dom.save(cap / f"{name}-pill.png")
            out["dom_crops"][name] = {"element": pill, "box": box}
            if "checker" not in name:
                out["rmse_vs_reference_pill"][f"{name}-pill"] = rmse(dom, ref_pill)
        else:
            out["notes"].append(f"{name}: no data-bench=\"search-pill\" box; only the fixed crop exists")

    # resize stability: after 1535x1024 -> 1180x820 -> 1920x1080 -> back
    a, b = cap / "full.png", cap / "resize-back.png"
    if a.exists() and b.exists():
        x = np.asarray(Image.open(a).convert("RGB"), np.int16)
        y = np.asarray(Image.open(b).convert("RGB"), np.int16)
        if x.shape == y.shape:
            diff = np.abs(x - y).max(axis=2)
            out["resize_roundtrip"] = {"mean_abs_diff": float(np.abs(x - y).mean()),
                                       "pct_pixels_over_8": float((diff > 8).mean() * 100)}
    if (cap / "full.png").exists():
        out["rmse_full_vs_reference_full"] = rmse(Image.open(cap / "full.png"), ref_full)

    # comparison sheets
    rows = [("Reference: reference/reference-pill.png", ref_pill)]
    for name, label in (("full-pill.png", "Your pill: crop around its data-bench box, framed like the reference"),
                        ("full-pill-fixed.png", "Your page at the reference pill's position in the 1535x1024 frame"),
                        ("checker-pill.png", "Your pill with ?bg=checker"),
                        ("nowebgl-pill.png", "Your pill with WebGL turned off (CSS fallback)")):
        if (cap / name).exists():
            rows.append((label, Image.open(cap / name)))
    labelled_stack(rows).save(cap / "compare-pill.png")
    if (cap / "full.png").exists():
        half = (768, 512)
        sheet = Image.new("RGB", (half[0] * 2 + 8, half[1] + 24), (24, 24, 28))
        d = ImageDraw.Draw(sheet)
        f = font(15)
        d.text((8, 4), "Reference: reference/reference-full.png (50%)", fill=(235, 235, 240), font=f)
        d.text((half[0] + 16, 4), "Your page: full.png (50%)", fill=(235, 235, 240), font=f)
        sheet.paste(ref_full.resize(half, Image.LANCZOS), (0, 24))
        sheet.paste(Image.open(cap / "full.png").convert("RGB").resize(half, Image.LANCZOS), (half[0] + 8, 24))
        sheet.save(cap / "compare-full.png")

    (cap / "crops.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"crops -> {cap / 'crops.json'}")
    if fb:
        write_feedback(cap, fb, metrics, out)


def write_feedback(cap, fb, metrics, crops):
    fb.mkdir(parents=True, exist_ok=True)
    files = ["compare-pill.png", "compare-full.png", "full.png", "checker.png", "nowebgl.png",
             "param-css.png", "keyboard-typed.png", "resize-1180x820.png", "resize-1920x1080.png"]
    for f in files:
        if (cap / f).exists():
            shutil.copy2(cap / f, fb / f)
    sc = metrics["scenarios"]
    lines = ["# Harness report for your first attempt", "",
             f"Rendered with Chromium {metrics['chromium']} (GPU: {metrics.get('gpu')}), DPR 1, served from this folder.", ""]

    def problems(name):
        s = sc.get(name, {})
        items = []
        if s.get("loadError"):
            items.append(f"load error: {s['loadError']}")
        if s.get("error"):
            items.append(f"harness error: {s['error']}")
        for k in ("pageErrors", "console", "blocked", "failed"):
            for v in s.get(k, [])[:8]:
                items.append(f"{k}: {v}")
        return items

    lines.append("## Scenarios")
    for name, label in (("full", "Default (1535x1024, wallpaper)"), ("checker", "?bg=checker"),
                        ("param-css", "?glass=css"), ("nowebgl", "WebGL turned off in Chromium"),
                        ("fresh-1280x800", "Fresh load at 1280x800")):
        s = sc.get(name)
        if not s:
            continue
        info = s.get("info") or {}
        lines.append(f"- **{label}**: benchReady {'seen' if s.get('ready') else 'not seen (waited 2 s)'}; "
                     f"WebGL contexts: {', '.join(info.get('webglContexts') or []) or 'none'}; "
                     f"search pill box: {fmt_box(info.get('pill'))}; "
                     f"page size {info.get('scroll', {}).get('w')}x{info.get('scroll', {}).get('h')}.")
        for p in problems(name):
            lines.append(f"  - {p}")
    k = sc.get("keyboard", {})
    lines += ["", "## Keyboard",
              f"- Tab presses from page start to the search field: {k.get('tabsToSearch') if k.get('tabsToSearch') is not None else 'not reached within 40'}.",
              f"- Focus order: {' → '.join(k.get('focusPath', [])[:20])}",
              f"- Typed \"aero glass\": field value afterwards = {json.dumps(k.get('typedValue'))}.",
              f"- After Enter: URL {k.get('urlAfterEnter')}, focus on {k.get('activeAfterEnter')}."]
    for p in problems("keyboard"):
        lines.append(f"  - {p}")
    r = sc.get("resize", {})
    lines += ["", "## Live resize (1535x1024 → 1180x820 → 1920x1080 → back)"]
    for step in r.get("steps", []):
        info = step.get("info") or {}
        lines.append(f"- {step['name']}: pill box {fmt_box(info.get('pill'))}, page size {info.get('scroll', {}).get('w')}x{info.get('scroll', {}).get('h')}")
    rr = crops.get("resize_roundtrip")
    if rr:
        lines.append(f"- After returning to 1535x1024, {rr['pct_pixels_over_8']:.2f}% of pixels differ from the first load by more than 8/255.")
    for p in problems("resize"):
        lines.append(f"  - {p}")
    lines += ["", "## Files", "- `compare-pill.png`: the reference pill above your pill crops.",
              "- `compare-full.png`: the reference and your page, each at 50%.",
              "- `full.png`, `checker.png`, `nowebgl.png`, `param-css.png`: full 1535x1024 frames.",
              "- `keyboard-typed.png`: after tabbing to the search field and typing.",
              "- `resize-1180x820.png`, `resize-1920x1080.png`: after a live resize."]
    (fb / "HARNESS.md").write_text("\n".join(lines) + "\n")
    print(f"feedback -> {fb}")


if __name__ == "__main__":
    main()
