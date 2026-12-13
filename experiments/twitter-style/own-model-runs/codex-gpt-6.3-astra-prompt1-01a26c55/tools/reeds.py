"""Calibrate individual blades visible through pale diffusing glass."""
from study import *
from scipy.optimize import minimize
import torch as T
import re,sys
T.set_num_threads(2)
V=pic(sys.argv[1])
p=Path('public/landscape.glsl')
s=p.read_text()
a,b=s.index(' // A few forward'),s.index(' vec2 local=')
def parse(g):
 return [float(q) for q in (','.join(g)).split(',')]
items=[parse(g)+[1.] for g in re.findall('gleam.*?frond\\(p,vec2\\((.*?)\\),vec2\\((.*?)\\),(.*?)\\);',s[a:b])]
# Forward and backward leaning stems; a few cross over the rising glimmers.
additional=[
 [469,978,499,897,-3,5.3,.62],[518,965,476,909,19,3.8,.64],
 [478,997,539,873,-40,5.2,.6],[512,987,501,912,4,3.2,.71],
 [534,971,560,867,-21,4.2,.71],[582,941,557,883,13,3.4,.56],
 [566,982,617,903,2,4.2,.76],[659,996,620,897,21,3.6,.76],
 [618,991,597,934,29,3.6,.79],[603,985,644,944,-15,5.1,.52],
 [685,990,663,914,1,4.1,.62],[734,999,705,928,10,5.1,.67],
 [789,994,801,927,3,4.1,.56],[824,981,847,908,0,5.2,.61],
 [841,971,806,910,16,4.2,.83],[889,964,925,895,-7,4.2,.63],
 [917,976,871,913,-8,7.3,.74],[941,950,956,875,2,3.6,.68],
 [1005,976,957,895,16,4.8,.84],[966,977,996,921,8,4.2,.71],
 [1032,993,1051,906,25,4.7,.68],[1052,992,1090,935,-15,4.2,.76]]
def ramp(a,b,t):
 u=T.clip((t-a)/(b-a),0.,1.)
 return u*u*(3.-2.*u)
def tune(lo,hi):
 before=T.tensor([l for l in items if lo<l[0]<=hi],dtype=T.float32)
 more=T.tensor([l for l in additional if lo<l[0]<=hi],dtype=T.float32)
 base=T.cat((before,more))
 yy,xx=np.mgrid[845:996:2,lo:hi:2]
 x=T.tensor(xx.ravel()+.5,dtype=T.float32)[:,None]
 y=T.tensor(yy.ravel()+.5,dtype=T.float32)[:,None]
 t=ramp(814.,985.,y)
 def grass(q):
  xf,yf,xt,yt,bow,w,power=q.T
  v=(y-yf)/(yt-yf)
  u=T.clamp(v,0.,1.)
  spine=xf+(xt-xf)*u+bow*u*(1.-u)
  r=T.maximum(T.tensor(2.06),w*(1.-u*.59))
  blade=T.exp(-.5*((x-spine)/r).square())*ramp(-.12,.1,v)*ramp(1.1,.84,v)
  return T.clamp((blade@power)[:,None],0.,1.46)*(.43+.57*t)*T.tensor([10.46,4.84,-3.315])
 delta=T.tensor((V-R)[yy,xx].reshape(-1,3),dtype=T.float32)-grass(before)
 std=T.tensor([8.,9.,14.,11.,21.,2.4,.68])
 def loss(v):
  q=T.tensor(v.reshape(base.shape),dtype=T.float32,requires_grad=True)
  e=delta+grass(base+q*std)
  obj=T.sqrt(e.square()+5.).mean()+.00118*q.square().sum()
  obj.backward()
  return obj.item(),q.grad.numpy().ravel().astype(float)
 res=minimize(loss,np.zeros(base.numel()),bounds=[(-1.24,1.24)]*5+[(-.59,1.58),(-.72,1.)] if len(base)==1 else ([(-1.24,1.24)]*5+[(-.59,1.58),(-.72,1.)])*len(base),method='L-BFGS-B',jac=True,options={'ftol':4e-6,'maxcor':21})
 print(lo,res.nit,res.fun,flush=True)
 params=(base+T.tensor(res.x.reshape(base.shape))*std).numpy()
 lines=[]
 for l in params:
  if l[-1]>.12:lines.append('   gleam+=%.3f*frond(p,vec2(%.2f,%.2f),vec2(%.2f,%.2f),%.2f,%.2f);'%(l[-1],*l[:-1]))
 return '\n'.join(lines)+'\n'
new=' // Individual defocused stems near the foot of the frost.\n if(p.x<757.){\n'+tune(398,757)+'   '+s[s.index('depth+=frond'):s.index(' }else{',a)]+' }else{\n'+tune(757,1096)+' }\n'
s=s[:a]+new+s[b:]
p.write_text(s.replace('min(1.12,gleam)','min(1.46,gleam)'))
