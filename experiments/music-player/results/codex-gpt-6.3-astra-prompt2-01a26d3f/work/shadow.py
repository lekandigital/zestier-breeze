from study import *
bb=blur(80)
def ratio(y,x,filter,a):
 i,j=round(y),round(x); s=np.s_[i-2:i+3,j-2:j+3,:];return round(r[s].mean()/filter[s].mean()/a,3)
for desc,x,y,dx,dy,b,f in [('outer',1145,1819,0,-1,bb,.7),('inner',1340,1803,0,-1,bb,.7),('disc',1558,1756,0,-1,bb,.7),('discBottom',1558,2006,0,1,bg,1),('mainTop',1700,321,0,-1,bg,1),('mainLeft',720,1425,-1,0,bg,1),('mainBottom',2160,1889,0,1,bg,1),('lyricRight',3274,945,1,0,bg,1),('lyricTop',2690,446,0,-1,bg,1),('coverTop',865,181,0,-1,bg,1),('coverRight',1243,517,1,0,bb,.7)]:
 print(desc,[(n,ratio(y+n*dy,x+n*dx,b,f)) for n in [4,8,12,16,20,25,30,40,50,60,80,100,140,170]])
