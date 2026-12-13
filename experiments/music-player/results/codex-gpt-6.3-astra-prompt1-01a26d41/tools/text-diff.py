import numpy as np, cv2
from PIL import Image
import sys
r=np.asarray(Image.open('/home/o/music-player-glass-lab/public/reference.png'))[:,:,:3].astype(float)
t=np.asarray(Image.open(sys.argv[1] if len(sys.argv)>1 else 'tmp/text-check.png'))[:,:,:3].astype(float)
black=len(sys.argv)==1
cases=[('Oklou',[1290,464,1473,522]),('•',[1479,464,1514,522]),('choke enough',[1527,465,1930,529]),('want to wanna come back',[1280,373,2130,444]),('ogs',[1243,589,1347,657]),('forces',[991,844,1181,861]),('Oklou',[980,879,1170,944]),('harvest sky',[976,1018,1316,1090]),('want to wanna come back',[984,1233,1720,1296]),('blade bird',[977,1448,1278,1512]),('Oklou',[980,1095,1165,1160]),('Oklou',[980,1311,1165,1377]),('Oklou',[980,1528,1165,1594]),('1:45',[2150,587,2300,647]),('1:04',[2150,804,2300,865]),('3:53',[2150,1018,2300,1083]),('2:46',[2150,1231,2300,1298]),('3:18',[2150,1449,2300,1511]),('11',[824,1018,913,1083]),('12',[824,1231,913,1298]),('13',[824,1449,913,1511]),('0:54',[786,1668,925,1731]),('2:46',[2200,1668,2335,1731]),('Hm, yeah',[2470,905,2754,978]),('I want to wanna want',[2470,1028,3197,1096]),('to wanna come back',[2470,1107,3160,1179]),('I took a walk through',[2470,1253,3075,1320]),('my neighborhood',[2470,1324,2980,1388]),('street',[2470,1394,2656,1451]),('Somedays, I’m sitting',[2470,709,3080,780]),('on a rock',[2470,786,2755,843]),('To take a break from',[2470,1505,3060,1575]),('my bedroom sleep',[2470,1584,3015,1649]),('I love the city and the',[2470,507,3075,579]),('friends I got',[2470,584,2840,652])]
def mask(r,x0,y0,x1,y1):
 c=r[y0:y1,x0:x1]
 bg=np.minimum(np.median(c[:4],0),np.median(c[-4:],0))
 return np.clip(((c-bg)/(np.clip(255-bg,1,None))).mean(2),0,1)
def groups(m):
 thresh=np.percentile(m,98)*.45
 if thresh<.02:return []
 ix=np.where((m>thresh).any(0))[0]
 return [(ii[0],ii[-1]+1) for ii in np.split(ix,np.where(np.diff(ix)>1)[0]+1)]
def de(m,roi):
 if roi[0]==991:
  m=np.clip(m-.13,0,1)
 if roi[1]==1107:
  m=np.minimum(m/(.212+.788*np.clip((2915-(np.arange(m.shape[1])[None,:]+roi[0]))/87,0,1)),1)
 return m
def diff(case,source=t,align=True):
 s,roi=case;b=de(mask(r,*roi),roi);m=de(mask(source,*roi),roi)
 if black and roi[1]==1233: m=np.clip((m-np.percentile(m,3,axis=0))/(1-np.percentile(m,3,axis=0)),0,1)
 amp1=np.percentile(b,99.8);amp2=np.percentile(m,99.8)
 b/=max(.01,amp1);m/=max(.01,amp2)
 q1=groups(b);q2=groups(m)
 base=np.abs(b-m).mean()
 if len(q1)!=len(q2):return f'{s} {len(q1)} {len(q2)} {q1}\n{q2}'
 vals=[]
 for ((x1,y1),(x2,y2)) in zip(q1,q2):
  target=b[:,x1:y1]; glyph=m[:,x2:y2]
  glyph=np.pad(glyph,((10,10),(10,10)))
  if glyph.shape[1]<target.shape[1]: return 'invalid'
  res=cv2.matchTemplate(glyph.astype('float32'),target.astype('float32'),cv2.TM_CCOEFF_NORMED)
  _,maxval,_,(x,y)=cv2.minMaxLoc(res)
  # Account for subpixel placement with quadratic interpolation of correlation peaks
  def sub(a,b,c):
   return .5*(a-c)/(a-2*b+c) if a-2*b+c else 0
  dx=sub(*res[y,x-1:x+2]) if 0<x<res.shape[1]-1 else 0
  dy=sub(*res[y-1:y+2,x]) if 0<y<res.shape[0]-1 else 0
  vals.append((x1-x2+10-x-dx,10-y-dy,y1-x1-y2+x2,maxval))
 v=np.array(vals)
 return f'{s:24} {amp1:.2f} {amp2:.2f} {v[:,3].mean():.3f} {base:.3f} Δy {np.median(v[:,1]):4.1f} Δx '+str(v[:,0].round(1).tolist())+' Δw '+str(v[:,2].astype(int).tolist())
if __name__=='__main__':
 for case in cases:print(diff(case))
