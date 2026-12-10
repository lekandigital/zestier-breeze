# For each panel side: find the reference's outer and inner rim peaks relative to the box edge (k=0 = first inside px)
import sys
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float).mean(axis=2)
P={'sidebar':(27,27,335,806),'account':(31,886,331,103),'window':(383,24,1102,978),'compose':(397,96,697,163),
   'feed':(397,271,697,726),'trends':(1109,102,357,731),'who':(1109,847,357,131),'search':(1046,42,348,42),
   'navActive':(55,122,283,48),'cta':(55,741,276,58),'card':(1131,178,312,131),'audience':(836,194,133,42),
   'composePost':(984,194,88,42),'thumb':(1141,189,105,109)}
def prof(name, side, frac=(0.3,0.7), out=4, inn=12):
    x,y,w,h = P[name]
    if side in ('top','bottom'):
        xs = np.arange(int(x+w*frac[0]), int(x+w*frac[1]))
        ks = range(-out, inn)
        vals = [ref[(y+k) if side=='top' else (y+h-1-k), xs].mean() for k in ks]
    else:
        ys = np.arange(int(y+h*frac[0]), int(y+h*frac[1]))
        ks = range(-out, inn)
        vals = [ref[ys, (x+k) if side=='left' else (x+w-1-k)].mean() for k in ks]
    return list(ks), np.array(vals)
names = sys.argv[1:] or P.keys()
for n in names:
    line = []
    for side in ('top','bottom','left','right'):
        frac = (0.3,0.7)
        if n in ('search','navActive','cta','audience','composePost') and side in ('left','right'): frac=(0.45,0.55)
        ks, v = prof(n, side, frac)
        # peaks
        pk = [(ks[i], int(v[i])) for i in range(1,len(v)-1) if v[i] >= v[i-1] and v[i] >= v[i+1] and v[i] - min(v[max(0,i-2)], v[min(len(v)-1,i+2)]) > 8]
        line.append(f"{side}: " + ' '.join(f"{k}({val})" for k,val in pk[:4]))
    print(f"{n:12s} " + ' | '.join(line))
