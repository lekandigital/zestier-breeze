"""Find outer/inner radii by probing the color gradients along each arc."""
from study import *
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.optimize import minimize_scalar
from pathlib import Path
import re
s=Path('tools/bevels.py').read_text()
boxes=eval(s[s.index('boxes=')+6:s.index('values=[]')])
for V in (R,pic('five')):
 intensity=V@np.array([.65,.28,.07])
 f=intensity-gaussian_filter(intensity,1.4)
 for (name,outer,inner,_),radi in zip(boxes,[[31.5,26.6],[31.1,25.5],[24.6,19.52],[22,18],[21.65,18.68],[22.3,17.9],[21.9,18.5]]):
  out=[]
  for box,r in zip([outer,inner],radi):
   corners=[]
   for xx,yy in [(0,1),(2,1),(0,3),(2,3)]:
    phi=np.linspace(.34,1.212,66)
    def peak(a):
     x=box[xx]-.5+(1-xx)*a*(1-np.cos(phi))
     y=box[yy]-.5+(2-yy)*a*(1-np.sin(phi))
     return np.mean(map_coordinates(f,[y,x],order=1))
    rs=np.arange(r-4,r+4.01,.1); values=list(map(peak,rs))
    k=np.argmax(values)
    corners.append('%4.1f/%d'%(rs[k],values[k]))
   out.append(' '.join(corners))
  print(name,' | '.join(out))
 print()
