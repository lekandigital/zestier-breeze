"""Measure independently positioned optical lobes and edge profiles of the small spheres.
No sample data is exported to the browser. The following analytical model isolates
the important shape parameters by approximating the background locally.
"""
import cv2, numpy as np
from pathlib import Path
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[2]
out=root/'artifacts'/'accents'
ref=cv2.imread(str(Path.home()/'aero-twitter-glass-lab/public/reference.png'))[:,:,::-1].astype(float)/255.
bubbles=[(278.6,640.5,15), (1510.7,369.,16.9), (1511.,217.3,9.65), (323.4,603.6,7.9), (19.,30.,7.6), (141.2,850.,13.2), (236.,863.4,12.5), (1514.4,865.9,15.5), (1430.,140.4,6.5), (1448.4,165.6,8.8)]
def gauss(x,y,cx,cy,sx,sy,ang):
    x,y=x-cx,y-cy
    u,v=np.cos(ang)*x+np.sin(ang)*y,-np.sin(ang)*x+np.cos(ang)*y
    return np.exp(-.5*((u/sx)**2+(v/sy)**2))
def render(x,y,b,p):
    cx,cy,r1,r2,edge,width,wall,a1,a2,eta,hue,sat=p[:12]
    u,v=(x-cx)/r1,(y-cy)/r2
    r=np.hypot(u,v)
    surface=np.clip((1.-r)*r1*.63+.5,0,1)
    body=(b+np.array((eta,hue,sat)))
    shade=np.exp(-.5*((r-edge)/width)**2)
    dark=np.clip(shade*(wall+.28*np.abs(u)-.20*v),0.,1.)
    rim=(np.exp(-.5*((r-.94)/.049)**2)*(.5+.5*np.sin(np.arctan2(v,u)*6.1))*.48)
    body=body+(np.array([.0,.27,.59]) -body)*dark[...,None]
    body=body+(np.array([.76,.94,1.])-body)*rim[...,None]
    low=gauss(u,v,-.15,.625,.54,.21,.05)
    cap=gauss(u,v,.12,-.77,.38,.15,.15)
    body=body+(np.array([.84,.98,1.])-body)*a1*low[...,None]
    body=body+(np.array([.83,.92,1.])-body)*a2*cap[...,None]
    glints=0
    for i in range(12,len(p),6):
        xx,yy,rx,ry,theta,strength=p[i:i+6]
        glints=glints+strength*gauss(u,v,xx,yy,rx,ry,theta)
    body=body+(1.-body)*np.minimum(1,glints)[...,None]
    return b+(body-b)*surface[...,None]

def measure(cx,cy,rad):
    x0,y0=max(0,int(cx)-20),int(cy)-20
    t=ref[y0:y0+40,x0:x0+40]
    y,x=np.mgrid[y0:y0+t.shape[0],x0:x0+t.shape[1]]+.5
    r=np.hypot(x-cx,y-cy)/rad
    outside=(r>1.08)&(r<1.33)
    # Estimate local ambient light using the sky gradient just outside the bubble.
    A=np.stack([x-cx,y-cy,x*0+1],axis=-1)
    b=(A@np.linalg.lstsq(A[outside],t[outside],rcond=None)[0])
    mask=r<1.18
    X,Y,B,T=x[mask],y[mask],b[mask],t[mask]
    p=[cx,cy,rad,rad,.94,.051,.37,.42,.51,-.035,.006,-.01,
       .32,-.74,.162,.13,.53,1.12,
       -.446,-.58,.105,.058,-.57,.76,
       -.44,.63,.142,.114,.65,.87,
       .40,.60,.117,.089,-.78,.71]
    d=[1.4,1.4,1.5,1.5,.103,.036,.55,.40,.44,.32,.25,.22,
       .18,.14,.092,.08,.8,.92,
       .20,.19,.084,.039,.94,.75,
       .20,.19,.10,.085,1.,.88,
       .21,.22,.095,.063,1.,.71]
    def objective(a): return np.r_[(render(X,Y,B,a)-T).ravel(),(a-np.array(p))/d*.08]
    res=least_squares(objective,p,bounds=(np.subtract(p,d),np.add(p,d)),ftol=1e-5,loss='soft_l1',f_scale=.09)
    show=render(x,y,b,res.x)
    print((cx,cy,rad),'MAE',np.mean(np.abs(show[mask]-t[mask]))*255)
    print(np.round(res.x.reshape(-1,6),3),flush=True)
    return np.hstack([t,show,np.minimum(1,4*np.abs(t-show))])
if __name__=='__main__':
    img=np.vstack([measure(*bubble) for bubble in bubbles])
    cv2.imwrite(str(out/'model-check.png'),np.clip(cv2.resize(img[:,:,::-1],None,fx=4,fy=4,interpolation=0)*255,0,255).astype('uint8'))
