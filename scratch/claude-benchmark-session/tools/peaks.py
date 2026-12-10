# usage: peaks.py img h|v fixed start end [thresh]
# prints positions where luminance has a sharp local max (rim lines)
import sys
from PIL import Image
import numpy as np
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
mode, fixed, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
th = float(sys.argv[6]) if len(sys.argv) > 6 else 25
L = img.mean(axis=2)
line = L[fixed, :] if mode == 'h' else L[:, fixed]
out = []
for t in range(max(a, 2), min(b, len(line) - 2)):
    v = line[t]
    if v >= line[t-1] and v >= line[t+1]:
        base = min(line[t-2], line[t+2])
        if v - base >= th:
            out.append(f'{t}({int(v)},+{int(v-base)})')
print(mode, fixed, ' '.join(out))
