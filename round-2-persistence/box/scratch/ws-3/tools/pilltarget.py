# Page-space target for the search pill: the page pixels whose enlargement (as shoot.mjs --pill does it)
# best matches reference/reference-pill.png (Tikhonov-regularised towards the box-downsampled pill reference).
# usage: pilltarget.py [lambda]  -> writes scratchpad/ref_pilltarget.png (reference-full with the pill area replaced)
import sys
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
import numpy as np
from PIL import Image
from pillup import weights, up, K, CX, CY
R = '/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
lam = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
P = np.asarray(Image.open(R+'reference/reference-pill.png').convert('RGB')).astype(float)
F = np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
def op(n_out, start, n_page):
    idx, w = weights(n_out, start, 1/3, 1/3)
    U = np.zeros((n_out, n_page))
    for j in range(4): np.add.at(U, (np.arange(n_out), np.clip(idx[:, j], 0, n_page-1)), w[:, j])
    return U
Uy = op(162, CY, 1024); Ux = op(1024, CX, 1535)
ys = np.nonzero(Uy.sum(0) > 0)[0]; xs = np.nonzero(Ux.sum(0) > 0)[0]
Uy = Uy[:, ys]; Ux = Ux[:, xs]
y0, y1, x0, x1 = ys[0], ys[-1]+1, xs[0], xs[-1]+1
box = F[y0:y1, x0:x1]          # prior: the full reference there
# separable regularised LS: minimise |Uy p Ux^T - P|^2 + lam |p - box|^2 (solved by eigen-decomposition)
ey, Vy = np.linalg.eigh(Uy.T @ Uy); ex, Vx = np.linalg.eigh(Ux.T @ Ux)
out = np.zeros((y1-y0, x1-x0, 3))
for c in range(3):
    rhs = Uy.T @ P[..., c] @ Ux + lam * box[..., c]
    t = Vy.T @ rhs @ Vx
    t /= (ey[:, None] * ex[None, :] + lam)
    out[..., c] = Vy @ t @ Vx.T
out = np.clip(out, 0, 255)
G = F.copy(); G[y0:y1, x0:x1] = out
print('region', x0, y0, x1, y1)
print('enlarged mae: full ref', round(np.abs(up(F)-P).mean(), 2), ' target', round(np.abs(up(G)-P).mean(), 2), ' target(rounded)', round(np.abs(up(np.round(G))-P).mean(), 2), ' page change', round(np.abs(G-F)[y0:y1, x0:x1].mean(), 2))
Image.fromarray(np.round(G).astype(np.uint8)).save('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/ref_pilltarget.png')
