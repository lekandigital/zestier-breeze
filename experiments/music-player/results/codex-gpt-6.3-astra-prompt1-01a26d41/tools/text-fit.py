import numpy as np
from PIL import Image
import cv2, json, subprocess
ref=np.asarray(Image.open('/home/o/music-player-glass-lab/public/reference.png'))[:,:,:3].astype(float)
def mask(x0,y0,x1,y1,alpha=1):
 a=ref[y0:y1,x0:x1]
 bg=np.median(np.concatenate([a[:4],a[-4:]],axis=0),0)
 return np.clip(np.mean((a-bg)/(255-bg),axis=2)/alpha,0,1)
def getgroups(m,n=2):
 ix=np.where((m>.4).any(0))[0]
 return [(ii[0],ii[-1]+1) for ii in np.split(ix,np.where(np.diff(ix)>n)[0]+1)]
def compare(b,m,dx):
 q1=getgroups(b);q2=getgroups(m)
 if len(q1)!=len(q2):return 9999
 d=[(x2+y2-x1-y1)/2 for ((x1,y1),(x2,y2)) in zip(q1,q2)]
 letter,gap=np.polyfit(np.arange(len(d)),d,1)
 err=0
 dy=[];dw=[]
 for ((x1,y1),(x2,y2)) in zip(q1,q2):
  l=max(0,x1-2);r=min(b.shape[1],y1+2)
  target=b[:,l:r]
  glyph=m[:,max(0,x2-4):y2+4]
  glyph=np.pad(glyph,((20,20),(8,8)))
  if glyph.shape[1]<target.shape[1]: return 9999
  res=cv2.matchTemplate(glyph.astype('float32'),target.astype('float32'),cv2.TM_SQDIFF)
  minval,_,loc,_=cv2.minMaxLoc(res)
  err+=minval
  dy.append(loc[1]-20)
  dw.append(y1-x1-y2+x2)
 return (round(err/b.sum(),4),np.mean(dy).round(1),np.mean(dw).round(1),round(letter,2),np.round(d,1).tolist())
def fit(cfg):
 json.dump(cfg,open('tmp/text-fit.json','w'))
 subprocess.run(['node','tools/text-fit.cjs'],check=True)
 for i,c in enumerate(cfg):
  x0,y0,x1,y1=c['roi']
  b=mask(*c['roi'],alpha=c.get('alpha',1))
  samples=np.array(Image.open('tmp/text-test-%d.png'%i))[:,:,0]/255
  print(c['text'],c.get('family',0),c.get('geometric',False),getgroups(b))
  scores=[]
  for j,p in enumerate(c['params']):
   m=samples[j*96:j*96+96]
   score=compare(b,m,0)
   if score==9999:continue
   scores.append((score,p))
  for sc,p in sorted(scores)[:3]:print(p,sc)
if __name__=='__main__':
 cfg=[]
 for family in range(3):
  for geometric in [True,False]:
   for text,roi,s,alpha in [('want to wanna come back',[984,1220,1730,1316],56,1),('Oklou',[1294,446,1467,542],56,.5),('want to wanna come back',[1290,362,2130,458],64,1),('I want to wanna want',[2475,1010,3188,1106],67,1),('0:54',[784,1650,929,1746],52,1)]:
    cfg.append(dict(family=family,geometric=geometric,text=text,roi=roi,alpha=alpha,params=[[size,weight] for size in np.arange(s-2.,s+2.1,1) for weight in [500,600,700,800,900,1000]]))
 fit(cfg)
