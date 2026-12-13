import sys,collections,os
from pathlib import Path
import cv2,numpy as np
from PIL import Image
exec(open('tools/text-diff.py').read().split('def mask')[0].split('cases=')[1].join(['cases=','']))
r=cv2.imread('/home/o/music-player-glass-lab/public/reference.png').astype('f')
vals=collections.defaultdict(list)
for key in sys.argv[1:]: 
 a=cv2.imread('artifacts/'+key+'/untouched.png').astype('f');c=abs(a-r).mean(2)
 for i,(text,(x,y,X,Y)) in enumerate(cases[:29]):
  if i in [4,5,25]:continue
  t=r[y:Y,x:X].mean(2)
  q=t-np.percentile(t,15,axis=0)
  idx=np.where(q.max(axis=0)>q.max()*.45)[0]
  blocks=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
  if len(blocks)!=len(text.replace(' ','')):continue
  for ch,b in zip(text.replace(' ',''),blocks):vals[(key,ch)].append(c[y:Y,x+b[0]-2:x+b[-1]+3].sum())
for ch in 'atwnohkysceIOlu':print(ch,*(round(sum(vals[(key,ch)])) for key in sys.argv[1:]))
