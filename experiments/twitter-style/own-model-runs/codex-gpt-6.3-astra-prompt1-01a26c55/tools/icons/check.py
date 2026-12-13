"""Compare the icon overlay at CSS size against the reference and captured PNG.
Only comparison reports go under artifacts/. The synthetic mode exercises
vector paths over flat representative backgrounds before browser integration.
"""
from pathlib import Path
import argparse
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts' / 'icons'
REF = Path.home() / 'aero-twitter-glass-lab/public/reference.png'

def load_rgb(path):
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(path)
    if image.shape[:2] != (1024,1535):
        raise ValueError("Full-size 1535 × 1024 screenshot required")
    return image[:,:,::-1].astype(np.float32)

def preview_svg():
    import gi
    gi.require_version('Rsvg','2.0')
    from gi.repository import Rsvg
    import cairo
    canvas = cairo.ImageSurface(cairo.FORMAT_ARGB32,1535,1024)
    # Older librsvg versions do not implement the feDropShadow shorthand.
    from xml.etree import ElementTree as et
    ns='{http://www.w3.org/2000/svg}'
    tree=et.parse(ROOT / 'public/icons.svg')
    for element in tree.iter(ns+'filter'):
        previous = 'SourceGraphic'
        for i,child in enumerate(list(element)):
            if child.tag!=ns+'feDropShadow': continue
            element.remove(child)
            et.SubElement(element,ns+'feGaussianBlur',{'in':previous,'stdDeviation':child.get('stdDeviation'),'result':'blur'})
            et.SubElement(element,ns+'feOffset',{'in':'blur','dx':child.get('dx'),'dy':child.get('dy'),'result':'offset'})
            et.SubElement(element,ns+'feFlood',{'flood-color':child.get('flood-color'),'flood-opacity':child.get('flood-opacity'),'result':'flood'})
            et.SubElement(element,ns+'feComposite',{'in':'flood','in2':'offset','operator':'in','result':'shadow'})
            result=f'layer{i}'
            et.SubElement(element,ns+'feComposite',{'in':previous,'in2':'shadow','operator':'over','result':result})
            previous=result
    doc=Rsvg.Handle.new_from_data(et.tostring(tree.getroot()))
    view=Rsvg.Rectangle()
    view.x=view.y=0
    view.width=1535
    view.height=1024
    doc.render_document(cairo.Context(canvas),view)
    canvas.flush()
    return np.frombuffer(canvas.get_data(),dtype=np.uint8).reshape(1024,1535,4).astype(np.float32)

# Region center, width, height, reference neutral sample color for the flat preview.
REGIONS = [
    ('bird',88,76,50,40,'51abe3'),
    ('home',88,146,36,32,'0762e4'),
    ('search-nav',88,202,34,34,'048fd9'),
    ('bell',88,257,32,34,'018cde'),
    ('message',88,313,32,30,'089ae2'),
    ('compass',88,369,32,32,'39aae5'),
    ('bookmark',88,426,30,34,'3dbbf3'),
    ('list',88,482,30,32,'5cbded'),
    ('people',88,537,34,30,'4db5e5'),
    ('x',88,592,34,32,'64c1dd'),
    ('profile',88,647,30,32,'7bcdd8'),
    ('more',88,702,34,32,'81c656'),
    ('feather',156,769,36,32,'0484d3'),
    ('gear',1436,63,28,28,'317bc7'),
    ('photo',519,214,26,26,'e5f1fb'),
    ('blank',569,214,26,26,'e4f0fa'),
    ('poll',619,214,26,26,'e4effb'),
    ('smile',669,214,26,26,'ddecfa'),
    ('calendar',719,214,26,26,'ddecfa'),
    ('pin',768,214,26,26,'ddecfa'),
    ('globe',861,215,22,22,'e0edfa'),
    ('down',952,215,14,12,'e0edfa'),
    ('reply',506,380,24,24,'f0f7fc'),
    ('repost',636,380,30,22,'e4f2fb'),
    ('like',765,380,26,22,'e5f3fc'),
    ('chart',899,380,24,22,'cce8fa'),
    ('upload',1042,380,26,22,'c5e5fa'),
    ('feed-more',1054,306,24,12,'d7edfb'),
    ('side-more',1424,349,24,12,'b8e2fa'),
    ('side-down',1421,794,18,16,'c0dfdb'),
    ('account',317,937,36,16,'559945'),
]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('capture',type=Path,nargs='?')
    ap.add_argument('label',nargs='?',default='preview')
    ap.add_argument('--scale',type=int,default=6)
    a=ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    reference=load_rgb(REF)
    if a.capture:
        rendered=load_rgb(a.capture)
    else:
        svg=preview_svg()
    grid=np.full((len(REGIONS)*42,156,3),33,dtype='uint8')
    for i,(tag,cx,cy,w,h,col) in enumerate(REGIONS):
        x0,y0=cx-w//2,cy-h//2
        roi=np.s_[y0:y0+h,x0:x0+w]
        ref=reference[roi]
        if a.capture:
            current=rendered[roi]
        else:
            premult=svg[roi]
            color=np.array(list(bytes.fromhex(col)),dtype=np.float32)
            current=premult[:,:,2::-1]+color*(1-premult[:,:,3:]/255)
        delta=np.abs(current-ref)
        r=np.mean(delta)
        maximum=np.max(delta)
        local=delta.mean(2)
        ny,nx=np.unravel_index(local.argmax(),local.shape)
        pos=(x0+nx,y0+ny)
        print(f'{tag:12} mean {r:5.2f}  p95 {np.percentile(delta,95):5.1f} max {maximum:5.1f} at {pos}  ref {ref[ny,nx].astype(int)}  out {current[ny,nx].astype(int)}')
        y=i*42+21-h//2
        for k,patch in enumerate((ref,current,delta*3)):
            x=k*52+26-w//2
            grid[y:y+h,x:x+w]=np.clip(patch,0,255)
    for j in range(0,len(REGIONS),7):
        block=grid[j*42:(j+7)*42]
        block=cv2.resize(block,None,fx=a.scale,fy=a.scale,interpolation=cv2.INTER_NEAREST)
        cv2.imwrite(str(OUT/f'{a.label}-{j//7}.png'), block[:,:,::-1])
if __name__=='__main__':
    main()
