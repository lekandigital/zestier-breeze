"""Second optical calibration, on a real browser frame.
Vary only the preexisting reflection widths, centers, gradients and colors.
Use the original physical constraints and a robust color loss, with
an explicit penalty on changing geometry. Never export a sampled image."""
from study import *
import sys, re, torch, math
import scipy.optimize as opt
torch.set_num_threads(2)
V=pic(sys.argv[1])
source=Path('tools/diffuse-initial.glsl').read_text()
def floats(s): return [float(f) for f in s.split(',')]
def vector(q): return 'vec%d('%len(q)+','.join('%.5f'%n for n in q)+')'
def select(name,x,y):
 def exclude(boxes):
  m=np.ones(x.shape,dtype=bool)
  for x1,y1,x2,y2 in boxes: m&=~((x>=x1)&(x<=x2)&(y>=y1)&(y<=y2))
  return m
 if name=='prism':
  return exclude([(395,94,1096,260),(396,269,1096,1002),(1107,100,1468,835),(1107,846,1468,981),(1044,39,1397,93),(1403,34,1467,98),(1438,20,1501,57),(913,11,957,64),(390,30,406,50)])
 if name=='navLight':
  return exclude([(58,52,118,109),(46,112,346,184),(68,182,107,728),(289,237,332,277),(46,731,340,809),(252,619,302,663),(306,585,344,621),(289,656,335,725),(34,30,80,57),(327,20,370,71)])
 if name=='accountLight': return exclude([(43,897,125,980),(296,926,339,948),(267,964,320,990),(322,880,360,924)])
 if name=='composerLight':return exclude([(484,189,791,239),(821,179,1083,252)])
 if name=='feedLight':return exclude([(415,286,490,673),(484,361,1080,393),(484,530,1080,566),(484,743,1080,784),(1041,290,1077,855),(403,402,1097,412),(402,575,1097,580),(400,788,1097,794)])
 if name=='sideLight':return exclude([(1122,169,1454,324),(1400,317,1443,731),(1391,761,1449,819)])
 if name=='tileLight':return exclude([(1138,186,1249,303),(1378,161,1445,237)])
 return np.ones(x.shape,dtype=bool)
def tune(func):
 name=func.split('(')[0]
 if name in ('homeLight','tweetLight'):return ''
 matches=re.findall(r'c\+=vec3\((.*?)\)\*reflection\(p,vec2\((.*?)\),vec2\((.*?)\),(.*?)\);',func)
 orig=np.array([floats(rgb)+floats(center)+floats(axes)+[float(tilt)] for rgb,center,axes,tilt in matches])
 rect=re.search(r'q=\(p-vec2\((.*?)\)\)/vec2\((.*?)\);',func)
 center=np.array(floats(rect[1]));radius=np.array(floats(rect[2]))
 a,b=(center-radius).astype(int);c,d=(center+radius).astype(int)
 j,i=np.mgrid[b+1:d-1,a+1:c-1]
 idx=select(name,i,j)
 i,j=i[idx],j[idx]
 rng=np.random.RandomState(152)
 if len(i)>13000:
  ids=rng.choice(len(i),13000,False)
  i,j=i[ids],j[ids]
 tensor=lambda n:torch.as_tensor(n,dtype=torch.float64)
 p=tensor(np.stack([i+.5,j+.5],-1))
 diff=tensor((V-R)[j,i])
 q=tensor(orig)
 amp=np.clip(np.max(np.abs(orig[:,:3]),1),8,148)[:,None]
 coeff=np.concatenate([np.tile(np.minimum(amp*.38,24),(1,3)),orig[:,5:7]*np.clip(5/amp,.018,.25),
                       orig[:,5:7]*np.clip(4.5/amp,.03,.20),np.clip(orig[:,6:7]/orig[:,5:6]*.091,.001,.14)],1)
 def light(params):
  x=(p[:,0:1]-params[:,3])
  y=p[:,1:2]-params[:,4]-x*params[:,7]
  return torch.exp(-.5*((x/params[:,5])**2+(y/params[:,6])**2)) @params[:,:3]
 first=light(q)
 def loss(v):
  t=torch.tensor(v,requires_grad=True)
  ctl=t.view(-1,8)
  sample=q+tensor(coeff)*ctl
  e=diff+(light(sample)-first)
  value=(torch.sqrt(e.square()+2.)).mean()+.00079*t.square().sum()
  value.backward()
  return value.item(),t.grad.detach().numpy()
 bounds=[(-1.55,1.55)]*3+[(-1.2,1.2)]*2+[(-1.52,1.6)]*2+[(-1.6,1.6)]
 res=opt.minimize(loss,np.zeros_like(orig).ravel(),method='L-BFGS-B',bounds=bounds*len(q),jac=True,options={'ftol':.00000045,'maxcor':23})
 params=orig+coeff*res.x.reshape(-1,8)
 print(name,'initial optical loss',round(np.sqrt(diff.numpy()**2+2).mean(),4),'fit',round(res.fun,4),'updates',res.nit,flush=True)
 for match,new in zip(matches,params):
  old='c+=vec3(%s)*reflection(p,vec2(%s),vec2(%s),%s);'%match
  text='c+='+vector(new[:3])+'*reflection(p,'+vector(new[3:5])+','+vector(new[5:7])+',%.5f);'%new[7]
  func=func.replace(old,text)
 return 'vec3 '+func
parts=source.split('\nvec3 ')
output=parts[0]+'\n'.join(['']+[tune(t) for t in parts[1:]])
Path('public/lighting.glsl').write_text(output)
