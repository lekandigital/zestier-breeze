import numpy as np
from PIL import Image
def g1(a, s, ax):
    if s <= 0: return a
    r = int(3*s+1); k = np.exp(-0.5*(np.arange(-r, r+1)/s)**2); k /= k.sum()
    pad = [(0,0)]*a.ndim; pad[ax] = (r, r)
    p = np.pad(a, pad, mode='edge')
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        sl = [slice(None)]*a.ndim; sl[ax] = slice(i, i + a.shape[ax]); out += w * p[tuple(sl)]
    return out
def blur(a, s): return g1(g1(a, s, 0), s, 1)
ref = np.asarray(Image.open('targets/reference.png').convert('L')).astype(float)
bg = np.asarray(Image.open('background.png').convert('L')).astype(float)
shot = np.asarray(Image.open('iterations/25/shot.png').convert('L')).astype(float)
regions = {'gap-bl': (0, 832, 360, 884), 'left-margin': (0, 600, 14, 1024), 'bottom': (0, 1004, 1535, 1024), 'right-margin': (1500, 600, 1535, 1024)}
def hp(a, s=6): return a - blur(a, s)
for name, (x0, y0, x1, y1) in regions.items():
    R = hp(ref)[y0:y1, x0:x1]
    print(name, 'ref hp std %.2f' % R.std(), ' mine hp std %.2f' % hp(shot)[y0:y1, x0:x1].std(), ' corr(ref, mine) %.2f' % np.corrcoef(R.ravel(), hp(shot)[y0:y1, x0:x1].ravel())[0, 1])
    for s in (0, 0.7, 1, 1.5, 2, 3, 4):
        B = hp(blur(bg, s))[y0:y1, x0:x1]
        print('   wallpaper sigma %.1f: hp std %.2f corr %.2f' % (s, B.std(), np.corrcoef(R.ravel(), B.ravel())[0, 1]))
