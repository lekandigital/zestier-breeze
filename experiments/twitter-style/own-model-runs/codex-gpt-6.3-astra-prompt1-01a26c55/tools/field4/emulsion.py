"""Estimate grain wavelengths and source-photo coherence, without a correction image."""
from apply import dest,root
from PIL import Image
from pathlib import Path
import numpy as np,cv2
files=[Path.home()/'aero-twitter-glass-lab/public/reference.png',dest.parent/'air/browser.png',root/'public/assets/aero-bg.png']
imgs=[np.asarray(Image.open(f).convert('RGB'),np.float32) for f in files]
x,y=np.meshgrid((np.arange(1535)+.5).astype(np.float32),(np.arange(1024)+.5).astype(np.float32))
tx=x*np.pi*1536/1535.
ty=y*np.pi
A,B,C=imgs
hpass=lambda v:v-cv2.GaussianBlur(v,(0,0),.85)
u=C.mean(2)
w=2*(u-cv2.blur(u,(3,3)))
freq=[np.sin(tx),np.cos(tx),np.sin(ty),np.sin(tx)*np.sin(ty),np.cos(tx)*np.sin(ty),
      np.sin(.5*(tx-ty)),np.cos(.5*(tx-ty)),np.sin(.5*(tx+ty)),np.cos(.5*(tx+ty))]
for label,mat in [('paper',C),('reference',A)]:
 for name,mask in [('sky',(y<645)),('feed',(x>405)&(x<1090)&(y>290)&(y<998)),('grass',(y>700)&((x<25)|(x>1488))),('gap',(x<350)&(y>835)&(y<884)),('floor',(y>1003))]:
    sig=hpass(mat).mean(2)
    mask=mask&(abs(sig)<5.)
    wave=np.stack([q[mask] for q in freq],axis=1)
    k=np.linalg.lstsq(wave,sig[mask],rcond=None)[0]
    print(label,name,k.round(3))
for name,mask in [('sky',(y<645)),('feed',(x>405)&(x<1090)&(y>290)&(y<998)),('grass',(y>700)&((x<25)|(x>1488))),('gap',(x<350)&(y>835)&(y<884)),('floor',(y>1003))]:
 delta=(A-B)[mask]
 photo=np.clip(w[mask],-1.6,1.6)
 k=np.linalg.lstsq(np.stack([*[q[mask] for q in freq],photo],axis=1),delta.mean(1),rcond=None)[0]
 print(name,'optical fit',k.round(3))

