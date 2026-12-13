import sys
from PIL import Image, ImageFilter
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
refI=Image.open(R+'reference/reference-full.png').convert('RGB')
wpI=Image.open(R+'assets/wallpaper.png').convert('RGB')
ref=np.asarray(refI).astype(float)
blurs={}
for s in [0,2,4,8,12,16,24,32,48]:
    blurs[s]=np.asarray(wpI.filter(ImageFilter.GaussianBlur(s)) if s>0 else wpI).astype(float)
regions={
 'left_sidebar':(45,190,345,720),
 'main_top':(400,35,1030,90),
 'compose':(410,110,1080,180),
 'feed':(410,285,1080,990),
 'right_sidebar':(1120,320,1455,820),
 'acct':(130,895,290,980),
 'bottom_right':(1125,860,1450,965),
}
for name,(x0,y0,x1,y1) in regions.items():
    r=ref[y0:y1,x0:x1].reshape(-1,3)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    xs=((xx-x0)/(x1-x0)).ravel(); ys=((yy-y0)/(y1-y0)).ravel()
    res=[]
    for s,b in blurs.items():
        w=b[y0:y1,x0:x1].reshape(-1,3)
        tot=0; coefs=[]
        for c in range(3):
            A=np.stack([w[:,c],np.ones_like(xs),xs,ys,xs*ys],1)
            co,*_=np.linalg.lstsq(A,r[:,c],rcond=None)
            pred=A@co; e=np.sqrt(np.mean((pred-r[:,c])**2)); tot+=e; coefs.append(co)
        res.append((tot/3,s,coefs))
    res.sort(key=lambda t:t[0])
    best=res[0]
    print(name,'best sigma',best[1],'rms %.2f'%best[0], ' others:',' '.join('%d:%.1f'%(s,e) for e,s,_ in sorted(res,key=lambda t:t[1])))
    for c,co in zip('RGB',best[2]):
        print('   ',c,' a=%.3f b0=%.1f bx=%.1f by=%.1f bxy=%.1f'%tuple(co))
