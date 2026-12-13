"""Pixel parity and optical checks for the live header controls."""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fix2 import output, sources, sizes

def load(folder,name):
    with Image.open(folder/(name+'.png')) as im:
        return im.convert('RGB')

def rgb(im):
    return np.asarray(im,dtype=np.int16)

def summary(folder):
    timing=json.loads((folder/'performance.json').read_text())
    return {k:v for k,v in timing.items() if type(v)!=list}

def lens_sheet(out,rows,label,width=904,columns=1):
    im0=rows[0][1]
    height=round(width*im0.height/im0.width)
    stride=height+30
    sheet=Image.new('RGB',((width+8)*columns,stride*len(rows)), '#142337')
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('DejaVuSans.ttf',15)
    for i,(name,*photos) in enumerate(rows):
        draw.text((7,i*stride+4),name,fill='white',font=font)
        for j,im in enumerate(photos):
            sheet.paste(im.resize((width,height),Image.Resampling.LANCZOS),(4+(width+8)*j,i*stride+26))
    sheet.save(out/(label+'.png'))

def compare(case):
    w,h,dpr=sizes[case]
    s=min(w/1535,h/1024)*dpr
    left,top=(w*dpr-s*1535)/2,(h*dpr-s*1024)/2
    def xy(x,y):
        return round(x*s+left),round(y*s+top)
    prior=output/'before'/case
    after=output/'final'/case
    box=(*xy(1024,25),*xy(1478,103))
    cbox=(*xy(1100,54),*xy(1350,73))
    gear=(*xy(1420,59),*xy(1424,68))
    report={'size':[w,h,dpr],'wallpaper':{},'live':{}}
    images={}
    old={}
    baseline=load(prior,'browser')
    for name in ['browser','after-escape','reload']+sources:
        im=load(after,name)
        assert im.size==baseline.size==(w*dpr,h*dpr)
        default=name not in sources
        ref=baseline if default else load(prior,name)
        delta=np.abs(rgb(im)-rgb(ref))
        rows,cols=np.nonzero(np.any(delta,axis=2))
        if default:
            report['wallpaper'][name]=dict(changed=len(rows),maxChannel=int(delta.max()),
                sha256=hashlib.sha256((after/(name+'.png')).read_bytes()).hexdigest())
            assert not len(rows),(case,name,len(rows))
        else:
            # The old lens and jewel also cast shadows up to 13 units
            # beyond their surfaces. Check the full frame beyond both SDFs.
            x=(cols+.5-left)/s
            y=(rows+.5-top)/s
            search=np.hypot(np.maximum(0,abs(x-1220.5694)-153.4596),y-62.931)<34.25
            jewel=np.hypot((x-1435.214)*.956,y-63.066)<35.25
            outside=int(np.count_nonzero(~(search|jewel)))
            assert outside==0,(name,outside)
            assert search.any() and jewel.any()
            report['live'][name]=dict(otherChanged=outside,searchChanged=int(search.sum()),
                gearChanged=int(jewel.sum()),center=list(im.getpixel(xy(1215,62))),
                averageSearch=rgb(im.crop(cbox)).mean((0,1)).round(2).tolist(),
                averageGear=rgb(im.crop(gear)).mean((0,1)).round(2).tolist())
        old[name]=ref.crop(box)
        images[name]=im.crop(box)
    for name in ['averageSearch','averageGear']:
        colors={k:np.array(v[name]) for k,v in report['live'].items()}
        assert np.all(colors['white']>colors['black'])
        assert colors['red'][0]>max(colors['red'][1:])
        assert min(colors['yellow'][0:2])>colors['yellow'][2]
    for i in range(3):
        images['video-'+str(i)]=load(after,'video-'+str(i)).crop(box)
    def sample(image,area):
        a,b=xy(*area[:2])
        c,d=xy(*area[2:])
        return rgb(image)[b-box[1]:d-box[1],a-box[0]:c-box[0]].astype(float)
    def face(image):
        return sample(image,(1100,54,1350,73))
    video=[face(images['video-'+str(i)]) for i in range(3)]
    report['videoFrameChange']=[float(abs(a-b).mean()) for a,b in zip(video,video[1:])]
    assert max(report['videoFrameChange'])>0
    report['timing']=summary(after)
    stats=report['timing']
    assert stats['glError']==0 and stats['n']==240 and stats['fps']>23.8
    assert abs(stats['draws']-stats['videoCallbacks'])<=1
    report['checkerContrast']={k:float(face(c).mean(2).std()) for k,c in [
        ('before',old['checker']),('after',images['checker'])]}
    assert report['checkerContrast']['after']>report['checkerContrast']['before']
    if case=='native':
        under=load(prior,'under-checker').crop(box)
        report['checkerContrast']['underlying']=float(face(under).mean(2).std())
        assert report['checkerContrast']['after']<report['checkerContrast']['underlying']
        lens_sheet(after,[('Frame under the controls',under),('Previous controls',old['checker']),
            ('Clear controls',images['checker'])],'refraction')
        report['skyBodyMAE']=float(abs(face(images['browser'])-face(images['sky'])).mean())
    # Radial groups exclude the diagonal handle. Measure ring to surrounding
    # shadow contrast in sRGB luminance on the two brightest test swatches.
    yy,xx=np.indices((images['white'].height,images['white'].width))
    dx=(xx+box[0]+.5-left)/s-1080.045
    dy=(yy+box[1]+.5-top)/s-61.145
    r=np.hypot(dx,dy)
    sector=(dx<0)|(dy<0)
    report['magnifier']={}
    for name in ['white','yellow']:
        gray=rgb(images[name])@np.array([.2126,.7152,.0722])
        stroke=float(gray[(abs(r-7.226)<.43)&sector].mean())
        shadow=float(gray[(abs(r-8.95)<.40)&sector].mean())
        assert stroke>shadow
        report['magnifier'][name]={'stroke':stroke,'outerShadow':shadow}
    lens_sheet(after,[(label,images[k]) for k,label in [
       ('browser','Original wallpaper'),('sky','Clean sky through the live API'),('checker','Checkerboard'),
       ('white','White'),('black','Black'),('red','Red'),('yellow','Yellow'),('rainbow','Rainbow'),
       ('dropped-image','Image file')]],'lenses')
    lens_sheet(after,[(str(i+1)+'   Playing 1080p video',images['video-'+str(i)]) for i in range(3)],'video')
    lens_sheet(after,[(n.capitalize()+'     /     Saved build on left, updated on right',old[n],images[n])
        for n in ['rainbow','checker','red','yellow','white','black','sky']],'side',width=685,columns=2)
    return report

if __name__=='__main__':
    cases=sys.argv[1:] or ['native','mac-size']
    report={}
    for case in cases:
        data=compare(case)
        host=output/'final'/('host' if case=='native' else 'host-'+case)/'report.json'
        if host.exists():
            data['host']=json.loads(host.read_text())
        report[case]=data
        print(case,'wallpaper changed',data['wallpaper']['browser']['changed'],
              'other changed',sum(c['otherChanged'] for c in data['live'].values()),
              'checker',data['checkerContrast'],'magnifier',data['magnifier'],flush=True)
    (output/'final'/('report.json' if len(cases)==2 else cases[0]+'.json')).write_text(
        json.dumps(report,indent=2)+'\n')
