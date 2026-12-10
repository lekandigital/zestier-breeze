"""bandE.py shot.png x0,y0,x1,y1 ...: texture band energies (std of L-b1.5, b1.5-b4, b4-b10, b10-b25) for ref, shot, wallpaper; and the wallpaper blurred by sigma s for several s."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10')
def g1(a, s, ax):
    r = int(3*s+1); k = np.exp(-0.5*(np.arange(-r, r+1)/s)**2); k /= k.sum()
    pad = [(0,0)]*a.ndim; pad[ax] = (r, r); p = np.pad(a, pad, mode='edge'); out = np.zeros_like(a)
    for i, w in enumerate(k):
        sl = [slice(None)]*a.ndim; sl[ax] = slice(i, i + a.shape[ax]); out += w * p[tuple(sl)]
    return out
def blur(a, s): return a if s <= 0 else g1(g1(a, s, 0), s, 1)
def bands(a, box):
    x0, y0, x1, y1 = box
    b = [a] + [blur(a, s) for s in (1.5, 4, 10, 25)]
    return [float((b[i] - b[i + 1])[y0:y1, x0:x1].std()) for i in range(4)]
if __name__ == '__main__':
    L = lambda f: np.asarray(Image.open(f).convert('L')).astype(float)
    ref, shot, bg = L('targets/reference.png'), L(sys.argv[1]), L('background.png')
    for bx in sys.argv[2:]:
        box = tuple(map(int, bx.split(',')))
        print(box)
        print('   ref       ', ' '.join('%6.2f' % v for v in bands(ref, box)))
        print('   mine      ', ' '.join('%6.2f' % v for v in bands(shot, box)))
        for s in (0, 2, 4, 6, 8, 12):
            print('   bg blur %2d' % s, ' '.join('%6.2f' % v for v in bands(blur(bg, s), box)))
