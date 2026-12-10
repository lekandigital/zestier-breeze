# usage: corner.py img x0 y0 dx dy n   -> luminance along diagonal from (x0,y0) stepping (dx,dy)
import sys
from PIL import Image
import numpy as np
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float).mean(axis=2)
x0, y0, dx, dy, n = map(int, sys.argv[2:7])
vals = []
for k in range(n):
    x, y = x0 + dx * k, y0 + dy * k
    vals.append(f'{k}:{int(img[y, x])}')
print(' '.join(vals))
