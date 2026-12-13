# derive per-side rim/band parameters: outer alpha, band mix, inner alpha
import sys, json
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float).mean(axis=2)
raws={L: np.asarray(Image.open(R+f'shots/raw{L}.png').convert('RGB')).astype(float).mean(axis=2) for L in (1,2,3,4)}
# name: (box, level, inset)
P={'sidebar':((27,27,335,806),1,6),'account':((31,886,331,103),1,5),'window':((383,25,1103,977),1,5),
   'compose':((397,96,697,162),2,6),'feed':((397,271,697,726),2,5),'trends':((1109,102,357,731),2,8),
   'who':((1109,847,357,131),2,4),'card':((1131,178,312,131),3,4),'thumb':((1141,189,105,109),4,4)}
def line(img, box, side, k, frac=(0.3,0.7)):
    x,y,w,h = box
    if side in ('top','bottom'):
        xs = np.arange(int(x+w*frac[0]), int(x+w*frac[1]))
        yy = y+k if side=='top' else y+h-1-k
        return img[yy, xs].mean()
    ys = np.arange(int(y+h*frac[0]), int(y+h*frac[1]))
    xx = x+k if side=='left' else x+w-1-k
    return img[ys, xx].mean()
res = {}
for n,(box,L,ins) in P.items():
    raw = raws[L]
    out = {}
    for side in ('top','bottom','left','right'):
        I = np.mean([line(ref,box,side,k) for k in range(ins+3, ins+7)])
        bk = list(range(2, ins-1)) or [2]
        B = np.mean([line(ref,box,side,k) for k in bk])
        W = np.mean([line(raw,box,side,k) for k in bk])
        O = line(ref,box,side,0)
        N = max(line(ref,box,side,ins), line(ref,box,side,ins+1)*0.9)
        b = np.clip((I - B)/(I - W) if abs(I-W) > 3 else 0, 0, 1)
        ao = np.clip((O - B)/(250 - B), 0, 1)
        ai = np.clip((N - I)/(250 - I), 0, 1) if N > I else 0
        out[side] = (round(float(ao),2), round(float(b),2), round(float(ai),2), int(I), int(B), int(W), int(O), int(N))
    res[n] = out
    print(f"{n:9s}", '  '.join(f"{s[0]}: aO={v[0]:.2f} band={v[1]:.2f} aI={v[2]:.2f} (I{v[3]} B{v[4]} W{v[5]} O{v[6]} N{v[7]})" for s,v in out.items()))
