import sys
from study import *
v=c.imread('captures/'+sys.argv[1]+'.png')[:,:,::-1].astype('float32')
for key,x,y,w,h in [('first',2475,510,600,150),('second',2475,700,612,150),('last',2475,1504,600,150),('last1',2475,1504,600,70),('last2',2475,1575,600,70),('top',1300,375,820,67),('author',1294,455,180,69),('bum',1537,465,400,70),('visible',1244,584,125,70),('name',992,1240,720,60),('lyr',2480,1110,705,73),('lyr1',2480,1110,345,73),('lyr2',2825,1110,350,73),('clock',788,1675,131,50),('bar',958,1676,1199,45),('time',2207,1670,130,56),('d1',2170,578,125,88),('d2',2170,795,125,88),('d3',2150,1010,151,88),('d4',2150,1225,151,88),('d5',2150,1442,151,88)]:
 z=30
 t=r[y:y+h,x:x+w].mean(2)
 b=v[y-z:y+h+z,x-z:x+w+z].mean(2)
 t=t-c.GaussianBlur(t,(0,0),13)
 b=b-c.GaussianBlur(b,(0,0),13)
 prob=c.matchTemplate(b,t,c.TM_CCOEFF_NORMED)
 j,i=np.unravel_index(prob.argmax(),prob.shape)
 def off(l):
  a,b,c=l
  return .5*(a-c)/(2*b-a-c+1e-6)
 dy,dx=(z-j+off(prob[j-1:j+2,i]),z-i+off(prob[j,i-1:i+2]))
 print(key,'corr',prob.max().round(3),'dx/dy',round(dx,2),round(dy,2),'opacityAdj:',round(t.std()/b[j:j+h,i:i+w].std(),3))
for y in [344, 760,1043,1154,1222,1290,1374,1644,1698,1760]:
 print(y,' '.join('%d:%d/%d/%d'%(x,*np.round((v-r)[y:y+7,x:x+7].mean((0,1))).astype(int)) for x in range(850,3300,200)))
