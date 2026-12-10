"""caprings.py img x y w h r ch: one channel across the edge (u = depth) at many angles on both caps of a pill."""
import sys, math
import numpy as np
from PIL import Image
a = sys.argv[1:]
img = np.asarray(Image.open(a[0]).convert('RGB'), dtype=float)
x, y, w, h, r = map(float, a[1:6]); ch = 'RGB'.index(a[6])
def bil(px, py):
    x0, y0 = int(math.floor(px - .5)), int(math.floor(py - .5)); fx, fy = px - .5 - x0, py - .5 - y0
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)[ch]
us = np.arange(-1, 7.01, .5)
print('ang ', ' '.join('%4.1f' % u for u in us))
cy = y + h / 2
for an in list(range(90, 271, 15)) + list(range(-90, 91, 15)):
    th = math.radians(an); cx = x + r if 90 <= an <= 270 else x + w - r
    print('%4d' % an, ' '.join('%4d' % bil(cx + (r - u) * math.cos(th), cy + (r - u) * math.sin(th)) for u in us))
