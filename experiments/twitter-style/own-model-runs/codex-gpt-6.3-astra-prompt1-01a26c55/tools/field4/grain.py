"""Measure coherence of the fine photographic weave at the horizon."""
from PIL import Image
from apply import root,dest
from pathlib import Path
import cv2,numpy as np
from scipy.ndimage import maximum_filter
files=[Path.home()/'aero-twitter-glass-lab/public/reference.png',dest.parent/'fringe/browser.png',root/'public/assets/aero-bg.png']
imgs=[np.asarray(Image.open(f).convert('RGB'),float) for f in files]
for x,y,w,h in [(0,688,25,163),(1490,740,45,110),(35,835,94,47),(70,911,262,66),(375,1004,691,20),(1095,1004,397,20),(46,505,84,95),(509,610,277,113)]:
 print(x,y)
 for im in imgs:
    i=im[y:y+h,x:x+w].mean(2)
    z=i-cv2.GaussianBlur(i,(0,0),1.15)
    win=np.sqrt(np.outer(np.hanning(h),np.hanning(w)))
    n,m=2*h,2*w
    f=np.abs(np.fft.rfft2(z*win,(n,m)))/win.sum()
    fx=np.fft.rfftfreq(m);fy=np.fft.fftfreq(n)
    f[np.hypot(fx,fy[:,None])<.265]=0
    f[f<maximum_filter(f,size=5)]=0
    print(round(z.std(),2),*[tuple(float(round(t,3)) for t in (fx[u],fy[v],f[v,u])) for v,u in zip(*np.unravel_index(f.ravel().argsort()[-2:],f.shape))])

