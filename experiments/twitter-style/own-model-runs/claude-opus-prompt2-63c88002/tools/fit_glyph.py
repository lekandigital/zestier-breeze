"""Fit an icon's SVG primitives (in its symbol's viewBox units) to the reference's ink: tracing by hand, but
measured. The model rasterises strokes/fills with 4x4 supersampled coverage, maps units to the screen with the
icon's on-screen transform (centre + px per unit) and compares ink = local background - luminance. Lift (the
reference's white sharpening rings) is ignored. Output: the fitted primitives as SVG markup, and the loss.
(tools/fit_icon.py is the older magnifier-only fitter used for the search pill.)

  python3 -I tools/fit_glyph.py calib NAME [shot]  fit only the mapping (cx, cy, sx, sy) to OUR render of the
                                                  current primitives: checks the mapping before fitting shapes
  python3 -I tools/fit_glyph.py place NAME         fit only the mapping to the REFERENCE (shape kept)
  python3 -I tools/fit_glyph.py fit NAME [--ink N] fit the primitives to the reference (mapping from the spec);
                                                  --ink fixes the full ink to the colour the page draws with;
                                                  --free-inst lets each instance shift (shared shape)

Primitive kinds (units of the symbol's viewBox):
  poly   pts=[[u,v],...] w=stroke width closed=bool   (round joins and caps: distance to segments)
  polyfill pts=[[u,v],...]                            (filled polygon, even-odd)
  circle c=[u,v] r w=stroke width                      dot  c=[u,v] r (filled)
  ellipse c=[u,v] rx ry w=stroke width
  rrect  x y w h rx sw=stroke width or None (filled)
"""
import sys, json, copy
import numpy as np
from PIL import Image

ROOT = __file__.rsplit('/tools/', 1)[0]
LUM = [0.299, 0.587, 0.114]
REF = np.asarray(Image.open(ROOT + '/reference/reference-full.png').convert('RGB')).astype(float) @ LUM
SPECS = json.load(open(ROOT + '/tools/glyph-specs.json'))


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
    return np.hypot(px - ax - t * dx, py - ay - t * dy)


def rrect_sd(px, py, x, y, w, h, rx):
    cx, cy = x + w / 2, y + h / 2
    rx = max(0.0, min(rx, w / 2, h / 2))
    qx, qy = np.abs(px - cx) - (w / 2 - rx), np.abs(py - cy) - (h / 2 - rx)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rx


def cover(prims, U, V):
    c = np.zeros(U.shape, bool)
    for p in prims:
        t = p['t']
        if t == 'inst':
            continue
        if t == 'poly':
            pts = p['pts'] + ([p['pts'][0]] if p.get('closed') else [])
            d = np.full(U.shape, 1e9)
            for a, b in zip(pts[:-1], pts[1:]):
                d = np.minimum(d, seg_dist(U, V, a[0], a[1], b[0], b[1]))
            c |= d <= p['w'] / 2
        elif t == 'polyfill':
            pts, inside = p['pts'], np.zeros(U.shape, bool)
            for k in range(len(pts)):
                (xa, ya), (xb, yb) = pts[k], pts[(k + 1) % len(pts)]
                cond = (ya > V) != (yb > V)
                xint = xa + (V - ya) * (xb - xa) / ((yb - ya) if yb != ya else 1e-9)
                inside ^= cond & (U < xint)
            c |= inside
        elif t == 'dot':
            c |= np.hypot(U - p['c'][0], V - p['c'][1]) <= p['r']
        elif t == 'circle':
            c |= np.abs(np.hypot(U - p['c'][0], V - p['c'][1]) - p['r']) <= p['w'] / 2
        elif t == 'ellipse':   # stroked ellipse: first-order distance |f| / |grad f|, f = normalised radius - 1
            ex, ey = U - p['c'][0], V - p['c'][1]
            rn = np.sqrt((ex / p['rx']) ** 2 + (ey / p['ry']) ** 2)
            g = np.sqrt((ex / p['rx'] ** 2) ** 2 + (ey / p['ry'] ** 2) ** 2) / np.maximum(rn, 1e-6)
            c |= np.abs(rn - 1) / np.maximum(g, 1e-6) <= p['w'] / 2
        elif t == 'rrect':
            sd = rrect_sd(U, V, p['x'], p['y'], p['w'], p['h'], p['rx'])
            c |= (sd <= 0) if p.get('sw') is None else (np.abs(sd) <= p['sw'] / 2)
    return c


def render(prims, mp, vc, box, ss=4):
    if isinstance(vc, (int, float)): vc = (vc, vc)
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    o = (np.arange(ss) + 0.5) / ss
    X, Y = np.meshgrid((x0 + np.arange(W)[:, None] + o).ravel(), (y0 + np.arange(H)[:, None] + o).ravel())
    cx, cy, sx, sy = mp
    c = cover(prims, vc[0] + (X - cx) / sx, vc[1] + (Y - cy) / sy).astype(float)
    return c.reshape(H, ss, W, ss).mean(axis=(1, 3))


def ink_of(L, box, light=False):
    """ink = background - luminance (dark glyph) or luminance - background (light glyph, spec "light": true)"""
    x0, y0, x1, y1 = box
    a = L[y0:y1, x0:x1]
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]))
    return np.clip((a - bg) if light else (bg - a), 0, None), bg


def instances(sp):
    """one symbol drawn several times (e.g. the three feed rows): "inst": [{"box":..., "map":...}, ...]"""
    return sp['inst'] if 'inst' in sp else [dict(box=sp['box'], map=sp['map'])]


def offsets(prims, n):
    for p in prims:
        if p['t'] == 'inst':
            return p['d']
    return [[0.0, 0.0]] * n


def loss_all(prims, sp, targets):
    """shared shape; a pseudo-primitive {"t": "inst", "d": [[dx, dy], ...]} shifts each instance (screen px):
    the reference's repeated icons are not placed identically (e.g. the feed rows)"""
    its = instances(sp)
    d = offsets(prims, len(its))
    covs = [render(prims, [it['map'][0] + d[k][0], it['map'][1] + d[k][1]] + it['map'][2:], sp['vc'], it['box']) for k, it in enumerate(its)]
    A = INK if INK is not None else sum((c * t).sum() for c, t in zip(covs, targets)) / max(sum((c * c).sum() for c in covs), 1e-9)
    n = sum(t.size for t in targets)
    return float(sum(((A * c - t) ** 2).sum() for c, t in zip(covs, targets)) / n), A


INK = None   # --ink N: full ink fixed (background lum - the stroke colour's lum); otherwise least squares


def loss(prims, mp, vc, box, target):
    cov = render(prims, mp, vc, box)
    A = INK if INK is not None else (cov * target).sum() / max((cov * cov).sum(), 1e-9)
    r = A * cov - target
    return float((r * r).mean()), A


def params(prims):
    out = []
    for i, p in enumerate(prims):
        fixed = set(p.get('fix', []))
        def add(key, j=None, step=0.2):
            if key not in fixed: out.append((i, key, j, step))
        if p['t'] == 'inst':
            for k in range(len(p['d'])):
                add('d', (k, 0), step=0.2); add('d', (k, 1), step=0.2)
        elif p['t'] == 'poly':
            for k in range(len(p['pts'])):
                add('pts', (k, 0)); add('pts', (k, 1))
            add('w', step=0.1)
        elif p['t'] == 'polyfill':
            for k in range(len(p['pts'])):
                add('pts', (k, 0)); add('pts', (k, 1))
        elif p['t'] in ('circle', 'dot'):
            add('c', 0); add('c', 1); add('r', step=0.1)
            if p['t'] == 'circle': add('w', step=0.1)
        elif p['t'] == 'ellipse':
            add('c', 0); add('c', 1); add('rx', step=0.1); add('ry', step=0.1); add('w', step=0.1)
        elif p['t'] == 'rrect':
            for k in ('x', 'y', 'w', 'h'): add(k)
            add('rx', step=0.2)
            if p.get('sw') is not None: add('sw', step=0.1)
    return out


def getp(prims, q):
    i, key, j, _ = q
    v = prims[i][key]
    return v if j is None else v[j[0]][j[1]] if isinstance(j, tuple) else v[j]


def setp(prims, q, val):
    i, key, j, _ = q
    if j is None: prims[i][key] = val
    elif isinstance(j, tuple): prims[i][key][j[0]][j[1]] = val
    else: prims[i][key][j] = val


POS = ('w', 'sw', 'r', 'h', 'ry')


def descend(f, prims, rounds=60):
    ps = params(prims)
    best, scale = f(prims), 1.0
    for _ in range(rounds):
        improved = False
        for q in ps:
            for sgn in (1, -1):
                v0 = getp(prims, q)
                v1 = v0 + sgn * q[3] * scale
                if (q[1] in POS and v1 < 0.3) or (q[1] == 'rx' and v1 < 0):
                    continue
                setp(prims, q, v1)
                l = f(prims)
                if l < best - 1e-9:
                    best, improved = l, True
                    break
                setp(prims, q, v0)
        if not improved:
            scale *= 0.5
            if scale < 0.03: break
    return best


def svg(prims):
    f = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')
    out = []
    for p in prims:
        if p['t'] == 'inst':
            continue
        if p['t'] == 'poly':
            d = 'M' + ' '.join('%s %s' % (f(u), f(v)) for u, v in p['pts']) + ('Z' if p.get('closed') else '')
            out.append('<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, f(p['w'])))
        elif p['t'] == 'polyfill':
            out.append('<path d="M%sZ" fill="currentColor"/>' % ' '.join('%s %s' % (f(u), f(v)) for u, v in p['pts']))
        elif p['t'] == 'dot':
            out.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>' % (f(p['c'][0]), f(p['c'][1]), f(p['r'])))
        elif p['t'] == 'ellipse':
            out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="currentColor" stroke-width="%s"/>' % (f(p['c'][0]), f(p['c'][1]), f(p['rx']), f(p['ry']), f(p['w'])))
        elif p['t'] == 'circle':
            out.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" stroke-width="%s"/>' % (f(p['c'][0]), f(p['c'][1]), f(p['r']), f(p['w'])))
        elif p['t'] == 'rrect':
            fill = 'fill="currentColor"' if p.get('sw') is None else 'fill="none" stroke="currentColor" stroke-width="%s"' % f(p['sw'])
            out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" %s/>' % (f(p['x']), f(p['y']), f(p['w']), f(p['h']), f(max(p['rx'], 0)), fill))
    return '\n'.join(out)


if __name__ == '__main__':
    FREE_INST = '--free-inst' in sys.argv
    if FREE_INST: sys.argv.remove('--free-inst')
    if '--ink' in sys.argv:
        k = sys.argv.index('--ink'); INK = float(sys.argv[k + 1]); del sys.argv[k:k + 2]
    mode, name = sys.argv[1], sys.argv[2]
    sp = SPECS[name]
    vc, light = sp['vc'], sp.get('light', False)
    if mode in ('calib', 'place'):
        # calib: the mapping that reproduces OUR render (check); place: the mapping that best matches the REFERENCE
        if mode == 'place':
            L = REF
        else:
            shot = sys.argv[3] if len(sys.argv) > 3 else 'shots/full.png'
            L = np.asarray(Image.open(ROOT + '/' + shot).convert('RGB')).astype(float) @ LUM
        for it in instances(sp):
            box = it['box']
            target, bg = ink_of(L, box, light)
            mp, steps = list(it['map']), [0.1, 0.1, 0.01, 0.01]
            best, scale = loss(sp['prims'], mp, vc, box, target)[0], 1.0
            while scale > 0.02:
                imp = False
                for k in range(4):
                    for sgn in (1, -1):
                        mp[k] += sgn * steps[k] * scale
                        l = loss(sp['prims'], mp, vc, box, target)[0]
                        if l < best - 1e-9: best, imp = l, True; break
                        mp[k] -= sgn * steps[k] * scale
                if not imp: scale *= 0.5
            l, A = loss(sp['prims'], mp, vc, box, target)
            print('calibrated map', [round(v, 3) for v in mp], 'loss %.1f  A %.1f   spec map %s' % (l, A, it['map']))
    else:
        targets, bgs = zip(*[ink_of(REF, it['box'], light) for it in instances(sp)])
        prims = copy.deepcopy(sp.get('start', sp['prims']))
        if FREE_INST and not any(p['t'] == 'inst' for p in prims):
            prims.append(dict(t='inst', d=[[0.0, 0.0] for _ in instances(sp)]))
        l0 = loss_all(sp['prims'], sp, targets)[0]
        l1 = loss_all(prims, sp, targets)[0]
        descend(lambda pr: loss_all(pr, sp, targets)[0], prims)
        l, A = loss_all(prims, sp, targets)
        bg = float(np.mean(bgs))
        print('%s loss: current %.1f  start %.1f  fitted %.1f   full ink %.1f (bg %.0f, glyph lum %.0f)' % (name, l0, l1, l, A, bg, bg + A if light else bg - A))
        print(svg(prims))
        for p in prims:
            if p['t'] == 'inst':
                print('instance offsets (px):', [[round(a, 2), round(b, 2)] for a, b in p['d']])
        json.dump(prims, open(ROOT + '/tools/fit-glyph-%s.json' % name, 'w'), indent=1)
