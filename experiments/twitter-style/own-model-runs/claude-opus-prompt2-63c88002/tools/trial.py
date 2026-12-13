#!/usr/bin/env python3
"""Trial material overrides with one shot each: insert JS before MATERIALS_DARK, shoot, score, restore js/materials.js.
  python3 -I tools/trial.py "$PWD" 'label|MATERIALS.pill = { ...MATERIALS.pill, blob1: [0.62, -1, 16, 0.5] };' ['label|JS' ...]
  ('base|' = no override). Check the disk first: sh tools/diskok.sh
Scores: pill crop MAE at 1x (1034,34,1407,94), the rim band, and listed boxes."""
import subprocess, sys, shutil, json
from pathlib import Path
import numpy as np
from PIL import Image

demo = Path(sys.argv[1])
mats = demo / "js/materials.js"
orig = mats.read_text()
ref = np.asarray(Image.open(demo / "reference/reference-full.png").convert("RGB")).astype(float)
BOXES = {"crop": (1034, 34, 1407, 94), "TRcorner": (1370, 40, 1392, 52), "BRcorner": (1376, 72, 1394, 84),
         "toprim": (1240, 40, 1372, 47), "capR": (1384, 44, 1398, 82), "capL": (1040, 40, 1064, 86), "capLmid": (1040, 52, 1050, 74)}


def score(path):
    b = np.asarray(Image.open(path).convert("RGB")).astype(float)
    return {k: round(float(np.abs(b[y0:y1, x0:x1] - ref[y0:y1, x0:x1]).mean()), 3) for k, (x0, y0, x1, y1) in BOXES.items()}


try:
    for spec in sys.argv[2:]:
        label, js = spec.split("|", 1)
        src = orig.replace("export const MATERIALS_DARK = ", js + "\nexport const MATERIALS_DARK = ", 1) if js else orig
        mats.write_text(src)
        r = subprocess.run(["node", "tools/shoot.mjs", "--out", "shots/trial.png"], cwd=demo, capture_output=True, text=True)
        log = r.stdout + r.stderr
        j = json.loads(log[log.index("{"):])
        bad = {k: j[k] for k in ("console", "pageErrors", "blocked", "failed") if j.get(k)}
        print(label, score(demo / "shots/trial.png"), "LOG " + str(bad) if bad else "", flush=True)
finally:
    mats.write_text(orig)
    (demo / "shots/trial.png").unlink(missing_ok=True)
