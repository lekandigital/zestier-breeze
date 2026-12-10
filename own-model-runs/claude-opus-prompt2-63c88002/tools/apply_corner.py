#!/usr/bin/env python3
"""Write tools/fit-corner.json (tools/fit_corner.py) into index.html (corner-star glint) and js/materials.js
(LIGHT.light2 and the frame's outer-line multiplier)."""
import json
import re

ROOT = __file__.rsplit('/tools/', 1)[0]
F = json.load(open(f'{ROOT}/tools/fit-corner.json'))
p = f'{ROOT}/index.html'
s = open(p).read()
C1 = F['C1']
new = (f'data-fit="corner-star" data-glint="{F["size"]},0,{F.get("core", 9.5)},{F["rayW"]},{F["rot"]},{F["fall"]},0,7,{F["rayA"]},{F["wid"]}" '
       f'data-glint-mix="{F["A1"]},{F["s1"]},{C1[0]:g},{C1[1]:g},{C1[2]:g},{F["A2"]},{F["D2"]}" '
       f'data-glint-arms="{F["arm1"]},{F["arm2"]},{F["arm3"]},{F["arm4"]},{F.get("len1", 1)},{F.get("len2", 1)},{F.get("len3", 1)},{F.get("len4", 1)}" '
       f'style="--x:{F["cx"]}px; --y:{F["cy"]}px; --gs:{round(F["size"] * 2)}px; --gr:{F["rot"]}deg"')
s, n = re.subn(r'data-fit="corner-star"[^>]*?style="[^"]*"', new, s)
assert n == 1, n
open(p, 'w').write(s)
p = f'{ROOT}/js/materials.js'
s = open(p).read()
lobes = (f"    lobes: [{{ x: {F['xA']}, y: {F['yA']}, lx: {F['lxA']}, ly: {F['lyA']}, amp: {F['aA']}, gamma: {F['gA']} }},\n"
         f"            {{ x: {F['xB']}, y: {F['yB']}, lx: {F['lxB']}, ly: {F['lyB']}, amp: {F['aB']}, gamma: {F['gB']} }}],\n"
         f"    color: [{F['C2'][0]}, {F['C2'][1]}, {F['C2'][2]}],\n")
s, n = re.subn(r"    lobes: \[.*?\],\n    color: \[[^\]]*\],\n", lobes, s, flags=re.S)
assert n == 1, n
s, n = re.subn(r"const LIGHT2 = \{ frame: \[1, [0-9.]+\]", f"const LIGHT2 = {{ frame: [1, {F['kR']}]", s)
assert n == 1, n
open(p, 'w').write(s)
print('applied', {k: F[k] for k in ('A1', 's1', 'A2', 'D2', 'size', 'fall', 'wid', 'kR')})
