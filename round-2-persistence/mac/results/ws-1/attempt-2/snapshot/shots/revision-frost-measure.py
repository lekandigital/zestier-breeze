from PIL import Image,ImageFilter
import numpy as np
r=np.asarray(Image.open('reference/reference-full.png'),dtype=float)
d=np.asarray(Image.open('review-1/full.png'),dtype=float)
a=np.asarray(Image.open('shots/revision-frost-a.png'),dtype=float)
import sys
if len(sys.argv)>1:
 a=np.asarray(Image.open(sys.argv[1]),dtype=float)
bands=[('composer',402,101,1090,257),('composer core',413,110,1084,245),('feed',397,270,1095,1001),('feed first',410,280,1080,409),('feed second',410,410,1080,576),('feed third',410,581,1080,788),('feed grass',420,850,1076,989),('feed edge',402,980,1090,1001),('right',1108,101,1467,835),('right core',1117,111,1458,825),('right ring lhs',1108,320,1118,790),('right ring rhs',1456,320,1467,790),('right feature',1130,177,1444,310),('right portrait',1142,192,1248,299),('right card shadow',1122,308,1453,323),('right text bg',1118,320,1455,745),('right bottom',1118,750,1457,824)]
for name,x,y,xx,yy in bands:
 t,o,n = [im[y:yy,x:xx] for im in [r,d,a]]
 e=np.abs(t-o).mean((0,1))
 ne=np.abs(t-n).mean((0,1))
 def hp(s):
  im=Image.fromarray(s.astype(np.uint8)).getchannel(0)
  return np.std(s[:,:,0]-np.asarray(im.filter(ImageFilter.GaussianBlur(12)),dtype=float))
 print(name,round(e.mean(),2),round(ne.mean(),2),(ne-e).round(2), 'delta', (t-n).mean((0,1)).round(1), 'hp', round(hp(t),1),round(hp(n),1))
