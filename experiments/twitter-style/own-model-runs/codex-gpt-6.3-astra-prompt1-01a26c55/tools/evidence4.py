"""Compact labeled evidence, with unmodified RGB samples enlarged by nearest neighbor."""
from compare import root,ref
import json,sys
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter,map_coordinates
out=root/'artifacts'/sys.argv[1]
sources=[Image.open(p).convert('RGB') for p in [ref,out.parent/'base/browser.png',out/'browser.png',out/'difference-8x.png']]
regions=[
 ('West bank at the navigation corner', (0,775,57,837)),('Two blades above the account', (50,839,107,887)),
 ('Dew and the bottom seam',(409,981,466,1024)),('Lower-right corner of the frame',(1434,964,1491,1017)),
 ('Cloud behind the compass',(61,325,118,381)),('End of the inner glint',(312,16,369,67)),
 ('Toolbar photo and corner',(495,191,552,231)),('Feather cutout',(125,747,182,788))]
dest=out/'proof'
def picture(name,regions,scale):
 font=lambda s:ImageFont.truetype('DejaVuSans.ttf',s)
 width=max(X-x for _,(x,y,X,Y) in regions)*scale+8
 height=sum((Y-y)*scale+36 for _,(x,y,X,Y) in regions)+51
 page=Image.new('RGB',(4*width,height),'#102137');draw=ImageDraw.Draw(page)
 for i,title in enumerate(['Target','Before fix4','Current Chromium','Current error ×8']):
    draw.text((9+i*width,10),title,font=font(18),fill='#aff0ff')
 t=40
 for label,(x,y,X,Y) in regions:
    arr=[im.crop((x,y,X,Y)) for im in sources]
    ref,old,actual=[np.array(i,dtype=float) for i in arr[:3]]
    d=abs(ref-actual)
    draw.text((8,t),f'{label}      ({x}, {y})   {scale}×      mean {abs(ref-old).mean():.2f} → {d.mean():.2f}      peak {int(d.max())}',font=font(17))
    t+=29
    for j,i in enumerate(arr):
        page.paste(i.resize(((X-x)*scale,(Y-y)*scale),Image.Resampling.NEAREST),(j*width+4,t))
    t+=(Y-y)*scale+7
 page.save(dest/name)
picture('remaining.png',regions,6)
picture('summary.png',[
 ('Left bank',(0,775,57,811)), ('Account',(50,855,107,890)),
 ('Compass',(59,337,116,377)), ('Feed corner',(381,969,438,1011)),
 ('Toolbar',(495,195,552,234))],4)
picture('grass-detail.png',[
 ('Left edge',(0,696,96,819)),('Account and direction of the leaves',(39,822,135,907)),('Bottom',(106,964,202,1024)),
 ('Under the right sidebar',(1224,950,1320,1024)),('Right margin',(1439,767,1535,889))],4)
# Is there a residual uniform shift or camera focus error? These trials
# operate on the offline browser capture. They never feed the renderer.
A,_,B=[np.array(i,dtype=float) for i in sources[:3]]
H=B-gaussian_filter(B,(1.45,1.45,0))
fits={}
for label,(x,y,X,Y) in regions:
 yy,xx=np.mgrid[y:Y,x:X]
 def render(delta):
    u,v,boost=delta
    q=[yy+v,xx+u]
    return np.stack([map_coordinates(B[:,:,i],q,order=1,mode='nearest') for i in range(3)],axis=-1)+boost*H[y:Y,x:X]
 def f(delta):return (render(delta)-A[y:Y,x:X]).ravel()
 z=least_squares(f,[0.,0.,0.],bounds=([-.8,-.8,-.6],[.8,.8,.6]))
 rms=lambda q:float(np.sqrt(np.mean(q*q)))
 fits[label]=dict(shift=z.x[:2].tolist(),highFrequencyGain=float(z.x[2]),currentRMS=rms(f([0,0,0])),bestTrialRMS=rms(z.fun))
(dest/'camera.json').write_text(json.dumps(fits,indent=2))
# Search is displayed at the old and new focus states with an identical query.
photos=[out.parent/'base/typed.png',out/'focus/sky-idle.png',out/'focus/sky-typed.png',out/'focus/white-typed.png']
if all(p.exists() for p in photos):
 sheet=Image.new('RGB',(740,4*166),'#102137')
 draw=ImageDraw.Draw(sheet)
 for i,(p,caption) in enumerate(zip(photos,['Saved page   /   focused','Updated page   /   idle','Updated page   /   focused','Updated page   /   white background'])):
    draw.text((15,i*166+6),caption,font=ImageFont.truetype('DejaVuSans.ttf',17))
    sheet.paste(Image.open(p).resize((740,134),Image.Resampling.NEAREST),(0,i*166+32))
 sheet.save(dest/'search-focus.png')

