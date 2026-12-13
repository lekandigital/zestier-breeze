from study import *
import cv2,sys
v=pic(sys.argv[1])
for name,x,y,u,b in [('lower',(386),996,1119,1024),('right',1483,683,1535,1024),('lowright',1094,977,1502,1024),('navrim',18,68,47,826),('feedrim',1063,260,1149,753),('navr',330,183,410,786),('rightcloud',1467,275,1535,740),('topright',1326,0,1535,132)]:
 z=np.s_[y:b,x:u]
 ims=[a[z] for a in [R,v]]
 pair=Image.fromarray(np.concatenate(ims,axis=int(b-y>u-x)).astype('uint8'))
 k=2 if max(u-x,b-y)>475 else 3
 pair.resize((pair.width*k,pair.height*k)).save('artifacts/'+sys.argv[1]+'/near-'+name+'.png')
 for img in ims:
  q=img[:,:,0]; print(name,img.mean((0,1)).round(1),[round(np.std(q-cv2.GaussianBlur(q,(0,0),f)),1) for f in [1,3,5,10]])
