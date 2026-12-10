from PIL import Image
import numpy as np
import sys
p='/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark/'
a=np.asarray(Image.open(p+'starter/references/reference.png').convert('RGB'),dtype=np.float32); b=np.asarray(Image.open(sys.argv[1]).convert('RGB'),dtype=np.float32)
x,y=np.meshgrid((np.arange(1046,1395)+.5-1046)/349,(np.arange(42,84)+.5-42)/42)
centre=(x-.5)*349,(y-.5)*42
qx,qy=np.abs(centre[0])-174.5+21,np.abs(centre[1])-21+21
d=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-21)
zone=(d>1.5)&~((x>.053)&(x<.134)&(y>.22)&(y<.79))
def g(value, midpoint, width): return np.exp(-((value-midpoint)/width)**2)
factors={
 'left shoulder':g(x,0,.19)*g(y,.26,.36),
 'left underside':g(x,.08,.23)*g(y,.73,.28),
 'axial blue':g(x,.42,.32)*g(y,.48,.36),
 'center pocket':g(x,.70,.23)*g(y,.55,.33),
 'cap mid':g(x,.958,.12)*g(y,.42,.39),
 'upper wash':g(x,.46,.48)*g(y,.16,.095),
 'cap upper wash':g(x,.91,.12)*g(y,.093,.075),
 'left lip':g(x,.14,.19)*g(d,2.6,1.3)*(y<.5),
 'center upper lip':g(x,.44,.27)*g(d,2.2,1.2)*(y<.5),
 'lower wash':g(x,.44,.42)*g(y,.856,.10),
 'cap lower wash':g(x,.973,.15)*g(y,.79,.20),
 'lower lip':g(x,.58,.47)*g(d,1.18,.9)*(y>.5),
}
A=np.stack(list(factors.values()),axis=-1)[zone]
D=(a-b)[42:84,1046:1395][zone]
weights=np.ones(len(D))
for i in range(5):
 C=np.linalg.lstsq(A*weights[:,None],D*weights[:,None],rcond=None)[0]
 res=D-A@C
 weights=np.clip(10/np.abs(res).mean(1).clip(1),0,1)**.5
for key,c in zip(factors, C):print(key,np.round(c,1))
print('MAE baseline',np.abs(D).mean(),'fit',np.abs(res).mean())
