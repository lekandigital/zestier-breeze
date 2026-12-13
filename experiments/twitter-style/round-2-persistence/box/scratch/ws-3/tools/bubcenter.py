# fit each bubble's centre and radius to the dark outline ring in the reference
import sys, numpy as np
from PIL import Image
R='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float).mean(2)
raw=np.asarray(Image.open(R+'shots/raw99.png').convert('RGB')).astype(float).mean(2)
D=raw-ref
def bil(img,x,y):
    x0=np.floor(x-0.5).astype(int); y0=np.floor(y-0.5).astype(int); fx=x-0.5-x0; fy=y-0.5-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
B=[tuple(map(float,a.split(','))) for a in sys.argv[1:]] or [(18,28,7),(322.5,603,7.5),(278.8,640,14.8),(1510,217,9),(1511,368.8,16.2)]
th=np.linspace(0,2*np.pi,96,endpoint=False)
for cx,cy,r in B:
    best=None
    for dr in np.arange(-2,2.01,0.25):
        for dx in np.arange(-2,2.01,0.25):
            for dy in np.arange(-2,2.01,0.25):
                R_=r+dr; x=cx+dx+R_*np.cos(th); y=cy+dy+R_*np.sin(th)
                # ring darkness, and contrast with just inside/outside
                v=bil(D,x,y).mean()
                if best is None or v>best[0]: best=(v,cx+dx,cy+dy,R_)
    print(f'({cx},{cy},{r}) -> centre ({best[1]:.2f},{best[2]:.2f}) r {best[3]:.2f}  ring darkness {best[0]:.1f}')
