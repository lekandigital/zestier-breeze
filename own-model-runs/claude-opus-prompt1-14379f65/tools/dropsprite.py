"""Analysis only (never used by the page): if every drop were the same sprite pasted with normal blending,
out = bg*(1-a) + C*a. Solve a(q) and C(q) per drop-normalised position q by least squares across drops
whose backgrounds differ. dropsprite.py ref.png nodrops.png out-prefix cx,cy,r[,w] ..."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import bilinear
ref = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=np.float64) / 255
bgi = np.asarray(Image.open(sys.argv[2]).convert('RGB'), dtype=np.float64) / 255
pre = sys.argv[3]
drops = []
for a in sys.argv[4:]:
    v = list(map(float, a.split(','))); drops.append(v + [1.0] * (4 - len(v)))
g = np.arange(-1.3, 1.3001, 0.05)
QX, QY = np.meshgrid(g, g); RR = np.hypot(QX, QY)
ring = (RR >= 1.15) & (RR <= 1.3)
Ps, Bs, ws = [], [], []
for cx, cy, r, w in drops:
    # css coords -> index coords: subtract 0.5
    P = bilinear(ref, cx - .5 + QX * r, cy - .5 + QY * r); B = bilinear(bgi, cx - .5 + QX * r, cy - .5 + QY * r)
    B = B + (P[ring] - B[ring]).mean(0)
    Ps.append(P); Bs.append(B); ws.append(w)
Ps = np.array(Ps); Bs = np.array(Bs); ws = np.array(ws)[:, None, None, None]
D = Ps - Bs
# unknowns x = [a, b_r, b_g, b_b]; equation per drop/channel: d_c = -a*bg_c + b_c
# normal equations
A11 = (ws * Bs * Bs).sum((0, 3))                    # sum w bg^2
A1c = -(ws * Bs).sum(0)                             # per channel: sum w (-bg) * 1  -> (H,W,3)
Acc = ws.sum() * np.ones_like(A1c)                  # sum w * 1
r1 = -(ws * Bs * D).sum((0, 3))
rc = (ws * D).sum(0)
H, Wd = QX.shape
a = np.zeros((H, Wd)); C = np.zeros((H, Wd, 3))
for j in range(H):
    for i in range(Wd):
        M = np.zeros((4, 4)); v = np.zeros(4)
        M[0, 0] = A11[j, i]; v[0] = r1[j, i]
        for c in range(3):
            M[0, c + 1] = M[c + 1, 0] = A1c[j, i, c]; M[c + 1, c + 1] = Acc[j, i, c]; v[c + 1] = rc[j, i, c]
        x = np.linalg.lstsq(M + 1e-6 * np.eye(4), v, rcond=None)[0]
        a[j, i] = x[0]; C[j, i] = x[1:] / max(x[0], 1e-3)
fit = Bs * (1 - a[None, ..., None]) + C[None] * a[None, ..., None]
print('rmse sprite per drop:', [round(255 * float(np.sqrt(((fit[k] - Ps[k])[RR <= 1.1] ** 2).mean())), 1) for k in range(len(drops))])
np.save(pre + '-a.npy', a); np.save(pre + '-C.npy', C)
print('alpha (rows qy -1.3..1.3 step .1) x100:')
for j in range(0, H, 2): print('  %+.1f ' % g[j] + ' '.join('%3d' % round(100 * a[j, i]) for i in range(0, Wd, 2)))
print('colour where alpha > .15 (R,G,B 0-255) at selected points:')
for (qx, qy) in [(0, 0), (0, -.4), (0, .4), (.3, -.68), (-.42, -.56), (-.5, .66), (0, .75), (-.7, 0), (.7, 0), (-.98, 0), (.98, 0), (0, -.98), (0, .98), (-.7, .7), (.7, -.7)]:
    i = int(round((qx + 1.3) / .05)); j = int(round((qy + 1.3) / .05))
    print(f'  q=({qx:+.2f},{qy:+.2f}) a={a[j, i]:.2f} C={np.round(255 * C[j, i]).astype(int).tolist()}')
sc = 6
img = np.concatenate([np.clip(a, 0, 1)[..., None].repeat(3, -1), np.clip(C, 0, 1) * (a[..., None] > .08)], 1)
Image.fromarray((img * 255).astype(np.uint8)).resize((img.shape[1] * sc, img.shape[0] * sc), Image.NEAREST).save(pre + '.png')
