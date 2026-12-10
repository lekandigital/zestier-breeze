"""Inner edge glow per side: (reference - shot) as white alpha vs depth u, averaged along the middle of each side,
and an exponential fit A*exp(-(u - u0)/L) over u in [umin, umax].
edgeglow.py shot.png name x y w h [--umin 9] [--umax 50] [--u0 1.4] [--span .2,.8] [--skip T,B]"""
import sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
shot, name = a[0], a[1]; X, Y, W, H = map(float, a[2:6])
def opt(k, d): return a[a.index(k) + 1] if k in a else d
umin, umax, u0 = float(opt('--umin', 9)), float(opt('--umax', 50)), float(opt('--u0', 1.4))
s0, s1 = map(float, opt('--span', '.2,.8').split(','))
skip = opt('--skip', '').split(',')
ref = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
me = np.asarray(Image.open(shot).convert('RGB'), dtype=float)
us = np.arange(umin, umax + .1, 1.0)
res = {}
for side in 'TRBL':
    if side in skip: continue
    prof = []
    for u in us:
        if side in 'TB':
            xs = np.arange(X + s0 * W, X + s1 * W, 3).astype(int)
            y = int(Y + u) if side == 'T' else int(Y + H - u)
            rr = ref[y, xs]; mm = me[y, xs]
        else:
            ys = np.arange(Y + s0 * H, Y + s1 * H, 3).astype(int)
            x = int(X + u) if side == 'L' else int(X + W - u)
            rr = ref[ys, x]; mm = me[ys, x]
        prof.append(((rr - mm) / np.maximum(255 - mm, 1)).mean())
    prof = np.array(prof)
    # fit log-linear on positive part
    m = prof > 0.01
    if m.sum() >= 4:
        k, b = np.polyfit(us[m] - u0, np.log(prof[m]), 1)
        L = -1 / k if k < 0 else 999; A = np.exp(b)
    else: L, A = 0, 0
    res[side] = (A, L)
    print(f'{name} {side}: ' + ' '.join(f'{v:+.2f}' for v in prof[::3]) + f'   fit A {A:.2f} L {L:.1f}')
print('u: ' + ' '.join(f'{u:5.0f}' for u in us[::3]))
