# Emulate shoot.mjs's pill enlargement (page image -> 1024x162) with a separable cubic kernel.
import numpy as np
K = 348/955; CX = 1046 - 33*K; CY = 42 + 21 - 78*K
def kern(x, B, C):
    x = np.abs(x)
    return np.where(x < 1, ((12-9*B-6*C)*x**3 + (-18+12*B+6*C)*x**2 + (6-2*B))/6,
           np.where(x < 2, ((-B-6*C)*x**3 + (6*B+30*C)*x**2 + (-12*B-48*C)*x + (8*B+24*C))/6, 0.0))
def weights(n_out, start, B, C):
    s = start + (np.arange(n_out) + 0.5)*K - 0.5          # source coordinate in pixel-centre units
    i0 = np.floor(s).astype(int)
    idx = i0[:, None] + np.arange(-1, 3)[None, :]
    w = kern(s[:, None] - idx, B, C); w /= w.sum(1, keepdims=True)
    return idx, w
def up(img, B=1/3, C=1/3):
    img = np.asarray(img, dtype=float)
    iy, wy = weights(162, CY, B, C); ix, wx = weights(1024, CX, B, C)
    t = (img[iy] * wy[:, :, None, None]).sum(1)            # 162 x W x 3
    return (t[:, ix] * wx[None, :, :, None]).sum(2)
