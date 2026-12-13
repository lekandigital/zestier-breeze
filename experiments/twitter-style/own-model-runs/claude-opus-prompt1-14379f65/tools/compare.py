#!/usr/bin/env python3
"""Compare a render with the reference.

  compare.py <iteration dir>      (expects shot.png and, optionally, shot-pill.png in it)

Writes into the same dir:
  compare.png   reference | mine (top), ΔE heat map x3 | 50/50 blend (bottom), half scale
  crops-key.png fixed key details, reference | mine | |diff|x3, enlarged
  crops-worst.png  the 10 worst 48 px tiles (by mean ΔE), same layout
  pill.png      e7 pill reference / my pill (1024x162) / |diff|x3
  metrics.txt   mean ΔE per region (ranked) + panel band colours (ref vs mine)
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import json
import numpy as np
from PIL import Image, ImageDraw
from imgmath import load, srgb_to_lab

ROOT = __file__.rsplit('/', 2)[0]
D = sys.argv[1].rstrip('/')
REF = load(f'{ROOT}/targets/reference.png')
MINE = load(f'{D}/shot.png')
assert MINE.shape == REF.shape, MINE.shape

LR, LM = srgb_to_lab(REF), srgb_to_lab(MINE)
DE = np.sqrt(((LR - LM) ** 2).sum(-1))

REGIONS = {
    # panels (interiors) and details: x0, y0, x1, y1
    'leftnav': (27, 27, 362, 833), 'account': (31, 886, 362, 989), 'shell-top': (383, 25, 1040, 96),
    'compose': (397, 96, 1094, 260), 'feed': (397, 271, 1094, 1000), 'rightcol': (1109, 102, 1466, 833),
    'botright': (1109, 847, 1466, 978), 'search-pill': (1040, 36, 1400, 90), 'gear': (1406, 34, 1464, 92),
    'home-pill': (50, 116, 342, 176), 'tweet-btn': (50, 735, 334, 805), 'audience+post': (830, 188, 1076, 240),
    'trend': (1126, 172, 1448, 314), 'nav-icons': (60, 50, 116, 725), 'compose-icons': (500, 196, 790, 232),
    'feed-actions': (480, 360, 1065, 785), 'shell-gaps': (1094, 100, 1109, 1000),
    'bg-left': (0, 0, 26, 1024), 'bg-right': (1487, 0, 1535, 1024), 'bg-bottom': (0, 1002, 1535, 1024),
    'bg-top': (0, 0, 1535, 24), 'bg-gap': (363, 30, 382, 1000), 'bg-between': (30, 834, 362, 885),
}
KEY = [  # name, x, y, w, h, scale
    ('pill', 1036, 34, 430, 60, 2), ('home', 46, 112, 300, 66, 2), ('tweet', 46, 730, 290, 80, 2),
    ('leftnav-top', 18, 18, 160, 110, 2), ('compose-bar', 495, 186, 590, 56, 2), ('feed-row1', 400, 286, 300, 110, 2),
    ('trend', 1120, 168, 340, 150, 2), ('account', 22, 876, 348, 120, 2), ('flare', 860, 0, 170, 110, 2),
    ('right-edge', 1440, 80, 95, 230, 2), ('feed-bottom', 390, 930, 300, 80, 2), ('chev', 1380, 740, 100, 100, 2),
]


def to_img(a):
    return Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8))


def heat(de):
    v = np.clip(de * 3 / 100.0, 0, 1)
    r = np.clip(v * 3, 0, 1); g = np.clip(v * 3 - 1, 0, 1); b = np.clip(v * 3 - 2, 0, 1)
    return np.stack([r, g, b], -1) * 255


def triple(x, y, w, h, s):
    a = to_img(REF[y:y + h, x:x + w]); b = to_img(MINE[y:y + h, x:x + w])
    d = to_img(np.clip(np.abs(REF[y:y + h, x:x + w] - MINE[y:y + h, x:x + w]) * 3, 0, 255))
    W, H = int(w * s), int(h * s)
    rs = Image.NEAREST if s >= 3 else Image.BICUBIC
    return [im.resize((W, H), rs) for im in (a, b, d)]


def sheet(rows, path, label=True, maxw=1500):
    # rows: list of (name, [a, b, d])
    pad = 4
    W = max(sum(i.width for i in ims) + pad * 2 for _, ims in rows)
    H = sum(ims[0].height + pad + (14 if label else 0) for _, ims in rows)
    out = Image.new('RGB', (W, H), (255, 0, 255))
    dr = ImageDraw.Draw(out)
    y = 0
    for name, ims in rows:
        if label:
            dr.rectangle([0, y, W, y + 13], fill=(30, 30, 30)); dr.text((4, y + 1), name, fill=(255, 255, 255)); y += 14
        x = 0
        for im in ims:
            out.paste(im, (x, y)); x += im.width + pad
        y += ims[0].height + pad
    if out.width > maxw:
        out = out.resize((maxw, int(out.height * maxw / out.width)), Image.LANCZOS)
    out.save(path)


# compare.png
half = lambda a: to_img(a).resize((768, 512), Image.LANCZOS)
cmp = Image.new('RGB', (768 * 2 + 4, 512 * 2 + 4), (255, 0, 255))
cmp.paste(half(REF), (0, 0)); cmp.paste(half(MINE), (772, 0))
cmp.paste(half(heat(DE)), (0, 516)); cmp.paste(half((REF + MINE) / 2), (772, 516))
cmp.save(f'{D}/compare.png')

# key crops (two columns of rows)
rows = [(f'{n} ({x},{y} {w}x{h})', triple(x, y, w, h, s)) for n, x, y, w, h, s in KEY]
sheet(rows[:6], f'{D}/crops-key1.png'); sheet(rows[6:], f'{D}/crops-key2.png')

# worst tiles
T = 48
tiles = []
for ty in range(0, 1024 - T + 1, T // 2):
    for tx in range(0, 1535 - T + 1, T // 2):
        tiles.append((float(DE[ty:ty + T, tx:tx + T].mean()), tx, ty))
tiles.sort(reverse=True)
picked = []
for v, tx, ty in tiles:
    if all(abs(tx - px) >= T or abs(ty - py) >= T for _, px, py in picked):
        picked.append((v, tx, ty))
    if len(picked) == 10:
        break
rows = [(f'tile ({tx},{ty}) dE {v:.1f}', triple(max(0, tx - 12), max(0, ty - 12), T + 24, T + 24, 3)) for v, tx, ty in picked]
sheet(rows[:5], f'{D}/crops-worst1.png'); sheet(rows[5:], f'{D}/crops-worst2.png')

# pill
lines = []
try:
    P = load(f'{D}/shot-pill.png'); PR = load(f'{ROOT}/targets/reference-pill.png')
    pd = np.clip(np.abs(P - PR) * 3, 0, 255)
    out = Image.new('RGB', (1024, 162 * 3 + 8), (255, 0, 255))
    out.paste(to_img(PR), (0, 0)); out.paste(to_img(P), (0, 166)); out.paste(to_img(pd), (0, 332))
    out.save(f'{D}/pill.png')
    pde = np.sqrt(((srgb_to_lab(P) - srgb_to_lab(PR)) ** 2).sum(-1))
    lines.append(f'PILL (1024x162 enlarged crop vs e7): mean dE {pde.mean():.2f}')
except FileNotFoundError:
    lines.append('PILL: no shot-pill.png')

lines.append(f'GLOBAL mean dE {DE.mean():.2f}   median {np.median(DE):.2f}   RMSE(rgb) {np.sqrt(((REF - MINE) ** 2).mean()):.2f}')
res = []
for n, (x0, y0, x1, y1) in REGIONS.items():
    res.append((float(DE[y0:y1, x0:x1].mean()), n))
res.sort(reverse=True)
lines.append('REGIONS (mean dE, ranked):')
for v, n in res:
    lines.append(f'  {v:6.2f}  {n}')
lines.append('WORST TILES: ' + ', '.join(f'({tx},{ty}) {v:.1f}' for v, tx, ty in picked))
# band colours for the main panels: ref vs mine (mean RGB) in 6 vertical bands of the interior
lines.append('PANEL BANDS (interior, x inset 14 px; mean RGB ref -> mine):')
for n in ['leftnav', 'account', 'shell-top', 'compose', 'feed', 'rightcol', 'botright', 'trend']:
    x0, y0, x1, y1 = REGIONS[n]
    x0 += 14; x1 -= 14; y0 += 10; y1 -= 10
    nb = 6 if y1 - y0 > 200 else 2
    e = np.linspace(y0, y1, nb + 1).astype(int)
    parts = []
    for i in range(nb):
        r = REF[e[i]:e[i + 1], x0:x1].reshape(-1, 3).mean(0); m = MINE[e[i]:e[i + 1], x0:x1].reshape(-1, 3).mean(0)
        parts.append(f'y{e[i]}: {tuple(int(v) for v in r)}->{tuple(int(v) for v in m)}')
    lines.append(f'  {n}: ' + ' | '.join(parts))
open(f'{D}/metrics.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
