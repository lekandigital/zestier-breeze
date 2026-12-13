from study import *
import sys
from PIL import Image
key=sys.argv[1]
v=pic(key)
def sheet(name,points,w,h,s,n):
 result=Image.new('RGB',((w*2+6)*n,(h+3)*((len(points)+n-1)//n)))
 for i,(x,y) in enumerate(points):
  z=np.s_[y:y+h,x:x+w]
  pair=Image.fromarray(np.concatenate([R[z],v[z]],axis=1).astype('uint8'))
  result.paste(pair,((i%n)*(w*2+6),(i//n)*(h+3)))
 result.resize((result.width*s,result.height*s)).save('artifacts/'+key+'/'+name+'.png')
sheet('corners',[(16,15),(305,13),(370,13),(1425,9),(17,773),(305,775),(18,867),(305,867),(18,937),(305,938),(370,947),(1424,940),(389,88),(1034,87),(390,260),(1035,257),(1099,92),(1407,89),(1097,778),(1408,781),(1100,838),(1407,835),(1100,919),(1407,918)],73,69,2,4)
sheet('symbols',[(51,47),(47,120),(49,170),(48,225),(48,286),(48,343),(48,396),(48,451),(48,507),(47,562),(46,617),(46,672),(109,740),(1402,33),(1041,34),(1324,36),(479,182),(585,184),(690,183),(823,182),(475,347),(597,347),(730,348),(856,346),(1005,341),(1386,764),(1382,313),(12,0)],84,58,2,4)
