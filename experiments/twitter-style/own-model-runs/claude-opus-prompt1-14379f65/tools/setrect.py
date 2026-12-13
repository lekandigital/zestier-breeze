#!/usr/bin/env python3
"""Move/resize a top-level stage panel without moving its contents.

  setrect.py index.html <id> x y w h

Sets the panel's inline left/top/width/height (stage px) and shifts the inline
left/top of its direct children (the lines indented 4 spaces under it) by the
opposite amount, so every child keeps its stage position.
"""
import re
import sys

path, pid = sys.argv[1], sys.argv[2]
x, y, w, h = (float(v) for v in sys.argv[3:7])
lines = open(path).read().split('\n')


def fmt(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


start = next(i for i, l in enumerate(lines) if f'id="{pid}"' in l and l.startswith('  <'))
m = re.search(r'left:([-\d.]+)px;top:([-\d.]+)px;width:([-\d.]+)px;height:([-\d.]+)px', lines[start])
ox, oy = float(m.group(1)), float(m.group(2))
dx, dy = x - ox, y - oy
lines[start] = lines[start][:m.start()] + f'left:{fmt(x)}px;top:{fmt(y)}px;width:{fmt(w)}px;height:{fmt(h)}px' + lines[start][m.end():]
n = 0
if not lines[start].rstrip().endswith('></div>'):
    i = start + 1
    while i < len(lines) and not re.match(r'  </', lines[i]):
        l = lines[i]
        if re.match(r'    <[a-z]', l):
            def sub(mm, key, d):
                v = float(mm.group(1)) - d
                return f'{key}:{fmt(v)}' + ('px' if mm.group(2) else 'px')
            l2, k1 = re.subn(r'left:([-\d.]+)(px)?', lambda mm: sub(mm, 'left', dx), l, count=1)
            l2, k2 = re.subn(r'top:([-\d.]+)(px)?', lambda mm: sub(mm, 'top', dy), l2, count=1)
            lines[i] = l2; n += 1
        i += 1
open(path, 'w').write('\n'.join(lines))
print(f'{pid}: moved by ({dx:+.2f}, {dy:+.2f}), size {fmt(w)}x{fmt(h)}; shifted {n} children')
