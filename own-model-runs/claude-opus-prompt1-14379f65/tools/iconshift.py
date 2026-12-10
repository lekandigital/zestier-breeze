"""iconshift.py shot.png x0,y0,x1,y1 [...]: per box, the sub-pixel shift (dx, dy) that best moves the shot's icon onto
the reference's (ink = 255 - red channel; bilinear resampling, 0.1 px grid). Measurement only."""
import sys
import numpy as np
from PIL import Image
R = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)[..., 0]
M = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=float)[..., 0]
def shifted(B, dx, dy):
    yy, xx = np.mgrid[0:B.shape[0], 0:B.shape[1]].astype(float)
    xs, ys = xx - dx, yy - dy
    x0 = np.clip(np.floor(xs).astype(int), 0, B.shape[1] - 2); y0 = np.clip(np.floor(ys).astype(int), 0, B.shape[0] - 2)
    fx = np.clip(xs - x0, 0, 1); fy = np.clip(ys - y0, 0, 1)
    return B[y0, x0] * (1 - fx) * (1 - fy) + B[y0, x0 + 1] * fx * (1 - fy) + B[y0 + 1, x0] * (1 - fx) * fy + B[y0 + 1, x0 + 1] * fx * fy
for box in sys.argv[2:]:
    x0, y0, x1, y1 = map(int, box.split(','))
    A = 255 - R[y0 - 4:y1 + 4, x0 - 4:x1 + 4]; B = 255 - M[y0 - 4:y1 + 4, x0 - 4:x1 + 4]
    best = None
    for dx in np.arange(-2, 2.01, .1):
        for dy in np.arange(-2, 2.01, .1):
            e = ((A - shifted(B, dx, dy)) ** 2)[4:-4, 4:-4].mean()
            if best is None or e < best[0]: best = (e, dx, dy)
    e0 = ((A - B) ** 2)[4:-4, 4:-4].mean()
    print(box, 'shift mine by (%+.1f, %+.1f)' % (best[1], best[2]), 'rms %.1f -> %.1f' % (np.sqrt(e0), np.sqrt(best[0])))
