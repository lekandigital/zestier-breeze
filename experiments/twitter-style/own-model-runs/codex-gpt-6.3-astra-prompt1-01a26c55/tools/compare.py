from pathlib import Path
import sys, json, numpy as np, cv2
from PIL import Image,ImageDraw
from skimage.metrics import structural_similarity
root=Path(__file__).resolve().parents[1]
ref=Path.home()/'aero-twitter-glass-lab/public/reference.png'
regions={
'full':(0,0,1535,1024),'top':(370,0,1535,101),'nav':(14,14,376,841),
'selected':(45,114,347,180),'compose':(46,733,341,809),'account':(23,879,373,999),
'composer':(387,89,1105,266),'feed':(389,263,1104,1008),'sidebar':(1101,92,1472,842),
'inset':(1120,166,1454,317),'lower':(1100,837,1473,988),'search':(1034,34,1407,94),
'capsule':(1046,42,1395,84),'gear':(1404,32,1468,94),'toolbar':(490,182,1084,247),
'actions':(478,357,1065,399),'bubble':(249,583,342,670),'sky':(0,0,1535,22),
'right':(1468,0,1535,1024),'left':(0,0,50,1024),'grass':(0,833,390,1024),
'floor':(380,955,1535,1024),'avatar':(411,282,494,362),'bottomlight':(764,828,994,1010),
'header':(376,0,1041,96),'navtop':(7,0,375,119),'navmiddle':(50,181,326,721),
'edge':(343,30,418,1002),'star':(1391,0,1535,121),'dots':(1034,294,1076,320),
'feedmid':(420,447,1073,751),'pill-left':(1038,34,1122,94),'pill-right':(1334,34,1403,94)}
def compare(out):
 out=Path(out); A=Image.open(ref).convert('RGB'); B=Image.open(out/'browser.png').convert('RGB')
 assert A.size==B.size==(1535,1024)
 a,b=map(lambda im:np.asarray(im).astype('float32'),[A,B])
 D=np.abs(a-b); d=Image.fromarray(D.astype('uint8'));d.save(out/'abs.png')
 amp=Image.fromarray(np.minimum(D*6,255).astype('uint8'));amp.save(out/'amp.png')
 Image.blend(A,B,.5).save(out/'overlay.png')
 A.save(out/'blink.png',save_all=True,append_images=[B],duration=550,loop=0)
 pair=Image.new('RGB',(3070,1024));pair.paste(A);pair.paste(B,(1535,0));pair.save(out/'side.png')
 def edges(v):
  y=cv2.cvtColor(v,cv2.COLOR_RGB2GRAY)
  return y,cv2.magnitude(cv2.Sobel(y,5,1,0)/8,cv2.Sobel(y,5,0,1)/8)
 ya,ea=edges(a);yb,eb=edges(b)
 score,ssim=structural_similarity(a,b,channel_axis=2,data_range=255,full=True)
 def offsets(g,e):
  return cv2.distanceTransform((e<12).astype('uint8'),cv2.DIST_L2,5)
 near1,near2=offsets(ya,ea),offsets(yb,eb)
 result={};crops=out/'crops';crops.mkdir(exist_ok=True)
 for key,box in regions.items():
  x,y,X,Y=box;z=np.s_[y:Y,x:X];err=D[z]
  pixelError=err.max(axis=2)
  ne=np.concatenate((near1[z][eb[z]>=12],near2[z][ea[z]>=12]))
  result[key]=dict(mae=err.mean(),rmse=np.sqrt(np.mean(err**2)),ssim=score if key=='full' else ssim[z].mean(),
   p95PixelMax=np.percentile(pixelError,95),p99PixelMax=np.percentile(pixelError,99),
   differingPixels=int(np.count_nonzero(pixelError)),p95=np.percentile(err,95),p99=np.percentile(err,99),max=err.max(),avgError=(b[z]-a[z]).mean((0,1)).round(3).tolist(),
   luminance=[ya[z].mean(),yb[z].mean()],sharpness=[ea[z].mean(),eb[z].mean()],edgeOffsetMean=ne.mean() if ne.size else 0)
  if key=='full': continue
  w,h=X-x,Y-y;scale=6 if max(w,h)<170 else 4 if max(w,h)<450 else 2
  vert=w>h*1.6;tile=Image.new('RGB',(w,h*3) if vert else (w*3,h))
  for i,im in enumerate([A,B,amp]):tile.paste(im.crop(box),(0,h*i) if vert else (w*i,0))
  tile.resize((tile.width*scale,tile.height*scale),Image.Resampling.NEAREST).save(crops/(key+'.png'),compress_level=1)
 (out/'metrics.json').write_text(json.dumps(result,default=float,indent=2))
 print(out.name, 'MAE RMSE SSIM p99 RGB bias')
 for k in list(regions)[:19]:
  v=result[k];print(f"{k:10} {v['mae']:5.2f} {v['rmse']:5.2f} {v['ssim']:.5f} {v['p99']:3.0f}",np.round(v['avgError'],1))
if __name__=='__main__':
 for i in sys.argv[1:]: compare(root/'artifacts'/i)
