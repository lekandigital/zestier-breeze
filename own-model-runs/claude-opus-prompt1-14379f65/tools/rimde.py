"""rimde.py shot.png: mean dE76 in each glass panel's rim band (-1..-9 px inside to +1 outside) vs its interior,
panel rects read from index.html (data-glass elements with left/top/width/height styles; nested ones offset by
their parents is NOT handled, so only stage-level panels and those given explicitly). Measurement only."""
import re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
R = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
M = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=float)
def lab(a):
    a = a / 255; a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92)
    X = a @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]])
    X = X / np.array([.95047, 1, 1.08883]); f = np.where(X > .008856, np.cbrt(X), 7.787 * X + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
dE = np.sqrt(((lab(R) - lab(M)) ** 2).sum(-1))
yy, xx = np.mgrid[0:1024, 0:1535]; X = xx + .5; Y = yy + .5
P = {  # name: x, y, w, h, r (stage px)
    'leftnav': (26.5, 26.2, 336.4, 807.5, 30), 'shell': (382.1, 24, 1104.1, 978.8, 31), 'account': (30.4, 885.2, 332.1, 104.6, 26),
    'compose': (396.6, 95.6, 698, 163, 25), 'feed': (396.5, 270.4, 697.9, 731.65, 25), 'rightcol': (1108.3, 101.2, 358.3, 732.9, 25),
    'botright': (1108.2, 846.3, 358.5, 132.7, 25), 'pill': (1045.04, 41.12, 350.6, 43.7, 21.85), 'gear': (1411.75, 40.15, 47, 45.4, 22.7)}
for n, (x, y, w, h, r) in P.items():
    qx = np.maximum(np.abs(X - x - w / 2) - (w / 2 - r), 0); qy = np.maximum(np.abs(Y - y - h / 2) - (h / 2 - r), 0)
    sd = np.hypot(qx, qy) - r
    rim = (sd > -9) & (sd < 1); inner = sd <= -9
    print('%-9s rim dE %5.2f (n %6d)   interior dE %5.2f' % (n, dE[rim].mean(), rim.sum(), dE[inner].mean()))
