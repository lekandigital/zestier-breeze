# usage: prof.py img h|v fixed start end [img2]
import sys
from PIL import Image
import numpy as np
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
mode, fixed, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
img2 = np.asarray(Image.open(sys.argv[6]).convert('RGB')).astype(int) if len(sys.argv) > 6 else None
for t in range(a, b):
    p = img[fixed, t] if mode == 'h' else img[t, fixed]
    s = f'{t:5d} {p[0]:4d}{p[1]:4d}{p[2]:4d}  L={int(p.mean()):4d}'
    if img2 is not None:
        q = img2[fixed, t] if mode == 'h' else img2[t, fixed]
        s += f'   | {q[0]:4d}{q[1]:4d}{q[2]:4d}'
    print(s)
