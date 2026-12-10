"""rimsides.py panel shot.png [shot2.png ...]: rim-band dE (-1..9 px) of one panel split into sides, corners and
x/y segments (8 per side), for one or more shots. Measurement only."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
P = {'leftnav': (26.5, 26.2, 336.4, 807.5, 30), 'shell': (382.1, 24, 1104.1, 978.8, 31), 'account': (30.4, 885.2, 332.1, 104.6, 26),
     'compose': (396.6, 95.6, 698, 163, 25), 'feed': (396.5, 270.4, 697.9, 731.65, 23), 'rightcol': (1108.3, 101.2, 358.3, 732.9, 27),
     'botright': (1108.2, 846.3, 358.5, 132.7, 24), 'pill': (1045.04, 41.12, 350.6, 43.7, 21.85)}
def lab(a):
    a = a / 255; a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92)
    X = a @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]])
    X = X / np.array([.95047, 1, 1.08883]); f = np.where(X > .008856, np.cbrt(X), 7.787 * X + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
name = sys.argv[1]; shots = sys.argv[2:]
x, y, w, h, r = P[name]
R = lab(np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float))
yy, xx = np.mgrid[0:1024, 0:1535]; X = xx + .5; Y = yy + .5
qx = np.abs(X - x - w / 2) - (w / 2 - r); qy = np.abs(Y - y - h / 2) - (h / 2 - r)
sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
band = (sd > -9) & (sd < 1)
corner = (qx > 0) & (qy > 0)
side = np.where(corner, 'C', np.where(qy > qx, np.where(Y < y + h / 2, 'T', 'B'), np.where(X < x + w / 2, 'L', 'R')))
for s in shots:
    dE = np.sqrt(((R - lab(np.asarray(Image.open(s).convert('RGB'), dtype=float))) ** 2).sum(-1))
    out = [f'{s.split("/")[-2]}/{s.split("/")[-1][:10]:10s} all {dE[band].mean():5.2f}']
    for k in 'TRBLC':
        m = band & (side == k)
        out.append(f'{k} {dE[m].mean():5.2f}')
    print('  '.join(out))
    for k in 'TBLR':
        m = band & (side == k)
        if k in 'TB': coord, lo, hi = X, x + r, x + w - r
        else: coord, lo, hi = Y, y + r, y + h - r
        seg = np.linspace(lo, hi, 9)
        print(f'   {k}: ' + ' '.join(f'{dE[m & (coord >= seg[i]) & (coord < seg[i + 1])].mean():5.1f}' for i in range(8)))
