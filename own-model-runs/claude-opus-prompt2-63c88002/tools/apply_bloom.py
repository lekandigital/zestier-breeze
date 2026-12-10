#!/usr/bin/env python3
"""Write tools/fit-bloom.json (tools/fit_bloom.py) into index.html: the corner-star glint's mix layers and ray sets."""
import json
import re

ROOT = __file__.rsplit('/tools/', 1)[0]
P = json.load(open(f'{ROOT}/tools/fit-bloom.json'))
sets = []
for k in range(3):
    g = lambda n: P[f's{k}{n}']
    if max(g('a1'), g('a2'), g('a3'), g('a4')) <= 0:
        continue
    sets.append(','.join(f'{v:g}' for v in [g('rot'), g('len'), g('fall'), g('W'), g('wid'), g('a1'), g('a2'), g('a3'), g('a4'),
                                            g('l1'), g('l2'), g('l3'), g('l4')]))
C1 = P['C1']
longest = max(P[f's{k}len'] * max(P[f's{k}l{i}'] for i in range(1, 5)) for k in range(3))
new = (f'data-fit="corner-star" data-glint="{longest:g},0,{P["ramp"]:g},1,48.5,1,0,7,1" '
       f'data-glint-mix="{P["A1"]:g},{P["sig1"]:g},{C1[0]:g},{C1[1]:g},{C1[2]:g},{P["A2"]:g},{P["D2"]:g}" '
       f'data-glint-rays="{" | ".join(sets)}" '
       f'style="--x:{P["cx"]:g}px; --y:{P["cy"]:g}px; --gs:{round(longest * 1.5)}px; --gr:48.5deg"')
p = f'{ROOT}/index.html'
s = open(p).read()
s, n = re.subn(r'data-fit="corner-star"[^>]*?style="[^"]*"', new, s)
assert n == 1, n
open(p, 'w').write(s)
print(new)
