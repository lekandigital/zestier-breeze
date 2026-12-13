"""Bend the project's photographic wallpaper with cubic B-splines.
Only the x and y offsets of coarse geometric knots are exported. There are
no per-knot colours. Reflections, bubbles and rims are excluded from fitting.
"""
from pathlib import Path
import numpy as np, cv2, torch as t, json, sys
from PIL import Image
from scipy.optimize import minimize
import torch.nn.functional as F
root=Path(__file__).resolve().parents[2]
dest=root/'artifacts/fix4/grass'
base=dest.parent/'base'
def read(path):return np.asarray(Image.open(path).convert('RGB'),np.float32)
ref=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
paper=read(root/'public/assets/aero-bg.png')
wall=read(base/'wall/browser.png')
frame=read(base/'browser.png')
t.set_num_threads(1);cv2.setNumThreads(1)
D=lambda a:t.as_tensor(a,dtype=t.float32)
# Separate sweeps of blades with distinct depths of field.
areas={
 'West':(0,642,390,1024,13),
 'East':(1458,660,1535,1024,12),
 'Low':(390,988,1100,1024,13),
 'Bank':(1100,825,1458,1024,16)}
def spline(n,s):
    x=np.arange(n)/s
    b=x.astype(int);x=x-b
    m=np.zeros((n,b[-1]+4))
    for i,y in enumerate(((1-x)**3,4-6*x*x+3*x**3,1+3*x+3*x*x-3*x**3,x**3)):
        m[np.arange(n),b+i]=y/6
    return D(m)
def step(a,b,x):
    h=np.clip((x-a)/(b-a),0,1)
    return h*h*(3-2*h)
def region(area):
    X,Y,R,B,s=areas[area];y,x=np.mgrid[Y:B,X:R]+.5
    tr=np.ones((*x.shape,3)); soft=np.zeros_like(x); visible=np.ones_like(x)
    if area=='West':
        # Grass seen between, below and through the left panels.
        a=step(642,681,y)*step(42,19,x)
        b=step(815,839,y)
        c=step(337,365,x)*step(706,794,y)
        use=np.maximum.reduce([a,b,c])*step(390,377,x)
        inside=(x>32)&(x<361)&(y>886)&(y<988)
        soft[inside]=1.;tr[inside]=[.28,.32,.30]
        nav=(x>27)&(x<363)&(y<833)
        soft[nav]=1.;tr[nav]=[.66,.75,.77]
        for u,v,r in [(142,849,15),(236,863,14),(51,881,6),(299,984,10),(87,937,31)]:
            visible[(x-u)**2+(y-v)**2<r*r]=0.
        visible[(x>301)&(x<333)&(y>930)&(y<943)]=0.
        for l,r,h,f in [(27,362,660,833),(31,362,886,989)]:
            d=np.minimum.reduce([r-x,x-l,y-h,f-y])
            visible[(d>-3)&(d<7)]=.04
    if area=='East':
        use=step(1458,1490,x)*step(660,703,y)
        visible[((x-1514)**2+(y-865)**2<16**2)|(x<1487)]=0.
    if area=='Low':
        use=step(996,1005,y)*step(390,410,x)*step(1100,1085,x)
        visible[y<1003]=0.
    if area=='Bank':
        use=step(1100,1110,x)*step(825,840,y)*step(1458,1448,x)
        tr[y<1001]=[.63,.73,.75]
        inside=(x>1109)&(y>847)&(y<978)
        soft[inside]=1.;tr[inside]=[.155,.198,.192]
        for line in [834,847,978,996,1002]:visible[abs(y-line)<4]=.1
    return D(use),D(visible),D(tr),D(soft)
def fit(key):
    x0,y0,x1,y1,s=areas[key]
    z=np.s_[y0:y1,x0:x1]
    h,w=y1-y0,x1-x0
    sy,sx=spline(h,s),spline(w,s)
    alpha,valid,trans,soft=region(key)
    yy,xx=np.mgrid[:h,:w]
    grid=D(np.stack((xx,yy),2))
    # Account and lower panels scatter the wallpaper with a 2.5 px blur.
    u=t.arange(-8,9)
    g=t.exp(-u*u/(2*2.55**2));g=(g/g.sum()).repeat(3,1,1,1)
    def lens(delta):
        a=delta.permute(2,0,1)[None]
        a=F.conv2d(a,g,groups=3,padding=(0,8))
        a=F.conv2d(a,g.transpose(2,3),groups=3,padding=(8,0))
        return (delta+soft[:,:,None]*(a[0].permute(1,2,0)-delta))*trans
    def source(a):
        return D(np.pad(a,((18,18),(18,18),(0,0)),mode='edge')[y0:y1+36,x0:x1+36]).permute(2,0,1)[None]
    orig=source(wall)
    target=D(ref[z]); previous=D(frame[z])
    wt=(alpha*valid)[:,:,None]
    def sample(a,d):
        return F.grid_sample(a,(grid+18+d)[None]*D([2/(w+35),2/(h+35)])-1,align_corners=True,padding_mode='border')[0].permute(1,2,0)
    def report(err):return round(float((err.abs()*wt).sum()/(3*wt.sum())),4)
    def baseLoss(err):return (((err.square()+3.).sqrt()+.014*err.square())*wt).sum()/wt.sum()
    def solve(img,init):
        init=D(init)
        def function(raw,finish=False):
            coeff=D(raw.reshape(2,sy.shape[1],sx.shape[1])).requires_grad_(not finish)
            d=(sy@coeff@sx.T).permute(1,2,0)
            displacement=alpha[:,:,None]*d
            color=sample(img,displacement+init)
            if img is orig: delta=color-D(wall[z])
            else: delta=(color-D(wall[z]))*alpha[:,:,None]
            err=previous+lens(delta)-target
            # Guard against folds, sudden compression and large travel.
            a=displacement[:-1,1:]-displacement[:-1,:-1]
            b=displacement[1:,:-1]-displacement[:-1,:-1]
            jac=(1+a[:,:,0])*(1+b[:,:,1])-a[:,:,1]*b[:,:,0]
            if finish:return err,jac,coeff
            penalty=(a.square()+b.square()).mean()*1.05 + t.relu(.56-jac).square().mean()*190.
            penalty+=.009*coeff.square().mean()+.001*coeff.diff(n=2,dim=2).square().mean()+.001*coeff.diff(n=2,dim=1).square().mean()
            loss=baseLoss(err)+penalty
            loss.backward()
            return float(loss.detach()),coeff.grad.numpy().reshape(-1).astype('float64')
        x=np.zeros((2*sy.shape[1]*sx.shape[1]))
        sol=minimize(function,x,method='L-BFGS-B',bounds=[(-13.,13.)]*len(x),jac=True,options={'ftol':2e-7,'maxiter':130})
        return function(sol.x,True)
    # First try registering the unpainted photographic grass using the broad
    # horizon displacement. Compare to bending the previous retouch in place.
    raw=source(cv2.GaussianBlur(paper,(0,0),1.65))
    rawError,_,_=solve(raw,[1.,-2.8])
    err,jac,ctrl=solve(orig,[0.,0.])
    print(key,'saved',report(previous-target),'photo',report(rawError),'graded',report(err),'min determinant',float(jac.min()),flush=True)
    ctrl=ctrl.numpy().transpose(1,2,0)
    # Adjacent offset pairs occupy a single vec4. No image data are written.
    cols=ctrl.shape[1]
    baseRow=[x0,y0,s,cols]
    pairs=ctrl.reshape(-1,2)
    if len(pairs)%2:pairs=np.vstack([pairs,[0,0]])
    (dest/(key+'.json')).write_text(json.dumps([baseRow]+np.round(pairs.reshape(-1,4).astype(float),3).tolist()))
    sheet=np.concatenate([ref[z],previous.numpy(),(target+rawError).numpy(),(target+err).numpy()],axis=0 if w>h*2 else 1)
    Image.fromarray(np.uint8(np.clip(sheet,0,255))).save(dest/(key+'-warp.png'))
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as pool:pool.map(fit,sys.argv[1:] or list(areas))

