"""Examine the spread of focused light around local details."""
from pathlib import Path
from PIL import Image
import numpy as np,sys
import cv2
cv2.setNumThreads(2)
target,render=[np.array(Image.open(p).convert('RGB')).astype(float)for p in [Path.home()/'aero-twitter-glass-lab/public/reference.png','artifacts/fix3/'+sys.argv[1]+'/browser.png']]
boxes={'bottom L':(0,994,355,1024),'bottom M':(415,1006,1090,1024),'bottom R':(1100,1006,1470,1024),'bank':(1112,983,1456,998),'gap':(45,836,348,882),'meadow L':(0,706,25,872),'meadow R':(1490,755,1535,968),'cloud':(160,434,308,557),'high':(120,342,321,414),'edgeCloud':(1491,461,1535,685),'account':(123,899,290,973),'mist':(435,846,1064,978),'rightplate':(1132,860,1446,961),'feed':(481,600,1031,724),'wing':(1130,440,1394,637)}
def spread(im,r):
 k=np.array([1,0,0,0,2,0,0,0,1] if r==4 else [1]+[0]*(r-1)+[2]+[0]*(r-1)+[1],float)/4.
 return im-cv2.sepFilter2D(im,-1,k,k,borderType=cv2.BORDER_REPLICATE)
for name,(x,y,X,Y) in boxes.items():
 a,b=[f[y:Y,x:X]for f in (target,render)]
 rms=lambda c:np.sqrt((c*c).mean())
 ae=lambda c:abs(c).mean()
 blur=[spread(b,r) for r in [1,2,4]]
 sharp=[spread(a,r) for r in [1,2,4]]
 A=np.array(blur).reshape(3,-1).T
 rhs=(a-b).ravel()
 q=np.linalg.lstsq(A,rhs,rcond=None)[0]
 c=(A@q-rhs)
 print('%-11s'%name,'desired',np.round([rms(s)/rms(r)for s,r in zip(sharp,blur)],2),'fit',np.round(q,2),'MAE',round(ae(rhs),3),round(ae(c),3),'rms',round(rms(rhs),2),round(rms(c),2))

