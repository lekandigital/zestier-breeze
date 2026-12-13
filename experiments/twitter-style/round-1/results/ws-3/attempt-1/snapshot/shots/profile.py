# usage: python3 shots/profile.py render.png  -> reference vs render colour samples
import sys
from PIL import Image, ImageFilter
import numpy as np
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB').filter(ImageFilter.BoxBlur(2))).astype(int)
ren = np.asarray(Image.open(sys.argv[1]).convert('RGB').filter(ImageFilter.BoxBlur(2))).astype(int)
def col(name, x, ys):
    out = []
    for y in ys:
        r, n = ref[y, x], ren[y, x]
        out.append(f'y{y}: ref({r[0]:3d},{r[1]:3d},{r[2]:3d}) ren({n[0]:3d},{n[1]:3d},{n[2]:3d}) d{int(np.abs(r-n).mean()):3d}')
    print(f'--- {name} x={x}'); print('\n'.join('   ' + o for o in out))
col('sidebar', 220, [40, 60, 80, 100, 180, 240, 300, 700, 760, 810])
col('pill', 1220, [36, 46, 52, 62, 74, 78, 88])
col('header', 600, [34, 50, 70, 88])
col('header', 800, [34, 50, 70, 88])
col('header', 1000, [34, 50, 70, 88])
col('feed', 700, [300, 500, 850, 950, 985])
col('rcol', 1300, [130, 400, 700, 800])
col('profile', 200, [900, 940, 970])
col('rbot', 1300, [870, 910, 950])
col('gaps', 1101, [300, 500, 700, 900])
col('gaps', 390, [300, 500, 700, 900])
col('outside', 10, [300, 500, 700, 900])
col('outside', 1520, [300, 500, 700, 950])
col('bottom', 700, [1006, 1015, 1020])
d = np.abs(ref - ren).mean()
print('mean abs diff (blurred):', round(float(d), 2))
