"""Enlarge corner and edge pairs and report the worst errors by location."""
from study import *
import sys
name=sys.argv[1]
V=pic(name)
points=[(20,20),(311,16),(374,18),(0,765),(21,942),(311,938),(1409,930),(1420,970)]
layers=[]
for x,y in points:
 a=R[y:y+54,x:x+58];b=V[y:y+54,x:x+58];layers.append(np.hstack([a,b]))
Image.fromarray(np.vstack([np.hstack(layers[i:i+2]) for i in range(0,len(points),2)]).astype('uint8')).resize((1392,1296),resample=0).save('artifacts/'+name+'/close.png')
d=(np.abs(V-R)).max(2)
for _ in range(20):
 y,x=np.unravel_index(np.argmax(d),d.shape);print(x,y,int(d[y,x]),V[y,x].astype('int'),R[y,x].astype(int));d[max(0,y-10):y+11,max(0,x-10):x+11]=0
