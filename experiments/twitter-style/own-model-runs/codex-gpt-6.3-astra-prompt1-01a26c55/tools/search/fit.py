"""Offline fit of a softbox-lit glass capsule. Only material and geometry
parameters are exported. No images are read by the resulting shader.
Run from project root with 'python3 -B tools/search/fit.py backdrop.png'.
"""
import numpy as np, torch as T, sys
from PIL import Image
from pathlib import Path
from scipy.optimize import minimize
T.set_num_threads(1)
T.set_default_dtype(T.float64)
out=Path('artifacts/search')
if len(sys.argv)>2: out=out/sys.argv[2]
out.mkdir(parents=True,exist_ok=True)
ref=Path.home()/'aero-twitter-glass-lab/public/reference.png'
x0,x1,y0,y1=1039,1402,34,96
yy,xx=T.meshgrid(T.arange(y0,y1)+.5,T.arange(x0,x1)+.5,indexing='ij')
x,y=xx,yy
def read(path):
    return T.Tensor(np.array(Image.open(path))[y0:y1,x0:x1,:3])
target=read(ref)
bg=read(sys.argv[1])
# Keep every fit parameter interpretable and penalize implausible deviations.
P={}; start=[]; weights=[]; bounds=[]
def register(name,values,scales,mins=None,maxes=None):
    n=len(values); assert len(scales)==n
    P[name]=slice(len(start),len(start)+n)
    weights.extend(scales);start.extend(values)
    for v,s,low,high in zip(values,scales,mins or [-1e3]*n,maxes or [2e3]*n):
        bounds.append((max(-4.,(low-v)/s),min(4.,(high-v)/s)))
def lobe(name,cx,cy,sx,sy,shear,r,g,b):
    register(name,[cx,cy,sx,sy,shear,r,g,b],
      [max(sx*.22,2),max(sy*.4,.4),sx*.26,sy*.26,.0015+sy*.22/sx,
      3+abs(r)*.32,2+abs(g)*.35,1+abs(b)*.42],
      [800,0,.38*sx,.4*sy,-1,-12,-9,-7])
register('geometry',[1220.42,63.03,153.2,20.50,20.50],
    [.19,.075,.22,.10,.10])
register('interior',[6.,102.,195.,.04],[8,6,6,.024],[-8,87,180,.008],[28,118,220,.18])
# Broad transmitted light and studio reflections.
lobe('leftSky',1053,40,66,23,-.06,101,59,26)
lobe('leftGlow',1051,67,28,31,.03,25,19,12)
lobe('topWash',1175,38,178,9,.006,30,19,13)
lobe('rightSky',1365,49,21,12,.058,22,16,9)
lobe('lowerLight',1260,91,205,8,-.012,113,93,56)
lobe('lowerWave',1391,81,56,15,-.25,67,52,29)
lobe('lowerLeft',1055,90,22,13,-.13,35,43,25)
lobe('lowerHaze',1170,88,116,15,.03,17,18,12)
# Inner reflected arcs and axial strips. 'cy' here is the rim inset.
def arc(name,cx,cy,sx,sy,fall,red,green,blue):
    register(name,[cx,cy,sx,sy,fall,red,green,blue],
     [sx*.3,.5,sx*.32,sy*.28,.15,3+abs(red)*.32,2+abs(green)*.32,1+abs(blue)*.32],
     [1030,.9,sx*.33,max(.34,sy*.4),.4,-9,-9,-7])
arc('upperLeft',1061,2.75,5.3,.84,1.,87,53,17)
arc('upperRight',1377,2.31,6.1,.81,1.,154,82,37)
arc('rightBevel',1393,3.17,5.,.77,1.,31,16,9)
arc('lowerRight',1383,2.27,5.4,.66,1.,113,62,31)
arc('lowerLeftArc',1059,2.53,4.4,.74,1.,90,44,14)
arc('topStrip',1093,2.9,60,.64,1.,34,21,19)
arc('rightStrip',1363,1.82,24,.81,1.,100,62,28)
arc('upperMid',1267,1.4,20,.63,1.,33,19,8)
arc('lowerLeftLine',1087,2.2,61,.84,1.,8,19,16)
arc('lowerStrip',1204,2.1,55,.73,1.,12,12,12)
# Distinct reflectivity and width at top, bottom and endcaps.
register('rim',[.53,.51,.56,.55,.24,.40,.47,.6],
    [.09,.09,.10,.10,.15,.16,.14,.14],[.33,.33,.33,.33,.04,.12,.14,.26])
def shine(name,cx,sx,brightness):
    register(name,[cx,sx,brightness],[sx*.28,sx*.32,.12],[1030,sx*.33,-.40])
shine('topMain',1120,81,.83)
shine('topSpot',1332,13,.27)
shine('capLeft',1055,8,.24)
shine('capRight',1385,9,.24)
shine('bottomLeft',1065,20,.12)
shine('bottomMain',1313,59,.39)
shine('bottomSpot',1387,7,.13)
register('rimTone',[1.,1.02,1.02],[.07,.07,.09])
register('shadow',[.11,.75,1.65,.35,.15,.30,.08],[.1,.25,.35,.10,.10,.15,.08],[.01,.3,.75,.06,.02,.02,.01])
register('edge',[0.,.6,.12,1.06,.46],[.3,.15,.1,.25,.15],[-.6,.22,.01,.48,.28])
register('loupe',[1080.1,61.15,7.24,1.76,.37,1089.59,70.72,2.25,.46],
    [.19,.19,.19,.22,.09,.21,.21,.2,.09],
    [1079,60.4,6.75,1.32,.23,1089,70,1.62,.24])
register('loupeShadow',[.35,1.88,1.09,.79,8,48,143],[.4,.5,.25,.18,9,21,28],
    [-1,.3,.35,.2,0,0,78])
register('loupeGlass',[1.,0.,.35,.2,1.1,.57,.05,.3,-.03],
    [.018,.018,.26,.1,.26,.05,.06,.3,.06],[.96,-.05,-.45,0.,.64,.50,-.15,-.35,-.24])
register('film',[1.64,.47,1200,96,-19.,-4.,7.],
    [.22,.15,32.,39.,12.,6.,6.],[.98,.28,1080,42,-70,-25,-12])
register('cap',[0.,0.,0.,0.,0.,0.],[.1,.10,.10,.10,.10,.10])
register('ambient',[.24,.040,1.34,.48,1.74,.61,0.05,.08],
    [.05,.04,.2,.19,.3,.22,.034,.04],[0.,0.,.68,.32,.95,.28,-.05,-.03])
shine('topReflection',1208,8.,.09)
shine('topShade',1298,19.,-.14)
shine('bottomReflection',1154,10.,.09)
shine('bottomShade',1196,29.,-.09)
lobe('topDiffuse',1147,47,19,7,-.10,8,5,3)
lobe('lowerDiffuse',1339,74,29,10,-.17,9,6,3)
lobe('lowerSky',1220,74,54,5,.03,6,4,2)
arc('lowerCaustic',1259,3.6,19.,.92,1.,10.,7.,4.)
arc('upperCaustic',1107,3.5,28.,.55,1.,15.,8.,2.)
register('arcTilt',[-.11,.1,-.03,.03,.01,.0],[.06,.05,.05,.05,.01,.01])
register('loupeWarp',[0.,0.,0.],[.015,.012,.05])
register('rimCurvature',[.04,-.14,-.08,-.08,0.,-.05],[.09,.08,.1,.08,.06,.07])
register('rimTransition',[.08,-.12,.08,0.,0.,0.],[.08,.08,.08,.08,.15,.12])
register('contrast',[.08,.87,.08,.9],[.07,.24,.06,.23],[.0,.5,0.,.55])
shine('topGlare',1177,8.,.067)
shine('topCapShade',1354,16.,-.04)
shine('bottomCapShade',1358,13.,-.08)
arc('lowerArc',1157,4.8,73.,1.1,1.,-4.,-4.,-1.)
arc('topArc',1334,2.,20.,.49,1.,17.,8.,4.)
register('dispersion',[.03,-.02,-.06,.02,.02,-.07,.03,.03,.03],[.04,.05,.12]*3)
register('aperture',[.02,-.03,.02,.02,-.02,-.02],[.055]*6)
register('bevelContrast',[.03,.03,.008,.45,1.62],[.045,.045,.023,.12,.31],[-.03,-.03,-.04,.31,.98])
register('loupeShade',[.3,1.1,.25,.3,1.3],[.34,.33,.19,.19,.41],[-.45,.56,.1,.04,.7])
lobe('skyReflex',1351,56,16,6,-.07,8,6,3)
arc('lowerDiffuseArc',1167,4.2,62.,.95,1.,6.,5.,2.)
register('edgeNormals',[.02,.0,.08,-.08,.21,.05,.02,.02],[.15,.10,.14,.11,.20,.11,.07,.09])
register('edgeVignette',[.0,.0,.0,.0,.03,.0],[.09,.09,.10,.10,.12,.09])
register('capShine',[.05,.05,.03,.37],[.08,.13,.09,.14])
register('bentReflections',[.02,.03,.04,.02],[.16,.14,.17,.17])
register('tubeLight',[.0,.0,.0,.0,.0,.0,.0,.0],[.12,.10,.09,.04,.05,.02,.12,.08])
register('strokeLight',[.0,.0,.0,.0],[.13,.13,.19,.19])
register('contact',[1253.,76.,3.1,3.,14.,10.,4.],[21.,21.,.8,.8,5.,4.,2.],
         [1180.,35.,1.5,.25,0.,0.,-1.],[1320.,133.,5.0,5.,25.,16.,10.])
register('rimCast',[.0,9.,2.,-5.,.0,1.,-3.],[.23,6.,4.,3.,4.,4.,3.])
register('upperBloom',[1090.,29.,3.7,2.2,8.,5.,1.],[10.,8.,.75,.6,4.,3.,1.],
         [1060.,10.,1.3,.6,0.,0.,0.],[1140.,55.,5.1,3.8,16.,12.,4.])
start=T.Tensor(start); weights=T.Tensor(weights)
import json
guess=T.zeros_like(start)
for key,v in json.loads(Path('tools/search/seed.json').read_text()).items():
    if key in P: guess[P[key]]=(T.Tensor(v)-start[P[key]])/weights[P[key]]

bw=((x>1066)&(x<1096)&(y>48)&(y<77))
mask=((x-1220.42).abs()-153.2).clamp(min=0).square()+(y-63.03)**2
w=(1.+2.5*(x>1368)+2.5*(x<1074)+3*bw)*T.where(mask>22**2,.16,1.)
# Increase weight around the eight colors specified for calibration.
for i,j in [(1110,42),(1110,62),(1215,42),(1215,62),(1215,80),(1215,83),(1340,62),(1340,83)]:
    w+=8.*T.exp(-.5*((x-i-.5)/2.7)**2-.5*((y-j-.5)/1.08)**2)
w=w[...,None]
def g(z): return T.exp(-.5*z.square())
def rgb(z):return z[...,None]
def ss(a,b,t):
    u=((t-a)/(b-a)).clamp(0,1)
    return u*u*(3.-2.*u)
def predict(a):
    def p(key): return a[P[key]]
    cx,cy,h,rt,rb=p('geometry')
    dx=x-cx;dy=y-cy
    ex=(dx.abs()-h).clamp(min=0)
    l,r,lt,rt0,lb,rb0=p('cap')
    side=sideCap=(dx<0)
    bend=T.where(side,l,r)+ss(0.,15.,-dy)*T.where(side,lt,rt0)+ss(0.,15.,dy)*T.where(side,lb,rb0)
    d=T.lerp(rt,rb,ss(-6.,6.,dy))-(ex.square()+dy.square()+1.e-10).sqrt()+bend*ss(0.,16.,ex)

    mat=p('interior')
    c=mat[:3]+mat[-1]*(bg-T.Tensor([23.,112.,201.]))
    waveBend,stripBend,topBend,capBend=p('bentReflections')
    for k in ('leftSky','leftGlow','topWash','rightSky','lowerLight','lowerWave','lowerLeft','lowerHaze','topDiffuse','lowerDiffuse','lowerSky','skyReflex'):
        v=p(k)
        ax,ay,sx,sy,slope=v[:5]
        t=(x-ax)/sx
        bend=waveBend*t.square() if k=='lowerWave' else 0.
        c=c+rgb(g(t)*g((y-ay-(x-ax)*slope)/sy-bend))*v[5:]
    top=ss(1.,8.,-dy)
    bottom=ss(1.,8.,dy)
    tilts=dict(zip(('upperLeft','upperRight','lowerLeftArc','lowerRight','rightStrip','upperCaustic'),p('arcTilt')))
    for k in ('upperLeft','upperRight','rightBevel','lowerRight','lowerLeftArc','topStrip','rightStrip','upperMid','lowerLeftLine','lowerStrip','lowerCaustic','upperCaustic','lowerArc','topArc','lowerDiffuseArc'):
        v=p(k)
        ax,ay,sx,sy,fade=v[:5]
        factor={'rightBevel':1-ss(5.,15.,dy.abs()*fade)}
        side=factor.get(k,bottom if k.startswith('lower') else top)
        t=(x-ax)/sx
        arcBend={'lowerStrip':stripBend,'rightStrip':topBend,'upperRight':capBend}.get(k,0.)
        c=c+rgb(g(t)*g((d-ay-tilts.get(k,0.)*(x-ax))/sy-arcBend*t.square())*side)*v[5:]
    film=p('film')
    c=c+rgb(g((d-film[0])/film[1])*g((x-film[2])/film[3])*top)*film[4:]
    # Fresnel response differs along and across the pale upper strip.
    l,r,q,ink,center=p('bevelContrast')
    tone=T.lerp(l,r,ss(1088.,1345.,x))
    c=c+rgb(g((d-center)/ink)*(q*bottom-tone*top))*(T.Tensor([233.,209.,236.])-c)
    # Surface transition, contact, and dark stroke immediately underneath rim.
    offset,aa,shade,inset,innerWidth=p('edge')
    shadow,sigma,falloff,darkL,darkM,darkR,darkB=p('shadow')
    outer=bg*rgb(1.-shadow*g((d+.9)/falloff)*(1-.55*top))
    edge=(darkM+(darkL-darkM)*ss(0.,12.,-dx-h+1)+(darkR-darkM)*ss(0.,12.,dx-h+1)+darkB*bottom)
    outer=outer*rgb(1.-edge*g((d+1.4)/sigma))
    G,K,gI,gS,sI,sS,topStrength,lowerStrength=p('ambient')
    outer=outer+rgb(g((d+gI)/gS)*top*(G*ss(0.,220.,x-1120)+topStrength))*(T.Tensor([180.,226.,255.])-outer)
    outer=outer+rgb(g((d+sI)/sS)*bottom*K)*(T.Tensor([0.,50.,130.])-outer)
    contact=p('contact')
    bloom=p('upperBloom')
    cast=p('rimCast')
    # Tinted light through the glass and its underside contact shadow.
    contactG=g((x-contact[0])/contact[1])*g((d+contact[2])/contact[3])*bottom
    bloomG=g((x-bloom[0])/bloom[1])*g((d+bloom[2])/bloom[3])*top
    lowerBand=g((d+1.03+cast[0])/.42)*bottom
    extent=ss(8.,13.,-d)
    outer=outer+rgb(1.-extent)*(rgb(bloomG)*bloom[4:]-rgb(contactG)*contact[4:]+rgb(lowerBand)*(cast[1:4]+rgb(dx/166.)*cast[4:]))
    c=c-rgb(g((d-inset)/innerWidth)*shade)*(c-T.Tensor([1.,26.,92.]))
    c=T.lerp(outer,c,rgb(ss(offset-aa,offset+aa,d)))
    t,b,l,r,at,ab,al,ar=p('rim')
    left=ss(0.,18.,-dx-h+2.)
    right=ss(0.,18.,dx-h+2.)
    topGate=ss(-15.,15.,-dy)
    sigma=(t*topGate+b*(1.-topGate))*(1-left-right)+l*left+r*right
    alpha=(at*topGate+ab*(1.-topGate))*(1-left-right)+al*left+ar*right
    for k in ('topMain','topSpot','capLeft','capRight','bottomLeft','bottomMain','bottomSpot','topReflection','topShade','bottomReflection','bottomShade','topGlare','topCapShade','bottomCapShade'):
        ax,sx,amp=p(k);gate=topGate if k.startswith(('top','cap')) else 1.-topGate
        alpha=alpha+amp*g((x-ax)/sx)*gate
    tl,bl,tr,br,midleft,midright=p('rimCurvature')
    leftTransition=g((x-1062)/5)
    rightTransition=g((x-1379)/5)
    alpha=alpha+(tl*top+bl*bottom)*leftTransition+(tr*top+br*bottom)*rightTransition+midleft*left*(1.-top-bottom)+midright*right*(1.-top-bottom)
    ul,ll,ur,lr,dl,dr=p('rimTransition')
    shift=leftTransition*(ul*top+ll*bottom)+rightTransition*(ur*top+lr*bottom)
    sigma=sigma*(1.+dl*leftTransition+dr*rightTransition)
    white,widthTop,blue,widthBottom=p('contrast')
    ulw,umw,urw,llw,lmw,lrw=p('aperture')
    u=dx/166.
    sigma=sigma*(1.+top*(ulw*u+umw+urw*u.square())+bottom*(llw*u+lmw+lrw*u.square()))
    # Local surface normal angle changes the projected radius of the rim.
    ssL,ssR,aL,aR,aTL,aTR,uL,uR=p('edgeNormals')
    vL,vR,vTL,vTR,vBL,vBR=p('edgeVignette')
    nx=(ex/20.5).clamp(0.,1.)
    ny=(dy/20.5).clamp(-1.,1.)
    diagonal=(2.*nx*ny).square().clamp(max=1.)
    shift=shift+T.where(sideCap,ssL,ssR)*diagonal+T.where(sideCap,uL,uR)*nx*ny
    sigma=sigma*(1.+T.where(sideCap,aL,aR)*diagonal+T.where(sideCap,aTL,aTR)*nx*ny)
    alpha=alpha+T.where(sideCap,vL,vR)*nx*ny+diagonal*(T.where(sideCap,vTL,vTR)*top+T.where(sideCap,vBL,vBR)*bottom)
    ampLeft,ampRight,shiftRight,angleWidth=p('capShine')
    gL=g((nx-.25)/angleWidth.clamp(min=.075))*g((x-1061.)/5.)
    gR=g((nx-.26)/angleWidth.clamp(min=.075))*g((x-1378.)/5.)
    alpha=alpha+ampLeft*gL*bottom+ampRight*gR*top
    shift=shift+shiftRight*gR*top
    response=g((d-shift)/sigma)
    glare=T.lerp(blue,white,topGate)
    unsharp=g((d-shift)/T.lerp(widthBottom,widthTop,topGate))
    tint=p('dispersion')
    color=p('rimTone')+rgb(u)*tint[:3]+rgb(bottom)*tint[3:6]+rgb(left+right)*tint[6:]
    c=c+(255.-c)*rgb(alpha*(response+glare*(response-unsharp)))*color
    c=c+rgb(g((d-2.25)/.57)*lowerStrength*bottom*ss(0.,108.,abs(dx)-32))*(T.Tensor([90.,180.,246.])-c)
    # SDF magnifier with optically weighted handle.
    hx,hy,r,stroke,smooth,tx,ty,handle,soft=p('loupe')
    stretch,skew,endTilt,sharp,broad,join,interior,thick,slope=p('loupeGlass')
    warp,flatten,taper=p('loupeWarp')
    strokeBiasX,strokeBiasY,strokeBiasXY,tubeWidth,sag,bow,skewX,skewY=p('tubeLight')
    def sdf(u,v):
        circle=(((u+skew*v+warp*(v.square()/r).clamp(max=14.)).square()+(v*stretch+flatten*(u.square()/r).clamp(max=14.)).square()+1.e-9).sqrt()-r).abs()-.5*stroke+(slope*v+taper*u)/r
        txRing=(u/r).clamp(-1.,1.)
        tyRing=(v/r).clamp(-1.,1.)
        circle=circle+tubeWidth*txRing*tyRing+sag*(txRing.square()-tyRing.square())+bow*(txRing.square()-tyRing.square()).square()
        endX,endY=tx-hx,ty-hy
        t=((u*endX+v*endY)/(endX*endX+endY*endY)).clamp(min=join,max=1.+0.*join)
        stem=(((u-endX*t+endTilt*(1.-t)).square()+(v-endY*t-endTilt*(1.-t)).square()+1.e-9).sqrt()-.5*handle-thick*(1.-t))
        return circle,stem
    u=x-hx;v=y-hy
    offx,offy,size,opacity=p('loupeShadow')[:4]
    ring,stem=sdf(u-offx,v-offy)
    c=T.lerp(c,p('loupeShadow')[4:],rgb(opacity*g(T.minimum(ring,stem).clamp(min=0)/size)))
    ring,stem=sdf(u,v)
    c=c+rgb(interior*g((u.square()+v.square())/(r*r)))*(T.Tensor([0.,60.,140.])-c)
    ix=(u/r).clamp(-1.,1.)
    iy=(v/r).clamp(-1.,1.)
    softEdge=smooth*(1.+strokeBiasX*ix+strokeBiasY*iy+strokeBiasXY*ix*iy+skewX*(ix.square()-iy.square())).clamp(min=.55)
    alpha=ss(-1.82,1.82,-T.minimum(ring/softEdge,stem/soft))
    tilt,falloff,falloffTilt,brightness,lightSize=p('loupeShade')
    radial=(u.square()+v.square()+1.e-9).sqrt()-r
    c=c+rgb(brightness*g((radial-1.45)/lightSize)*ss(0.,-6.,v))*(T.Tensor([94.,160.,231.])-c)
    alpha=alpha+(sharp+tilt*.25*(v/r).clamp(-1.,1.))*(alpha-ss(-1.82,1.82,-T.minimum(ring,stem)/broad))
    a1,a2,a3,a4=p('strokeLight')
    alpha=alpha*(1.+.10*falloffTilt*ix+skewY*iy+a1*ix*iy+a2*(ix.square()-iy.square())+a3*ix*iy.square()+a4*iy*ix.square())*falloff
    return T.lerp(c,T.Tensor([255.,255.,255.]),rgb(alpha)).clamp(0,255)
n=0
def loss(z):
    global n
    a=T.tensor(z,requires_grad=True)
    err=predict(start+weights*a)-target
    loss=T.sum(w*err.square())*.0001+.003*T.sum(a*a)
    if n%80==0:
        import json
        aa=(start+weights*a).detach()
        (out/'current.json').write_text(json.dumps({name:aa[sl].numpy().tolist() for name,sl in P.items()},indent=2)) 
        print(n,float(loss.detach()),flush=True)
    n+=1
    loss.backward()
    return float(loss.detach()),a.grad.numpy()
result=minimize(loss,guess.numpy(),bounds=bounds,method='L-BFGS-B',jac=True,options={'ftol':2e-6,'maxcor':32})
a=start+weights*T.Tensor(result.x)
pred=predict(a)
for name,sl in P.items(): print(name,np.round(a[sl].numpy(),4))
for label,ms in (('loupe',bw),('body',(mask<18**2)&~bw),('edge',((mask>18**2)&(mask<22**2))),('caps',((x<1067)|(x>1372))&(mask<22**2))):
    v=(pred-target)[ms].abs().numpy()
    print(label,'mae',v.mean(),'rmse',np.sqrt((v**2).mean()),'p99',np.percentile(v,99),'max',v.max())
def save(z,name):
    img=Image.fromarray(z.round().clamp(0,255).numpy().astype('uint8'));img.save(out/(name+'.png'))
save(T.cat([target,pred,(target-pred).abs()*4],0),'stack')
params={name:a[sl].numpy().tolist() for name,sl in P.items()}
import json
(out/'fit.json').write_text(json.dumps(params,indent=2))
