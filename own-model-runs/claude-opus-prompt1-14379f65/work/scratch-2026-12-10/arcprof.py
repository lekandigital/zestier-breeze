import numpy as np, sys
from PIL import Image
r = np.asarray(Image.open('targets/reference.png').convert('RGB')).astype(float)
m = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) if len(sys.argv) > 1 else None
cx, cy, R = 52.2, 932.8, 72.2
def samp(img, x, y):
    x0, y0 = int(np.floor(x)), int(np.floor(y)); fx, fy = x - x0, y - y0
    return (img[y0, x0]*(1-fx)*(1-fy) + img[y0, x0+1]*fx*(1-fy) + img[y0+1, x0]*(1-fx)*fy + img[y0+1, x0+1]*fx*fy)
ds = np.arange(-10, 10.5, 1.0)
print('d:      ' + ' '.join('%5.0f' % d for d in ds))
for ang in range(-100, -35, 5):
    a = np.radians(ang)
    prof = np.array([samp(r, cx + (R+d)*np.cos(a), cy + (R+d)*np.sin(a)).mean() for d in ds])
    line = '%4d ref ' % ang + ' '.join('%5.0f' % v for v in prof)
    if m is not None:
        pm = np.array([samp(m, cx + (R+d)*np.cos(a), cy + (R+d)*np.sin(a)).mean() for d in ds])
        line += '\n     me  ' + ' '.join('%5.0f' % v for v in pm)
    print(line)
