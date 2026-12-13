import numpy as np
from PIL import Image
from pathlib import Path
R=np.asarray(Image.open(Path.home()/'aero-twitter-glass-lab/public/reference.png')).astype('float')
B=np.asarray(Image.open("public/assets/aero-bg.png")).astype('float')
def colors(xs,ys,r=3,target=R):
 print(' ' * 6,' '.join('%6d'%x for x in xs))
 for y in ys:
  print('%4d '%y,' '.join('%02x%02x%02x'%tuple(np.round(np.median(target[max(0,y-r):y+r+1,max(0,x-r):x+r+1],axis=(0,1))).astype(int)) for x in xs))
def lines(ranges,cols,axis=0,A=R):
 if axis: A=A.transpose(1,0,2)
 print('     ',' '.join('%6d'%x for x in cols))
 for y in ranges:
  print('%4d '%y,' '.join('%02x%02x%02x'%tuple(np.round(np.mean(A[y,x-4:x+5],axis=0)).astype(int)) for x in cols))
def pic(key='one'):
 return np.asarray(Image.open('artifacts/'+key+'/browser.png').convert('RGB')).astype('float')
def delta(xs,ys,target=None,r=4,channel=0):
 if target is None:target=pic()
 a=(target-R)
 print('     ',' '.join('%4d'%x for x in xs))
 for y in ys:
  print('%4d '%y,' '.join('%4d'%int(round(np.median(a[max(0,y-r):y+r+1,max(0,x-r):x+r+1,channel]))) for x in xs))
def pro(target,axis,start,end,at,width=8):
 for a in (R,target):
  if axis=='x':a=a.transpose(1,0,2)
  vs=a[start:end,at-width:at+width].mean(axis=1)
  print(axis,start,'@',at,'|',' '.join('%d'%round(v) for v in vs[:,0]))
