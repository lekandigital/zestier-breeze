"""Register a glyph as rendered (our shot) onto the reference: fit a shift (dx, dy) and scale (sx, sy) about the
glyph's on-screen centre (the centre of its getBoundingClientRect, i.e. after its CSS transform) that best maps our
ink onto the reference's ink. For glyphs too intricate to trace (the logo bird, the account dots): the result goes
into the icon's CSS as --tx += dx, --ty += dy, --kx *= sx, --ky *= sy.
  python3 -I tools/register_glyph.py CX CY HALF_W HALF_H [light] [--shot shots/full.png]"""
import sys
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
LUM = [0.299, 0.587, 0.114]
args = sys.argv[1:]
shot = 'shots/full.png'
if '--shot' in args:
    k = args.index('--shot'); shot = args[k + 1]; del args[k:k + 2]
cx, cy, hw, hh = map(float, args[:4])
light = len(args) > 4 and args[4] == 'light'
REF = np.asarray(Image.open(ROOT + '/reference/reference-full.png').convert('RGB')).astype(float) @ LUM
ME = np.asarray(Image.open(ROOT + '/' + shot).convert('RGB')).astype(float) @ LUM
x0, y0, x1, y1 = int(cx - hw), int(cy - hh), int(cx + hw) + 1, int(cy + hh) + 1


def ink(L):
    a = L[y0:y1, x0:x1]
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]))
    return np.clip((a - bg) if light else (bg - a), 0, None)


T, G = ink(REF), ink(ME)
H, W = T.shape
yy, xx = np.mgrid[0:H, 0:W]
px, py = x0 + xx + 0.5, y0 + yy + 0.5          # pixel centres (screen)


def warp(d):
    dx, dy, sx, sy = d
    # our glyph moved by (dx, dy) and scaled about (cx, cy): sample ours at the inverse-mapped position
    qx = cx + (px - cx - dx) / sx - x0 - 0.5
    qy = cy + (py - cy - dy) / sy - y0 - 0.5
    ix, iy = np.floor(qx).astype(int), np.floor(qy).astype(int)
    fx, fy = qx - ix, qy - iy
    def at(i, j):
        ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
        return np.where(ok, G[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)], 0.0)
    return (at(ix, iy) * (1 - fx) * (1 - fy) + at(ix + 1, iy) * fx * (1 - fy) + at(ix, iy + 1) * (1 - fx) * fy + at(ix + 1, iy + 1) * fx * fy)


def loss(d):
    w = warp(d)
    A = (w * T).sum() / max((w * w).sum(), 1e-9)
    return float(((A * w - T) ** 2).mean()), A


d, steps = [0.0, 0.0, 1.0, 1.0], [0.25, 0.25, 0.01, 0.01]
best, scale = loss(d)[0], 1.0
l0 = best
while scale > 0.02:
    imp = False
    for k in range(4):
        for sgn in (1, -1):
            d[k] += sgn * steps[k] * scale
            l = loss(d)[0]
            if l < best - 1e-9:
                best, imp = l, True
                break
            d[k] -= sgn * steps[k] * scale
    if not imp:
        scale *= 0.5
l, A = loss(d)
print('loss %.1f -> %.1f  gain %.3f   dx %.2f  dy %.2f  sx %.4f  sy %.4f' % (l0, l, A, *d))
