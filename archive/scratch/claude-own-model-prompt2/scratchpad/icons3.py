import sys, numpy as np
from PIL import Image
D='/Users/lekan/Dev/aero-glass-demo-2026-12-09/'
R=np.asarray(Image.open(D+'reference/reference-full.png').convert('RGB')).astype(float)
M=np.asarray(Image.open(D+'shots/full.png').convert('RGB')).astype(float)
L=lambda I: I@[0.299,0.587,0.114]
LR,LM=L(R),L(M)
pts=[tuple(map(float,t.split(','))) for t in sys.argv[1].split(';')]
h=int(sys.argv[2]) if len(sys.argv)>2 else 16
SG=-1 if len(sys.argv)>3 and sys.argv[3]=='light' else 1
def meas(Lx,cx,cy):
    x0,y0,x1,y1=int(cx-h),int(cy-h),int(cx+h)+1,int(cy+h)+1
    a=Lx[y0:y1,x0:x1]; border=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]); bg=np.median(border)
    ink=np.clip(SG*(bg-a),0,None); thr=0.5*ink.max(); m=ink>thr; ys,xs=np.nonzero(m)
    gy,gx=np.mgrid[0:a.shape[0],0:a.shape[1]]; t=ink.sum()
    lift=np.clip(-SG*(a-bg)-4,0,None).sum()
    return 'bb50 x %5.1f..%5.1f y %5.1f..%5.1f (%4.1f x %4.1f) c (%6.2f,%6.2f) ink %6d lift %5d min %3d'%(x0+xs.min(),x0+xs.max(),y0+ys.min(),y0+ys.max(),xs.max()-xs.min()+1,ys.max()-ys.min()+1,x0+(ink*gx).sum()/t,y0+(ink*gy).sum()/t,t,lift,a.min())
for cx,cy in pts:
    print((cx,cy)); print('  ref',meas(LR,cx,cy)); print('  me ',meas(LM,cx,cy))
