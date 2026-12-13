from study import *
import sys
key=sys.argv[1]
im=pic(key)
for label,rect in [('header',(365,0,1535,118)),('field',(0,804,1535,1024)),('transmission',(0,213,429,754)),('outer',(1088,87,1535,829)),('main',(390,213,1107,1005)),('bottom',(0,732,431,1024)),('top',(0,0,381,283)),('rim',(356,50,413,1022)),('glass',(1097,805,1487,997))]:
 x,y,u,v=rect; z=np.s_[y:v,x:u]; axis=1 if v-y>u-x else 0
 a=np.concatenate((R[z],im[z]),axis);Image.fromarray(a.astype('uint8')).save('artifacts/'+key+'/'+label+'.png')
