"""Oblique cloud banks under the two pale panes and light near the tool tray.
Fit the radiance of hand-placed soft lobes. All coordinates use design pixels.
"""
from pathlib import Path
import json,cv2,numpy as np
from PIL import Image
cv2.setNumThreads(1)
d=Path('artifacts/fix3/frost')
read=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(float)
base=read(d/'browser.png')
target=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
stalks=json.loads((d/'stalks.json').read_text())
def paint(key,region,seeds):
 l,t,r,b=region
 x,y=np.mgrid[l:r:2,t:b:2].reshape(2,-1)
 actual=target[y,x]-base[y,x]
 x=x+.5;y=y+.5
 def lobe(cx,cy,wx,wy,skew):
  return np.exp(-.5*(((x-cx)/wx)**2+((y-cy-skew*(x-cx))/wy)**2))
 g=np.stack([lobe(*s) for s in seeds],axis=1)
 weights=np.ones_like(x)
 for i in range(6):
  a=g.T*weights
  colors=np.linalg.solve(a@g+np.eye(len(seeds))*1.55,a@actual)
  delta=actual-g@colors
  weights=1/(1+(np.linalg.norm(delta,axis=1)/6)**2)
 print(key,np.abs(actual).mean(),np.abs(delta).mean())
 stalks[key]=[list(map(float,s))+list(map(float,np.round(color,4))) for s,color in zip(seeds,colors)]
paint('FrostLight',(414,112,1078,245),[
 (705,221,206,13,0),(560,235,81,9,.018),(744,195,102,16,-.03),(447,216,65,30,-.12),
 (957,238,33,6.2,-.02),(909,241,67,10,.014),(1051,122,38,28,.3),(946,165,77,30,.06)])
paint('FrostLight2',(411,286,1080,789),[
 (929,560,65,17,-.51),(910,565,33,9,-.17),(938,602,42,15,-.21),(976,600,33,9,-.17),
 (891,665,38,15,-.25),(1033,450,38,16,-.51),(1018,395,27,14,-.68),
 (1045,409,21,7,-.39),(1076,295,40,13,-.28),(973,314,18,9,-.79),
 (1010,478,53,13,-.68),(980,475,41,13,-.56),(733,626,157,80,-.02),
 (1030,735,42,15,-.53),(1026,673,53,12,-.63),(995,764,59,12,-.38),
 (481,756,47,18,.5),(425,754,33,21,.34),(453,567,35,16,.62),(484,394,68,27,.45),
 (832,440,95,63,-.16),(523,466,81,34,.62),(556,722,67,22,.4)])
paint('FrostLight3',(1121,326,1454,814),[
 (1402,342,23,19,-.37),(1334,383,26,15,-.52),(1407,401,30,14,-.6),
 (1414,512,21,24,.3),(1398,550,33,12,-.69),(1415,580,27,11,-.12),
 (1340,576,29,18,-.63),(1170,651,26,12,-.48),(1295,622,33,14,-.62),(1136,515,37,14,-.39),
 (1392,659,31,13,-.63),(1280,506,52,32,.44),(1331,683,53,15,-.56),(1380,624,68,14,-.57),
 (1363,777,27,50,.65),(1449,734,16,14,-.35),(1431,795,40,24,-.63),
 (1308,795,79,19,-.26),(1208,772,42,14,-.4)])
Path('public/frost.json').write_text(json.dumps(stalks,separators=(',',':')))

