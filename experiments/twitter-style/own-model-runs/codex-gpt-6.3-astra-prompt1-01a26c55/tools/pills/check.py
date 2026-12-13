"""Compare the rendered buttons, including the independent SVG overlays."""
from PIL import Image
import numpy as np
from pathlib import Path
import json,sys
root=Path('artifacts/pills')
def read(path):
    return np.array(Image.open(path).convert('RGB')).astype(float)
ref=read(Path.home()/'aero-twitter-glass-lab/public/reference.png')
dst=read(sys.argv[1])
out=root/sys.argv[2]
out.mkdir(parents=True,exist_ok=True)
def img(v):
    return Image.fromarray(np.clip(np.round(v),0,255).astype('uint8'))
for name,box,shape,icon in [
    ('home',(40,111,351,182),(196.,146.,118.,24.),(70,129,106,165)),
    ('post',(40,726,344,819),(192.,770.35,107.,30.),(137,752,176,787))]:
    x0,y0,x1,y1=box
    cx,cy,h,r=shape
    y,x=np.mgrid[y0:y1,x0:x1]+.5
    R,B=[im[y0:y1,x0:x1] for im in (ref,dst)]
    D=abs(R-B)
    d=r-np.hypot(np.maximum(0,abs(x-cx)-h),y-cy)
    pictogram=(x>icon[0])&(y>icon[1])&(x<icon[2])&(y<icon[3])
    regions={'all':d>-.7,'glass':(d>-.7)&~pictogram,'icon':pictogram,
             'bevel':(d>-.7)&(d<4),'interior':(d>=4)&~pictogram,
             'caps':(d>-.7)&(abs(x-cx)>h),'contact':(d<-.7)&(d>-5)}
    summary={}
    for k,area in regions.items():
        v=D[area]
        summary[k]=dict(mae=v.mean(),rmse=(v**2).mean()**.5,p99=np.percentile(v,99),max=v.max())
    print(name,[(k,round(v['mae'],3)) for k,v in summary.items()])
    (out/(name+'.json')).write_text(json.dumps(summary,indent=2))
    img(np.hstack([R,B])).save(out/(name+'-pair.png'))
    stack=img(np.vstack([R,B,D*5]))
    stack.resize((stack.width*4,stack.height*4),Image.Resampling.NEAREST).save(out/(name+'-zoom.png'))
    img((R+B)/2).save(out/(name+'-overlay.png'))
    img(R).save(out/(name+'-blink.png'),save_all=True,append_images=[img(B)],duration=540,loop=0)
