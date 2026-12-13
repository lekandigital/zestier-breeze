import sys, cv2 as cv
from PIL import Image,ImageChops
import numpy as np
cv.setNumThreads(3)
img=sys.argv[1]
r=Image.open('references/reference.png')
v=Image.open('captures/'+img+'.png')
def crop(name,box,scale=1,side=False):
 x,y,x1,y1=box
 w=x1-x;h=y1-y
 row=Image.new('RGB',(2*w if side else w,h if side else h*2))
 a=r.crop(box);b=v.crop(box)
 row.paste(a);row.paste(b,(w,0) if side else (0,h))
 row.resize((int(row.width*scale),int(row.height*scale))).save('work/'+name+'.png')
 err=np.asarray(ImageChops.difference(a,b))
 print(name,round(err.mean(),3),round((err.astype(float)**2).mean()**.5,3),np.percentile(err,95))
crop('top',(1260,357,2150,547))
crop('now',(800,1160,1800,1435))
crop('verse',(2412,890,3252,1250))
crop('cd',(500,110,1290,900),.98,True)
crop('side',(2340,425,3295,1780),.69,True)
crop('bar',(768,1638,2358,1753))
crop('knobs',(1050,1730,2070,2030))
crop('mic',(2200,240,2480,510),1.75,True)
crop('layout',(0,0,3840,2160),.31,False)
c=np.array(v)[1730:2030,1050:2070].astype(float)
t=np.array(r)[1730:2030,1050:2070].astype(float)
diff=c-t
cv.imwrite('work/bdiff.png',np.clip(128+diff[:,:,::-1]*10,0,255).astype('uint8'))
for key,x1,x2,y1,y2 in [('above',0,390,0,70),('below',0,390,230,300),('shadow',400,600,278,300),('shuffle',29,197,89,213),('back',198,384,73,229),('pause',384,633,26,276),('next',633,818,73,229),('loop',820,988,89,213)]:
 print(key)
 for v1 in np.array_split(diff[y1:y2,x1:x2],4):
  print('    ',v1.mean((0,1)).round(1),round(abs(v1).mean(),2))

