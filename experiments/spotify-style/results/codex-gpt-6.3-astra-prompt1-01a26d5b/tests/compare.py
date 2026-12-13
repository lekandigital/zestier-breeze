from pathlib import Path
from PIL import Image
import numpy as np,cv2 as cv,json,sys
from skimage.metrics import structural_similarity as ssim
cv.setNumThreads(3)
out=Path(sys.argv[1])
base=Path.home()/'spotify-glass-lab/public'
t=cv.imread(str(base/'reference.jpeg'))
c=cv.imread(str(base/'reference-images/player-bar.png'))
a=cv.imread(str(out/'full.png'))
assert a.shape==t.shape==(1750,2368,3)
assert (t[1520:]==c).all()
d=cv.absdiff(t,a)
regions=dict(full=(0,0,2368,1750),player=(0,1520,2368,1750),header=(0,0,2368,153),sidebar=(25,154,520,1522),nav=(25,154,520,460),cover=(570,182,1042,667),title=(1050,340,1900,488),buttons=(574,658,1178,838),table=(581,848,2287,1520),track=(590,934,2280,1047),search=(702,40,1505,132),body=(553,154,2342,1522),icons=(975,1560,1544,1668))
metrics={}
for name,coords in regions.items():
 x,y,X,Y=coords
 m=d[y:Y,x:X]
 gt=cv.cvtColor(t[y:Y,x:X],cv.COLOR_BGR2GRAY);gs=cv.cvtColor(a[y:Y,x:X],cv.COLOR_BGR2GRAY)
 edge=np.abs(cv.Sobel(gt,cv.CV_32F,1,0)-cv.Sobel(gs,cv.CV_32F,1,0)).mean()+np.abs(cv.Sobel(gt,cv.CV_32F,0,1)-cv.Sobel(gs,cv.CV_32F,0,1)).mean()
 metrics[name]=[round(float(v),4) for v in [m.mean(),float(np.sqrt(np.mean(m.astype('float32')**2))),ssim(gt,gs,data_range=255),edge]]
 print('%10s'%name, *metrics[name])
 if name in ('full','player'):
  cv.imwrite(str(out/(name+'-comparison.png')),np.hstack((t[y:Y,x:X],a[y:Y,x:X])) if name=='full' else np.vstack((c,a[y:])))
 elif name not in ('body','sidebar','table'):
  pair=np.vstack([im[y:Y,x:X] for im in [t,a]])
  cv.imwrite(str(out/(name+'-2x.png')),cv.resize(pair,None,fx=2,fy=2,interpolation=cv.INTER_NEAREST))
cv.imwrite(str(out/'player.png'),a[1520:])
cv.imwrite(str(out/'difference.png'),d)
cv.imwrite(str(out/'amplified.png'),cv.multiply(d,(5,5,5,5)))
cv.imwrite(str(out/'overlay.png'),cv.addWeighted(t,.5,a,.5,0))
(out/'metrics.json').write_text(json.dumps({'columns':['mae','rmse','ssim_y','edge'],'regions':metrics},indent=2))
