"""Compare an actual Chromium screenshot to both search references offline.
Usage from project root: python3 -B tools/search/check.py <browser PNG> <tag>.
The full mockup is authoritative. The lossy enlargement is for optics only.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from skimage.metrics import structural_similarity
ref=Path.home()/'aero-twitter-glass-lab/public'
out=Path('artifacts/search')/sys.argv[2]
out.mkdir(exist_ok=True,parents=True)
def read(src):
    return np.asarray(Image.open(src).convert('RGB')).astype(float)
def img(a):
    return Image.fromarray(np.clip(np.round(a),0,255).astype('uint8'))
target=read(ref/'reference.png')
detail=read(ref/'reference-images/e7-glass-pill-search-bar.png')
actual=read(sys.argv[1])
assert actual.shape==target.shape==(1024,1535,3)
Y,X=np.mgrid[0:162,0:1024]
# Pixel-center index registration estimated with subpixel least squares.
ix=1034.124+X*.363891154; iy=34.07048+Y*.364903979
def magnified(raw):
    return np.stack([map_coordinates(channel[27:101,1027:1416],(iy-27,ix-1027),order=3) for channel in raw.transpose(2,0,1)],axis=-1)
img(np.vstack([detail,magnified(target),magnified(actual)])).save(out/'detail-target-browser.png')
reg=np.s_[34:93,1034:1407,:]
a,b=target[reg],actual[reg]
diff=np.abs(a-b)
y,x=np.mgrid[34:93,1034:1407]
mask=np.hypot(np.maximum(abs(x-1219.93)-153.2,0),y-62.54)
loupe=(x>=1069)&(x<=1093)&(y>=50)&(y<=74)
calc={}
luma=np.array([.2126,.7152,.0722])
def shape(region):
    delta=diff[region]
    grayShift=(b[region]-a[region])@luma
    def sharp(c):
        return np.mean(np.hypot(*np.gradient(c@luma))[region])
    return dict(mae=delta.mean(),rmse=np.sqrt(np.mean(delta**2)),p99=np.quantile(delta,.99),max=delta.max(),
         meanRGBShift=(b[region]-a[region]).mean(0).tolist(), lumaShift=grayShift.mean(),
         targetSharpness=sharp(a),browserSharpness=sharp(b))
for part,region in [('pill',mask<22),('interior',(mask<18)&~loupe),('rim',(mask>=18)&(mask<22)),('capLeft',(x<1067)&(mask<22)),('capRight',(x>1372)&(mask<22)),('magnifier',loupe),('surround',(mask>=22)&(mask<27))]:
    calc[part]=shape(region)
calc['ssim']=structural_similarity(a,b,channel_axis=2,data_range=255.)
calc['samplePoints']={}
for i,j in [(1110,42),(1110,62),(1215,42),(1215,62),(1215,80),(1215,83),(1340,62),(1340,83)]:
    calc['samplePoints'][f'{i},{j}']=[('#%02x%02x%02x'%tuple(map(int,arr[j,i]))) for arr in (target,actual)]
def peak(profile,start,end):
    k=start+np.argmax(profile[start:end])
    aa,bb,cc=profile[k-1:k+2]
    # A stronger secondary reflection can sit just beyond the outer edge.
    # Only interpolate a genuine local maximum with negative curvature.
    if aa>=bb or cc>=bb: return float(k)
    return k+0.5*(aa-cc)/(aa-2.*bb+cc)
def checkEdges(arr):
    c=arr@luma
    return {str(i):[peak(c[:,i],40,44),peak(c[:,i],81,85)] for i in (1090,1110,1215,1301,1340,1365)}
calc['peakRowsTarget']=checkEdges(target)
calc['peakRowsBrowser']=checkEdges(actual)
(out/'metrics.json').write_text(json.dumps(calc,indent=2))
print(sys.argv[2], [(k,round(v['mae'],3)) for k,v in calc.items() if type(v) is dict and 'mae' in v])
print(calc['samplePoints'])
comparison=img(np.concatenate([a,b],axis=1))
comparison.save(out/'side.png')
img((a+b)/2).save(out/'overlay.png')
img(diff).save(out/'abs.png')
img(6*diff).save(out/'amp.png')
seq=[img(row).resize((a.shape[1]*4,a.shape[0]*4),Image.Resampling.NEAREST) for row in [a,b,6*diff]]
img(np.vstack([np.asarray(row) for row in seq])).save(out/'zoom.png')
seq[0].save(out/'flip.png',save_all=True,append_images=seq[1:2],duration=600,loop=0)
for component,R in [('loupe',np.s_[15:42,34:61]),('left',np.s_[5:54,7:41]),('right',np.s_[5:54,-40:-8])]:
    tile=img(np.hstack([a[R],b[R],diff[R]*6]))
    tile.resize((tile.width*14,tile.height*14),Image.Resampling.NEAREST).save(out/(component+'.png'))

# Trace luminance at native pixel centers. Lines are for offline inspection only.
from PIL import ImageDraw, ImageFont
page=Image.new('RGB',(1500,1164),'#f5f7fa')
draw=ImageDraw.Draw(page)
def label(pos,text,size=16,color='#132a3c'):
    draw.text(pos,text,fill=color,font=ImageFont.load_default(size))
label((28,16),'Search glass     /     Luminance profiles',27)
label((940,23),'Full reference',17,'#1262b1')
label((1140,23),'Browser capture',17,'#c04e19')
chartDefs=[
    ('V',1054,36,90,'Left endcap'),
    ('V',1080,36,90,'Magnifier'),
    ('V',1110,36,90,'Upper left illumination'),
    ('V',1215,36,90,'Center'),
    ('V',1340,36,90,'Lower reflection'),
    ('V',1385,36,90,'Right endcap'),
    ('H',42,1038,1402,'Upper rim'),
    ('H',83,1038,1402,'Lower rim'),
    ('H',61,1040,1103,'Magnifier ring'),
    ('H',68,1068,1095,'Magnifier handle')]
for k,(dim,i,start,end,title) in enumerate(chartDefs):
    left=56+(k%2)*738
    top=96+(k//2)*218
    wid,hei=663,148
    axis='x' if dim=='V' else 'y'
    label((left,top-27),f'{title}     /     {axis} = {i}',16)
    draw.rectangle((left,top,left+wid,top+hei),fill='white')
    for q in (0,64,128,192,255):
        h=top+hei*(1-q/255.)
        draw.line((left,h,left+wid,h),fill='#d9e2eb')
        label((left-30,h-7),str(q),12,'#435a73')
    for tick in np.linspace(start,end,6).round().astype(int):
        u=left+wid*(tick-start)/(end-start)
        draw.line((u,top,u,top+hei),fill='#d9e2eb')
        label((u-10,top+hei+4),str(tick),12,'#435a73')
    for rgba,arr,width in (('#1262b1',target,3),('#e47b31',actual,1)):
        z=(arr[start:end+1,i] if dim=='V' else arr[i,start:end+1])@luma
        points=list(zip(np.linspace(left,left+wid,len(z)),top+hei-hei*z/255.))
        draw.line(points,fill=rgba,width=width)
        if len(z)<100:
            for u,h in points:
                draw.ellipse((u-1.7,h-1.7,u+1.7,h+1.7),fill=rgba)
page.save(out/'profiles.png')
