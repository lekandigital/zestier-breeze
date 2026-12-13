"""regde.py a.png b.png ... -- mean dE76 vs the reference over named boxes (x0,y0,x1,y1)"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/Users/lekan/Dev/aero-glass-own-model-2026-12-09/tools')
from imgmath import srgb_to_lab, de76
R = srgb_to_lab(np.asarray(Image.open('/Users/lekan/Dev/aero-glass-own-model-2026-12-09/targets/reference.png').convert('RGB')).astype(float))
boxes = {}
shots = []
for a in sys.argv[1:]:
    if '=' in a: k, v = a.split('='); boxes[k] = tuple(map(int, v.split(',')))
    else: shots.append(a)
for s in shots:
    d = de76(srgb_to_lab(np.asarray(Image.open(s).convert('RGB')).astype(float)), R)
    print(s.split('/')[-1].ljust(12), '  '.join(f'{k} {d[y0:y1, x0:x1].mean():.2f}' for k, (x0, y0, x1, y1) in boxes.items()), f' global {d.mean():.3f}')
