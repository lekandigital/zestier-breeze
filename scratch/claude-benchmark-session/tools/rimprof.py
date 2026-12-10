# usage: rimprof.py shot.png name side [from to]  -> averaged perpendicular profile (ref | shot) across a panel edge
import sys
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
shot=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
P={'sidebar':(27,27,335,806),'account':(31,886,331,103),'window':(383,25,1103,977),'compose':(397,96,697,162),
   'feed':(397,271,697,726),'trends':(1109,102,357,731),'who':(1109,847,357,131),'search':(1046,42,348,42),
   'navActive':(55,122,283,48),'cta':(55,741,276,58),'card':(1131,178,312,131),'audience':(836,194,133,42),
   'composePost':(984,194,88,42),'thumb':(1141,189,105,109),'settings':(1412,40,45,45)}
name, side = sys.argv[2], sys.argv[3]
x,y,w,h = P[name]
out=12; inn=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4].isdigit() else 16
def prof(img):
    rows=[]
    if side=='top':
        xs=range(int(x+w*0.3), int(x+w*0.7)); 
        for k in range(-out, inn): rows.append(img[y+k, xs].mean(0))
    elif side=='bottom':
        xs=range(int(x+w*0.3), int(x+w*0.7));
        for k in range(-out, inn): rows.append(img[y+h-1-k, xs].mean(0))
    elif side=='left':
        ys=range(int(y+h*0.3), int(y+h*0.7));
        for k in range(-out, inn): rows.append(img[ys, x+k].mean(0))
    elif side=='right':
        ys=range(int(y+h*0.3), int(y+h*0.7));
        for k in range(-out, inn): rows.append(img[ys, x+w-1-k].mean(0))
    return rows
a=prof(ref); b=prof(shot)
if '--compact' in sys.argv:
    print(' '.join('%d:%d/%d' % (k-out, p.mean(), q.mean()) for k,(p,q) in enumerate(zip(a,b))))
else:
    for k,(p,q) in enumerate(zip(a,b)):
        print('%4d  ref %4d %4d %4d  L%4d | mine %4d %4d %4d  L%4d   dL %+d' % (k-out, *p, p.mean(), *q, q.mean(), q.mean()-p.mean()))
