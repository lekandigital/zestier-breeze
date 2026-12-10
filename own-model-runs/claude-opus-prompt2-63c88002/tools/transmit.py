"""Registered detail transmission: regress each band (fine 0-1.5 / mid 1.5-4 / coarse 4-10 px DoG) of an image on the
wallpaper's same band, per patch; slope = how much wallpaper detail passes (corr in brackets). Bare areas of the
reference give ~0.05 / 0.43 / 0.9 (the reference itself is soft): normalise by those. Run from the demo folder:
  python3 -I tools/transmit.py ref,render reference/reference-full.png,shots/full.png name=x,y,w,h [...]
"""
import sys, numpy as np
from PIL import Image, ImageFilter
def L(p): return Image.open(p).convert('L')
def g(im,s): return np.asarray(im.filter(ImageFilter.GaussianBlur(s))).astype(float) if s>0 else np.asarray(im).astype(float)
def bands(im): return (g(im,0)-g(im,1.5), g(im,1.5)-g(im,4), g(im,4)-g(im,10))
names=sys.argv[1].split(','); paths=sys.argv[2].split(',')
B={n:bands(L(p)) for n,p in zip(names,paths)}
W=bands(L('assets/wallpaper.png'))
patches={}
for spec in sys.argv[3:]:
    n,box=spec.split('=');patches[n]=tuple(int(v) for v in box.split(','))
print('slope (corr) of each band on the wallpaper band: fine / mid / coarse')
for pn,(x,y,w,h) in patches.items():
    out=[]
    for n in names:
        s=[]
        for k in range(3):
            X=B[n][k][y:y+h,x:x+w].ravel(); Y=W[k][y:y+h,x:x+w].ravel()
            Y=Y-Y.mean(); X=X-X.mean()
            sl=(X*Y).sum()/max((Y*Y).sum(),1e-9); c=(X*Y).sum()/max(np.sqrt((X*X).sum()*(Y*Y).sum()),1e-9)
            s.append(f'{sl:.2f}({c:.2f})')
        out.append(f'{n}: '+' '.join(s))
    print(f'{pn:14s}','  |  '.join(out))
