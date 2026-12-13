from PIL import Image, ImageDraw, ImageFilter
import numpy as np
D='/Users/lekan/Dev/aero-glass-demo-2026-12-09/'
OUT='/private/tmp/claude-501/s/684658851591/scratchpad/review/'
def load(f): return Image.open(D+f).convert('RGB')
def label(im, text):
    d=ImageDraw.Draw(im); d.rectangle([0,0,8*len(text)+6,14],fill=(0,0,0)); d.text((3,1),text,fill=(255,255,0)); return im
def pair(a,b,box,z,name,stack='v',la='REF',lb='DEMO',resample=Image.NEAREST, extra=None):
    x0,y0,x1,y1=box
    ims=[]
    for im,l in [(a,la),(b,lb)]+([extra] if extra else []):
        c=im.crop(box).resize((int((x1-x0)*z),int((y1-y0)*z)),resample)
        ims.append(label(c,l))
    w,h=ims[0].size
    n=len(ims)
    if stack=='v':
        out=Image.new('RGB',(w,h*n+4*(n-1)),(255,0,255))
        for i,c in enumerate(ims): out.paste(c,(0,i*(h+4)))
    else:
        out=Image.new('RGB',(w*n+4*(n-1),h),(255,0,255))
        for i,c in enumerate(ims): out.paste(c,(i*(w+4),0))
    out.save(OUT+name,quality=85)
    print(name,out.size)
