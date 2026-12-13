"""Shape and optical fitting of the narrow curved bevels on the pane corners.
The optical model works in normal / tangent space. Two samples of the
previous browser pass, beyond the bevel on either side, illuminate the wall.
Only radii, profile positions, intensities, widths and tints are exported."""
from study import *
import torch as t
from scipy.optimize import minimize
from scipy.ndimage import map_coordinates
import sys
t.set_num_threads(1)
under=pic('arcs/panels')/255.
browser=pic(sys.argv[1])/255.
def sample(x,y):
 return np.stack([map_coordinates(a,(y-.5,x-.5),order=1,mode='nearest') for a in under.transpose(2,0,1)],-1)
def fmt(a):
 return ','.join('%.5f'%v for v in a)
def smooth(a,b,z):
 z=np.clip((z-a)/(b-a),0.,1.)
 return z*z*(3-2*z)
def fit(name,x,y,nx,ny,r,h,glint):
 yy,xx=np.mgrid[max(0,int(y-r-8)):min(1024,int(y+r+8)),max(0,int(x-r-8)):min(1535,int(x+r+8))]
 X=xx+.5;Y=yy+.5
 dx=r-(X-x)*nx;dy=r-(Y-y)*ny
 l=np.maximum(np.hypot(dx,dy),.00001)
 z=(dx-dy)/l
 d=r-l
 f=smooth(-.155,.179,np.minimum(dx,dy)/l)*smooth(-2.3,-.5,d)*smooth(h+2.7,h+.45,d)
 ok=f>.02
 z,d,f,dx,dy,X,Y,xx,yy=[a[ok] for a in (z,d,f,dx/l,dy/l,X,Y,xx,yy)]
 def light(step):
  return sample(X+(step-d)*dx*nx,Y+(step-d)*dy*ny)
 tensor=lambda q:t.tensor(q,dtype=t.float64)
 outside=tensor(.5*(light(-2.65)+light(-3.8)))
 inside=tensor(.5*(light(h+2.5)+light(h+3.8)))
 base=tensor(under[yy,xx])
 target=tensor(R[yy,xx]/255.)
 current=tensor(browser[yy,xx])
 fade=tensor(f[:,None])
 d=tensor(d[:,None]);z=tensor(z[:,None])
 Z=t.cat((t.ones_like(z),z,z*z),1)
 # Position, tangent, curvature, width, incident power and angular response.
 bands=np.array([[0.,0.,0.,.545,.72,.03,-.08],
 [h,0.,0.,.512,.66,-.04,-.05],[h*.37,0.,0.,.61,.144,.01,.025],
 [h*.65,0.,0.,.77,.108,.04,-.05],[h*.85,0.,0.,.56,-.12,0.,.03],
 [-1.11,0.,.0,.61,-.09,.04,.0]])
 bandShift=np.array([[.71,.53,.74,.22,.41,.41,.37],
 [1.01,.68,1.19,.22,.36,.44,.43],[.91,.85,.79,.36,.42,.35,.31],
 [.82,.63,.79,.32,.4,.32,.32],[.61,.61,.54,.24,.31,.22,.28],
 [.39,.37,.49,.29,.22,.21,.18]])
 misc=np.array([.54,.04,.05,.055,.034,.04,.0,.0,.0,h*.47,.79,glint,.22,.51])
 spread=np.array([.40,.24,.28,.095,.08,.08,.084,.081,.062,1.14,.57,.27,.115,.34])
 init=tensor(np.r_[bands.flatten(),misc]);stdev=tensor(np.r_[bandShift.flatten(),spread])
 def model(vector):
  p=vector[:42].reshape(6,7)
  k=vector[42:]
  e=(d-Z@p[:,:3].T)/p[:,3]
  energy=(Z@p[:,4:].T)*t.exp(-.5*e.square())
  glint=t.exp(-.5*(((d-k[9])/k[10]).square()+((z-k[11])/k[12]).square()))*k[13]
  amount=(Z@k[:3])[:,None].clamp(0,1)
  wall=outside*(1.-amount)+inside*amount+k[3:6]+z*k[6:9]
  def ramp(d):
   v=(.5+.65*d).clamp(0.,1.)
   return v*v*(3.-2.*v)
  mid=outside+ramp(d)*(wall-outside)
  mid=mid+ramp(d-h)*(inside-mid)
  for a in [energy[:,2:6].sum(1,keepdim=True),energy[:,0:1],energy[:,1:2],glint]:
   mid=mid+(a-a.relu()*mid + t.minimum(a,t.zeros_like(a))*(mid-1.))
  return mid
 def loss(v):
  q=t.tensor(v,requires_grad=True)
  new=model(init+q*stdev)
  u=255*(current+(new-base)*fade-target)
  error=t.sqrt(12.+u.square())+.003*u.square()
  obj=error.mean()+.029*q.square().sum()
  obj.backward()
  return obj.item(),q.grad.numpy()
 bounds=[(-1.8,1.8),(-1.4,1.4),(-1.6,1.6),(-.69,1.58),(-1.8,1.6),(-1.8,1.8),(-1.6,1.6)]*6+[(-1.1,1.1)]*9+[(-1.5,1.5),(-.71,1.8),(-1.32,1.32),(-1.,1.24),(-1.6,1.42)]
 results=[]
 for sign in [1.,-1.]:
  q=np.zeros(len(init));q[2*7+4]=.57*sign;q[3*7+4]=-.55*sign
  results.append(minimize(loss,q,jac=True,method='L-BFGS-B',bounds=bounds,options={'ftol':.0000012,'maxcor':24}))
 res=min(results,key=lambda r:r.fun)
 params=init+stdev*tensor(res.x)
 mae=lambda x:round(float(x.abs().mean())*255,2)
 print(name,mae(current-target),'to',mae(current+(model(params)-base)*fade-target),flush=True)
 K=params.numpy()[42:]
 s=f'''  // {name}
  if (max(abs(p.x-{x:.2f}),abs(p.y-{y:.2f}))<{r+7:.2f}) {{
    float radius={r:.2f},thickness={h:.2f};
    vec2 axis=vec2({nx}.,{ny}.);
    vec2 v=vec2(radius)-(p-vec2({x:.2f},{y:.2f}))*axis;
    float dist=max(.00001,length(v)),d=radius-dist;
    v/=dist;
    float fade=ramp(-.155,.179,min(v.x,v.y))*ramp(-2.3,-.5,d)*ramp(thickness+2.7,thickness+.45,d);
    if(fade>0.){{
      vec2 n=v*axis;
      vec3 sky=.5*(scene(p-(2.65+d)*n)+scene(p-(3.8+d)*n));
      vec3 body=.5*(scene(p+(thickness+2.5-d)*n)+scene(p+(thickness+3.8-d)*n));
      float z=v.x-v.y;
      vec3 basis=vec3(1.,z,z*z);
      vec3 wall=mix(sky,body,clamp(dot(basis,vec3({fmt(K[:3])})),0.,1.));
      wall+=vec3({fmt(K[3:6])})+z*vec3({fmt(K[6:9])});
      vec3 base=mix(sky,wall,ramp(-.76923,.76923,d));
      base=mix(base,body,ramp(-.76923,.76923,d-thickness));
'''
 for i,P in enumerate(params.numpy()[:42].reshape(6,7)):
  s+='      float ray%d=arcRay(basis,d,vec3(%s),%.5f,vec3(%s));\n'%(i,fmt(P[:3]),P[3],fmt(P[4:]))
 s+=f'''      float flash={K[13]:.5f}*gauss(d-({K[9]:.5f}),{K[10]:.5f})*gauss(z-({K[11]:.5f}),{K[12]:.5f});
      base=arcLight(base,ray2+ray3+ray4+ray5);
      base=arcLight(arcLight(arcLight(base,ray0),ray1),flash);
      return mix(c,base,fade);
    }}
  }}
'''
 return s
shader="""// Curved finishes on the thickest edges. The ambient term samples the
// already composited interior and exterior along the radial normal.
float arcRay(vec3 basis,float d,vec3 position,float width,vec3 intensity){
 return gauss(d-dot(position,basis),width)*dot(intensity,basis);
}
vec3 arcLight(vec3 c,float energy){
 return c+max(0.,energy)*(1.-c)+min(0.,energy)*c;
}
vec3 corners(vec2 p){
  vec3 c=scene(p);
"""
corners=[('Navigation northwest',27.89,27.13,1,1,37.35,6.19,-.56),
 ('Navigation northeast',361.76,27.13,-1,1,29.29,5.93,.42),
 ('Navigation southwest',27.89,832.36,1,-1,28.9,6.,-.4),
 ('Navigation southeast',361.76,832.36,-1,-1,28.36,5.82,-.16),
 ('Account southwest',31.29,988.54,1,-1,27.78,6.,-.55),
 ('Account southeast',361.66,988.54,-1,-1,28.19,6.,-.41),
 ('Account northwest',31.29,886.43,1,1,26.94,5.43,.37),
 ('Account northeast',361.66,886.43,-1,1,25.6,5.31,-.19),
 ('Main northwest',383.02,24.94,1,1,32.53,5.28,.43),
 ('Main southeast',1485.21,1001.62,-1,-1,32.2,5.04,.19),
 ('Sidebar northeast',1465.67,102.43,-1,1,22.12,8.43,-.57),
 ('Lower southeast',1465.42,977.58,-1,-1,19.35,4.23,-.24),
 ('Lower southwest',1109.47,977.58,1,-1,20.86,4.39,-.32)]
corners += [('Composer northwest',397.87,96.99,1,1,22.69,5.6,-.53),
 ('Composer northeast',1093.93,96.99,-1,1,22.09,5.75,-.45),
 ('Composer southwest',397.87,258.08,1,-1,19.78,4.2,.07),
 ('Composer southeast',1093.93,258.08,-1,-1,19.96,4.8,.38),
 ('Feed northwest',397.83,271.76,1,1,19.79,3.7,-.29),
 ('Feed northeast',1093.91,271.76,-1,1,19.85,3.8,-.33),
 ('Feed southwest',397.83,1001.49,1,-1,24.65,5.1,.23),
 ('Feed southeast',1093.91,1001.49,-1,-1,24.54,5.,-.44),
 ('Sidebar northwest',1109.55,102.43,1,1,22.1,8.44,-.32),
 ('Sidebar southwest',1109.55,833.14,1,-1,22.24,7.94,-.52),
 ('Sidebar southeast',1465.67,833.14,-1,-1,21.74,8.,-.54),
 ('Lower northwest',1109.47,847.43,1,1,21.83,4.2,-.36),
 ('Lower northeast',1465.42,847.43,-1,1,19.38,4.2,-.48)]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=4) as pool:
 for code in pool.map(lambda a:fit(*a),corners):shader+=code
Path('public/corners.glsl').write_text(shader+'  return c;\n}\n')
