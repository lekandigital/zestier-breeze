import numpy as np, sys
from PIL import Image
def g1(a, s, ax):
    if s <= 0: return a
    r = int(3*s+1); k = np.exp(-0.5*(np.arange(-r, r+1)/s)**2); k /= k.sum()
    pad = [(0,0)]*a.ndim; pad[ax] = (r, r); p = np.pad(a, pad, mode='edge'); out = np.zeros_like(a)
    for i, w in enumerate(k):
        sl = [slice(None)]*a.ndim; sl[ax] = slice(i, i + a.shape[ax]); out += w * p[tuple(sl)]
    return out
def blur(a, s): return g1(g1(a, s, 0), s, 1)
def hp(a, s=8): return a - blur(a, s)
ref = np.asarray(Image.open('targets/reference.png').convert('L')).astype(float)
shot = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.asarray(Image.open('background.png').convert('L')).astype(float)
boxes = [tuple(map(int, b.split(','))) for b in sys.argv[2:]]
for (x0, y0, x1, y1) in boxes:
    R = hp(ref)[y0:y1, x0:x1]; M = hp(shot)[y0:y1, x0:x1]
    print('box', (x0, y0, x1, y1), 'ref hp std %.2f  mine %.2f  corr %.2f' % (R.std(), M.std(), np.corrcoef(R.ravel(), M.ravel())[0, 1]))
    for s in (1, 2, 3, 4, 6, 8):
        B = hp(blur(bg, s))[y0:y1, x0:x1]
        print('    bg sigma %d: hp std %.2f  corr with ref %.2f' % (s, B.std(), np.corrcoef(R.ravel(), B.ravel())[0, 1]))
