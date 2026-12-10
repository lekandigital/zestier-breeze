"""Small numpy image helpers (no scipy): load, Gaussian blur, sRGB->Lab, ΔE76."""
import numpy as np
from PIL import Image


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def save(a, p):
    Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(p)


def gblur(img, sigma):
    """Gaussian blur with edge-clamped (reflect) padding, via FFT. img: HxW or HxWxC."""
    if sigma <= 0.05:
        return img.copy()
    pad = int(np.ceil(sigma * 3.5)) + 1
    two = img.ndim == 2
    a = img[..., None] if two else img
    a = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode='reflect')
    H, W = a.shape[:2]
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.rfftfreq(W)[None, :]
    tf = np.exp(-2 * (np.pi ** 2) * (sigma ** 2) * (fy ** 2 + fx ** 2))
    out = np.empty_like(a)
    for c in range(a.shape[2]):
        out[..., c] = np.fft.irfft2(np.fft.rfft2(a[..., c]) * tf, s=(H, W))
    out = out[pad:-pad, pad:-pad]
    return out[..., 0] if two else out


def srgb_to_lab(rgb):
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ M.T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], -1)


def de76(a, b):
    return np.sqrt(((srgb_to_lab(a) - srgb_to_lab(b)) ** 2).sum(-1))
