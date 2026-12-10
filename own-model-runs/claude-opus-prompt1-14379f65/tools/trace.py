"""Trace a light glyph on a coloured background into a small SVG path (stage px), for redrawing icons by measurement.
trace.py img x0 y0 x1 y1 [--level .5] [--tol .18] [--ch R] [--dark] [--minarea 1]
alpha = (channel - bg) / (255 - bg), bg = median of the box border; contour at --level after 4x bilinear upsampling
(marching squares), simplified (Douglas-Peucker, tolerance in px). Prints the path and the point count."""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
img = a[0]; x0, y0, x1, y1 = map(int, a[1:5])
level = float(a[a.index('--level') + 1]) if '--level' in a else .5
tol = float(a[a.index('--tol') + 1]) if '--tol' in a else .18
ch = 'RGB'.index(a[a.index('--ch') + 1]) if '--ch' in a else 0
im = np.asarray(Image.open(img).convert('RGB'), dtype=float)[y0:y1, x0:x1, ch]
border = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
bg = np.median(border)
al = np.clip((im - bg) / (255 - bg), 0, 1)
if '--dark' in a:   # dark ink on a light background: alpha = (bg - v) / (bg - ink), ink = 2nd percentile of the box
    ink = np.percentile(im, 2); al = np.clip((bg - im) / max(bg - ink, 1), 0, 1)
S = 4
H, W = al.shape
# bilinear upsample, sample points at pixel-centre coordinates
ys = (np.arange(H * S) + .5) / S - .5; xs = (np.arange(W * S) + .5) / S - .5
yi = np.clip(ys, 0, H - 1.001); xi = np.clip(xs, 0, W - 1.001)
y0i = np.floor(yi).astype(int); x0i = np.floor(xi).astype(int); fy = (yi - y0i)[:, None]; fx = (xi - x0i)[None]
A = (al[y0i][:, x0i] * (1 - fx) * (1 - fy) + al[y0i][:, x0i + 1] * fx * (1 - fy) + al[y0i + 1][:, x0i] * (1 - fx) * fy + al[y0i + 1][:, x0i + 1] * fx * fy)
A = np.pad(A, 1)
X = np.concatenate([[xs[0] - 1 / S], xs, [xs[-1] + 1 / S]]) + .5 + x0     # stage coords of sample points (pixel i centre = i + .5)
Y = np.concatenate([[ys[0] - 1 / S], ys, [ys[-1] + 1 / S]]) + .5 + y0
segs = {}
def interp(p, q):
    (j1, i1), (j2, i2) = p, q; v1, v2 = A[j1, i1], A[j2, i2]
    t = (level - v1) / (v2 - v1)
    return (round(X[i1] + t * (X[i2] - X[i1]), 4), round(Y[j1] + t * (Y[j2] - Y[j1]), 4))
edges = []
for j in range(A.shape[0] - 1):
    for i in range(A.shape[1] - 1):
        c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
        inside = [A[p] >= level for p in c]
        pts = []
        for k in range(4):
            p, q = c[k], c[(k + 1) % 4]
            if inside[k] != inside[(k + 1) % 4]: pts.append(interp(p, q))
        if len(pts) == 2: edges.append(tuple(pts))
        elif len(pts) == 4: edges.append((pts[0], pts[1])); edges.append((pts[2], pts[3]))
adj = {}
for p, q in edges: adj.setdefault(p, []).append(q); adj.setdefault(q, []).append(p)
seen = set(); loops = []
for start in adj:
    if start in seen: continue
    loop = [start]; seen.add(start); prev = None; cur = start
    while True:
        nxt = [n for n in adj[cur] if n != prev and n not in seen]
        if not nxt: break
        prev, cur = cur, nxt[0]; seen.add(cur); loop.append(cur)
    loops.append(loop)
def area(l): return 0.5 * abs(sum(l[k][0] * l[k - 1][1] - l[k - 1][0] * l[k][1] for k in range(len(l))))
loops.sort(key=area, reverse=True)
def dp(pts, tol):
    if len(pts) < 3: return pts
    p0, p1 = np.array(pts[0]), np.array(pts[-1]); d = p1 - p0; n = np.hypot(*d) + 1e-9
    dist = [abs(np.cross(d, np.array(p) - p0)) / n for p in pts]
    k = int(np.argmax(dist))
    if dist[k] > tol: return dp(pts[:k + 1], tol)[:-1] + dp(pts[k:], tol)
    return [pts[0], pts[-1]]
MINAREA = float(a[a.index('--minarea') + 1]) if '--minarea' in a else 1.0
out = []
for l in loops:
    if area(l) < MINAREA: continue
    # split the closed loop at its farthest point pair for DP
    m = len(l) // 2
    s = dp(l[:m + 1], tol)[:-1] + dp(l[m:] + [l[0]], tol)[:-1]
    out.append(s)
    print(f'loop area {area(l):.1f} px2, {len(s)} points', file=sys.stderr)
print(' '.join('M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in s) + 'Z' for s in out))
