"""Polar profile of a round feature (droplet) against its local background.
polar.py img cx cy r [--sheet out.png] [--bg ring|img2]
Prints: radial profile of dY (mean over angle), angular profile near the rim,
and the brightest interior spots (rho, angle deg; 0 = right, 90 = down)."""
import sys
import numpy as np
from PIL import Image

def bilinear(a, x, y):
    h, w = a.shape[:2]
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy)
            + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)

def polar(a, cx, cy, r, nth=180, rhos=None):
    if rhos is None: rhos = np.arange(0, 1.501, 0.025)
    th = np.radians(np.arange(nth) * 360.0 / nth)
    R, T = np.meshgrid(rhos, th, indexing='ij')
    x = cx + R * r * np.cos(T); y = cy + R * r * np.sin(T)
    return bilinear(a, x, y), rhos, np.degrees(th)

def lum(p): return p[..., 0] * .299 + p[..., 1] * .587 + p[..., 2] * .114

def analyse(path, cx, cy, r, label):
    a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64)
    P, rhos, th = polar(a, cx, cy, r)
    ring = (rhos >= 1.25) & (rhos <= 1.45)
    bg = P[ring].mean(axis=0)            # per-angle background colour (nth,3)
    bgm = bg.mean(axis=0)
    # interpolate background inside: blend angle-local ring colour with the mean
    D = P - bg[None]
    Y = lum(D)
    print(f'[{label}] bg mean RGB {np.round(bgm).astype(int).tolist()}')
    prof = Y.mean(axis=1)
    rgbp = D.mean(axis=1)
    print('  rho   dY    dR    dG    dB')
    for i in range(0, len(rhos), 2):
        print(f'  {rhos[i]:.2f} {prof[i]:+6.1f} {rgbp[i,0]:+5.1f} {rgbp[i,1]:+5.1f} {rgbp[i,2]:+5.1f}')
    # angular profile in the band 0.8-0.95 (crescent) and 0.95-1.05 (outline)
    for lo, hi in [(0.70, 0.85), (0.85, 0.95), (0.95, 1.05)]:
        m = (rhos >= lo) & (rhos <= hi)
        ang = Y[m].mean(axis=0)
        s = '  '.join(f'{int(th[j]):3d}:{ang[j:j+15].mean():+5.1f}' for j in range(0, 180, 15))
        print(f'  ang {lo:.2f}-{hi:.2f}: {s}')
    # interior spots
    m = rhos <= 1.0
    Yi = Y[m]
    spots = []
    Z = Yi.copy()
    for _ in range(5):
        i, j = np.unravel_index(np.argmax(Z), Z.shape)
        spots.append((rhos[i], th[j], Z[i, j]))
        ii = slice(max(0, i - 4), i + 5)
        for dj in range(-12, 13): Z[ii, (j + dj) % 180] = -999
    print('  spots: ' + '  '.join(f'(rho {s[0]:.2f}, {s[1]:.0f}deg, +{s[2]:.0f})' for s in spots))
    return P, D

if __name__ == '__main__':
    a = sys.argv[1:]
    img, cx, cy, r = a[0], float(a[1]), float(a[2]), float(a[3])
    analyse(img, cx, cy, r, img.split('/')[-2] if '/' in img else img)
