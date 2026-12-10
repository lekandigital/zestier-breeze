# usage: bubprof.py shot.png raw99.png  -> per-bubble polar profiles of ref, raw (what the bubble sees) and shot
import sys, numpy as np
from PIL import Image
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
shot=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
raw=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
B=[(18,28,7),(322.5,603,7.5),(278.8,640,14.8),(1510,217,9),(1511,368.8,16.2)]
for cx,cy,r in B:
    x0,x1=int(cx-r-4),int(cx+r+5); y0,y1=int(cy-r-4),int(cy+r+5)
    yy,xx=np.mgrid[y0:y1,x0:x1]+0.5
    dx,dy=xx-cx,yy-cy; rr=np.hypot(dx,dy)/r; th=np.degrees(np.arctan2(dy,dx))
    Y=ref[y0:y1,x0:x1].mean(2); X=raw[y0:y1,x0:x1].mean(2); S=shot[y0:y1,x0:x1].mean(2)
    print(f'bubble ({cx},{cy}) r={r}')
    bins=np.arange(0,1.3,0.1)
    for lab,img in (('ref',Y),('raw',X),('me ',S)):
        row=[]
        for a,b in zip(bins[:-1],bins[1:]):
            m=(rr>=a)&(rr<b); row.append(img[m].mean() if m.any() else np.nan)
        print('  ',lab,' '.join(f'{v:6.1f}' for v in row))
    # sector profiles (8 sectors) of ref - raw for rr in bins
    print('   ref-raw by sector (rows) x radius (cols)')
    for s0 in range(-180,180,45):
        m0=(th>=s0)&(th<s0+45); row=[]
        for a,b in zip(bins[:-1],bins[1:]):
            m=m0&(rr>=a)&(rr<b); row.append((Y-X)[m].mean() if m.any() else np.nan)
        print(f'   {s0+22.5:6.1f}',' '.join(f'{v:6.1f}' for v in row))
