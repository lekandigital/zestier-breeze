"""peaks.py shot.png x0,y0,x1,y1 [thr]: bright point-like peaks (L - local median 9x9 > thr), ref vs shot, matched within 3 px."""
import sys
import numpy as np
from PIL import Image, ImageFilter
x0, y0, x1, y1 = map(int, sys.argv[2].split(',')); thr = float(sys.argv[3]) if len(sys.argv) > 3 else 25
def peaks(f):
    im = Image.open(f).convert('L').crop((x0 - 8, y0 - 8, x1 + 8, y1 + 8))
    a = np.asarray(im, float); m = np.asarray(im.filter(ImageFilter.MedianFilter(11)), float)
    d = a - m; out = []
    for j in range(8, d.shape[0] - 8):
        for i in range(8, d.shape[1] - 8):
            v = d[j, i]
            if v > thr and v == d[j - 2:j + 3, i - 2:i + 3].max(): out.append((i + x0 - 8, j + y0 - 8, round(v), int(a[j, i])))
    return out
R = peaks('targets/reference.png'); M = peaks(sys.argv[1])
print('ref peaks', len(R), 'mine', len(M))
for p in R:
    near = [q for q in M if abs(q[0] - p[0]) <= 3 and abs(q[1] - p[1]) <= 3]
    print('  ref (%d,%d) +%d L%d' % p, '-> mine' if near else '-> MISSING', near[0] if near else '')
for q in M:
    if not [p for p in R if abs(q[0] - p[0]) <= 3 and abs(q[1] - p[1]) <= 3]: print('  mine only (%d,%d) +%d L%d' % q)
