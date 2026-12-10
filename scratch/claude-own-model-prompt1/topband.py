import sys, ast
import numpy as np
from PIL import Image, ImageFilter
R=np.asarray(Image.open('targets/reference.png').convert('RGB'),float)
M=np.asarray(Image.open(sys.argv[1]).convert('RGB'),float)
B6=np.asarray(Image.open('background.png').convert('RGB').filter(ImageFilter.GaussianBlur(6)),float)
st=ast.literal_eval(sys.argv[2]); L=ast.literal_eval(sys.argv[3])
Y,H=24,978.8; tt=[s[0] for s in st]
x0,x1=450,850
for yy in range(28,96,4):
    xs=np.arange(x0,x1); t=(yy+.5-Y)/H
    g=np.interp(t,tt,[s[1] for s in st]); F=np.array([np.interp(t,tt,[s[2][c] for s in st]) for c in range(3)])
    col=g*B6[yy,xs]+(1-g)*F
    for (cx,cy,sx,sy,a,C) in L:
        e=np.clip(a*np.exp(-(((xs+.5-cx)/sx)**2+((yy+.5-cy)/sy)**2)),0,1)[:,None]; col=col*(1-e)+np.array(C)*e
    print('y%d ref %3.0f %3.0f %3.0f  pred %3.0f %3.0f %3.0f  shot %3.0f %3.0f %3.0f'%(yy,*R[yy,x0:x1].mean(0),*col.mean(0),*M[yy,x0:x1].mean(0)))
