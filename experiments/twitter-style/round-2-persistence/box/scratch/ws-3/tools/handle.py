# Handle ridge of the pill's search icon: perpendicular peak offset and brightness along the handle axis.
import sys
sys.path.insert(0, '/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools')
import numpy as np
from PIL import Image
from pillup import K, CX, CY
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float).min(2)
cx, cy = float(sys.argv[2]), float(sys.argv[3])
H, W = img.shape
def samp(px, py):   # bilinear sample of the enlarged image at page coords
    u = (px - CX)/K - 0.5; v = (py - CY)/K - 0.5
    i = int(np.floor(u)); j = int(np.floor(v)); fu = u - i; fv = v - j
    return (img[j, i]*(1-fu)*(1-fv) + img[j, i+1]*fu*(1-fv) + img[j+1, i]*(1-fu)*fv + img[j+1, i+1]*fu*fv)
dvec = np.array([np.cos(np.radians(45)), np.sin(np.radians(45))]); nvec = np.array([-dvec[1], dvec[0]])
rows = []
for t in np.arange(8.5, 15.01, 0.5):
    offs = np.arange(-3, 3.01, 0.1)
    prof = np.array([samp(*(np.array([cx, cy]) + dvec*t + nvec*o)) for o in offs])
    k = int(prof.argmax()); half = (prof.max() + np.percentile(prof, 5))/2
    above = offs[prof > half]
    rows.append((t, offs[k], prof.max(), above.min() if len(above) else 0, above.max() if len(above) else 0))
for r in rows: print(f't {r[0]:5.1f}  peak off {r[1]:+.2f}  max {r[2]:5.0f}  half-width span {r[3]:+.2f}..{r[4]:+.2f} ({r[4]-r[3]:.2f})')
