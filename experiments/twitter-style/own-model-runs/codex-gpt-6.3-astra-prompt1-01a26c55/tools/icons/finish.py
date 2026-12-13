"""Fit or apply geometric, edge softness and shadow settings to the SVG.
The asset export path reads only our vectors, their initial raster, and
the parameter file. All sampling operates on independently drawn SVG paths."""
import torch as T, torch.nn.functional as F
import cv2,json,sys,subprocess
from PIL import Image
from pathlib import Path
import numpy as np
from check import REGIONS, ROOT
T.set_num_threads(3)
cv2.setNumThreads(2)
M=4
S=2 if "--retina" in sys.argv else 1
if S!=1 and "--fit" in sys.argv: raise ValueError("Calibration runs at native resolution")
config=Path('tools/icons/finish.json')
def source():
 pixels=subprocess.check_output(['node','tools/icons/render.cjs',str(M),'--bare'])
 return np.frombuffer(pixels,np.uint8).reshape(1024*M,1535*M,4)
def run(fit):
 pixels=source()
 if S==1:
  atlas=np.asarray(Image.open('public/assets/icons.png').convert('RGBA')).copy()
 else:
  atlas=cv2.resize(pixels,(1535*S,1024*S),interpolation=cv2.INTER_AREA)
  atlas[:,:,:3]=np.rint(np.minimum(255,atlas[:,:,:3].astype('float32')*255/np.maximum(atlas[:,:,3:],1)))
 names=[];targets=[];background=[];glyphs=[];places=[]
 # A padded bounding box for each SVG symbol.
 boxes=REGIONS[:]
 for dy in (171,384):
  for name,x,y,w,h,k in REGIONS[22:27]:
   boxes.append((name+str(dy),x-(3 if name=='chart' and dy==171 else 0),y+dy,w,h,k))
 for y in [438,608,819]:boxes.append(('feed'+str(y),1054,y,24,12,''))
 for y in [450,556,661]:boxes.append(('wing'+str(y),1424,y,24,12,''))
 def crop(a,x,y,s):
  return a[(y-32)*s:(y+32)*s,(x-32)*s:(x+32)*s]
 if fit:
  target=np.asarray(Image.open(Path.home()/'aero-twitter-glass-lab/public/reference.png')).astype('float32')/255.
  bg=np.asarray(Image.open('artifacts/fix3/plain/browser.png').convert('RGB')).astype('float32')/255.
 for name,x,y,w,h,_ in boxes:
  names.append(name);l=32-w//2-4;t=32-h//2-4
  places.append((x,y,l,t))
  if fit:
   targets.append(crop(target,x,y,1));background.append(crop(bg,x,y,1))
  glyphs.append(crop(pixels,x,y,M).copy())
 count=len(names)
 tensor=lambda x:T.tensor(np.array(x),dtype=T.float32)
 fields=tensor(glyphs).permute(0,3,1,2)/255.
 # Create an antialiased sampling filter with adjustable subpixel stroke.
 def avg(a): return F.avg_pool2d(a,2)
 if S==1: fields=avg(fields)
 row=(T.arange(128*S,dtype=T.float32)+.5)*(.5/S)-32.
 y,x=T.meshgrid(row,row,indexing='ij')
 base=T.stack((x,y),2)
 white=tensor([k<14 or k==30 for k in range(count)])[:,None,None,None]
 button=tensor([14<=k<22 for k in range(count)])[:,None,None,None]
 shadowColor=white*tensor([.001,.115,.29])[None,:,None,None]+(1-white)
 def gaussian(a,w):
  return F.avg_pool2d(a,2*w+1,stride=1,padding=w)
 # Small shear, bow and taper terms compensate for foreshortening of
 # each stamp. Their support ends outside the symbol to keep independent
 # stamps separate on the source sheet.
 halfsize=tensor([[max(9,w*.39),max(8,h*.4)] for _,_,_,w,h,_ in boxes])
 u,vv=(base[None]/halfsize[:,None,None,:]).clamp(-1.1,1.1).unbind(dim=-1)
 bend=T.stack([vv,u*u,u*vv,vv*vv,u*u*u,u*u*vv,u*vv*vv,vv*vv*vv],1).flatten(2)
 rise=T.stack([u,u*u,u*vv,vv*vv,u*u*u,u*u*vv,u*vv*vv,vv*vv*vv],1).flatten(2)
 def optics(v):
  # Output only the transformed vectors and two components of light.
  q=T.tanh(v)
  coords=(base[None]-.48*q[:,None,None,:2])/(1.+.048*q[:,None,None,2:4])
  dx=T.bmm(q[:,None,13:21],bend)
  dy=T.bmm(q[:,None,21:29],rise)
  coords=coords+.4*T.stack((dx,dy),-1).reshape_as(coords)
  src=F.grid_sample(fields,coords/32,align_corners=False,mode='bicubic').clamp(0,1)
  strength=lambda k:q[:,k:k+1,None,None]
  alpha=src[:,3:]
  weight=.51*strength(4)+.27*(u[:,None]*strength(29)+vv[:,None]*strength(30))
  src=src*(1.+weight*(1-alpha))
  blur=.24+.23*strength(5)
  src=avg(src+blur*(gaussian(src,1)-src))
  src=src+.051*(1+strength(5))*(gaussian(src,1)-src)
  opacity=1.-.054*(1.+strength(6))
  src=src*opacity
  alpha=src[:,3:]
  rgb=src[:,:3]+.036*q[:,7:10,None,None]*alpha
  shadowBlur=gaussian(gaussian(alpha,2*S),S)
  contact=gaussian(alpha,S)
  offset=white*(1.93+.98*strength(10))
  st=base[1::2,1::2]-0.25/S
  def shifted(x,k):
   return F.grid_sample(x,(st[None]-k*offset.permute(0,2,3,1)*tensor([0.,1.]))/32,align_corners=False)
  s=(.29+.255*strength(11))*white+(.35+.34*strength(11))*(1-white)+.22*button
  shadow=shifted(shadowBlur,1.)*s
  shadow+=shifted(contact,.44)*(.17+.15*strength(12))*white
  rgb+=shadowColor*shadow*(1.-alpha)
  return T.cat([rgb,alpha+shadow*(1.-alpha)],1)
 if fit:
  goal=tensor(targets).permute(0,3,1,2)
  backdrop=tensor(background).permute(0,3,1,2)
  mask=T.zeros((count,1,64,64))
  for k,(_,_,l,t) in enumerate(places):
   mask[k,:,t:64-t,l:64-l]=1.
  data=json.loads(config.read_text())
  v=tensor([data[name][:13]+[0]*18 for name in names]).requires_grad_()
  opt=T.optim.Adam([v],lr=.078)
  def loss():
   a=optics(v);err=255*(a[:,:3]+backdrop*(1.-a[:,3:])-goal)
   return ((mask*(err.square()+12.).sqrt()).sum((1,2,3))/(3*mask.sum((1,2,3)))+.006*(v**2).sum(1)).sum()
  for i in range(115):
   opt.zero_grad()
   er=loss()
   if i%25==0:print(i,er.item()/count,flush=True)
   if i in [35,70,100]:opt.param_groups[0]['lr']*=.4
   er.backward();opt.step()
  config.write_text(json.dumps({name:[round(float(k),6) for k in weights] for name,weights in zip(names,v.detach().numpy())},indent=2))
 data=json.loads(config.read_text())
 color=optics(tensor([data[name] for name in names])).permute(0,2,3,1).numpy()
 color[:,:,:,:3]/=np.maximum(color[:,:,:,3:],.0001)
 color=np.clip(np.round(color*255),0,255).astype('uint8')
 for k,(x,y,l,t) in enumerate(places):
  atlas[(y-32+t)*S:(y+32-t)*S,(x-32+l)*S:(x+32-l)*S]=color[k,t*S:(64-t)*S,l*S:(64-l)*S]
 Image.fromarray(atlas).save('public/assets/icons.png' if S==1 else 'public/assets/icons@2x.png')
if __name__=='__main__':run('--fit' in sys.argv)
