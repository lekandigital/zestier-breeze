#!/usr/bin/env python3
"""Icon sheet: reference | mine at N x for a list of icon boxes. iconsheet.py shot.png out.png [scale]"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from PIL import Image, ImageDraw
from imgmath import load
ROOT = __file__.rsplit('/', 2)[0]
R = load(f'{ROOT}/targets/reference.png'); S = load(sys.argv[1]); out = sys.argv[2]
sc = int(sys.argv[3]) if len(sys.argv) > 3 else 5
ICONS = [  # name, cx, cy, half-size
    ('bird', 88, 76.5, 24), ('home', 88, 147, 16), ('search', 88, 201, 16), ('bell', 88, 257, 16), ('mail', 88, 312.5, 16),
    ('explore', 88, 368.5, 16), ('bookmark', 88, 426, 16), ('lists', 88, 482, 16), ('comm', 88, 537.5, 16), ('x', 88, 593, 16),
    ('profile', 88, 647.5, 16), ('more', 88, 702, 16), ('feather', 155.5, 768.5, 18),
    ('img', 519, 214, 14), ('square', 569, 214, 14), ('poll', 619, 214, 14), ('emoji', 669, 214, 14), ('sched', 718.5, 214, 14), ('pin', 767, 214, 14),
    ('globe', 860, 214, 12), ('chev', 951.5, 215, 8), ('reply', 505, 379, 13), ('rt', 635.5, 379, 14), ('like', 764.5, 379, 13), ('views', 898, 379, 12), ('share', 1041.5, 379, 12),
    ('dots', 1053.5, 305.5, 13), ('mag', 1079, 60, 14), ('gear', 1435, 63, 16), ('chevdown', 1421, 790, 11), ('acctdots', 316.5, 936.5, 16), ('bead', 309, 257, 17),
]
tiles = []
for name, cx, cy, h in ICONS:
    x0, y0 = int(round(cx - h)), int(round(cy - h)); w = 2 * h
    a = Image.fromarray(np.clip(R[y0:y0 + w, x0:x0 + w], 0, 255).astype(np.uint8)).resize((w * sc, w * sc), Image.NEAREST)
    b = Image.fromarray(np.clip(S[y0:y0 + w, x0:x0 + w], 0, 255).astype(np.uint8)).resize((w * sc, w * sc), Image.NEAREST)
    tiles.append((name, a, b))
cols = 4
cw = max(t[1].width * 2 + 12 for t in tiles); ch = max(t[1].height + 16 for t in tiles)
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cw * cols, ch * rows), (40, 40, 40)); d = ImageDraw.Draw(sheet)
for i, (name, a, b) in enumerate(tiles):
    X, Y = (i % cols) * cw, (i // cols) * ch
    d.text((X + 4, Y + 1), name, fill=(255, 255, 0))
    sheet.paste(a, (X + 2, Y + 14)); sheet.paste(b, (X + a.width + 6, Y + 14))
sheet.save(out)
print(out, sheet.size)
