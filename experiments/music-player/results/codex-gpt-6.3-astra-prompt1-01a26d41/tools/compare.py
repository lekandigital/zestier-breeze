"""Diagnostic only. Output images are never loaded into the player."""
from pathlib import Path
import cv2 as cv,numpy as np, sys,json
cv.setNumThreads(6)
root=Path(__file__).resolve().parents[1]
ref=Path.home()/'music-player-glass-lab'/'public'
out=root/'artifacts'/sys.argv[1]
a=cv.imread(str(ref/'reference.png'))
b=cv.imread(str(out/'untouched.png'))
c=cv.imread(str(ref/'reference-images/playback-buttons.png'))
assert np.array_equal(a[1730:2030,1050:2070],c) and a.shape==b.shape
d=cv.absdiff(a,b)
def write(name,img):cv.imwrite(str(out/(name+'.png')),img,[cv.IMWRITE_PNG_COMPRESSION,2])
def ssim(x,y):
 x,y=[cv.cvtColor(im,cv.COLOR_BGR2GRAY).astype('float32') for im in (x,y)]
 g=lambda m:cv.GaussianBlur(m,(11,11),1.5)
 mx,my=g(x),g(y)
 cov=g(x*y)-mx*my
 return float((((2*mx*my+6.5025)*(2*cov+58.5225))/((mx*mx+my*my+6.5025)*(g(x*x)+g(y*y)-mx*mx-my*my+58.5225)))[5:-5,5:-5].mean())
zones={'frame':(0,0,3840,2160),'wall':(0,0,500,2160),'sky':(50,30,3760,130),'interface':(565,170,3300,2010),'cover':(587,188,1236,841),'rim':(555,156,1267,872),'header':(1270,356,2190,536),'body':(1280,325,2180,565),'list':(767,570,2354,1628),'row12':(772,1193,2348,1414),'wing':(2399,440,3288,1768),'current':(2428,987,3238,1221),'mic':(2224,260,2460,490),'rail':(957,1670,2165,1730),'time':(773,1655,943,1743),'transport':(1050,1730,2070,2030),'pause':(1508,1820,1608,1942),'shuffle':(1128,1839,1216,1921),'previous':(1306,1839,1382,1921),'next':(1728,1839,1804,1921),'repeat':(1904,1839,1986,1921)}
results={}
for key,(x,y,X,Y) in zones.items():
 p,q,h=[im[y:Y,x:X] for im in [a,b,d]]
 metrics=dict(mae=round(float(h.mean()),4),p95=int(np.percentile(h,95)),p99=int(np.percentile(h,99)),max=int(h.max()),ssim=round(ssim(p,q),5))
 print(key,*metrics.values());results[key]=metrics
 if key in ['frame','wall','sky','interface','cover','body']:continue
 scale=4 if len(p)<155 else 2 if len(p)<410 else 1
 both=np.vstack((p,q,cv.convertScaleAbs(h,alpha=5))) if p.shape[1]>2*p.shape[0] else np.hstack((p,q,cv.convertScaleAbs(h,alpha=5)))
 write('detail-'+key,cv.resize(both,None,fx=scale,fy=scale,interpolation=cv.INTER_NEAREST))
(out/'metrics.json').write_text(json.dumps(results,indent=2))
write('difference',d);write('amplified',cv.convertScaleAbs(d,alpha=8))
write('side-by-side',np.hstack((a,b)))
write('overview',cv.resize(np.hstack((a,b)),(2304,648),interpolation=cv.INTER_AREA))
write('playback',b[1730:2030,1050:2070])
write('playback-pair',np.hstack((c,b[1730:2030,1050:2070])))
