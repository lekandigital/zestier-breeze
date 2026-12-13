"""fillcorr.py shot.png x y w h 'stops-json' [--inset 10] [--excl x0,y0,x1,y1 ...]
Correct a panel's frost fill colours for the bias left after glows and lights were added on top.
Model: the page mixes out = g(t)*blur + (1-g(t))*fill(t) and then adds glows; a change dF_k at stop k moves a row at t
by (1-g(t)) * hat_k(t) * dF_k. Rows are averaged over the interior (inset, minus excluded boxes); dF is solved by
least squares per channel. Prints the corrected stops (measured: the reference minus the current shot)."""
import sys, json, ast
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot = a[0]; X, Y, W, H = map(float, a[1:5]); stops = ast.literal_eval(a[5])
inset = 10.0; excl = []
i = 6
while i < len(a):
    if a[i] == '--inset': inset = float(a[i + 1]); i += 2; continue
    if a[i] == '--excl':
        i += 1
        while i < len(a) and not a[i].startswith('--'): excl.append(tuple(map(float, a[i].split(',')))); i += 1
        continue
    i += 1
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
mine = np.asarray(Image.open(shot).convert('RGB'), dtype=float)
ts = np.array([s[0] for s in stops]); gs = np.array([s[1] for s in stops])
rows, res = [], []
for j in range(int(Y + inset), int(Y + H - inset)):
    xs = np.arange(int(X + inset), int(X + W - inset))
    keep = np.ones(len(xs), bool)
    for e in excl:
        if e[1] <= j + .5 <= e[3]: keep &= ~((xs + .5 >= e[0]) & (xs + .5 <= e[2]))
    if keep.sum() < 20: continue
    rows.append((j + .5 - Y) / H); res.append((ref[j, xs[keep]] - mine[j, xs[keep]]).mean(0))
rows = np.array(rows); res = np.array(res)
hat = np.array([np.interp(rows, ts, np.eye(len(ts))[k]) for k in range(len(ts))]).T   # rows x stops
g = np.interp(rows, ts, gs)
A = (1 - g)[:, None] * hat
d, *_ = np.linalg.lstsq(A, res, rcond=None)
print('rows', len(rows), 'bias before', np.round(res.mean(0), 2), 'rms row bias before', round(float(np.sqrt((res ** 2).mean())), 2),
      'after', round(float(np.sqrt(((res - A @ d) ** 2).mean())), 2))
out = []
for k, s in enumerate(stops):
    c = np.clip(np.round(np.array(s[2], float) + d[k]), 0, 255).astype(int).tolist()
    out.append([s[0], s[1], c])
print(json.dumps(out).replace(' ', '').replace('],[', '], [').replace(',[', ', [').replace(',', ', ').replace(',  ', ', '))
