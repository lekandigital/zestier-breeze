from PIL import Image, ImageChops
import numpy as np
import sys
name=sys.argv[1]
for view in ('full','pill'):
 previous=Image.open(f'reference/reference-{view}.png').convert('RGB')
 actual=Image.open(f'shots/{name}{"-pill" if view=="pill" else ""}.png').convert('RGB')
 w,h=previous.size
 pair=Image.new('RGB',(2*w,h))
 pair.paste(previous,(0,0))
 pair.paste(actual,(w,0))
 if view=='full': pair=pair.resize((2302,768),Image.Resampling.LANCZOS)
 pair.save(f'shots/{name}-compare-{view}.png')
 score=np.asarray(previous,dtype=float)-np.asarray(actual,dtype=float)
 print(view, 'mean abs',np.abs(score).mean(axis=(0,1)).round(2), 'rms',np.sqrt((score**2).mean()).round(2))
 if view=='full':
  sections={'nav':(45,42,344,816),'header':(400,34,1474,95),'compose':(405,105,1083,249),'feed':(405,280,1085,985),'trends':(1120,111,1454,823),'profile':(40,894,352,981),'tray':(1120,856,1455,966)}
  for n,(x,y,x1,y1) in sections.items():
   sc=score[y:y1,x:x1]
   print(n,np.abs(sc).mean(axis=(0,1)).round(1),'mean ref - live',sc.mean(axis=(0,1)).round(1))
