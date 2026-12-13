"""Measure flare centers, radii, ray headings and relative light strengths.
Run against a ?pass=search screenshot, e.g. python3 tools/accents/flares.py one/search
"""
import numpy as np,cv2,sys
from pathlib import Path
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[2]
def read(p):return cv2.imread(str(p))[:,:,::-1].astype('float64')/255.
ref=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
img=read(root/'artifacts'/sys.argv[1]/'browser.png')
def mix(a,b,z): return a+(np.array(b)-a)*np.clip(z,0.,1.)[:,None]
def G(x,y,sx,sy):return np.exp(-.5*((x/sx)**2+(y/sy)**2))
def ray(x,y,a,b,long,w,d):
    u=(a*x+b*y)/np.hypot(a,b);v=(a*y-b*x)/np.hypot(a,b)
    t=np.clip((u+2*w)/(2*w),0,1)
    return G(u,v,long,w+d*np.abs(u))*(t*t*(3-2*t))
def fit(bounds,maskfunc,seed,ranges,model):
    l,t,r,b=bounds
    j,i=np.mgrid[t:b,l:r]+.5
    mask=maskfunc(i,j)
    x,y=i[mask],j[mask]
    src=img[t:b,l:r][mask];target=ref[t:b,l:r][mask]
    scale=np.array(ranges)
    def residual(z):
        p=np.array(seed)+z*scale
        est=np.clip(model(p,x,y,src),0,1)
        return np.r_[(est-target).ravel(),.14*z]
    initial=np.zeros(len(seed))
    res=least_squares(residual,initial,loss='soft_l1',f_scale=.045,bounds=(-1.,1.),ftol=1.e-5)
    print(seed[:2],np.round(np.mean(np.abs(residual(initial)))*255,3),'->',np.round(np.mean(np.abs(res.fun))*255,3),flush=True)
    print(np.round(seed+res.x*scale,4),flush=True)

def flare(p,x,y,bg):
    cx,cy,sw,sh,sg,sb,low,lw,lh,hi,hw,hh,hotred,hotgreen=p
    x=x-cx;y=y-cy
    bg=bg+np.array([0.,sg,sb])*G(x,y,sw,sh)[:,None]
    return mix(bg,[hotred,hotgreen,1.],low*G(x,y,lw,lh)+hi*G(x,y,hw,hh))
for cx,cy,sw,sh,sg,sb,al,lw,lh,ah,hw,hh in [(449.1,25.8,14.,6.2,.128,.173,.57,7.,2.25,.57,3.5,1.6),
    (674.,25.6,23.,6.4,.078,.16,.27,16.,1.5,.1,3.8,1.0),
    (1007.8,24.6,18.,6.1,.048,.093,.37,5.7,1.75,.1,3.,1.3),
    (1083.9,25.2,10.,6.4,.116,.16,.51,5.,3.,.61,2.1,1.75)]:
    fit((int(cx)-30,6,int(cx)+31,37),lambda x,y:np.ones_like(x,dtype=bool),
        [cx,cy,sw,sh,sg,sb,al,lw,lh,ah,hw,hh,1.,.985],
        [2.,2.,.5*sw,.4*sh,.10,.14,.25,lw*.52,lh*.6,.32,hw*.50,hh*.63,.06,.067],flare)

def star(p,x,y,bg):
    cx,cy,core,w,h,outer,ow,oh,mask,*b=p
    x=x-cx;dy=y-cy
    top=np.clip((27-y)/4,0,1)
    above=top*top*(3.-2.*top)
    bg=bg+np.array([0.,.087,.115])*(G(x,dy,45.,8.6)*above)[:,None]
    bloom=core*G(x,dy,w,h)+outer*G(x,dy,ow,oh)+.17*G(x,dy,24.,14.2)
    beams=sum(level*ray(x,dy,direction,sign,reach,width,spread) for (level,direction,reach,width,spread),sign in zip(np.array(b).reshape(-1,5),[-1,-1,-1,1,1,1]))
    return mix(bg,[1,.997,1],(bloom+beams)*(1-mask*above))
fit((882,3,988,95),lambda x,y:(y<26)|((x-934)**2<((y-30)*.4+16)**2),
    [934.7,28.6,.58,5.9,5.1,.33,14.,8.9,.42,
     .12,-.84,10.,.6,.055, .18,-.16,7.4,.5,.05, .09,.6,8.,.7,.08,
     .12,1.05,26.,1.1,.14, .17,-1.389,24.,.64,.106, .50,-.266,44.,2.,.05],
    [2,2,.4,3,3,.22,7.,5,.35]+[.18,.22,5,.32,.037]*3+[.11,.33,12,.49,.07]*2+[.26,.07,19,1,.034],star)

def corner(p,x,y,bg):
    cx,cy,a,w,h,b,ow,oh,r,g,s,ax,ay,l,wx,wy,*beams=p
    x=x-cx;y=y-cy
    bg=mix(bg,[r,g,1.],a*G(x,y,w,h)+b*G(x,y,ow,oh))
    glow=s*G((.89*x+y)/1.339,(.89*y-x)/1.339,ax,ay)+l*G(x,y,wx,wy)
    rays=sum(strength*ray(x,y,np.cos(angle),np.sin(angle),reach,width,spread) for strength,angle,reach,width,spread in np.array(beams).reshape(-1,5))
    return mix(bg,[1.,.997,1.],glow+rays)
fit((1412,0,1516,73),lambda x,y:(y<42)|(x>1462),
    [1470.9,30.7,.51,12.,11.,.21,21.,21.,.81,.77,.81,6.2,3.4,.37,8.2,6.8,
     .32,-2.34,24.,.98,.046,.16,-.675,28.,1.29,.066,.215,2.43,14.,.63,.044,
     .19,.119,21.,.77,.04,.12,-1.514,16.,.65,.036,.27,-3.057,42.,.88,.021,.2,1.11,11.,1.25,.12],
    [2.,2.,.25,6.,6.,.20,10.,10.,.16,.12,.5,3.,1.6,.31,4.,3.]+[.19,.067,12.,.51,.037]*5+[.23,.048,22.,.72,.018,.15,.27,8.,1.,.096],corner)
