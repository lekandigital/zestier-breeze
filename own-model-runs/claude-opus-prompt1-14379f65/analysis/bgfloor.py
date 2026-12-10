import sys; sys.path.insert(0, 'tools')
import numpy as np
from imgmath import load, gblur, de76
R = load('targets/reference.png'); W = load('background.png')
regions = {
 'sky-left x0-22 y40-560': (slice(40,560), slice(0,22)),
 'sky-top y0-18 x400-1000': (slice(0,18), slice(420,900)),
 'sky-gap x367-379 y60-560': (slice(60,560), slice(367,379)),
 'sky-right x1492-1535 y250-330': (slice(250,330), slice(1492,1535)),
 'grass-left x0-22 y700-1024': (slice(700,1024), slice(0,22)),
 'grass-bot y1004-1024 x400-1100': (slice(1004,1024), slice(420,1080)),
 'grass-gap y840-880 x40-120': (slice(840,880), slice(40,120)),
 'grass-right x1492-1535 y900-1024': (slice(900,1024), slice(1492,1535)),
 'grass-gap2 x367-379 y700-1000': (slice(700,1000), slice(367,379)),
}
for s in [0, 1, 2, 3, 4, 6, 8]:
    B = gblur(W, s) if s else W
    row = []
    for k, (ys, xs) in regions.items():
        r = R[ys, xs].reshape(-1,3); b = B[ys, xs].reshape(-1,3)
        rm = np.sqrt(((r-b)**2).mean())
        # per-channel affine fit
        fit = np.empty_like(b)
        for c in range(3):
            A = np.c_[b[:,c], np.ones(len(b))]
            coef, *_ = np.linalg.lstsq(A, r[:,c], rcond=None)
            fit[:,c] = A @ coef
        rf = np.sqrt(((r-fit)**2).mean())
        row.append(f'{rm:5.1f}/{rf:4.1f}')
    print(f'sigma {s}:', ' | '.join(row))
print('regions:', list(regions))
for k,(ys,xs) in regions.items():
    print(k, 'ref mean', R[ys,xs].reshape(-1,3).mean(0).round(1), 'bg mean', W[ys,xs].reshape(-1,3).mean(0).round(1))
