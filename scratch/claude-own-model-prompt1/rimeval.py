"""rimeval.py shot.png x,y,w,h,r u0 u1 box(x0,y0,x1,y1) [excl ...]: rms over the rim pixels (same mask as fitrimpx)"""
import sys, numpy as np
from PIL import Image
shot = sys.argv[1]; x, y, w, h, r = map(float, sys.argv[2].split(',')); u0, u1 = float(sys.argv[3]), float(sys.argv[4])
box = tuple(map(float, sys.argv[5].split(','))); excl = [tuple(map(float, e.split(','))) for e in sys.argv[6:]]
REF = np.asarray(Image.open('targets/reference.png').convert('RGB'), float); A = np.asarray(Image.open(shot).convert('RGB'), float)
def sdbox(px, py):
    cx, cy, bx, by = x + w / 2, y + h / 2, w / 2, h / 2
    qx, qy = np.abs(px - cx) - bx + r, np.abs(py - cy) - by + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
X0, X1 = int(np.floor(x + u0 - 1)), int(np.ceil(x + w - u0 + 1)); Y0, Y1 = int(np.floor(y + u0 - 1)), int(np.ceil(y + h - u0 + 1))
gy, gx = np.mgrid[Y0:Y1, X0:X1]; px, py = gx + .5, gy + .5
u = -sdbox(px, py)
keep = (u >= u0) & (u <= u1) & (px >= box[0]) & (px <= box[2]) & (py >= box[1]) & (py <= box[3])
for e in excl: keep &= ~((px >= e[0]) & (px <= e[2]) & (py >= e[1]) & (py <= e[3]))
print('%s rms %.2f (%d px)' % (shot.split('/')[-1], np.sqrt(((A[gy[keep], gx[keep]] - REF[gy[keep], gx[keep]]) ** 2).mean()), keep.sum()))
