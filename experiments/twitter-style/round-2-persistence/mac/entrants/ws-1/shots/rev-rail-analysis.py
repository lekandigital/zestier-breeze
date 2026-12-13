import numpy as np
from PIL import Image, ImageFilter
im=[Image.open(x) for x in ('reference/reference-full.png','review-1/full.png','assets/wallpaper.png')]
w,h=im[0].size
raw=[np.asarray(x,dtype=float)/255 for x in im]
for y in range(45,825,35):
 print(y, ' '.join(','.join(str(int(s+0.5)) for s in np.mean((raw[0]-raw[1])[y-7:y+8,x-12:x+13,:]*255,axis=(0,1))) for x in (54,120,175,230,280,337)))
def hipass(im,ch=0,r=20):
 v=im.split()[ch]
 return (np.asarray(v.filter(ImageFilter.GaussianBlur(2)),dtype=float)-np.asarray(v.filter(ImageFilter.GaussianBlur(r)),dtype=float))[::2,::2]
A=hipass(im[0])
B=hipass(im[2])
C=hipass(im[1])
for y in [205,255,305,355,395,435,480,515,565,605,645,677,712]:
 for x in [112,160,205,250,300,341]:
  half=18
  xx,yy=x//2,y//2
  target=A[yy-half:yy+half,xx-half:xx+half].copy()
  existing=C[yy-half:yy+half,xx-half:xx+half].copy()
  target-=target.mean()
  performance=np.sum(target*existing)/(np.linalg.norm(target)*np.linalg.norm(existing-existing.mean()))
  if np.std(target)<2.2: continue
  ort=np.lib.stride_tricks.sliding_window_view(B[max(0,yy-half-26):yy+half+26,max(0,xx-half-26):xx+half+26],target.shape)
  with np.errstate(invalid='ignore'):
   numerator=np.einsum('ijmn,mn->ij',ort,target)
   denominator=(np.einsum('ijmn,ijmn->ij',ort,ort) - np.square(ort.sum(axis=(2,3)))/(4*half**2))**.5
   corr=numerator/(denominator*np.linalg.norm(target)+1e-6)
  kk=np.nanargmax(corr)
  iy,ix=np.unravel_index(kk,corr.shape)
  print((x,y), 'score',round(corr[iy,ix],2), 'shift',(ix*2-52,iy*2-52), 'existing',round(performance,2), 'std',round(np.std(target),1))
