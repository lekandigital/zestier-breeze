"""Fit the changing incidence of light on the vertical faces of the glass.
Each rail has a local normal coordinate. Each highlight has a position on
the bevel, an optical width, a length, an inclination and light intensity.
The output only contains material parameters for analytic light functions.
"""
from study import pic, R
import torch as t
import numpy as np
from scipy.optimize import minimize
from pathlib import Path
from sys import argv
t.set_num_threads(2)
V=pic(argv[1])
def fit(name,x0,normal,margin,begin,end,width,lights,across=False):
 x1,x2=sorted((x0-normal*width,x0+normal*margin))
 yy,xx=np.mgrid[begin:end:2,int(x1):int(np.ceil(x2))]
 y=t.tensor(yy.reshape(-1,1)+.5)
 d=t.tensor((xx.reshape(-1,1)+.5-x0)*normal)
 pos=(xx,yy) if across else (yy,xx)
 actual=t.tensor(V[pos].reshape(-1,3)/255.)
 target=t.tensor(R[pos].reshape(-1,3)/255.)
 grass=across and x0>700
 base=np.array([[mid,spot,radius,length,0.,0.,0.] for mid,spot,radius,length in lights])
 # Sky scatter, and a slightly warmer ambient term for the thicker edges.
 def shade(coeff):
  cy,pos,w,h,tilt,I,tint=coeff.T
  along=(y-cy)/h
  across=(d-pos-tilt*along)/w
  envelope=t.exp(-.5*(along**2+across**2))
  light=(envelope @ I).reshape(-1,1)
  warmth=(envelope @ tint).reshape(-1,1)
  if grass:return actual+light*t.tensor([1.,.69,.80])+warmth*t.tensor([.5,.35,-.81])
  return actual+light*t.tensor([1.,.55,.22])+warmth*t.tensor([.11,.74,1.])
 da=t.tensor(np.column_stack([base[:,3]*.64,base[:,2]*.67,base[:,2]*.63,base[:,3]*.70,np.minimum(base[:,2]*.5,.41),np.full(len(lights),.205),np.full(len(lights),.071)]))
 def fun(v):
  q=t.tensor(v.reshape(base.shape),requires_grad=True)
  m=t.tensor(base)+da*q
  e=(shade(m)-target)*255
  loss=t.mean(t.sqrt(e.square()+4.))+.006*t.sum(q.square())
  loss.backward()
  return loss.item(), q.grad.numpy().ravel()
 sol=minimize(fun,np.zeros(base.size),bounds=[(-1.2,1.2),(-1,1),(-.58,1.45),(-.65,1.2),(-1,1),(-2.25,2.25),(-1.,1.)]*len(base),method='L-BFGS-B',jac=True,options={'ftol':2e-6,'maxcor':20})
 opt=t.tensor(base)+t.tensor(sol.x.reshape(base.shape))*da
 print(name,'model MAE',round((actual-target).abs().mean().item()*255,3),'to',round((shade(opt)-target).abs().mean().item()*255,3),'iterations',sol.nit,flush=True)
 desc=f'''  // {name}
  if (p.y>{begin-12}. && p.y<{end+12}. && p.x>{round(x1-2)}. && p.x<{round(x2+2)}.) {{
    float s=(p.x-{x0})*{normal}.;
    vec2 energy=vec2(0.);
'''
 for cy,pos,w,h,tilt,I,tint in opt.numpy():
  if max(abs(I),abs(tint))>.01:
   desc+=f'    energy+=shaft(p.y,s,{cy:.2f},{pos:.3f},{w:.3f},{h:.2f},{tilt:.3f})*vec2({I:.5f},{tint:.5f});\n'
 desc+=f'''    float fade=ramp({begin-12}.,{begin+5}.,p.y)*ramp({end+12}.,{end-4}.,p.y)
              *ramp({margin+1.6:.2f},{margin:.2f},s)*ramp({-width-1.6:.2f},{-width:.2f},s);
    c+=fade*(energy.x*vec3(1.,.55,.22)+energy.y*vec3(.11,.74,1.));
  }}
'''
 if across:desc=desc.replace('p.y','p.z').replace('p.x','p.y').replace('p.z','p.x')
 if grass:desc=desc.replace('vec3(1.,.55,.22)','vec3(1.,.69,.80)').replace('vec3(.11,.74,1.)','vec3(.5,.35,-.81)')
 return desc
def write():
 source="""// Directional lighting on the polished vertical surfaces.
float shaft(float y,float d,float origin,float position,float radius,float span,float slope) {
  float u=(y-origin)/span;
  return exp(-.5*(u*u+sq((d-position-u*slope)/radius)));
}
vec3 railLight(vec2 p,vec3 c){
"""
 source+=fit('Navigation, west',27.89,-1,5,61,799,10,[(130,-6,.7,127),(312,-5.8,.76,83),(144,-4.,1.3,164),(460,-5.65,.86,168),(625,-3.7,1.88,93),(760,-6.1,.75,42),(190,0,.52,132),(173,-1.13,.54,100),(374,2.,1.35,145),(624,2.,1.22,82),(379,-2.2,2.,132)])
 source+=fit('Navigation, east',361.76,1,4,57,801,11,[(98,-3.4,1.4,42),(123,-1.,.7,74),(168,.4,.74,110),(428,1.52,.5,253),(444,-.6,1.,93),(686,.29,1.,81),(244,-6.,1.2,147),(338,-3.,1.5,78),(543,-5.7,.67,140),(555,-2.1,1.5,125),(499,-8.,1.5,126)])
 source+=fit('Frame, west',383.02,-1,4,57,966,9,[(210,-1.35,.60,175),(331,-4.,1.36,163),(123,-5.36,.74,105),(884,-1.59,2.3,88),(253,.5,1.3,53)])
 source+=fit('Frame, east',1485.21,1,4,66,967,9,[(144,-.51,.74,145),(180,1.,.91,57),(109,-3.5,.87,59),(309,1.65,.78,89),(373,-2.1,.96,64),(490,-.85,.77,70),(628,.62,.67,127),(596,-3.,1.06,98),(815,.4,.89,98),(669,1.95,.8,58),(910,1.3,.61,73)])
 source+=fit('Timeline, east',1093.91,1,3,293,974,7,[(346,-1.,.97,77),(542,-1.2,1.23,108),(667,1.21,.56,168),(551,-3.06,.65,86)])
 source+=fit('Sidebar, east',1465.67,1,5,128,809,12,[(160,-.23,.66,52),(192,.91,.61,78),(259,-3.92,2.32,48),(426,-4.42,1.81,89),(465,2.1,1.16,176),(549,-1.04,1.02,88),(463,-7.4,1.24,83),(242,-9.2,2.,61)])
 Path('public/rails.glsl').write_text(source+'  return c;\n}\n')
if __name__=='__main__':write()
