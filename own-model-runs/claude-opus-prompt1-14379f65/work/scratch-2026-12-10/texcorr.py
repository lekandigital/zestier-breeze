"""texcorr.py shot.png box...: correlation of band-passed (blur s1 - blur 25) reference vs wallpaper (and vs shot), and the LS gain"""
import sys, numpy as np
from PIL import Image
sys.path.insert(0, '/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10')
from bandE import blur
L = lambda f: np.asarray(Image.open(f).convert('L')).astype(float)
ref, shot, bg = L('targets/reference.png'), L(sys.argv[1]), L('background.png')
for bx in sys.argv[2:]:
    x0, y0, x1, y1 = map(int, bx.split(','))
    print((x0, y0, x1, y1))
    for s in (2, 4, 6, 8):
        r = blur(ref, s) - blur(ref, 25); w = blur(bg, s) - blur(bg, 25); m = blur(shot, s) - blur(shot, 25)
        r, w, m = r[y0:y1, x0:x1].ravel(), w[y0:y1, x0:x1].ravel(), m[y0:y1, x0:x1].ravel()
        c = np.corrcoef(r, w)[0, 1]; g = (r * w).sum() / (w * w).sum(); cm = np.corrcoef(r, m)[0, 1]
        print('   s %d  corr(ref, wall) %.2f  LS gain %.3f   corr(ref, mine) %.2f  std ref %.2f wall %.2f mine %.2f' % (s, c, g, cm, r.std(), w.std(), m.std()))
