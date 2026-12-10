import sys, json, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
F.load_light()
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)/255
plate = F.WALL
print('LIGHT', F.LIGHT, 'FRAME', F.FRAME, 'FLARE_COLOR', (F.FLARE_COLOR*255).round())
L = F.LIGHT
def field(px, py):
    dx, dy = (px - L["fx"]) / L["lx"], (py - L["fy"]) / L["ly"]
    e1 = L["amp"] * np.exp(-np.power(np.maximum(np.hypot(dx, dy), 1e-4), L["gamma"]))
    a = np.deg2rad(L["rang"]); rx, ry = np.cos(a), np.sin(a)
    vx, vy = px - L["fx"], py - L["fy"]
    along = vx * rx + vy * ry; perp = -vx * ry + vy * rx
    e2 = np.where(along > 0, L["ramp"] * np.exp(-(perp * perp) / (L["rw"] ** 2)) * np.exp(-np.maximum(along, 0) / L["rl"]), 0.0)
    return e1 + e2
# strip above the frame top edge, away from the gear (x < 1395) and the top-left corner (x > 470)
ys, xs = np.mgrid[3:25, 470:1395]
ys = ys.ravel(); xs = xs.ravel()
px, py = xs + 0.5, ys + 0.5
sd, *_ = F.sd_rr(px, py, F.FRAME)
keep = sd > 0.6
px, py, ys, xs, sd = px[keep], py[keep], ys[keep], xs[keep], sd[keep]
Fv = field(px, py)
R = ref[ys, xs]; P = plate[ys, xs]
best = None
for D in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15):
    e = Fv * np.exp(-np.maximum(sd, 0) / D)
    # model per channel: R - P = k*e*(FC - P) + c0 + c1*(24-y)/24
    rows = []; rhs = []
    A = np.concatenate([np.stack([e[:, None] * (F.FLARE_COLOR - P)], 0)[0].reshape(-1, 1),
                        np.ones((len(e) * 3, 1)), np.repeat(((24 - ys) / 24)[:, None], 3, 0).reshape(-1, 1)], 1)
    y = (R - P).reshape(-1)
    x, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = (A @ x).reshape(-1, 3) + P
    mae = np.abs(pred - R).mean() * 255
    mae0 = np.abs(P + (A[:, 1:] @ x[1:]).reshape(-1, 3) - R).mean() * 255
    print(f'D {D:4.1f}  k {x[0]:.3f}  c0 {x[1]*255:6.2f}  c1 {x[2]*255:6.2f}  MAE {mae:.2f} (no spill {mae0:.2f})')
    if best is None or mae < best[0]: best = (mae, D, x[0])
print('best', best)
# also check in the bright zone x 860..1080 only
sel = (xs >= 860) & (xs < 1080)
for D, k in ((best[1], best[2]),):
    e = Fv * np.exp(-np.maximum(sd, 0) / D)
    for y0 in range(18, 25):
        m = sel & (ys == y0)
        pred = P[m] + k * e[m, None] * (F.FLARE_COLOR - P[m])
        print(f'  y{y0}: ref-plate {((R[m]-P[m]).mean()*255):6.1f}  pred-plate {((pred-P[m]).mean()*255):6.1f}')
print('--- concentrated spill: k * F^p * exp(-so/D)')
res = []
for p in (1.0, 1.5, 2.0, 3.0, 4.0):
    for D in (4, 6, 8, 10, 12, 15):
        e = np.power(Fv, p) * np.exp(-np.maximum(sd, 0) / D)
        A = np.concatenate([(e[:, None] * (F.FLARE_COLOR - P)).reshape(-1, 1),
                            np.ones((len(e) * 3, 1)), np.repeat(((24 - ys) / 24)[:, None], 3, 0).reshape(-1, 1)], 1)
        y = (R - P).reshape(-1)
        x, *_ = np.linalg.lstsq(A, y, rcond=None)
        pred = (A @ x).reshape(-1, 3) + P
        res.append((np.abs(pred - R).mean() * 255, p, D, x[0], x[1]*255, x[2]*255))
res.sort()
for r in res[:6]: print('MAE %.3f p %.1f D %4.1f k %.3f c0 %.2f c1 %.2f' % r)
mae, p, D, k, c0, c1 = res[0]
e = np.power(Fv, p) * np.exp(-np.maximum(sd, 0) / D)
for xa in range(480, 1390, 70):
    m = (xs >= xa) & (xs < xa + 70) & (ys >= 17) & (ys <= 22)
    pred = P[m] + k * e[m, None] * (F.FLARE_COLOR - P[m])
    print(f'  x{xa}: ref-plate {((R[m]-P[m]).mean()*255):6.1f}  pred spill {((pred-P[m]).mean()*255):6.1f}')
