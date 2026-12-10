# Fit the magnifier ring + handle of the pill's search icon, in page coordinates, from an enlarged pill image.
import sys
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
import numpy as np
from PIL import Image
from pillup import K, CX, CY
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
x0, y0, x1, y1 = 88, 40, 175, 120
s = img[y0:y1, x0:x1]; v = s.min(2)
bg = np.percentile(v, 30); pk = np.percentile(v, 99.5); ink = np.clip((v - bg)/(pk - bg), 0, 1)
yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
X = CX + xx*K; Y = CY + yy*K          # page coordinates of each enlarged pixel centre
# ring: pixels in an annulus guess, excluding the handle quadrant beyond the ring
w = ink**2
cx, cy, r = 1080.1, 61.1, 7.2
for it in range(30):
    d = np.hypot(X-cx, Y-cy)
    m = (np.abs(d - r) < 3.2) & ~((X > cx + 3) & (Y > cy + 3) & (d > r + 0.5))
    ww = w*m
    # Kasa-style algebraic fit on the weighted ring pixels
    A = np.c_[X[m], Y[m], np.ones(m.sum())]; b = (X[m]**2 + Y[m]**2)
    sw = np.sqrt(ww[m])
    sol = np.linalg.lstsq(A*sw[:, None], b*sw, rcond=None)[0]
    cx, cy = sol[0]/2, sol[1]/2; r = np.sqrt(sol[2] + cx*cx + cy*cy)
d = np.hypot(X-cx, Y-cy)
m = (np.abs(d - r) < 3.2) & ~((X > cx + 3) & (Y > cy + 3))
# ring thickness: ink-weighted spread of the radial distance, and the radial profile
prof = [(round(rr, 2), round(float(ink[(d > rr-0.15) & (d < rr+0.15) & m].mean()), 2)) for rr in np.arange(r-3, r+3.01, 0.3)]
tot = ink[m].sum()
width = tot / (m.sum()) * 6.4   # area-equivalent band width
print(f'ring centre ({cx:.2f}, {cy:.2f}) r {r:.2f}  band ~{width:.2f}')
print('radial ink', prof)
# handle: pixels beyond the ring in the lower-right
hm = (X > cx + 3) & (Y > cy + 3) & (d > r + 1.2) & (ink > 0.5)
pts = np.c_[X[hm], Y[hm]]; wts = ink[hm]
mu = (pts*wts[:, None]).sum(0)/wts.sum(); C = np.cov((pts-mu).T, aweights=wts)
ev, evec = np.linalg.eigh(C); dirv = evec[:, 1]
proj = (pts-mu) @ dirv; perp = (pts-mu) @ evec[:, 0]
print(f'handle mean ({mu[0]:.2f}, {mu[1]:.2f}) dir ({dirv[0]:.3f}, {dirv[1]:.3f}) extent {proj.min():.2f}..{proj.max():.2f} halfwidth~{np.sqrt(ev[0])*2:.2f}')
end = mu + dirv*proj.max(); print(f'handle far end ({end[0]:.2f}, {end[1]:.2f})')
