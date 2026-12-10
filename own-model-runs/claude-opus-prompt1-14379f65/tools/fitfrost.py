"""fitfrost.py panel-rect 'ts' sigma box [box ...] [--check shot.png --stops '[[t,g,[r,g,b]],...]']
Fit a panel's frost stops on chosen visible pixels (boxes x0,y0,x1,y1), against the reference:
  out = g(t)*blur_sigma(wallpaper) + h(t),  g and h piecewise linear in t over the given stop positions ts,
  g shared by the channels, h per channel; linear least squares. Prints stops [t, g, fill] with fill = h/(1-g).
panel-rect: x,y,w,h (t = (y - Y)/H). With --check, also reports how well the current stops + a Gaussian
predict the shot in the same boxes (to confirm the Gaussian stands in for the page's blur)."""
import sys, ast
import numpy as np
from PIL import Image, ImageFilter
a = sys.argv[1:]
X, Y, W, H = map(float, a[0].split(',')); ts = np.array(ast.literal_eval(a[1]), float); sig = float(a[2])
boxes = []; i = 3
while i < len(a) and not a[i].startswith('--'): boxes.append(tuple(map(float, a[i].split(',')))); i += 1
def opt(n): return a[a.index(n) + 1] if n in a else None
gmin = float(opt('--gmin') or 0); gmax = float(opt('--gmax') or 1)
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), float)
BLUR = np.asarray(Image.open('background.png').convert('RGB').filter(ImageFilter.GaussianBlur(sig)), float)
pix = []
for (x0, y0, x1, y1) in boxes:
    yy, xx = np.mgrid[int(y0):int(y1), int(x0):int(x1)]; pix.append(np.stack([yy.ravel(), xx.ravel()], 1))
pix = np.concatenate(pix)
t = np.clip((pix[:, 0] + .5 - Y) / H, 0, 1)
hat = np.array([np.interp(t, ts, np.eye(len(ts))[k]) for k in range(len(ts))]).T     # n x K
B = BLUR[pix[:, 0], pix[:, 1]]; Rv = REF[pix[:, 0], pix[:, 1]]
K = len(ts); n = len(t)
# unknowns: g_k (K), h_kc (3K). rows: 3n
A = np.zeros((3 * n, 4 * K)); b = np.zeros(3 * n)
for c in range(3):
    A[c * n:(c + 1) * n, :K] = hat * B[:, c:c + 1]
    A[c * n:(c + 1) * n, K + c * K:K + (c + 1) * K] = hat
    b[c * n:(c + 1) * n] = Rv[:, c]
# how many pixels support each stop
sup = hat.sum(0)
sol, *_ = np.linalg.lstsq(A, b, rcond=None)
g = np.clip(sol[:K], gmin, gmax)
# refit h with g clipped
A2 = np.zeros((3 * n, 3 * K)); b2 = b - (A[:, :K] @ g)
for c in range(3): A2[c * n:(c + 1) * n, c * K:(c + 1) * K] = hat
hsol, *_ = np.linalg.lstsq(A2, b2, rcond=None)
h = hsol.reshape(3, K).T
pred = A[:, :K] @ g + A2 @ hsol
print('pixels %d  rms %.2f  (support per stop: %s)' % (n, np.sqrt(((pred - b) ** 2).mean()), ' '.join('%.0f' % s for s in sup)))
out = []
for k in range(K):
    fill = np.clip(h[k] / max(1 - g[k], 1e-3), 0, 255) if g[k] < .999 else np.array([0, 0, 0])
    out.append('[%g, %.2f, [%d, %d, %d]]' % (ts[k], g[k], *np.round(fill)))
print('stops: [' + ', '.join(out) + ']')
for k in range(K): print('  t %.3f g %.2f h %s' % (ts[k], g[k], np.round(h[k]).astype(int)))
if '--check' in a:
    shot = np.asarray(Image.open(opt('--check')).convert('RGB'), float); st = ast.literal_eval(opt('--stops'))
    tt = [s[0] for s in st]; gg = np.interp(t, tt, [s[1] for s in st]); F = np.stack([np.interp(t, tt, [s[2][c] for s in st]) for c in range(3)], 1)
    p = gg[:, None] * B + (1 - gg[:, None]) * F; S = shot[pix[:, 0], pix[:, 1]]
    print('check: current stops + Gaussian vs shot: rms %.2f, mean %s' % (np.sqrt(((p - S) ** 2).mean()), np.round((S - p).mean(0), 1)))
