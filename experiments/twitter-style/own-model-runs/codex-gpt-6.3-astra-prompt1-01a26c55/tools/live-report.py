"""Check optical response and create review sheets outside the served tree."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]/'artifacts/fix1'
def read(name):
    return json.loads((root/(name+'.json')).read_text())
def photo(name):
    with Image.open(root/(name+'.png')) as im:
        return im.convert('RGB')
def sheet(rows, filename, cols=2, width=550, height=345):
    out=Image.new('RGB',(cols*width,((len(rows)+cols-1)//cols)*(height+29)),'#141e2e')
    draw=ImageDraw.Draw(out)
    font=ImageFont.truetype('DejaVuSans.ttf',15)
    for i,name in enumerate(rows):
        x,y=i%cols*width,i//cols*(height+29)
        im=photo(name)
        draw.text((x+8,y+4),name+'    '+str(im.width)+' × '+str(im.height),'white',font=font)
        im.thumbnail((width-10,height-3),Image.Resampling.LANCZOS)
        out.paste(im,(x+(width-im.width)//2,y+26+(height-im.height)//2))
    out.save(root/(filename+'.png'))

# Interior samples avoid the white specular lines, glyphs and separators.
samples={
 'outside':(368,115,7,270),'frame':(480,51,195,29),'nav':(135,222,155,337),
 'home':(166,135,104,20),'compose':(137,755,99,27),'account':(151,913,114,54),
 'profile':(62,917,47,30),'composer':(476,125,400,56),'feed':(544,441,400,66),
 'avatar':(436,309,27,25),'search':(1115,55,200,16),'gear':(1431,51,7,10),
 'sidebar':(1172,452,217,58),'card':(1286,213,80,60),'square':(1156,216,79,67),
 'lower':(1158,869,256,70),'bubble':(1504,364,15,12)
}
images=[np.array(photo('native/'+name),dtype=np.int16) for name in ['black','white','checker']]
optics={}
for name,(x,y,w,h) in samples.items():
    dark,light,board=[im[y:y+h,x:x+w] for im in images]
    response=float(np.mean(light-dark))
    contrast=float(np.std(board.mean(2)))
    optics[name]=dict(bounds=[x,y,w,h],whiteMinusBlack=response,checkerStdDev=contrast)
    assert response>0 and contrast>0,name
c=[optics[n]['checkerStdDev'] for n in ['outside','nav','sidebar','feed']]
assert all(a>b for a,b in zip(c,c[1:])),c

cases=['native','mac-size','retina','portrait','phone','small','wide']
report={'nativeVsBefore':read('native/parity'),'optics':optics}
for name in cases:
    status=read(name+'/log')['status']
    report[name]={k:status[k] for k in ['width','height','dpr','glError']}
    if name in ['native','mac-size']:
        report[name]['inputs']=read(name+'/input')
        perf=read(name+'/performance')
        report[name]['video']={k:v for k,v in perf.items() if type(v)!=list}
        assert photo(name+'/browser').tobytes()==photo(name+'/clean-reload').tobytes()
        report[name]['reloadDifferentPixels']=0
for name in ['native','mac-size']:
    if (root/'continuous'/name/'performance.json').exists():
        perf=read('continuous/'+name+'/performance')
        report[name]['continuousVideo']={k:v for k,v in perf.items() if type(v)!=list}
for name in ['host','host-mac-size']:
    if (root/name/'report.json').exists():
        report[name]=read(name+'/report')
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
sheet([n+'/browser' for n in cases]+['portrait/color'],'sizes',height=310)
sheet(['native/'+n for n in ['black','white','checker','color','dropped-image','dropped-video']],'backgrounds')
sheet(['mac-size/'+n for n in ['browser','checker','dropped-video','dropped-video-next']],'large',width=645,height=365)
sheet(['native/side'],'comparison',cols=1,width=1400,height=480)
for n in cases:
    im=photo(n+'/browser')
    im.thumbnail((1800,1024) if n in ['native','mac-size'] else (1280,800),Image.Resampling.LANCZOS)
    im.save(root/n/'fit.png')
print('Compared 17 material samples and wrote',root/'report.json')

