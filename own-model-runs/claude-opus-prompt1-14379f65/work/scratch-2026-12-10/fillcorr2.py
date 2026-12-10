"""fillcorr2.py shot x y w h stops --only i,j --rows y0,y1 --minpx n --inset n --excl boxes...
Like tools/fillcorr.py, but solves only the listed stops, over a row range, with a minimum pixel count per row."""
import sys, json, ast
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]; X, Y, W, H = map(float, a[1:5]); stops = ast.literal_eval(a[5])
inset = 10.0; excl = []; only = None; rws = (0, 99999); minpx = 20
i = 6
while i < len(a):
    if a[i] == '--inset': inset = float(a[i + 1]); i += 2; continue
    if a[i] == '--only': only = [int(t) for t in a[i + 1].split(',')]; i += 2; continue
    if a[i] == '--rows': rws = tuple(int(t) for t in a[i + 1].split(',')); i += 2; continue
    if a[i] == '--minpx': minpx = int(a[i + 1]); i += 2; continue
    if a[i] == '--excl':
        i += 1
        while i < len(a) and not a[i].startswith('--'): excl.append(tuple(map(float, a[i].split(',')))); i += 1
        continue
    i += 1
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
mine = np.asarray(Image.open(shot).convert('RGB'), dtype=float)
ts = np.array([s[0] for s in stops]); gs = np.array([s[1] for s in stops])
rows, res, wts = [], [], []
for j in range(max(int(Y + inset), rws[0]), min(int(Y + H - inset), rws[1])):
    xs = np.arange(int(X + inset), int(X + W - inset))
    keep = np.ones(len(xs), bool)
    for e in excl:
        if e[1] <= j + .5 <= e[3]: keep &= ~((xs + .5 >= e[0]) & (xs + .5 <= e[2]))
    if keep.sum() < minpx: continue
    rows.append((j + .5 - Y) / H); res.append((ref[j, xs[keep]] - mine[j, xs[keep]]).mean(0)); wts.append(keep.sum())
rows = np.array(rows); res = np.array(res); wts = np.sqrt(np.array(wts, float))
hat = np.array([np.interp(rows, ts, np.eye(len(ts))[k]) for k in range(len(ts))]).T
g = np.interp(rows, ts, gs)
A = (1 - g)[:, None] * hat
if only is not None: A = A[:, only]
d, *_ = np.linalg.lstsq(A * wts[:, None], res * wts[:, None], rcond=None)
print('rows', len(rows), 'bias before', np.round(np.average(res, 0, wts ** 2), 2), 'rms before', round(float(np.sqrt(np.average((res ** 2).sum(1) / 3, weights=wts ** 2))), 2),
      'after', round(float(np.sqrt(np.average(((res - A @ d) ** 2).sum(1) / 3, weights=wts ** 2))), 2))
out = [list(s) for s in stops]
for n, k in enumerate(only if only is not None else range(len(stops))):
    out[k] = [stops[k][0], stops[k][1], np.clip(np.round(np.array(stops[k][2], float) + d[n]), 0, 255).astype(int).tolist()]
print(json.dumps(out).replace(' ', '').replace('],[', '], [').replace(',[', ', [').replace(',', ', ').replace(',  ', ', '))
