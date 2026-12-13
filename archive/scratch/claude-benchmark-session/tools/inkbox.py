# usage: inkbox.py shot.png  -> ink bounding boxes / centroids of icons in ref and shot
import sys
from PIL import Image
import numpy as np
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
ref=np.asarray(Image.open(R+'reference/reference-full.png').convert('RGB')).astype(float)
shot=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
# name, search box (x0,y0,x1,y1), mode
ICONS=[
 ('bird',(60,52,118,100),'w'),('home',(68,128,108,166),'w'),('search',(70,184,106,220),'w'),('bell',(70,239,106,276),'w'),
 ('mail',(70,296,106,330),'w'),('explore',(70,352,106,387),'w'),('bookmark',(70,408,106,445),'w'),('lists',(70,463,106,500),'w'),
 ('people',(70,521,106,553),'w'),('x',(70,575,106,610),'w'),('profile',(70,629,106,665),'w'),('more',(70,684,106,720),'w'),
 ('feather',(136,750,176,788),'w'),('pillsearch',(1066,47,1096,78),'w'),('gear',(1420,47,1450,77),'w'),
 ('image',(503,198,536,231),'b'),('square',(553,198,586,231),'b'),('poll',(603,198,636,231),'b'),('smile',(653,198,686,231),'b'),
 ('schedule',(702,198,736,231),'b'),('pin',(753,198,783,231),'b'),('globe',(847,200,875,229),'b'),('chev',(942,207,962,223),'b'),
 ('reply1',(491,370,521,389),'a'),('rt1',(619,370,653,389),'a'),('like1',(750,370,781,389),'a'),('stats1',(885,370,912,389),'a'),('share1',(1027,370,1057,389),'a'),
 ('reply3',(491,754,521,773),'a'),('rt3',(619,754,653,773),'a'),('stats3',(885,754,912,773),'a'),
 ('dotsF1',(1040,300,1068,312),'a'),('dotsT1',(1410,342,1437,354),'a'),('showmore',(1412,787,1432,800),'a'),
 ('acctdots',(296,928,336,945),'w'),
]
def ink(img, box, mode):
    x0,y0,x1,y1=box; s=img[y0:y1,x0:x1]
    r,g,b=s[...,0],s[...,1],s[...,2]
    bg=np.median(s.reshape(-1,3),0)
    if mode=='w': m=np.clip((s.min(2)-np.minimum(bg.min()+15,235))/ (255-np.minimum(bg.min()+15,235)),0,1)
    else:
        L=s.mean(2); Lb=bg.mean(); m=np.clip((Lb-L-12)/60,0,1)
    if m.sum()<1: return None
    ys,xs=np.nonzero(m>0.35)
    if len(xs)==0: return None
    cy,cx=(np.mgrid[y0:y1,x0:x1]+0.5)
    w=m.sum(); mx=(m*cx).sum()/w; my=(m*cy).sum()/w
    return (x0+xs.min(), y0+ys.min(), x0+xs.max()+1, y0+ys.max()+1, round(mx,1), round(my,1), round(w,1))
print(f"{'name':10s} {'ref bbox':>22s} {'ref c':>14s} {'mass':>6s} | {'shot bbox':>22s} {'shot c':>14s} {'mass':>6s}  dW dH dcx dcy")
for name,box,mode in ICONS:
    a=ink(ref,box,mode); b=ink(shot,box,mode)
    if a is None or b is None: print(name, a, b); continue
    dW=(b[2]-b[0])-(a[2]-a[0]); dH=(b[3]-b[1])-(a[3]-a[1])
    print(f"{name:10s} {str(a[:4]):>22s} {str(a[4:6]):>14s} {a[6]:6.0f} | {str(b[:4]):>22s} {str(b[4:6]):>14s} {b[6]:6.0f}  {dW:+d} {dH:+d} {b[4]-a[4]:+.1f} {b[5]-a[5]:+.1f}")
