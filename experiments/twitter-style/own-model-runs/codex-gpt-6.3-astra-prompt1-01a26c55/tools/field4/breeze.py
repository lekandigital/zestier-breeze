"""Refraction and registration of cloud wisps as seen through the wide panel.
Exclude the bevel and all controls. Route only coordinate offsets to the GPU.
"""
from warp import *
from multiprocessing import get_context
from apply import save,pub
shots=dest.parent
present=read(shots/'polish/browser.png')
sourceFrame=read(shots/'loft/frame/browser.png')
studies={'South':(33,181,356,826,17),'Stream':(361,152,384,753,15),
    'Shore':(0,104,27,653,17),'Mist':(1485,108,1535,695,18)}
def mask(key,x,y):
 if key=='South':
    compass=step(256,280,y)*step(447,421,y)*step(160,135,x)
    opacity=step(34,51,x)*step(355,339,x)*step(192,224,y)*step(824,815,y)
    return opacity*(1-compass)
 if key=='Shore':return step(27,17,x)*step(106,150,y)*step(652,630,y)
 if key=='Stream':return step(363,370,x)*step(382,376,x)*step(152,190,y)*step(747,713,y)
 return step(1486,1497,x)*step(109,142,y)*step(693,666,y)
def fitStudy(key):
 x0,y0,x1,y1,s=studies[key];h=y1-y0;w=x1-x0
 z=np.s_[y0:y1,x0:x1];y,x=np.mgrid[y0:y1,x0:x1]+.5
 sx,sy=spline(w,s),spline(h,s)
 exposure=mask(key,x,y)
 valid=np.ones((h,w))
 valid[(x>=69)&(x<=109)&(y<735)]=0
 valid[(x>=51)&(x<=334)&(y>738)&(y<804)]=0
 for i,j,r in [(309,257,16),(279,640,19),(323,603,10),(326,490,8),(1510,369,20),(1511,217,13),(1499,449,7)]:
    valid[(x-i)**2+(y-j)**2<r*r]=0
 weight=D((exposure*valid)[:,:,None])
 grid=D(np.stack((x-.5-x0,y-.5-y0),2))
 raw=D(np.pad(sourceFrame,((13,13),(13,13),(0,0)),mode='edge')[y0:y1+26,x0:x1+26]).permute(2,0,1)[None]
 def sample(d):
    return F.grid_sample(raw,((grid+d+13)*D([2/(w+25),2/(h+25)])-1)[None],padding_mode='border',align_corners=True)[0].permute(1,2,0)
 err=D(present[z]-ref[z]);under=D(sourceFrame[z])
 def fun(var,last=False):
    theta=D(var.reshape(2,sy.shape[1],sx.shape[1])).requires_grad_(not last)
    d=(sy@theta@sx.T).permute(1,2,0)*D(exposure)[:,:,None]
    diff=sample(d)-under
    a=d[:-1,1:]-d[:-1,:-1];b=d[1:,:-1]-d[:-1,:-1]
    j=(1+a[:,:,0])*(1+b[:,:,1])-a[:,:,1]*b[:,:,0]
    if last:return theta,diff,j
    loss=((((err+diff).square()+3).sqrt()+.022*(err+diff).square())*weight).sum()/weight.sum()
    loss+=.006*theta.square().mean()+1.2*(a.square()+b.square()).mean()+220*t.relu(.60-j).square().mean()
    loss.backward()
    return float(loss.detach()),theta.grad.numpy().ravel().astype(float)
 n=2*sy.shape[1]*sx.shape[1]
 output=minimize(fun,np.zeros(n),bounds=[(-10,10)]*n,method='L-BFGS-B',jac=True,options={'maxiter':150,'ftol':5e-8})
 knots,diff,j=fun(output.x,True)
 def score(e):return float((e.abs()*weight).sum()/(weight.sum()*3))
 print(key,score(err),score(err+diff),j.min(),flush=True)
 knot=knots.permute(1,2,0).numpy().astype(float)
 pairs=knot.reshape(-1,2)
 if len(pairs)%2:pairs=np.vstack([pairs,[0.,0.]])
 return key,[[x0,y0,s,knot.shape[1]]]+np.round(pairs.reshape(-1,4),3).tolist(),diff.numpy()
if __name__=='__main__':
 result=present.copy();groups={}
 with get_context('fork').Pool(4) as pool:
    for key,rows,diff in pool.map(fitStudy,studies):
        x0,y0,x1,y1,s=studies[key]
        groups['Drift'+key]=rows
        result[y0:y1,x0:x1]+=diff
 save(dest/'drift.json',groups)
 Image.fromarray(np.uint8(np.clip(result.round(),0,255))).save(dest/'breeze.png')
