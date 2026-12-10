"""Droplet template: per pixel, split (reference - background) into a white-overlay alpha W and a
dark-overlay alpha K (towards colour Cd), in drop-normalised coordinates, averaged over drops.
droptemplate.py ref.png nodrops.png out-prefix cx,cy,r [...]"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import bilinear

ref = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=np.float64)
bgi = np.asarray(Image.open(sys.argv[2]).convert('RGB'), dtype=np.float64)
pre = sys.argv[3]
drops = [tuple(map(float, a.split(','))) for a in sys.argv[4:]]
g = np.arange(-1.4, 1.4001, 0.05)
QX, QY = np.meshgrid(g, g)
RR = np.hypot(QX, QY)
ring = (RR >= 1.2) & (RR <= 1.4)

def decompose(Cd):
    Ws, Ks, res = [], [], 0.0
    for cx, cy, r in drops:
        P = bilinear(ref, cx + QX * r, cy + QY * r)
        B = bilinear(bgi, cx + QX * r, cy + QY * r)
        B = B + (P[ring] - B[ring]).mean(axis=0)
        d = P - B
        a1 = 255.0 - B; a2 = np.array(Cd)[None, None] - B
        # per-pixel 2x2 normal equations
        s11 = (a1 * a1).sum(-1); s12 = (a1 * a2).sum(-1); s22 = (a2 * a2).sum(-1)
        b1 = (a1 * d).sum(-1); b2 = (a2 * d).sum(-1)
        det = s11 * s22 - s12 * s12 + 1e-6
        W = (s22 * b1 - s12 * b2) / det; K = (s11 * b2 - s12 * b1) / det
        # non-negativity: if one goes negative, solve with the other only
        m = W < 0; K[m] = np.clip(b2[m] / (s22[m] + 1e-6), 0, None); W[m] = 0
        m = K < 0; W[m] = np.clip(b1[m] / (s11[m] + 1e-6), 0, None); K[m] = 0
        fit = W[..., None] * a1 + K[..., None] * a2
        res += ((d - fit) ** 2).sum()
        Ws.append(W); Ks.append(K)
    return np.array(Ws), np.array(Ks), res

best = None
for Cd in [(0, 40, 110), (0, 60, 140), (10, 80, 160), (20, 100, 180), (30, 110, 190), (0, 90, 200), (40, 120, 200), (0, 0, 60)]:
    W, K, res = decompose(Cd)
    print('Cd', Cd, 'residual', round(res / 1e6, 3))
    if best is None or res < best[2]: best = (W, K, res, Cd)
W, K, res, Cd = best
print('best Cd', Cd)
np.save(pre + '-W.npy', W); np.save(pre + '-K.npy', K)
Wm = W.mean(0); Km = K.mean(0)
def show(M, name):
    print(name + ' (rows qy -1.4..1.4 step .1, cols qx -1.4..1.4 step .1), x100:')
    for j in range(0, len(g), 2):
        print('  %+.1f ' % g[j] + ' '.join('%3d' % round(100 * M[j, i]) for i in range(0, len(g), 2)))
show(Wm, 'W mean'); show(Km, 'K mean')
# radial profiles
for name, M in (('W', Wm), ('K', Km)):
    print(name, 'radial:', ' '.join(f'{rho:.2f}:{M[(RR >= rho - .025) & (RR < rho + .025)].mean():.2f}' for rho in np.arange(0, 1.31, 0.1)))
# images
sc = 8
im = np.zeros((len(g), len(g) * 2 + 2, 3))
im[:, :len(g)] = np.clip(Wm, 0, 1)[..., None] * 255
im[:, len(g) + 2:, 0] = np.clip(Km * 2, 0, 1) * 255
Image.fromarray(im.astype(np.uint8)).resize((im.shape[1] * sc, im.shape[0] * sc), Image.NEAREST).save(pre + '.png')
per = np.concatenate([np.concatenate([np.clip(W[i], 0, 1), np.clip(K[i] * 2, 0, 1)], 1) for i in range(len(drops))], 0)
Image.fromarray((per * 255).astype(np.uint8)).resize((per.shape[1] * 5, per.shape[0] * 5), Image.NEAREST).save(pre + '-each.png')
