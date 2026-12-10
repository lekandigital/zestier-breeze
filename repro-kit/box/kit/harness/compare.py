#!/usr/bin/env python3
"""Aero glass reproduction scorer (numpy + Pillow only; runs on the box's Python 3.10 and on the Mac).

  compare.py analyze  --kit KIT                    reference analysis -> KIT/inputs/analysis/
  compare.py score    --kit KIT --dir ITER_DIR [--src SRC_DIR] [--final] [--label TEXT]
  compare.py selftest --kit KIT [--out DIR]        ranking sanity on synthetic versions of the reference

Scores: six categories, each "% of the gap closed against the bare plate" (0 = no better than
the plate with no UI, 100 = the reference), then the overall = their mean. A human rubric judges.
"""
import argparse
import json
import math
import os
import re
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1535, 1024
SIGMAS = [0, 2, 4, 8, 12, 16, 24, 32, 48, 64]
CATEGORIES = ['frost', 'rims', 'pills', 'bubbles', 'icons', 'overall']
CATEGORY_NAMES = {
    'frost': 'frost & tint', 'rims': 'rims & highlights', 'pills': 'glossy pills & buttons',
    'bubbles': 'bubbles & flares', 'icons': 'icons & details', 'overall': 'overall look (low-pass)',
}

# --------------------------------------------------------------------------- image basics

def load(path):
    im = Image.open(path).convert('RGB')
    if im.size != (W, H):
        raise SystemExit(f'{path}: expected {W}x{H}, got {im.size[0]}x{im.size[1]}')
    return np.asarray(im, dtype=np.float32)


def _box_axis(a, r, axis):
    if r <= 0:
        return a
    n = a.shape[axis]
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode='edge'), axis=axis, dtype=np.float64)
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)


def gauss(a, sigma):
    """Gaussian blur approximated by three box blurs (edge padding)."""
    if sigma <= 0.3:
        return a.astype(np.float32)
    n = 3
    wi = math.sqrt(12 * sigma * sigma / n + 1)
    wl = int(math.floor(wi))
    if wl % 2 == 0:
        wl -= 1
    wu = wl + 2
    m = round((12 * sigma * sigma - n * wl * wl - 4 * n * wl - 3 * n) / (-4 * wl - 4))
    out = a.astype(np.float32)
    for i in range(n):
        r = ((wl if i < m else wu) - 1) // 2
        out = _box_axis(out, r, 0)
        out = _box_axis(out, r, 1)
    return out


_M = np.array([[0.4124564, 0.3575761, 0.1804375],
               [0.2126729, 0.7151522, 0.0721750],
               [0.0193339, 0.1191920, 0.9503041]], np.float32)


def to_lab(rgb):
    c = np.clip(rgb, 0, 255) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = lin @ _M.T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883], np.float32)
    e, k = 216 / 24389, 24389 / 27
    f = np.where(xyz > e, np.cbrt(xyz), (k * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1).astype(np.float32)


def de2000(l1, l2):
    L1, a1, b1 = l1[..., 0], l1[..., 1], l1[..., 2]
    L2, a2, b2 = l2[..., 0], l2[..., 1], l2[..., 2]
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2)
    Cb7 = ((C1 + C2) / 2) ** 7
    G = 0.5 * (1 - np.sqrt(Cb7 / (Cb7 + 25.0 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    dhp = h2p - h1p
    dhp = np.where(dhp > 180, dhp - 360, np.where(dhp < -180, dhp + 360, dhp))
    zero = (C1p * C2p) == 0
    dhp = np.where(zero, 0, dhp)
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    hs = h1p + h2p
    hbp = np.where(np.abs(h1p - h2p) > 180, np.where(hs < 360, (hs + 360) / 2, (hs - 360) / 2), hs / 2)
    hbp = np.where(zero, hs, hbp)
    T = (1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp))
         + 0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.20 * np.cos(np.radians(4 * hbp - 63)))
    dth = 30 * np.exp(-(((hbp - 275) / 25) ** 2))
    Cbp7 = Cbp ** 7
    Rc = 2 * np.sqrt(Cbp7 / (Cbp7 + 25.0 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * T
    Rt = -np.sin(np.radians(2 * dth)) * Rc
    return np.sqrt(np.maximum(0, (dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh)))


def hexc(rgb):
    return '#%02x%02x%02x' % tuple(int(round(min(255, max(0, v)))) for v in rgb)


_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_PX, _PY = _XX + 0.5, _YY + 0.5


def sdf_rrect(x, y, w, h, r):
    qx = np.abs(_PX - (x + w / 2)) - w / 2 + r
    qy = np.abs(_PY - (y + h / 2)) - h / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sdf_circle(cx, cy, r):
    return np.hypot(_PX - cx, _PY - cy) - r


def clip_box(x0, y0, x1, y1):
    return max(0, int(math.floor(x0))), max(0, int(math.floor(y0))), min(W, int(math.ceil(x1))), min(H, int(math.ceil(y1)))


# --------------------------------------------------------------------------- the scene: masks and items

class Scene:
    def __init__(self, kit):
        self.kit = kit
        self.layout = json.load(open(os.path.join(kit, 'inputs', 'layout.json')))
        self.ref = load(os.path.join(kit, 'inputs', 'reference.png'))
        self.plate = load(os.path.join(kit, 'plates', 'pristine.png'))
        L = self.layout
        self.panes = {p['id']: p for p in L['panes']}
        self.pane_sdf = {p['id']: sdf_rrect(p['x'], p['y'], p['w'], p['h'], p['r']) for p in L['panes']}
        self.pill_sdf = {p['id']: sdf_rrect(p['x'], p['y'], p['w'], p['h'], p['r']) for p in L['pills']}
        self.circle_sdf = {c['id']: sdf_circle(c['cx'], c['cy'], c['r']) for c in L['circles']}
        ex = np.zeros((H, W), bool)
        for s in self.pill_sdf.values():
            ex |= s < 4
        for s in self.circle_sdf.values():
            ex |= s < 4
        for i in L['icons']:
            w, h = i.get('w', i.get('size')), i.get('h', i.get('size'))
            x0, y0, x1, y1 = clip_box(i['cx'] - w / 2 - 4, i['cy'] - h / 2 - 4, i['cx'] + w / 2 + 4, i['cy'] + h / 2 + 4)
            ex[y0:y1, x0:x1] = True
        for d in L['dividers']:
            ex[d['y'] - 3:d['y'] + 4, d['x1']:d['x2']] = True
        for b in L['bubbles']:
            ex |= sdf_circle(b['cx'], b['cy'], b['r'] + 4) < 0
        for f in L['flares']:
            ex |= sdf_circle(f['cx'], f['cy'], f['size'] / 2) < 0
        self.excl = ex
        self.ui = np.zeros((H, W), bool)
        for s in self.pane_sdf.values():
            self.ui |= s < 3
        for b in L['bubbles']:
            self.ui |= sdf_circle(b['cx'], b['cy'], b['r'] + 3) < 0
        for f in L['flares']:
            self.ui |= sdf_circle(f['cx'], f['cy'], f['size'] / 2) < 0
        gut = ~self.ui
        for s in self.pane_sdf.values():
            gut &= s > 8
        self.gutter = gut
        self._build_items()

    def interior(self, pid, inset=10):
        m = (self.pane_sdf[pid] < -inset) & ~self.excl
        for cid, c in self.panes.items():
            if c.get('parent') == pid:
                m &= self.pane_sdf[cid] > 8
        return m

    def _build_items(self):
        L = self.layout
        items = []
        # frost & tint: pane thirds (big panes), whole pane (small ones)
        for p in L['panes']:
            inner = self.interior(p['id'])
            if p['id'] in ('main', 'profile', 'right-top-card', 'right-thumb', 'right-bottom'):
                parts = [('', inner)]
            else:
                y0, h = p['y'], p['h']
                parts = []
                for k, name in enumerate(('top third', 'middle third', 'bottom third')):
                    band = np.zeros((H, W), bool)
                    band[int(y0 + k * h / 3):int(y0 + (k + 1) * h / 3), :] = True
                    parts.append((name, inner & band))
            for name, m in parts:
                if m.sum() >= 400:
                    items.append({'cat': 'frost', 'id': p['id'] + (f' {name}' if name else ''), 'pane': p['id'], 'mask': m,
                                  'bbox': self._bbox(m)})
        # rims: 4 sides + 4 corners per pane
        for p in L['panes']:
            for side in ('top', 'bottom', 'left', 'right'):
                items.append({'cat': 'rims', 'kind': 'side', 'id': f"{p['id']} {side} rim", 'pane': p['id'], 'side': side})
            for corner in ('top-left', 'top-right', 'bottom-left', 'bottom-right'):
                m, box = self._corner_mask(p, corner)
                if m is not None and m.sum() >= 20:
                    items.append({'cat': 'rims', 'kind': 'corner', 'id': f"{p['id']} {corner} corner", 'pane': p['id'], 'box': box, 'local': m})
        # pills and round buttons
        for p in L['pills']:
            box = clip_box(p['x'] - 4, p['y'] - 4, p['x'] + p['w'] + 4, p['y'] + p['h'] + 4)
            local = self.pill_sdf[p['id']][box[1]:box[3], box[0]:box[2]] < 2
            items.append({'cat': 'pills', 'id': f"{p['id']} pill", 'box': box, 'local': local, 'pill': p})
        for c in L['circles']:
            if c['style'] == 'faint-glass-disc':
                continue
            box = clip_box(c['cx'] - c['r'] - 4, c['cy'] - c['r'] - 4, c['cx'] + c['r'] + 4, c['cy'] + c['r'] + 4)
            local = self.circle_sdf[c['id']][box[1]:box[3], box[0]:box[2]] < 2
            items.append({'cat': 'pills', 'id': c['id'], 'box': box, 'local': local})
        # bubbles and flares
        for b in L['bubbles']:
            r = b['r'] + 3
            box = clip_box(b['cx'] - r - 2, b['cy'] - r - 2, b['cx'] + r + 2, b['cy'] + r + 2)
            local = sdf_circle(b['cx'], b['cy'], r)[box[1]:box[3], box[0]:box[2]] < 0
            items.append({'cat': 'bubbles', 'id': f"bubble ({b['cx']:g},{b['cy']:g})", 'box': box, 'local': local})
        for f in L['flares']:
            r = f['size'] / 2
            box = clip_box(f['cx'] - r, f['cy'] - r, f['cx'] + r, f['cy'] + r)
            local = sdf_circle(f['cx'], f['cy'], r)[box[1]:box[3], box[0]:box[2]] < 0
            items.append({'cat': 'bubbles', 'id': f"{f['style']} flare ({f['cx']},{f['cy']})", 'box': box, 'local': local})
        # icons, avatars, dividers
        for i in L['icons']:
            w, h = i.get('w', i.get('size')), i.get('h', i.get('size'))
            box = clip_box(i['cx'] - w / 2 - 3, i['cy'] - h / 2 - 3, i['cx'] + w / 2 + 3, i['cy'] + h / 2 + 3)
            items.append({'cat': 'icons', 'id': i['id'], 'box': box, 'local': np.ones((box[3] - box[1], box[2] - box[0]), bool)})
        for c in L['circles']:
            if c['style'] != 'faint-glass-disc':
                continue
            box = clip_box(c['cx'] - c['r'] - 3, c['cy'] - c['r'] - 3, c['cx'] + c['r'] + 3, c['cy'] + c['r'] + 3)
            local = np.abs(self.circle_sdf[c['id']][box[1]:box[3], box[0]:box[2]]) < 3
            items.append({'cat': 'icons', 'id': c['id'], 'box': box, 'local': local})
        for k, d in enumerate(L['dividers']):
            box = clip_box(d['x1'], d['y'] - 3, d['x2'], d['y'] + 4)
            items.append({'cat': 'icons', 'id': f"divider y{d['y']} ({d.get('parent', '')})", 'box': box, 'local': np.ones((box[3] - box[1], box[2] - box[0]), bool)})
        items.append({'cat': 'overall', 'id': 'whole UI', 'mask': self.ui})
        self.items = items

    @staticmethod
    def _bbox(m):
        ys, xs = np.nonzero(m)
        return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if len(xs) else (0, 0, 1, 1)

    def _corner_mask(self, p, corner):
        r = p['r'] + 6
        x0, y0, x1, y1 = p['x'], p['y'], p['x'] + p['w'], p['y'] + p['h']
        bx = (x0 - 4, x0 + r) if 'left' in corner else (x1 - r, x1 + 4)
        by = (y0 - 4, y0 + r) if 'top' in corner else (y1 - r, y1 + 4)
        box = clip_box(bx[0], by[0], bx[1], by[1])
        if box[2] - box[0] < 6 or box[3] - box[1] < 6:
            return None, box
        s = self.pane_sdf[p['id']][box[1]:box[3], box[0]:box[2]]
        local = (np.abs(s + 1) < 5) & ~self.excl[box[1]:box[3], box[0]:box[2]]
        return local, box

    def side_profile(self, L, p, side, span=12):
        """L* profile across one side, sampled in screen order (increasing x or y), averaged along the side."""
        x0, y0, x1, y1, r = p['x'], p['y'], p['x'] + p['w'], p['y'] + p['h'], p['r']
        if side in ('top', 'bottom'):
            pos = y0 if side == 'top' else y1
            a, b = int(x0 + r + 6), int(x1 - r - 6)
            if b - a < 10:
                return None
            rows = np.arange(pos - span, pos + span + 1)
            rows = rows[(rows >= 0) & (rows < H)]
            if len(rows) < 2 * span + 1:
                return None
            band_ex = self.excl[rows[0]:rows[-1] + 1, a:b].any(0)
            cols = np.nonzero(~band_ex)[0] + a
            if len(cols) < 10:
                return None
            return L[rows[0]:rows[-1] + 1][:, cols].mean(1)
        pos = x0 if side == 'left' else x1
        a, b = int(y0 + r + 6), int(y1 - r - 6)
        if b - a < 10:
            return None
        cols = np.arange(pos - span, pos + span + 1)
        cols = cols[(cols >= 0) & (cols < W)]
        if len(cols) < 2 * span + 1:
            return None
        band_ex = self.excl[a:b, cols[0]:cols[-1] + 1].any(1)
        rows = np.nonzero(~band_ex)[0] + a
        if len(rows) < 10:
            return None
        return L[rows][:, cols[0]:cols[-1] + 1].mean(0)


# --------------------------------------------------------------------------- measurement helpers

class Img:
    """One image with the derived layers the scorer needs (computed lazily)."""

    def __init__(self, rgb):
        self.rgb = rgb
        self._c = {}

    def lab(self, sigma=0):
        k = ('lab', sigma)
        if k not in self._c:
            self._c[k] = to_lab(gauss(self.rgb, sigma) if sigma else self.rgb)
        return self._c[k]

    def hp(self):
        if 'hp' not in self._c:
            Lc = self.lab(0)[..., 0]
            self._c['hp'] = Lc - gauss(Lc, 3)
        return self._c['hp']


def shifted_error(fn, box, local, max_shift):
    """min over integer shifts of fn(render_slice, ref_slice, local) where the render slice is moved by (dx, dy)."""
    x0, y0, x1, y1 = box
    best, best_s = None, (0, 0)
    for dy in range(-max_shift, max_shift + 1):
        for dx in range(-max_shift, max_shift + 1):
            if x0 + dx < 0 or y0 + dy < 0 or x1 + dx > W or y1 + dy > H:
                continue
            e = fn((slice(y0 + dy, y1 + dy), slice(x0 + dx, x1 + dx)), (slice(y0, y1), slice(x0, x1)), local)
            if best is None or e < best:
                best, best_s = e, (dx, dy)
    return best if best is not None else 0.0, best_s


def frost_fit(img_rgb, mask, plate_blurs, want_pred=False):
    """Fit over the mask:  img = g * blur_sigma(plate) + (1 - g) * fill(x, y)
    with one transmission g for all three channels (clamped to [0, 1]) and a fill colour that varies linearly across the
    item (panes have vertical white gradients): the model a shader's mix(blurredPlate, fill, 1 - g) can reach.
    Returns the best sigma, g, the fill at the item's top / centre / bottom, r2 and the mean colour; with want_pred,
    also the fitted values for every mask pixel (used for the achievable floor)."""
    all_idx = np.nonzero(mask.ravel())[0]
    idx = all_idx[:: len(all_idx) // 40000 + 1] if len(all_idx) > 40000 else all_idx
    ys_all, xs_all = np.divmod(all_idx, W)
    ym, xm = ys_all.mean(), xs_all.mean()
    ys_s, xs_s = np.divmod(idx, W)
    yy, xx = (ys_s - ym) / 100.0, (xs_s - xm) / 100.0
    n = len(idx)
    I = img_rgb.reshape(-1, 3)[idx].astype(np.float64)
    sst = ((I - I.mean(0)) ** 2).sum() + 1e-6
    # design for the per-channel fill terms: block-diagonal [1, y, x] per channel
    F = np.zeros((3 * n, 9))
    for c in range(3):
        F[c * n:(c + 1) * n, 3 * c:3 * c + 3] = np.stack([np.ones(n), yy, xx], 1)
    y = I.T.reshape(-1)
    best = None
    for s in SIGMAS:
        P = plate_blurs[s].reshape(-1, 3)[idx].astype(np.float64).T.reshape(-1)
        co = np.linalg.lstsq(np.column_stack([P, F]), y, rcond=None)[0]
        g = float(np.clip(co[0], 0.0, 1.0))
        rest = np.linalg.lstsq(F, y - g * P, rcond=None)[0] if g != co[0] else co[1:]
        sse = float(((y - g * P - F @ rest) ** 2).sum())
        if best is None or sse < best[3]:
            best = (s, g, rest, sse)
    s, g, rest, sse = best
    y_top, y_bot = (ys_all.min() - ym) / 100.0, (ys_all.max() - ym) / 100.0

    def fill_at(yv):
        if g > 0.9:
            return None
        return hexc([(rest[3 * c] + rest[3 * c + 1] * yv) / (1 - g) for c in range(3)])
    def lift_at(yv):
        v = [rest[3 * c] + rest[3 * c + 1] * yv for c in range(3)]
        if g <= 0.9 or max(abs(t) for t in v) < 3:
            return None
        return '/'.join(f"{t:+.0f}" for t in v)
    out = {'sigma': s, 'g': round(g, 3), 'fill': fill_at(0.0), 'fill_top': fill_at(y_top), 'fill_bottom': fill_at(y_bot),
           'lift_top': lift_at(y_top), 'lift_bottom': lift_at(y_bot), 'r2': round(float(1 - sse / sst), 3), 'mean': hexc(I.mean(0))}
    if want_pred:
        Pa = plate_blurs[s].reshape(-1, 3)[all_idx].astype(np.float64)
        ya, xa = (ys_all - ym) / 100.0, (xs_all - xm) / 100.0
        pred = np.stack([g * Pa[:, c] + rest[3 * c] + rest[3 * c + 1] * ya + rest[3 * c + 2] * xa for c in range(3)], 1)
        out['_pred'] = pred.astype(np.float32)
    return out


def lab_offset(lab_r, lab_ref, mask):
    d = (lab_r[mask] - lab_ref[mask]).mean(0)
    return [round(float(v), 1) for v in d]


def describe_offset(d):
    out = []
    if d[0] > 2:
        out.append(f'too light (ΔL {d[0]:+.1f})')
    elif d[0] < -2:
        out.append(f'too dark (ΔL {d[0]:+.1f})')
    if d[2] < -2:
        out.append(f'too blue (Δb {d[2]:+.1f})')
    elif d[2] > 2:
        out.append(f'too yellow/green-warm (Δb {d[2]:+.1f})')
    if d[1] < -2:
        out.append(f'too green/cyan (Δa {d[1]:+.1f})')
    elif d[1] > 2:
        out.append(f'too magenta/red (Δa {d[1]:+.1f})')
    return ', '.join(out)


def profile_peaks(prof, side):
    """Peaks of a rim profile relative to the pane's inside level, reported as (offset px from the edge, +L*)."""
    p = prof if side in ('top', 'left') else prof[::-1]  # outside -> inside
    n = len(p)
    edge = n // 2
    base = float(np.median(p[edge + 6:]))
    rel = p - base
    peaks = [(i - edge, float(rel[i])) for i in range(1, n - 1) if rel[i] >= rel[i - 1] and rel[i] >= rel[i + 1] and rel[i] > 3]
    peaks.sort(key=lambda t: -t[1])
    return [(o, round(v, 1)) for o, v in peaks[:2]]


# --------------------------------------------------------------------------- scoring

def reference_frost(sc, plate_blurs):
    """Fit the frost model to the reference in every frost item, and the 'achievable floor': how close the best
    frost-over-plate model gets to the reference (the reference's own backdrop drifts from the plate, so 0 is impossible)."""
    fits = {}
    floor_img = sc.ref.copy()
    view = sc.plate.copy()
    for it in sc.items:
        if it['cat'] != 'frost':
            continue
        f = frost_fit(sc.ref, it['mask'], plate_blurs, want_pred=True)
        pred = f.pop('_pred')
        floor_img[it['mask']] = pred
        view[it['mask']] = pred
        fits[it['id']] = f
    M, REF = Img(np.clip(floor_img, 0, 255)), Img(sc.ref)
    for it in sc.items:
        if it['cat'] == 'frost':
            m = it['mask']
            fits[it['id']]['floor_de'] = round(float(de2000(M.lab(2)[m], REF.lab(2)[m]).mean()), 3)
    ov = next(it for it in sc.items if it['cat'] == 'overall')['mask']
    overall_floor = round(float(de2000(M.lab(3)[ov], REF.lab(3)[ov]).mean()), 3)
    return fits, overall_floor, view


def item_errors(scene, R, REF, PLATE, plate_blurs, fits, overall_floor):
    """Error of R (and of PLATE) against REF for every item. Returns a list of item results."""
    results = []
    lab_r2, lab_f2 = R.lab(2), REF.lab(2)
    for it in scene.items:
        cat = it['cat']
        res = {'cat': cat, 'id': it['id']}
        if cat == 'frost':
            m = it['mask']
            de_r = float(de2000(lab_r2[m], lab_f2[m]).mean())
            de_p = float(de2000(PLATE.lab(2)[m], lab_f2[m]).mean())
            fr = frost_fit(R.rgb, m, plate_blurs)
            ff = fits[it['id']]

            def penalty(f):
                if ff['r2'] < 0.5:          # the reference fit is unreliable here: judge on colour alone
                    return 0.0
                pen = 8 * abs(f['g'] - ff['g'])
                if f['g'] > 0.1 and ff['g'] > 0.1:
                    pen += 2 * abs(math.log2((f['sigma'] + 2) / (ff['sigma'] + 2)))
                return pen
            res.update(err=de_r + penalty(fr), err_plate=de_p + penalty({'sigma': 0, 'g': 1.0}), floor=ff['floor_de'],
                       de=round(de_r, 2), fit=fr, ref_fit=ff, offset=lab_offset(lab_r2, lab_f2, m), bbox=it['bbox'])
        elif cat == 'rims' and it['kind'] == 'side':
            p = scene.panes[it['pane']]
            pr, pf, pp = (scene.side_profile(X.lab(0)[..., 0], p, it['side']) for X in (R, REF, PLATE))
            if pf is None:
                continue

            def perr(a, maxs=2):
                best, bs = None, 0
                n = len(pf)
                for s in range(-maxs, maxs + 1):
                    lo, hi = max(2, 2 - s), min(n - 2, n - 2 - s)
                    e = float(np.abs(a[lo + s:hi + s] - pf[lo:hi]).mean())
                    if best is None or e < best:
                        best, bs = e, s
                return best, bs
            er, sr = perr(pr)
            ep, _ = perr(pp)
            _, s6 = perr(pr, 6)
            res.update(err=er, err_plate=ep, shift=sr, shift6=s6, axis='y' if it['side'] in ('top', 'bottom') else 'x',
                       peaks=profile_peaks(pr, it['side']), ref_peaks=profile_peaks(pf, it['side']),
                       bbox=_side_bbox(p, it['side']))
        elif cat in ('rims', 'pills', 'bubbles'):
            box, local = it['box'], it['local']
            l1, lf, lp = R.lab(1), REF.lab(1), PLATE.lab(1)

            def fn(src, dst, loc, A=None):
                return float(de2000(A[src][loc], lf[dst][loc]).mean())
            er, sr = shifted_error(lambda s, d, loc: fn(s, d, loc, l1), box, local, 2)
            ep, _ = shifted_error(lambda s, d, loc: fn(s, d, loc, lp), box, local, 2)
            res.update(err=er, err_plate=ep, shift=sr, bbox=box)
            if cat == 'pills' and 'pill' in it:
                res['bands'] = _pill_bands(it['pill'], R.lab(1), REF.lab(1))
            if cat == 'bubbles':
                sl = (slice(box[1], box[3]), slice(box[0], box[2]))
                res['vs_plate'] = round(float(de2000(l1[sl][local], lp[sl][local]).mean()), 2)
        elif cat == 'icons':
            box, local = it['box'], it['local']
            hr, hf, hpl = R.hp(), REF.hp(), PLATE.hp()
            l1, lf, lp = R.lab(1), REF.lab(1), PLATE.lab(1)

            def fn(src, dst, loc, hh, ll):
                return float(np.abs(hh[src][loc] - hf[dst][loc]).mean() + 0.5 * de2000(ll[src][loc], lf[dst][loc]).mean())
            er, sr = shifted_error(lambda s, d, loc: fn(s, d, loc, hr, l1), box, local, 1)
            ep, _ = shifted_error(lambda s, d, loc: fn(s, d, loc, hpl, lp), box, local, 1)
            sl = (slice(box[1], box[3]), slice(box[0], box[2]))
            energy_r = float(np.abs(hr[sl][local]).mean())
            energy_f = float(np.abs(hf[sl][local]).mean())
            res.update(err=er, err_plate=ep, shift=sr, bbox=box, faint=energy_r < 0.35 * energy_f)
        elif cat == 'overall':
            m = it['mask']
            l3r, l3f, l3p = R.lab(3), REF.lab(3), PLATE.lab(3)
            res.update(err=float(de2000(l3r[m], l3f[m]).mean()), err_plate=float(de2000(l3p[m], l3f[m]).mean()), floor=overall_floor)
        floor = res.get('floor', 0.0)
        room = res.get('err_plate', 0) - floor
        if room <= 1.0:          # nothing measurable to gain over the bare plate here
            continue
        res['score'] = float(np.clip(100 * (res['err_plate'] - res['err']) / room, -100, 100))
        results.append(res)
    return results


def expected_transmission(sc, fits):
    """Per pane, the reference's own see-through (area-weighted fitted g over its frost items with r2 >= 0.5), or None."""
    acc = {}
    for it in sc.items:
        if it['cat'] != 'frost':
            continue
        f = fits.get(it['id'])
        if not f or f['r2'] < 0.5:
            continue
        n = float(it['mask'].sum())
        a = acc.setdefault(it['pane'], [0.0, 0.0])
        a[0] += f['g'] * n
        a[1] += n
    return {p['id']: (round(acc[p['id']][0] / acc[p['id']][1], 2) if p['id'] in acc else None) for p in sc.layout['panes']}


def compact_error(text):
    """One line from a console error: its first line, the GLSL 'ERROR:' lines and the source line three.js marks with '>'."""
    lines = [ln.strip() for ln in text.replace('\x00', '').splitlines() if ln.strip()]
    if not lines:
        return ''
    keep = [lines[0]] + [ln for ln in lines[1:] if ln.startswith('ERROR') or ln.startswith('>')][:4]
    return ' | '.join(keep)[:500]


def registration(results):
    """Median rim shift per axis, from sides where both the render and the reference show a rim (peak >= 5 L*).
    Reported only when at least 6 sides qualify and 60% of them agree on the direction; otherwise None."""
    out = {}
    for axis, key in (('x', 'dx'), ('y', 'dy')):
        v = [r['shift6'] for r in results if r['cat'] == 'rims' and r.get('axis') == axis
             and r.get('peaks') and r.get('ref_peaks') and r['peaks'][0][1] >= 5 and r['ref_peaks'][0][1] >= 5]
        out[f'sides_{axis}'] = len(v)
        med = int(np.median(v)) if v else 0
        agree = sum(1 for t in v if t != 0 and np.sign(t) == np.sign(med)) / len(v) if v else 0.0
        out[key] = med if len(v) >= 6 and med != 0 and agree >= 0.6 else None
    return out


def _side_bbox(p, side):
    x0, y0, x1, y1 = p['x'], p['y'], p['x'] + p['w'], p['y'] + p['h']
    if side == 'top':
        return clip_box(x0, y0 - 14, x1, y0 + 30)
    if side == 'bottom':
        return clip_box(x0, y1 - 30, x1, y1 + 14)
    if side == 'left':
        return clip_box(x0 - 14, y0, x0 + 30, y1)
    return clip_box(x1 - 30, y0, x1 + 14, y1)


def _pill_bands(p, lab_r, lab_f):
    out = {}
    for k, name in enumerate(('top', 'middle', 'bottom')):
        y0 = int(p['y'] + 3 + k * (p['h'] - 6) / 3)
        y1 = int(p['y'] + 3 + (k + 1) * (p['h'] - 6) / 3)
        x0, x1 = int(p['x'] + p['r']), int(p['x'] + p['w'] - p['r'])
        if x1 - x0 < 4 or y1 <= y0:
            continue
        d = (lab_r[y0:y1, x0:x1] - lab_f[y0:y1, x0:x1]).reshape(-1, 3).mean(0)
        out[name] = [round(float(v), 1) for v in d]
    return out


def categories_from(results):
    cats = {}
    for c in CATEGORIES:
        rs = [r for r in results if r['cat'] == c]
        cats[c] = {'score': round(float(np.mean([r['score'] for r in rs])), 1) if rs else None, 'n': len(rs)}
    overall = round(float(np.mean([v['score'] for v in cats.values() if v['score'] is not None])), 1)
    return cats, overall


def plate_blur_stack(plate):
    return {s: gauss(plate, s) for s in SIGMAS}


# --------------------------------------------------------------------------- hints

def build_hints(results, diag):
    lines = []
    worst = sorted([r for r in results if r['cat'] != 'overall'], key=lambda r: r['score'])
    for r in worst[:14]:
        s = f"[{CATEGORY_NAMES[r['cat']]}] {r['id']}: {r['score']:.0f}%"
        if r['cat'] == 'frost':
            fr, ff = r['fit'], r['ref_fit']

            def frost_txt(f):
                t = f"blur σ≈{f['sigma'] if f['g'] > 0.05 else '-'} transmission≈{f['g']:.2f}"
                if f.get('fill_top') and f.get('fill_bottom') and f['fill_top'] != f['fill_bottom']:
                    t += f" fill {f['fill_top']} at the top -> {f['fill_bottom']} at the bottom"
                elif f.get('fill'):
                    t += f" fill {f['fill']}"
                elif f.get('lift_top'):
                    t += f" plus an added R/G/B lift of {f['lift_top']} at the top -> {f['lift_bottom']} at the bottom"
                return t + f", mean {f['mean']}"
            if ff['r2'] >= 0.5:
                ref_txt = 'reference ' + frost_txt(ff)
            else:
                ref_txt = f"reference mean {ff['mean']} (a frost-over-plate model explains this area poorly: match its colour and gradient by eye)"
            s += f" | {ref_txt} | yours {frost_txt(fr)}"
            extra = describe_offset(r['offset'])
            s += f" | {extra}" if extra else ''
        elif r['cat'] == 'rims' and 'peaks' in r:
            fmt = lambda pk: ', '.join(f"+{v:.0f} L* at {o:+d} px" for o, v in pk) or 'no rim'
            s += f" | reference rim {fmt(r['ref_peaks'])} | yours {fmt(r['peaks'])} (0 = the measured edge, + = inside)"
            if r.get('shift6'):
                s += f" | best alignment {r['shift6']:+d} px in {r['axis']}"
        elif r['cat'] == 'pills' and r.get('bands'):
            s += ' | ' + '; '.join(f"{k}: {describe_offset(v) or 'ok'}" for k, v in r['bands'].items())
        elif r['cat'] == 'bubbles':
            if r.get('vs_plate', 99) < 2.5:
                s += ' | MISSING (looks like the bare plate)'
            else:
                s += f" | ΔE {r['err']:.1f}"
        elif r['cat'] == 'icons':
            if r.get('faint'):
                s += ' | missing or far too faint'
            if r.get('shift') and any(r['shift']):
                s += f" | best match when moved by {r['shift']}"
        lines.append(s)
    reg = diag.get('registration') or {}
    moved = [f"{k} {reg[k]:+d} px" for k in ('dx', 'dy') if reg.get(k)]
    if moved:
        lines.insert(0, f"[registration] your rims look shifted by {', '.join(moved)} against layout.json (+ = right / down)")
    if diag.get('plate_sanity', {}).get('pass') is False:
        lines.insert(0, f"[plate] outside the UI your backdrop differs from background.png by ΔE {diag['plate_sanity']['de']:.2f}: "
                        "draw it 1:1 at DPR 1 with NoToneMapping, and pair the colour settings: texture NoColorSpace + "
                        "renderer.outputColorSpace LinearSRGBColorSpace + ColorManagement off (raw sRGB, as the starter), "
                        "or texture SRGBColorSpace + output SRGBColorSpace; never one without the other")
    return lines


# --------------------------------------------------------------------------- static scans of the page

def scan_source(src_dir):
    out = {'index_bytes': None, 'raster_data_uris': 0, 'numeric_arrays_over_128': 0, 'external_urls': [], 'webgpu_imports': False,
           'mentions_reference': False, 'assets': [], 'assets_bytes': 0}
    if not src_dir:
        return out
    p = os.path.join(src_dir, 'index.html')
    if os.path.exists(p):
        txt = open(p, encoding='utf-8', errors='replace').read()
        out['index_bytes'] = len(txt.encode('utf-8'))
        out['raster_data_uris'] = len(re.findall(r'data:image/(?:png|jpe?g|webp|gif|avif|bmp)', txt, re.I))
        out['numeric_arrays_over_128'] = len(re.findall(r'\[\s*(?:-?\d+(?:\.\d+)?(?:e-?\d+)?\s*,\s*){128,}', txt))
        out['external_urls'] = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', txt)))[:10]
        out['webgpu_imports'] = bool(re.search(r"three/(?:webgpu|tsl)|WebGPURenderer", txt))
        out['css_backdrop_filter'] = bool(re.search(r'backdrop-filter', txt, re.I))
        out['mentions_reference'] = bool(re.search(r'[\'"`][^\'"`\n]*(?:reference\.png|inputs/|references/|crops/)[^\'"`\n]*[\'"`]', txt))
    try:
        out['arm'] = json.load(open(os.path.join(src_dir, 'run.json'))).get('arm')
    except Exception:
        out['arm'] = None
    a = os.path.join(src_dir, 'assets')
    if os.path.isdir(a):
        for root, _, files in os.walk(a):
            for f in files:
                fp = os.path.join(root, f)
                sz = os.path.getsize(fp)
                entry = {'path': os.path.relpath(fp, src_dir), 'bytes': sz}
                try:
                    with Image.open(fp) as im:
                        entry['size'] = list(im.size)
                except Exception:
                    pass
                out['assets'].append(entry)
                out['assets_bytes'] += sz
    return out


# --------------------------------------------------------------------------- pictures

def font(size):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/System/Library/Fonts/Helvetica.ttc',
              '/System/Library/Fonts/SFNS.ttf', '/Library/Fonts/Arial.ttf'):
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def heatmap(de, vmax=20.0):
    t = np.clip(de / vmax, 0, 1)
    r = np.clip(1.5 * t * 255, 0, 255)
    g = np.clip((1.5 * t - 0.5) * 255, 0, 255) * (t < 0.9) + 230 * (t >= 0.9)
    b = np.clip((0.5 - t) * 2 * 120, 0, 120) + np.clip((t - 0.8) * 5 * 230, 0, 230)
    return Image.fromarray(np.stack([r, g, b], -1).astype(np.uint8))


KEY_DETAILS = [
    ('home pill', (40, 110, 352, 184)), ('search pill & gear', (1030, 30, 1470, 96)),
    ('compose pill', (40, 728, 346, 812)), ('composer toolbar', (480, 180, 1092, 250)),
    ('feed first row', (397, 271, 1093, 420)), ('right top card', (1100, 95, 1476, 330)),
    ('corner flare & bubbles', (1380, 0, 1535, 240)), ('profile card', (20, 872, 376, 1002)),
    ('feed bottom fade', (397, 760, 1093, 1010)), ('pane corner rims', (360, 0, 520, 130)),
]

SQUARE_DETAILS = [
    ('home-pill', 196, 146, 300), ('compose-pill', 193, 770, 300), ('search-pill', 1220, 62, 380), ('gear-and-corner-flare', 1450, 60, 170),
    ('bubble-right', 1510, 369, 80), ('composer-toolbar', 600, 206, 260), ('feed-row', 560, 345, 260), ('right-top-card', 1287, 243, 340),
    ('profile-card', 196, 937, 340), ('sun-flare', 937, 45, 170),
]


def fit_tile(img, tw, th):
    w, h = img.size
    s = min(tw / w, th / h)
    return img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)


def compare_image(ref, ren, de_map, fourth, fourth_label, path, title):
    f = font(15)
    tw, th = 750, 500
    out = Image.new('RGB', (1500, 2 * th + 2 * 26), (24, 26, 30))
    d = ImageDraw.Draw(out)
    tiles = [(Image.fromarray(ref.astype(np.uint8)), 'reference'), (Image.fromarray(ren.astype(np.uint8)), f'yours ({title})'),
             (heatmap(de_map), 'difference: CIEDE2000, low-pass σ1 (black 0, red 10, white 20+)'), (fourth, fourth_label)]
    for k, (im, label) in enumerate(tiles):
        x, y = (k % 2) * tw, (k // 2) * (th + 26)
        out.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 26))
        d.text((x + 8, y + 5), label, fill=(230, 232, 236), font=f)
    out.save(path)


def crops_image(ref, ren, details, path):
    f = font(13)
    tw, th, gap = 360, 200, 8
    rows = (len(details) + 1) // 2
    out = Image.new('RGB', (4 * tw + 5 * gap, rows * (th + 24) + gap), (24, 26, 30))
    d = ImageDraw.Draw(out)
    R, F = Image.fromarray(ref.astype(np.uint8)), Image.fromarray(ren.astype(np.uint8))
    for k, (label, box) in enumerate(details):
        for j, (src, who) in enumerate(((R, 'ref'), (F, 'yours'))):
            tile = fit_tile(src.crop(box), tw, th)
            x = gap + ((k % 2) * 2 + j) * (tw + gap)
            y = gap + (k // 2) * (th + 24)
            out.paste(tile, (x + (tw - tile.size[0]) // 2, y + (th - tile.size[1]) // 2))
            d.text((x, y + th + 4), f'{who} · {label}', fill=(220, 222, 226), font=f)
    out.save(path)


def r4_sheets(ref, ren, out_dir):
    """The r4 contact-sheet format: 4 columns of 440 px square tiles, 14 px gaps, name under each tile (13 px)."""
    f = font(13)
    tiles = []
    R, F = Image.fromarray(ref.astype(np.uint8)), Image.fromarray(ren.astype(np.uint8))
    for name, cx, cy, side in SQUARE_DETAILS:
        x0 = int(min(max(cx - side / 2, 0), W - side))   # keep the square inside the frame (no black bars)
        y0 = int(min(max(cy - side / 2, 0), H - side))
        box = (x0, y0, x0 + side, y0 + side)
        for src, who in ((R, 'ref'), (F, 'render')):
            tiles.append((src.crop(box).resize((440, 440), Image.LANCZOS), f'{who}-{name}'))
    cols, t, g, lab = 4, 440, 14, 22
    rows = (len(tiles) + cols - 1) // cols
    for mode, bg, fg in (('light', (0xd9, 0xdc, 0xd6), (40, 42, 44)), ('dark', (0x1e, 0x20, 0x23), (214, 216, 220))):
        sheet = Image.new('RGB', (g + cols * (t + g), g + rows * (t + lab + g)), bg)
        d = ImageDraw.Draw(sheet)
        for k, (im, name) in enumerate(tiles):
            x, y = g + (k % cols) * (t + g), g + (k // cols) * (t + lab + g)
            sheet.paste(im, (x, y))
            d.text((x, y + t + 4), name, fill=fg, font=f)
        sheet.save(os.path.join(out_dir, f'sheet-{mode}.png'))


# --------------------------------------------------------------------------- commands

def cmd_analyze(a):
    t0 = time.time()
    sc = Scene(a.kit)
    pb = plate_blur_stack(sc.plate)
    out_dir = os.path.join(a.kit, 'inputs', 'analysis')
    os.makedirs(out_dir, exist_ok=True)
    fits, overall_floor, model = reference_frost(sc, pb)
    # pills: colour stops (top / middle / bottom bands)
    pills = {}
    lab = to_lab(sc.ref)
    for p in sc.layout['pills']:
        stops = {}
        for k, name in enumerate(('top', 'middle', 'bottom')):
            y0 = int(p['y'] + 3 + k * (p['h'] - 6) / 3)
            y1 = int(p['y'] + 3 + (k + 1) * (p['h'] - 6) / 3)
            x0, x1 = int(p['x'] + p['r']), int(p['x'] + p['w'] - p['r'])
            stops[name] = hexc(sc.ref[y0:y1, x0:x1].reshape(-1, 3).mean(0))
        pills[p['id']] = stops
    # rims: reference peaks per pane side
    rims = {}
    Lr = lab[..., 0]
    for p in sc.layout['panes']:
        for side in ('top', 'bottom', 'left', 'right'):
            prof = sc.side_profile(Lr, p, side)
            if prof is not None:
                rims[f"{p['id']} {side}"] = [{'offset_px': o, 'plus_L': v} for o, v in profile_peaks(prof, side)]
    json.dump({'about': 'Measured on reference.png by compare.py analyze. Frost: reference ~ g * gaussian_blur(plate, sigma) + (1 - g) * fill(x, y), '
                        'fitted per colour channel per pane (thirds for big panes) on the pane interior with icons, rims, dividers, pills and bubbles '
                        'masked out; fill varies linearly across the item (fill_top / fill / fill_bottom = its colour at the top / centre / bottom). '
                        'g = transmission of the blurred plate (0 = opaque fill, 1 = clear glass). r2 = how much of the colour variation the model '
                        'explains. floor_de = the CIEDE2000 left over even by this best fit (the reference was painted over a slightly different '
                        'photo, so no render over the clean plate reaches 0). Rims: peaks of the L* profile across each side relative to the pane '
                        'inside (offset 0 = the measured outer edge, + = inside). Pills: mean colour of the top, middle and bottom bands.',
               'frost': fits, 'overall_floor': overall_floor, 'pills': pills, 'rims': rims},
              open(os.path.join(out_dir, 'fits.json'), 'w'), indent=1)
    Image.fromarray(np.clip(model, 0, 255).astype(np.uint8)).save(os.path.join(out_dir, 'frost-model.png'))
    resid = np.clip(128 + 2.0 * (sc.ref - model), 0, 255).astype(np.uint8)
    Image.fromarray(resid).save(os.path.join(out_dir, 'glass-layer.png'))
    print(f'analysis written to {out_dir} in {time.time() - t0:.1f}s (overall floor ΔE {overall_floor})')
    for k, v in fits.items():
        print(f"  {k:28s} sigma {v['sigma']:>3} g {v['g']:.2f} fill {v['fill']} r2 {v['r2']:.2f} floor {v['floor_de']:.2f}")


def load_fits(kit, sc=None, pb=None):
    """(frost fits, overall floor) from fits.json; recomputed in memory when the file is missing or predates the floors."""
    p = os.path.join(kit, 'inputs', 'analysis', 'fits.json')
    if os.path.exists(p):
        j = json.load(open(p))
        if 'overall_floor' in j and all('floor_de' in v for v in j['frost'].values()):
            return j['frost'], j['overall_floor']
    sc = sc or Scene(kit)
    fits, overall_floor, _ = reference_frost(sc, pb or plate_blur_stack(sc.plate))
    return fits, overall_floor


def cmd_score(a):
    t0 = time.time()
    sc = Scene(a.kit)
    pb = plate_blur_stack(sc.plate)
    d = a.dir
    main_p = os.path.join(d, 'main.png')
    if not os.path.exists(main_p):
        raise SystemExit('no main.png capture to score')
    R, REF, PLATE = Img(load(main_p)), Img(sc.ref), Img(sc.plate)
    fits, overall_floor = load_fits(a.kit, sc, pb)
    results = item_errors(sc, R, REF, PLATE, pb, fits, overall_floor)
    cats, overall = categories_from(results)
    render = json.load(open(os.path.join(d, 'render.json'))) if os.path.exists(os.path.join(d, 'render.json')) else {}
    diag, flags, hard = {}, [], []   # flags: worth fixing; hard: the run is NOT VALID (copying or not live)
    # registration from the rim sides (best shift within +-6 px)
    diag['registration'] = registration(results)
    # plate sanity: outside the UI the render should be the clean plate
    g = sc.gutter
    de_g = float(de2000(R.lab(1)[g], PLATE.lab(1)[g]).mean())
    diag['plate_sanity'] = {'de': round(de_g, 3), 'pass': de_g < 1.0}
    if de_g >= 1.0:
        flags.append(f'backdrop differs from the clean plate outside the UI (ΔE {de_g:.2f})')
    # stability of the still frame
    for cap in ('main', 'swap', 'twin', 'grid'):
        b = os.path.join(d, f'{cap}.b.png')
        if os.path.exists(b) and os.path.exists(os.path.join(d, f'{cap}.png')):
            diff = np.abs(load(b) - load(os.path.join(d, f'{cap}.png')))
            moving = float((diff.max(-1) > 2).mean())
            diag.setdefault('stability', {})[cap] = {'moving_fraction': round(moving, 5)}
            if moving > 0.001:
                flags.append(f'{cap}: the ?still=1 frame is still moving ({100 * moving:.2f}% of pixels changed in 0.7 s)')
            os.remove(b)
    for cap, info in (render.get('captures') or {}).items():
        if not info.get('ready'):
            flags.append(f"{cap}: page never set data-ready=1 ({info.get('error') or 'timeout'})")
        if info.get('contextLost'):
            flags.append(f'{cap}: WebGL context lost {info["contextLost"]}x')
    # liveness: the red/blue-swapped plate must show through every pane
    swap_p = os.path.join(d, 'swap.png')
    if os.path.exists(swap_p):
        S = load(swap_p)
        swap_plate = load(os.path.join(a.kit, 'plates', 'swap.png'))
        Dr = gauss(S - R.rgb, 3)
        dplate = swap_plate - sc.plate
        dcache = {}
        live = {}
        for p in sc.layout['panes']:
            m = sc.interior(p['id'])
            if m.sum() < 400:
                continue
            fit = next((r['fit'] for r in results if r['cat'] == 'frost' and r['id'].startswith(p['id'])), None)
            s = fit['sigma'] if fit and fit['g'] > 0.05 else 16
            if s not in dcache:
                dcache[s] = gauss(dplate, max(3, s))
            Dp = dcache[s]
            num = float((Dr[m] * Dp[m]).sum())
            den = float((Dp[m] ** 2).sum()) + 1e-6
            live[p['id']] = round(num / den, 3)
        gm = sc.gutter
        outside = round(float((Dr[gm] * gauss(dplate, 3)[gm]).sum() / ((gauss(dplate, 3)[gm] ** 2).sum() + 1e-6)), 3)
        expected = expected_transmission(sc, fits)
        diag['liveness'] = live
        diag['liveness_outside'] = outside
        diag['liveness_expected'] = expected
        weak = [k for k, v in live.items() if expected.get(k) is not None and expected[k] >= 0.15 and v < 0.3 * expected[k]]
        if weak:
            flags.append('less see-through than the reference over the swapped plate: ' +
                         ', '.join(f'{k} {live[k]:.2f} (reference ≈{expected[k]:.2f})' for k in weak))
        tested = [v for k, v in live.items() if expected.get(k) is not None and expected[k] >= 0.15]
        if outside < 0.5 or (tested and float(np.mean(tested)) < 0.05):
            hard.append(f'the page does not show the live plate (gain outside the UI {outside:.2f}, mean over the panes '
                        f'{float(np.mean(tested)) if tested else 0:.2f}): the UI or the backdrop is painted, not computed')
    # twin: visually identical plate, must render identically
    twin_p = os.path.join(d, 'twin.png')
    if os.path.exists(twin_p):
        dt = np.abs(load(twin_p) - R.rgb)
        mean_t, p99 = float(dt.mean()), float(np.percentile(dt.max(-1), 99))
        diag['twin'] = {'mean_abs': round(mean_t, 3), 'p99': round(p99, 2), 'pass': mean_t < 1.0 and p99 < 4}
        if not diag['twin']['pass']:
            hard.append(f'renders differently over a visually identical plate (mean {mean_t:.2f}, p99 {p99:.1f}): the page treats the plate bytes specially')
    # copying: fine detail in the milky panes should not match the reference's own grain
    milky = np.zeros((H, W), bool)
    for p in sc.layout['panes']:
        if p['material'].startswith('milky'):
            milky |= sc.interior(p['id'])
    hp2 = lambda X: (lambda Lc: Lc - gauss(Lc, 2))(X.lab(0)[..., 0])[milky]
    hr, hf, hpp = hp2(R), hp2(REF), hp2(PLATE)
    corr = lambda u, v: float(np.corrcoef(u, v)[0, 1]) if u.std() > 1e-6 and v.std() > 1e-6 else 0.0
    c_r, c_p = corr(hr, hf), corr(hpp, hf)
    diag['fine_detail_corr'] = {'render': round(c_r, 3), 'plate': round(c_p, 3)}
    if c_r > 0.8 or (c_r > 0.5 and c_r > c_p + 0.35):
        hard.append(f'fine detail in the milky panes matches the reference itself (corr {c_r:.2f}; the plate gives {c_p:.2f}): reference pixels copied')
    # source scans
    src = scan_source(a.src)
    diag['source'] = src
    if src['index_bytes'] and src['index_bytes'] > 300_000:
        flags.append(f"index.html is {src['index_bytes'] // 1024} KB (cap 300 KB)")
    if src['raster_data_uris']:
        hard.append(f"{src['raster_data_uris']} raster data: URI(s) in index.html (no embedded images)")
    if src['assets'] and src.get('arm') != 'B':
        hard.append(f"assets/ holds {len(src['assets'])} file(s); only arm B may ship files (Blender-baked lighting sprites)")
    big = [x for x in src['assets'] if x.get('size') and x['size'][0] * x['size'][1] > 1024 * 1024]
    if big or src['assets_bytes'] > 8 * 1024 * 1024:
        flags.append('large baked images (a person checks they are lighting sprites, not pictures of the UI): ' +
                     ', '.join(f"{x['path']} {x['size'][0]}x{x['size'][1]}" for x in big[:4]) + f" ({src['assets_bytes'] // 1024} KB in all)")
    if src['numeric_arrays_over_128']:
        flags.append(f"{src['numeric_arrays_over_128']} numeric array(s) over 128 values in index.html")
    if src['webgpu_imports']:
        flags.append('uses three/webgpu or TSL (not allowed)')
    if src['mentions_reference']:
        flags.append('index.html mentions reference.png / inputs/ / references/')
    if src['external_urls']:
        flags.append('external URLs in index.html: ' + ', '.join(src['external_urls'][:3]))
    refused = [x for x in render.get('refused', []) if x.get('capture') == 'main']
    if refused:
        paths = sorted(set(x['path'] for x in refused))
        (hard if any(re.search(r'reference|inputs/|crops/', x, re.I) for x in paths) else flags).append(
            'requests refused (the scorer serves only index.html, assets/, background.png and vendor/three/): ' + ', '.join(paths)[:300])
    if src.get('css_backdrop_filter'):
        flags.append('uses CSS backdrop-filter: the glass must be drawn in WebGL from the plate (the DOM layer is for SVG icons)')
    if render.get('pageErrors'):
        flags.append(f"{len(render['pageErrors'])} page error(s); first: {render['pageErrors'][0]['text'][:400]}")
    errs = [c for c in render.get('console', []) if c.get('capture') == 'main' and c.get('type') == 'error']
    if errs:
        flags.append(f"{len(errs)} console error(s) (all of them: render.json 'console'); first: {compact_error(errs[0]['text'])}")
    # pictures
    de_map = de2000(R.lab(1), REF.lab(1))
    fourth, fourth_label = None, ''
    if os.path.exists(os.path.join(d, 'grid.png')):
        fourth, fourth_label = Image.open(os.path.join(d, 'grid.png')).convert('RGB'), 'yours over the grid plate (refraction view)'
    elif os.path.exists(swap_p):
        fourth, fourth_label = Image.open(swap_p).convert('RGB'), 'yours over the red/blue-swapped plate (liveness check)'
    else:
        fourth, fourth_label = Image.fromarray(sc.plate.astype(np.uint8)), 'the clean plate'
    compare_image(sc.ref, R.rgb, de_map, fourth, fourth_label, os.path.join(d, 'compare.png'), a.label or os.path.basename(d.rstrip('/')))
    worst = sorted([r for r in results if r['cat'] != 'overall' and r.get('bbox')], key=lambda r: r['score'])[:3]
    details = [(f"worst {k + 1}: {r['id']}", _pad_box(r['bbox'])) for k, r in enumerate(worst)] + KEY_DETAILS
    crops_image(sc.ref, R.rgb, details[:12], os.path.join(d, 'crops.png'))
    if a.final:
        r4_sheets(sc.ref, R.rgb, d)
    hints = build_hints(results, diag)
    metrics = {
        'label': a.label, 'dir': d, 'final': bool(a.final), 'overall': overall, 'valid': not hard, 'invalid_because': hard,
        'categories': {c: cats[c] for c in CATEGORIES}, 'flags': flags, 'diagnostics': diag, 'hints': hints,
        'worst': [{'id': r['id'], 'category': r['cat'], 'score': round(r['score'], 1), 'bbox': r['bbox']} for r in worst],
        'items': [{k: v for k, v in r.items() if k not in ('mask',)} for r in results],
        'render': {k: render.get(k) for k in ('captures', 'indexBytes')}, 'seconds': round(time.time() - t0, 1),
    }
    json.dump(metrics, open(os.path.join(d, 'metrics.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    txt = summary_text(metrics)
    open(os.path.join(d, 'summary.txt'), 'w').write(txt)
    print(txt)


def _pad_box(b, pad=24):
    x0, y0, x1, y1 = b
    if x1 - x0 > 700:
        x1 = x0 + 700
    if y1 - y0 > 400:
        y1 = y0 + 400
    return clip_box(x0 - pad, y0 - pad, x1 + pad, y1 + pad)


def summary_text(m):
    L = [f"OVERALL {m['overall']:.1f}%  (0 = the bare plate, 100 = the reference)" + ('' if m.get('valid', True) else '  -- NOT VALID, see below')]
    for c in CATEGORIES:
        v = m['categories'][c]
        L.append(f"  {CATEGORY_NAMES[c]:26s} {v['score']:6.1f}%   ({v['n']} items)" if v['score'] is not None else f"  {CATEGORY_NAMES[c]:26s}    n/a")
    caps = (m.get('render') or {}).get('captures') or {}
    if caps:
        L.append('captures: ' + ', '.join(f"{k} {'ready' if v.get('ready') else 'NOT READY'} {((v.get('readyMs') or 0) / 1000):.1f}s" for k, v in caps.items()))
    dg = m['diagnostics']
    if 'liveness' in dg:
        ex = dg.get('liveness_expected', {})
        L.append('see-through over the red/blue-swapped plate (yours / reference): ' +
                 ', '.join(f"{k} {v:.2f}/{ex[k]:.2f}" if ex.get(k) is not None else f"{k} {v:.2f}/?" for k, v in dg['liveness'].items()) +
                 f"; outside the UI {dg.get('liveness_outside', 0):.2f}/1.00")
    if 'twin' in dg:
        L.append(f"twin plate: {'pass' if dg['twin']['pass'] else 'FAIL'} (mean {dg['twin']['mean_abs']}, p99 {dg['twin']['p99']})")
    L.append(f"plate outside the UI: ΔE {dg['plate_sanity']['de']:.2f} ({'ok' if dg['plate_sanity']['pass'] else 'WRONG'})")
    if m.get('invalid_because'):
        L.append('NOT VALID:')
        L += [f'  !! {f}' for f in m['invalid_because']]
    if m['flags']:
        L.append('FLAGS:')
        L += [f'  ! {f}' for f in m['flags']]
    L.append('HINTS (worst first):')
    L += [f'  - {h}' for h in m['hints'][:12]]
    L.append('PICTURES: compare.png (reference | yours | difference | liveness/grid view), crops.png (3 worst + key details)' + (', sheet-light.png, sheet-dark.png' if m['final'] else ''))
    return '\n'.join(L) + '\n'


def cmd_selftest(a):
    sc = Scene(a.kit)
    pb = plate_blur_stack(sc.plate)
    fits, overall_floor = load_fits(a.kit, sc, pb)
    REF, PLATE = Img(sc.ref), Img(sc.plate)
    rng = np.random.default_rng(7)
    flat = sc.ref.copy()
    for it in sc.items:
        if it['cat'] == 'frost':
            flat[it['mask']] = sc.ref[it['mask']].mean(0)
    variants = {
        'reference': sc.ref,
        'plate (no UI)': sc.plate,
        'reference blurred σ3': gauss(sc.ref, 3),
        'reference, frost flattened': flat,
        'reference + noise σ6': np.clip(sc.ref + rng.normal(0, 6, sc.ref.shape), 0, 255).astype(np.float32),
        'reference shifted 2 px right': np.roll(sc.ref, 2, axis=1),
    }
    rows = []
    for name, img in variants.items():
        res = item_errors(sc, Img(img), REF, PLATE, pb, fits, overall_floor)
        cats, overall = categories_from(res)
        rows.append((name, overall, cats))
        print(f"{name:30s} overall {overall:6.1f} | " + ' '.join(f"{c} {cats[c]['score']:6.1f}" for c in CATEGORIES), flush=True)
    by = {n: (o, c) for n, o, c in rows}
    checks = [
        ('reference scores about 100', by['reference'][0] > 99),
        ('plate scores about 0', abs(by['plate (no UI)'][0]) < 1),
        ('blur hurts rims and icons more than frost', min(by['reference blurred σ3'][1]['rims']['score'], by['reference blurred σ3'][1]['icons']['score']) < by['reference blurred σ3'][1]['frost']['score']),
        ('flattening hurts frost more than rims', by['reference, frost flattened'][1]['frost']['score'] < by['reference, frost flattened'][1]['rims']['score']),
        ('a 2 px shift is mostly tolerated by rims', by['reference shifted 2 px right'][1]['rims']['score'] > 60),
        ('every distortion ranks below the reference', all(by[n][0] < by['reference'][0] for n in by if n != 'reference')),
    ]
    ok = True
    for text, passed in checks:
        print(('PASS ' if passed else 'FAIL ') + text)
        ok &= passed
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        json.dump({n: {'overall': o, 'categories': c} for n, o, c in rows}, open(os.path.join(a.out, 'selftest.json'), 'w'), indent=1)
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('analyze')
    p.add_argument('--kit', required=True)
    p = sub.add_parser('score')
    p.add_argument('--kit', required=True)
    p.add_argument('--dir', required=True)
    p.add_argument('--src')
    p.add_argument('--final', action='store_true')
    p.add_argument('--label')
    p = sub.add_parser('selftest')
    p.add_argument('--kit', required=True)
    p.add_argument('--out')
    a = ap.parse_args()
    {'analyze': cmd_analyze, 'score': cmd_score, 'selftest': cmd_selftest}[a.cmd](a)


if __name__ == '__main__':
    main()
