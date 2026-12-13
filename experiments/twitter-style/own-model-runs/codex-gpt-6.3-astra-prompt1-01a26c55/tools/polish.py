"""Calibrate short contact shadows, highlights and secondary arcs on the
original search lens using its analytic distance and longitudinal axis."""
from pathlib import Path
from PIL import Image
import numpy as np,json
root=Path('artifacts/fix3')
read=lambda path:np.asarray(Image.open(path).convert('RGB'),np.float64)
target=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
actual=read(root/'combined/browser.png')
yy,xx=np.mgrid[31:96,1034:1406]
x=xx.ravel()+.5;y=yy.ravel()+.5
def step(a,b,v):
 u=np.clip((v-a)/(b-a),0,1)
 return u*u*(3-2*u)
u,v=x-1220.569392,y-62.930926
dx=np.abs(u)-153.459597
upper=step(1,8,-v)
lower=step(1,8,v)
bend=np.where(u<0,-.183038+.235571*step(0,15,-v)+.200633*step(0,15,v),-.4-.18345*step(0,15,-v)+.028057*step(0,15,v))
d=20.431166+.081733*step(-6,6,v)-np.hypot(np.maximum(dx,0),v)+bend*step(0,16,dx)
lamps=[
 (1148,86,40,6,-.03),(1292,88,91,5,.02),(1083,85,23,4,0),(1379,87,19,5,-.13),
 (1087,39,30,3,.02),(1180,39,57,3,0),(1345,40,48,1.5,.01),
 (1247,57,18,7,.21),(1102,52,22,9,-.34),(1229,73,29,5,-.08),(1327,65,28,9,-.23),
 (1093,77,44,3.5,.03),(1362,74,20,4,-.31)]
# Delicate dispersive reflection around the endcaps. Each glint follows the curved lip.
arcs=[
 (1063,.34,4.1,.4,1),(1054,-1.1,4.2,.59,1),(1051,1.35,3.8,.72,1),
 (1060,.14,2.4,.48,2),(1064,1.43,4.9,.46,2),(1054,2.1,4.8,.55,2),(1051,-.74,4.2,.56,2),
 (1047,.3,2.2,.66,0),(1048,-1.,2.1,.54,0),
 (1377,.12,4,.5,1),(1381,2.17,4.5,.56,1),(1389,-1.19,6,.47,1),(1392,-.58,3.2,.42,1),
 (1391,1.35,7,.54,1),(1394,-.84,1.6,.65,0),(1394,.45,1.9,.44,0),
 (1383,1.74,4,.56,2),(1388,.76,6,.54,2),(1386,-.45,5,.59,2),(1378,-1.2,6,.49,2),
 (1146,1.16,19,.55,1),(1199,1.46,31,.74,1),(1102,2.33,22,.77,1),(1331,.34,48,.55,1),
 (1100,2.,32,.65,2),(1154,1.1,25,.64,2),(1252,.35,55,.62,2),(1357,1.32,31,.7,2)]
def spot(cx,cy,w,h,slope):
 return np.exp(-.5*(((x-cx)/w)**2+((y-cy-slope*(x-cx))/h)**2))
m=np.stack([spot(*a)*step(-12,-6,d) for a in lamps]+[
 np.exp(-.5*(((x-cx)/w)**2+((d-cy)/h)**2))*[1-step(5,15,np.abs(v)*1.6),upper,lower][typ] for cx,cy,w,h,typ in arcs],1)
delta=(target-actual)[yy,xx].reshape(-1,3)
weight=np.ones_like(x)
for k in range(7):
 a=m.T*weight
 gain=np.linalg.solve(a@m+np.eye(m.shape[1])*.75,a@delta)
 error=delta-m@gain
 weight=1/np.sqrt(1+(np.linalg.norm(error,axis=1)/12)**2)
print('mae',np.abs(delta).mean(),np.abs(error).mean())
data=json.loads(Path('public/frost.json').read_text())
data.update(json.loads((root/'frost/detail.json').read_text()))
data['SpillLight']=[[*s,*np.round(g,5)] for s,g in zip(lamps,gain)]
data['CapArcs']=[[*s[:4],*np.round(g,5),s[-1],0,0,0,0] for s,g in zip(arcs,gain[len(lamps):])]
Path('public/frost.json').write_text(json.dumps(data,separators=(',',':')))

