from study import *
import cv2
cv2.setNumThreads(3)
for rect in [(44,840,337,881),(26,991,323,1024),(146,900,291,977),(440,867,1072,992),(1134,856,1440,965),(1491,840,1535,1016),(394,1005,1097,1024),(1118,981,1470,1000)]:
 x,y,u,v=rect; a=R[y:v,x:u,0].astype('float32')
 a=a-cv2.GaussianBlur(a,(0,0),10)
 a=np.clip(a,-2*a.std(),2*a.std())
 top=[]
 for sc in [0.91,0.98,1,1.02,1.09,1.25,1.46,1.66,1.84,2,2.3]:
  b=cv2.resize(B[680:,:,0].astype('float32'),None,fx=sc,fy=sc,interpolation=1)
  b=cv2.GaussianBlur(b,(0,0),1.7)-cv2.GaussianBlur(b,(0,0),10)
  x0=max(0,int(x*sc-200)); x1=int(u*sc+200)
  m=cv2.matchTemplate(b[:,x0:x1],a,cv2.TM_CCOEFF_NORMED)
  _,score,_,(X,Y)=cv2.minMaxLoc(m)
  top.append([round(score,3), sc, round((X+x0)/sc,1),round(Y/sc+680,1)])
 print(rect,sorted(top,reverse=True)[:3],top[2])
