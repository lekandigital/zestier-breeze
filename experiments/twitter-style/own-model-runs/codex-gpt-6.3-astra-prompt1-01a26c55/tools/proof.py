"""Native and enlarged inspection sheets for each independently made layer."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
from compare import root,ref
import numpy as np,json,sys
out=root/'artifacts'/sys.argv[1]
source=Image.open(ref).convert('RGB')
before=Image.open(root/'artifacts/fix3/ui1/browser.png').convert('RGB')
actual=Image.open(out/'browser.png').convert('RGB')
d=out/'proof'
d.mkdir(exist_ok=True)
font=ImageFont.truetype('DejaVuSans.ttf',14)
sheets={
 'meadow':[(13,846,111,896),(121,827,252,887),(191,977,318,1024),(724,979,855,1024),(1223,967,1354,1024),(1392,935,1519,1017)],
 'bank':[(396,992,540,1024),(660,989,807,1024),(823,986,970,1024),(1107,975,1250,1024),(1390,978,1475,1002),(0,739,54,872),(1486,738,1535,902)],
 'tiny':[(344,33,368,68),(1487,437,1512,459),(1494,345,1525,374),(70,861,108,888),(79,576,105,610),(132,840,155,866),(1500,855,1528,880)],
 'sky':[(174,447,308,556),(177,352,325,443),(1448,460,1535,578),(1447,568,1535,683)],
 'sparkle':[(894,7,974,72),(1401,0,1505,94),(1491,344,1535,399),(1489,838,1535,886),(800,948,881,1010)],
 'bevel':[(14,11,139,101),(308,19,426,105),(1013,237,1148,312),(1211,246,1322,318),(1047,934,1143,1012),(1371,923,1490,1017)],
 'strokes':[(64,349,112,390),(67,521,109,555),(135,749,176,789),(1410,39,1463,89),(698,196,738,234),(840,197,883,232),(1065,46,1098,77)],
 'pill':[(1036,34,1110,93),(1190,37,1268,92),(1334,33,1406,93)]}
results={}
for name,boxes in sheets.items():
 scale=10 if name=='tiny' else 7 if name=='strokes' else 5 if name in ('sparkle','pill') else 3
 w=max(X-x for x,y,X,Y in boxes)*scale
 h=sum((Y-y)*scale+26 for x,y,X,Y in boxes)+32
 sheet=Image.new('RGB',(4*(w+12),h),'#122639')
 pen=ImageDraw.Draw(sheet)
 for i,label in enumerate(['Reference','Before interaction work','Current render','Absolute error ×4']):pen.text((8+i*(w+12),5),label,font=font)
 top=29
 for box in boxes:
  x,y,X,Y=box
  t,b,a=[im.crop(box) for im in [source,before,actual]]
  e=ImageChops.difference(t,a)
  E=np.asarray(e).astype(float);B=np.asarray(ImageChops.difference(t,b)).astype(float)
  label=str(x)+', '+str(y)
  results[label]=dict(crop=box,before=B.mean(),after=E.mean(),rmse=np.sqrt((E**2).mean()),peak=E.max(),exactRGB=int((E.max(2)==0).sum()))
  pen.text((8,top),label,font=font,fill='#bfecfc')
  pen.text((8+w+12,top),'MAE %.3f'%B.mean(),font=font)
  pen.text((8+2*(w+12),top),'MAE %.3f'%E.mean(),font=font)
  pen.text((8+3*(w+12),top),'Peak %d'%E.max(),font=font)
  for i,tile in enumerate([t,b,a,e.point(lambda x:min(x*4,255))]):
   sheet.paste(tile.resize(((X-x)*scale,(Y-y)*scale),Image.Resampling.NEAREST),(6+i*(w+12),top+19))
  top+=(Y-y)*scale+26
 sheet.save(d/(name+'.png'))
(d/'regions.json').write_text(json.dumps(results,indent=2))
for size in ('native','mac-size'):
 folder=out/size
 if not (folder/'video-menu.png').exists():continue
 scale=1 if size=='native' else 1001*2/1024
 dx=0 if size=='native' else (3600-1535*scale)*.5
 sources=['browser','checker','white','black','red','yellow','color','dropped-image','playing']
 sheet=Image.new('RGB',(1450,len(sources)*207),'#122639')
 pen=ImageDraw.Draw(sheet)
 for i,name in enumerate(sources):
  crop=(round(dx+1034*scale),round(33*scale),round(dx+1467*scale),round(92*scale))
  part=Image.open(folder/(name+'.png')).crop(crop)
  sheet.paste(part.resize((1299,177),Image.Resampling.LANCZOS),(140,207*i+12))
  pen.text((12,207*i+84),name,font=font)
 sheet.save(d/(size+'-backgrounds.png'))

