import numpy as np
from PIL import Image
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float).mean(-1)
me = np.asarray(Image.open('shots/full.png').convert('RGB')).astype(float).mean(-1)
cx, cy, rx, ry = 1412 + 23, 41 + 22, 23.0, 22.0
def samp(img, x, y):
    x0, y0 = int(np.floor(x - .5)), int(np.floor(y - .5)); ax, ay = x - .5 - x0, y - .5 - y0
    return img[y0,x0]*(1-ax)*(1-ay)+img[y0,x0+1]*ax*(1-ay)+img[y0+1,x0]*(1-ax)*ay+img[y0+1,x0+1]*ax*ay
ds = np.arange(-4, 10.5, 0.5)   # px inside the edge (negative = outside)
print('depth ' + ' '.join(f'{d:5.1f}' for d in ds))
for ang in range(0, 360, 45):   # 0 = right, 90 = down (screen)
    a = np.radians(ang); ux, uy = np.cos(a), np.sin(a)
    rr = 1 / np.hypot(ux / rx, uy / ry)
    pr = [samp(ref, cx + ux * (rr - d), cy + uy * (rr - d)) for d in ds]
    pm = [samp(me, cx + ux * (rr - d), cy + uy * (rr - d)) for d in ds]
    print(f'{ang:3d} R ' + ' '.join(f'{v:5.0f}' for v in pr))
    print(f'    M ' + ' '.join(f'{v:5.0f}' for v in pm))
