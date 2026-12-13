# usage: python3 shots/pillmap.py pill-crop.png  -> luma grid: reference vs crop, and the signed difference
import sys
from PIL import Image, ImageFilter
import numpy as np
ref = np.asarray(Image.open('reference/reference-pill.png').convert('RGB').filter(ImageFilter.BoxBlur(2))).astype(int)
pil = np.asarray(Image.open(sys.argv[1]).convert('RGB').filter(ImageFilter.BoxBlur(2))).astype(int)
xs = [40, 50, 70, 90, 110, 140, 170, 200, 250, 300, 400, 500, 600, 700, 800, 860, 900, 930, 960, 975, 985]
L = lambda a, y, x: int(0.3*a[y,x,0]+0.59*a[y,x,1]+0.11*a[y,x,2])
print('mine - ref luma; rows y, columns x')
print('       ' + ' '.join(f'{x:4d}' for x in xs))
for y in [16, 20, 22, 24, 28, 34, 40, 46, 52, 58, 64, 70, 76, 82, 88, 94, 100, 106, 112, 118, 124, 128, 131, 134, 137, 142]:
    print(f'y{y:3d}   ' + ' '.join(f'{L(pil,y,x)-L(ref,y,x):4d}' for x in xs))
d = np.abs(ref - pil).mean()
print('mean abs diff', round(float(d), 2))
