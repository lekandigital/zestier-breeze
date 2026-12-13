"""Directional illumination on the navigation glass, top rail and cloud bank."""
from pathlib import Path
from PIL import Image
import numpy as np,json
root=Path('artifacts/fix3')
read=lambda path:np.asarray(Image.open(path).convert('RGB'),np.float64)
target=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
actual=read(root/'lenses/browser.png')
material=Path('public/frost.json')
table=json.loads(material.read_text())
def calibrate(key,bbox,beams):
 l,t,r,b=bbox
 y,x=np.mgrid[t:b:2,l:r:2]
 inside=np.ones_like(y,dtype=bool)
 if key=='GlazeLight':
  inside&=~((x<116)&(y<108))
  inside&=~((x>67)&(x<110)&(y>185)&(y<722))
  inside&=~((x>49)&(x<343)&(y>116)&(y<175))
  inside&=~((x>49)&(x<337)&(y>736)&(y<803))
  for cx,cy,radius in [(309,257,19),(278,640,18),(323,603,11)]:inside&=((x-cx)**2+(y-cy)**2>radius**2)
 if key=='HeaderLight':
  inside&=((x<1040)|(x>1399)|(y<41)|(y>87))
  inside&=~((x>1410)&(x<1460)&(y>40))
 y,x=y[inside],x[inside]
 diff=target[y,x]-actual[y,x]
 def lobe(cx,cy,w,h,slope=0):
  dx=x+.5-cx;dy=y+.5-cy
  return np.exp(-.5*((dx/w)**2+((dy-slope*dx)/h)**2))
 m=np.stack([lobe(*s) for s in beams],axis=-1)
 weight=np.ones_like(x)
 for k in range(7):
  a=m.T*weight
  gains=np.linalg.solve(a@m+np.eye(len(beams))*4,a@diff)
  error=diff-m@gains
  weight=1/np.sqrt(1+(np.linalg.norm(error,axis=1)/10)**2)
 print(key,np.abs(diff).mean(),np.abs(error).mean())
 table[key]=[[*(list(seed)+[0])[:5],*np.round(gain,5)] for seed,gain in zip(beams,gains)]
calibrate('GlazeLight',(41,39,353,822),[
 (96,99,36,14,-.33),(178,66,21,20,.65),(258,103,32,9,-.12),(332,62,13,18,.7),
 (167,182,75,23,-.14),(248,238,61,22,-.13),(120,278,49,29,.37),
 (311,328,21,25,.18),(81,349,16,17,-.13),(47,410,12,33,.25),
 (118,435,17,14,.43),(85,432,18,28,.61),(320,416,25,9,.46),
 (342,440,13,25,-.5),(217,395,30,7,.41),(232,466,9,6,-.52),
 (65,592,15,25,.6),(60,633,14,12,.44),(86,675,22,14,.5),(51,712,24,20,.35),
 (158,682,55,22,.39),(217,725,39,7,.21),(292,619,15,16,.07),
 (310,677,19,13,-.2),(329,707,15,18,.3),(346,757,20,28,.2),
 (287,794,54,22,.06),(70,746,27,15,.3),(166,812,51,9,.07),(43,777,17,41,-.39)])
calibrate('HeaderLight',(395,32,1468,95),[
 (958,76,40,10,-.32),(910,54,61,21,-.06),(870,94,55,14,.23),(1098,94,27,8,-.56),
 (675,62,33,26,.44),(449,40,29,11,.1),(552,72,55,18,.2),
 (748,53,34,20,.19),(1037,66,16,25,-.4),(1441,34,41,7,.33)])
calibrate('BankLight',(1489,447,1535,673),[
 (1499,507,8,6,-.89),(1509,486,16,6,-.82),(1513,539,11,5,-.74),(1515,560,9,7,-.64),
 (1498,592,8,9,-.41),(1527,621,11,4,-.63),(1512,643,23,8,-.61)])
material.write_text(json.dumps(table,separators=(',',':')))

