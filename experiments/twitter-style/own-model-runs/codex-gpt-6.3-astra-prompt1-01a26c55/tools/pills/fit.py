"""Fit the two blue glass controls, excluding their separate SVG pictograms."""
import numpy as np, torch as T, sys,json
from PIL import Image
from pathlib import Path
from scipy.optimize import minimize
T.set_num_threads(1)
T.set_default_dtype(T.float64)
name=sys.argv[1]
post=name=='post'
out=Path('artifacts/pills')
out.mkdir(exist_ok=True,parents=True)
def read(path):
    return T.Tensor(np.array(Image.open(path))[y0:y1,x0:x1,:3])
x0,x1=41,350
y0,y1=(727,819) if post else (112,181)
target=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
bg=read('artifacts/two/panels/browser.png')
yy,xx=T.meshgrid(T.arange(y0,y1)+.5,T.arange(x0,x1)+.5,indexing='ij')
x,y=xx,yy
P={}; start=[]; weights=[]; bounds=[]
def reg(k,z,steps,lo=None,hi=None):
    n=len(z); assert len(steps)==n
    P[k]=slice(len(start),len(start)+n)
    weights.extend(steps);start.extend(z)
    for v,s,low,high in zip(z,steps,lo or [-9999]*n,hi or [9999]*n):
        bounds.append((max(-4.,(low-v)/s),min(4.,(high-v)/s)))
def light(k,cx,cy,sx,sy,slope,r,g,b):
    reg(k,[cx,cy,sx,sy,slope,r,g,b],[sx*.25,sy*.32,sx*.33,sy*.31,.23*sy/sx,7+.27*abs(r),6+.29*abs(g),4+.33*abs(b)],
       [35,0,sx*.31,max(.43,sy*.31),-5,-90,-90,-55])
def arc(k,cx,d,sx,sy,slope,r,g,b):
    reg(k,[cx,d,sx,sy,slope,r,g,b],[sx*.25,.48,sx*.29,sy*.35,.21*sy/sx,7+.27*abs(r),6+.28*abs(g),4+.31*abs(b)],
       [40,.12,sx*.31,max(.32,sy*.31),-5,-90,-90,-55])
# The four outer limits describe the half-coverage boundary of the blue glass.
geom=[54.65,740.52,329.54,800.48] if post else [54.67,122.46,337.70,170.06]
reg('glass',geom,[.25,.18,.25,.20])
reg('rounding',[0.,0.,0.,0.,0.,0.],[.23,.22,.22,.22,.17,.17])
reg('face',[1.85,.65,.2,.28],[.32,.20,.28,.16],[.65,.28,-.95,.05])
reg('shadow',[5.7,5.,.24,.075,1.3,.71,4,34,56] if post else [2.5,2.2,.025,.11,1.38,.48,5,62,116],
      [1.,1.,.063,.06,.29,.21,7,16,26],[0.,.7,.0,.0,.5,.27,0.,0.,0.])
reg('shadeTilt',[.0,.0,.0],[.14,.09,.12])
# Base transmission gradient in a normalized coordinate system.
for k,home,send,scales in [
  ('body',[-12,87,225],[-14,135,224],[8,5,5]),
  ('xTint',[-12,-3,2],[-12,3,2],[10,6,3]),
  ('yTint',[-19,-26,-3],[-32,-67,-22],[12,12,6]),
  ('crossTint',[3,2,-1],[10,-6,-1],[10,8,4]),
  ('bowl',[52,86,28],[45,46,16],[19,17,9]),
  ('curvature',[-14,13,2],[-5,46,11],[17,14,7]),
  ('sideTint',[8,5,4],[8,2,-3],[9,6,4]),
]:
    reg(k,send if post else home,scales)
reg('transmission',[.028],[.014],[.002])
reg('saturation',[1.3],[.25],[.47])
if post:
 light('leftLight',98,748,53,16,.02,47,6,1)
 light('rightLight',287,740,33,17,0.,-17,6,3)
 light('sky',227,763,94,13,-.06,-15,-2,3)
 light('foot',223,807,123,8,-.02,-5,41,21)
 light('fill',170,770,32,36,-.09,-1,4,3)
 light('rightEnd',342,762,24,39,.1,5,23,11)
 light('leftEnd',52,790,21,14,.0,2,14,6)
 light('rightCaustic',320,750,16,10,.5,44,10,5)
else:
 light('leftLight',73,126,65,14,-.04,33,8,4)
 light('rightLight',258,125,29,15,-.14,-25,11,5)
 light('sky',158,124,91,18,0.,-12,1,1)
 light('foot',225,176,161,8,.0,4,15,8)
 light('fill',195,162,46,10,0.,0,7,2)
 light('rightEnd',342,149,29,25,.0,57,-5,3)
 light('leftEnd',47,155,14,22,0.,7,23,8)
 light('rightCaustic',313,175,34,14,-.25,20,5,2)
reg('reflection',[143.2,-8.,-6.,.95,12.,5.,0.],[2.,2.,2.,.41,4,3,2],[135.,-16.,-16.,.38,-2.,-2.,-6.])
# Narrow highlights and refractions running along the local bevel.
def line(k,cy,sy,r,g,b):
    reg(k,[cy,sy,r,g,b,0.,0.,0.],[.25,.17,8+.22*abs(r),5+.21*abs(g),3+.23*abs(b),13,6,4],[-.45,.31,-150,-150,-150,-140,-70,-45])
if post:
 line('topMain',1.,.56,104,55,14)
 line('topInner',2.4,.91,14,5,1)
 line('bottomMain',2.34,.69,47,42,18)
 line('bottomInner',.77,.57,6,-6,-7)
 line('lowerSpread',4.8,1.4,5,3,4)
else:
 line('topMain',.06,.48,209,118,33)
 line('topInner',2.21,.62,95,55,13)
 line('bottomMain',.34,.54,34,25,5)
 line('bottomInner',1.52,.58,-9,-12,-7)
 line('lowerSpread',2.68,.61,6,11,3)
reg('sideRim',[.35,.67,88.,57.,28.,-30.,-16.,-6.],[.19,.16,27.,17.,10.,21.,11.,8.],[-.5,.31,3.,-8.,-12.,-140.,-61.,-55.])
reg('rimAngle',[.0,.0,.0,.0,0.,0.,.0,.0],[.15,.15,.13,.13,.20,.2,.16,.17])
if post:
 arc('topArcL',68,3.39,6,.65,-.08,51,40,15)
 arc('topArcR',314,3.47,6.4,.6,.055,119,56,12)
 arc('bottomArcL',66,2.18,6.8,.85,.02,64,31,21)
 arc('bottomArcR',311,1.66,8,.61,-.05,73,34,16)
 arc('topFlareL',82,1.1,9,.74,.0,32,7,1)
 arc('topFlareR',299,1.65,11,1.48,.0,27,5,4)
 arc('bottomFlareL',94,2.2,15,.83,0.,29,6,2)
 arc('bottomFlareR',285,2.3,20,.83,.0,15,7,3)
else:
 arc('topArcL',68,3.0,6,.8,-.10,49,22,6)
 arc('topArcR',327,3.2,7,.77,.06,73,37,9)
 arc('bottomArcL',64,2.75,7,.7,.03,13,19,7)
 arc('bottomArcR',321,2.73,8,.8,-.03,17,15,7)
 arc('topFlareL',94,.25,34,.6,.0,14,4,1)
 arc('topFlareR',280,.34,24,.64,.0,-13,-7,1)
 arc('bottomFlareL',182,2.77,18,.97,0.,5,4,2)
 arc('bottomFlareR',291,2.7,12,1.12,.0,15,8,3)
reg('edgeGlow',[1.65,.97,0.,14.,6.,0.,0.,0.],[.46,.3,9.,8.,5.,6.,7.,5.],[.25,.42,-52.,-40.,-30.,-36.,-36.,-36.])
reg('refraction',[.03,.16,.04,.03,.0],[.07,.09,.08,.04,.04],[-.1,-.1,-.1,-.08,-.08])
reg('roundingLight',[.0,.0,.0,.0,.0,.0,.0,.0],[.15,.15,.12,.12,.19,.19,.15,.15])
reg('shadowColor',[2.3,1.6,1.,3.,21.,0.,0.,0.] if post else [1.4,.65,-1.,2.,0.,0.,0.,0.],
    [.55,.52,4.,4.,9.,6.,4.,8.],[.6,.38,-22,-30,-33,-30,-30,-45])
reg('shadowAmbient',[.12,.11,.12,.02],[.05,.035,.08,.06])
reg('perspective',[0.,0.,.0,.0,.0,.0],[.21,.21,.22,.19,.24,.24])
reg('highlightTilt',[0.,0.,.0,.0],[.1,.095,.20,.15])
reg('topFilm',[.42,.48,2.,1.,-20.,0.,1.,3.] if post else [.97,.5,-3.,0.,-2.,0.,1.,3.],
    [.21,.18,6.,5.,9.,6.,4.,7.],[-.24,.29,-35,-28,-55,-30,-20,-37])
reg('bottomFilm',[.0,.57,2.,1.,-3.,0.,1.,3.],
    [.21,.18,6.,5.,8.,6.,4.,7.],[-.24,.29,-35,-28,-55,-30,-20,-37])
reg('reflectGradient',[.0,.0,.0,.0,.0,.0],[9.,5.,3.,.27,1.8,1.7])
if post:
 arc('topRayL',77.,1.,5.,.54,0.,25.,11.,4.)
 arc('topRayR',311.,3.5,2.9,.56,.02,80.,24.,5.)
 arc('topRaySide',323.,3.4,2.4,.67,-.01,74.,27.,8.)
 arc('bottomRayL',71.,2.76,6.,.63,.07,17.,19.,9.)
 arc('bottomRayR',319.,1.8,7.,.8,-.03,21.,14.,7.)
 arc('bottomTint',174.,2.2,12.,.59,0.,30.,16.,3.)
 light('leftReflection',96,752,38,17,-.17,6,3,1)
 light('rightReflection',280,775,20,21,.15,-2,-3,-3)
else:
 arc('topRayL',71.,1.74,3.7,.79,0.,42.,23.,3.)
 arc('topRayR',319.,1.65,4.2,.75,.02,37.,17.,1.)
 arc('topRaySide',333.,.45,3.4,.74,.0,-15.,-9.,-7.)
 arc('bottomRayL',59.,1.17,3.5,.63,.07,25.,15.,6.)
 arc('bottomRayR',327.,2.,5.,.8,-.03,18.,7.,2.)
 arc('bottomTint',179.,2.8,24.,.59,0.,2.,3.,1.)
 arc('topBright',181.,.39,12.,.6,0.,23.,12.,4.)
 arc('topDim',165.,.34,5.,.6,0.,-29.,-9.,1.)
 arc('topCool',216.,5.1,53.,.47,.0,-5.,6.,4.)
 light('leftReflection',110,139,25,9,-.07,-6,3,0)
 light('rightReflection',242,135,28,8,-.12,-7,2,1)
start=T.Tensor(start); weights=T.Tensor(weights)
guess=T.zeros_like(start)
if len(sys.argv)>2:
    for k,z in json.loads(Path(sys.argv[2]).read_text()).items():
        if k in P:guess[P[k]]=(T.Tensor(z)-start[P[k]])/weights[P[k]]
def g(z): return T.exp(-.5*z.square())
def rgb(z):return z[...,None]
def ss(a,b,t):
    u=((t-a)/(b-a)).clamp(0,1)
    return u*u*(3.-2.*u)
cx,cy,h,r=(192.,770.3,107.,30.) if post else (196.,146.2,117.7,23.8)
md=r-(((x-cx).abs()-h).clamp(min=0.).square()+(y-cy)**2).sqrt()
icon=((x>137)&(x<176)&(y>752)&(y<787)) if post else ((x>70)&(x<106)&(y>129)&(y<165))
spot=((x>204)&(x<224)&(y<741)) if post else icon
w=(1.+1.75*(md<5.)+1.8*((x-cx).abs()>h))*T.where(md<(-1.9),.06 if post else .04,1.)*(~(icon|spot))
w=w[...,None]
def predict(a):
    def p(k): return a[P[k]]
    l,t,r,b=p('glass')
    radius=(b-t)*.5
    dx=x-(l+r)*.5;dy=y-(t+b)*.5
    h=(r-l)*.5-radius
    ex=(dx.abs()-h).clamp(min=0.)
    X=dx/140.;Y=dy/radius
    nx=(ex/radius).clamp(max=1.);ny=Y.clamp(-1.,1.)
    diag=4.*nx.square()*ny.square()
    L=dx<0;top=ss(0.,.78,-ny);bottom=ss(0.,.78,ny)
    A,B,C,D,E,F=p('rounding')
    d=radius-(ex.square()+dy.square()+1.e-9).sqrt()+T.where(L,A,B)*nx+T.where(L,C,D)*nx*ny+T.where(L,E,F)*diag
    l0,l1,l2,r0,r1,r2=p('perspective')
    d=d+diag*(T.where(L,l0,r0)*ny+T.where(L,l1,r1)*ny.square()+T.where(L,l2,r2)*ny**3)
    # Cast shadow outside the glass.
    sy,sd,alpha,edge,ed,es=p('shadow')[:6]
    ds=((ex.square()+(dy-sy).square()+1.e-9).sqrt()-radius).clamp(min=0.)
    k,m,n=p('shadeTilt')
    shadow=(alpha+k*X+m*ny+n*X.square())*g(ds/sd)+edge*g((d+ed)/es)
    outer=bg+rgb(shadow)*(p('shadow')[6:]-bg)
    z=p('shadowColor')
    sx,sy,sr,sl=p('shadowAmbient')
    outer=outer+rgb(top*g((d+z[0])/z[1]))*(z[2:5]+rgb(X)*z[5:]+rgb(X.square())*T.stack([sx,sy,sr])*64.)
    outer=outer+rgb(bottom*sl*g((d+3.)/4.))*(T.Tensor([25.,90.,67.])-bg)
    c=p('body')+rgb(X)*p('xTint')+rgb(Y)*p('yTint')+rgb(X*Y)*p('crossTint')+rgb(Y.square())*p('bowl')+rgb(Y**3)*p('curvature')+rgb(X.square())*p('sideTint')
    c=c+p('transmission')[0]*(bg-T.Tensor([81.,164.,102.] if post else [16.,133.,220.]))
    for k0 in ('leftLight','rightLight','sky','foot','fill','rightEnd','leftEnd','rightCaustic','leftReflection','rightReflection'):
        z=p(k0)
        c=c+rgb(g((x-z[0])/z[2])*g((y-z[1]-(x-z[0])*z[4])/z[3]))*z[5:]
    if not post:
        z=p('reflection')
        h0=p('reflectGradient')
        ycut=z[0]+z[1]*X+z[2]*X.square()+h0[4]*X**3+h0[5]*X**4
        blur=z[3]*(1.+h0[3]*X).clamp(min=.32)
        c=c+rgb(ss(-blur,blur,ycut-y))*(z[4:]+rgb(X)*h0[:3])
    c=T.maximum(c,p('saturation')[0]).clamp(max=255)
    sd,sw,off,aa=p('face')
    i,j,k,m,n=p('refraction')
    c=c+rgb((i*top+j*nx+k*bottom+m*X+n*ny)*g((d-sd)/sw))*(T.Tensor([6.,151.,247.])-c)
    outer=T.lerp(outer,c,rgb(ss(off-aa,off+aa,d)))
    c=outer
    aL,aR,wL,wR,tL,tR,bL,bR=p('rimAngle')
    shift=T.where(L,aL,aR)*diag
    width=1.+T.where(L,wL,wR)*diag
    gain=1.+diag*(T.where(L,tL,tR)*top+T.where(L,bL,bR)*bottom)
    s0,s1,w0,w1,g0,g1,g2,g3=p('roundingLight')
    shift=shift+T.where(L,s0,s1)*nx*ny
    width=width*(1.+T.where(L,w0,w1)*nx*ny)
    gain=gain+nx*(T.where(L,g0,g1)*ny+T.where(L,g2,g3)*ny.square())
    q=(d-shift)
    topTilt,botTilt,topCurve,botCurve=p('highlightTilt')
    for k0 in ('topMain','topInner','bottomMain','bottomInner','lowerSpread','sideRim','edgeGlow','topFilm','bottomFilm'):
        z=p(k0)
        side=top if k0.startswith('top') else bottom
        if k0 in ('sideRim','edgeGlow'):side=1.-top-bottom
        C=z[2:5]+rgb(X)*z[5:]
        adjust=topTilt*X+topCurve*X.square() if k0.startswith('top') else botTilt*X+botCurve*X.square()
        c=c+rgb(side*gain*g((q-z[0]-adjust)/(z[1]*width).clamp(min=.20)))*C
    for k0 in ('topArcL','topArcR','bottomArcL','bottomArcR','topFlareL','topFlareR','bottomFlareL','bottomFlareR','topRayL','topRayR','topRaySide','bottomRayL','bottomRayR','bottomTint','topBright','topDim','topCool'):
        if k0 not in P:continue
        z=p(k0)
        side=top if k0.startswith('top') else bottom
        c=c+rgb(side*g((x-z[0])/z[2])*g((d-z[1]-(x-z[0])*z[4])/z[3]))*z[5:]
    return c.clamp(0.,255.)
n=0
def savefit(a):
    pred=predict(a)
    stack=T.cat([target,pred,(pred-target).abs()*4],0)
    Image.fromarray(stack.round().clamp(0,255).numpy().astype('uint8')).save(out/(name+'.png'))
    (out/(name+'.json')).write_text(json.dumps({k:a[sl].numpy().tolist() for k,sl in P.items()},indent=2))
    for part,area in [('interior',md>4),('bevel',(md<=4)&(md>-.95)),('caps',(md>-.95)&((x-cx).abs()>h))]:
        error=(pred-target)[area&~icon].abs().numpy()
        print(name,part,'mae %.3f rmse %.3f p99 %.3f max %.2f'%(error.mean(),np.mean(error**2)**.5,np.percentile(error,99),error.max()),flush=True)
def loss(z):
    global n
    a=T.tensor(z,requires_grad=True)
    err=predict(start+weights*a)-target
    loss=T.sum(w*err.square())*.0001+.007*T.sum(a*a)
    if n%100==0:
        print(name,n,float(loss.detach()),flush=True)
        if n>0:savefit((start+weights*a).detach())
    n+=1
    loss.backward()
    return float(loss.detach()),a.grad.numpy()
result=minimize(loss,guess.numpy(),bounds=bounds,method='L-BFGS-B',jac=True,options={'ftol':3e-6,'maxcor':25})
savefit(start+weights*T.Tensor(result.x))
