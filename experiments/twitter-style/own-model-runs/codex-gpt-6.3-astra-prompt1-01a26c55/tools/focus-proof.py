"""Test whether high frequency differences come from a single optical spread.
Data only leaves this script as offline comparisons. No page files are written.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import cv2,sys,numpy as np,json
from scipy.optimize import minimize_scalar
root=Path(__file__).resolve().parents[1]
out=root/'artifacts'/sys.argv[1]
proof=out/'proof'
proof.mkdir(exist_ok=True)
a,b=[np.asarray(Image.open(p).convert('RGB'),dtype=float) for p in (Path.home()/'aero-twitter-glass-lab/public/reference.png',out/'browser.png')]
cv2.setNumThreads(1)
def band(x,sigma):
    return x-cv2.GaussianBlur(x,(0,0),sigma,borderType=cv2.BORDER_REFLECT_101)
def rms(x):return (np.mean(x**2))**.5
def energy(x):return rms(band(x,1.6))
high=band(b,1.6)
regions=[
 ('West cloud',184,452,295,543,4),
 ('Left gap',39,834,150,885,4),
 ('Field',626,1003,737,1024,4),
 ('Leaf',1390,979,1475,1002,5),
 ('Navigation',328,21,379,75,7),
 ('X',72,576,105,610,10),
 ('Magnifier',1063,46,1099,78,10)]
s=Image.new('RGB',(1848,130+sum(82+(Y-y)*k for _,x,y,X,Y,k in regions)),'#0c2337')
d=ImageDraw.Draw(s)
font=lambda k:ImageFont.truetype('DejaVuSans.ttf',k)
d.text((14,8),'Optical focus study',font=font(23))
d.text((14,42),'Each test uses the same rendered pixels. The third and fourth columns change only the local high-frequency contrast. These are offline trials.',font=font(17))
for i,title in enumerate(['Target','Current render','Match target contrast','Minimize RGB error']):
    d.text((14+458*i,79),title,font=font(19),fill='#99e4ff')
metrics={}
top=110
for label,x,y,X,Y,k in regions:
    src,browser,h=[v[y:Y,x:X] for v in (a,b,high)]
    trial=lambda t:np.clip(browser+t*h,0,255)
    match=minimize_scalar(lambda t:(energy(src)-energy(trial(t)))**2,bounds=(-1,3),method='bounded').x
    l2=minimize_scalar(lambda t:rms(trial(t)-src),bounds=(-1,3),method='bounded').x
    results=[]
    for i,(t,img) in enumerate([(None,src),(0,browser),(match,trial(match)),(l2,trial(l2))]):
        z=14+458*i
        entry=dict(factor=t,highFrequencyRMS=energy(img),rmse=rms(img-src),mae=abs(img-src).mean())
        results.append(entry)
        text=label+'  '+str(k)+'×' if i==0 else 'MAE %.3f    RMSE %.3f'%(entry['mae'],entry['rmse'])
        d.text((z,top),text,font=font(16))
        d.text((z,top+25),'Fine contrast %.3f'%entry['highFrequencyRMS']+('    gain %+.2f'%t if t is not None else ''),font=font(15),fill='#badbef')
        chip=Image.fromarray(np.rint(img).astype('uint8'))
        s.paste(chip.resize((chip.width*k,chip.height*k),Image.Resampling.NEAREST),(z,top+51))
    metrics[label]=dict(region=[x,y,X,Y],target=results[0],render=results[1],matchingContrast=results[2],leastSquares=results[3])
    top+=(Y-y)*k+82
s.save(proof/'focus.png')
(proof/'focus.json').write_text(json.dumps(metrics,indent=2))
for name,z in metrics.items():
 print(name,[tuple(round(z[k][attr],3)for attr in ('highFrequencyRMS','rmse'))for k in ('target','render','matchingContrast','leastSquares')])

