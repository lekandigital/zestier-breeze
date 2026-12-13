#!/usr/bin/env python3
"""Turns the full-size screenshots from stills.mjs into the pictures the slider shows, and measures each one against its original.

usage: stills.py <repo> <folder of id.png> <site src folder>
Writes shots/<id>.webp, shots/<id>.thumb.webp, ref/<design>.webp, ref/<design>.thumb.webp, ref/<design>-wall.webp,
tools/diffs.json (average color difference from the original, 0-255) and tools/offs.json (percent of pixels clearly off: any channel more than 12 away)."""
import json, os, sys
import numpy as np
from PIL import Image
repo, shots, src = sys.argv[1:4]
T = os.path.join(repo, 'site/tools'); designs = {d['id']: d for d in json.load(open(T + '/designs.json'))}
p = T + '/diffs.json'; diffs = json.load(open(p)) if os.path.exists(p) else {}
q = T + '/offs.json'; offs = json.load(open(q)) if os.path.exists(q) else {}  # share of pixels with any channel more than 12 of 255 away
os.makedirs(src + '/shots', exist_ok=True); os.makedirs(src + '/ref', exist_ok=True)
refs = {}
for k, d in designs.items():
    im = Image.open(os.path.join(repo, d['source'])).convert('RGB'); refs[k] = im
    im.save(f'{src}/ref/{k}.webp', quality=95, method=6); t = im.copy(); t.thumbnail((720, 720)); t.save(f'{src}/ref/{k}.thumb.webp', quality=86, method=6)
    w = Image.open(os.path.join(repo, d['wall'])).convert('RGB'); w.thumbnail((360, 360)); w.save(f'{src}/ref/{k}-wall.webp', quality=82, method=6)
for m in json.load(open(T + '/manifest.json')):
    f = f"{shots}/{m['id']}.png"
    if not os.path.exists(f):
        if m['id'] not in diffs: print('NO SCREENSHOT', m['id'])
        continue
    im = Image.open(f).convert('RGB'); r = refs[m['design']]
    if im.size != r.size: print('size', m['id'], im.size, r.size); r = r.resize(im.size, Image.LANCZOS)
    d = np.abs(np.asarray(im, np.int16) - np.asarray(r, np.int16))
    diffs[m['id']] = round(float(d.mean()), 2); offs[m['id']] = round(float((d.max(2) > 12).mean() * 100), 1)
    im.save(f"{src}/shots/{m['id']}.webp", quality=94, method=6); t = im.copy(); t.thumbnail((720, 720)); t.save(f"{src}/shots/{m['id']}.thumb.webp", quality=84, method=6)
json.dump(diffs, open(p, 'w'), indent=1); json.dump(offs, open(q, 'w'), indent=1)
for k, v in sorted(diffs.items(), key=lambda x: x[1]): print(f'{v:6.2f} {k}')
