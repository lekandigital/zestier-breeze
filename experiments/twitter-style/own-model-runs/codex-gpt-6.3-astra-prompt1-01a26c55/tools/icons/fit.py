"""Measure optional position, size and spread adjustments with fixed vector glyphs.
Fits only four geometry parameters and the antialias filter width per symbol.
"""
from check import REGIONS, ROOT, REF, load_rgb
import cv2
import numpy as np
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
import cairo
from scipy.optimize import minimize
from xml.etree import ElementTree as et
def geometry():
    tree=et.parse(ROOT / 'public/icons.svg')
    for e in tree.iter():
        e.attrib.pop('filter',None)
    return Rsvg.Handle.new_from_data(et.tostring(tree.getroot()))
def render(doc,x,y,w,h,scale=8):
    canvas=cairo.ImageSurface(cairo.FORMAT_ARGB32,w*scale,h*scale)
    ctx=cairo.Context(canvas)
    ctx.scale(scale,scale)
    ctx.translate(-x,-y)
    view=Rsvg.Rectangle()
    view.x=view.y=0
    view.width=1535
    view.height=1024
    doc.render_document(ctx,view)
    canvas.flush()
    return np.frombuffer(canvas.get_data(),dtype=np.uint8).reshape(h*scale,w*scale,4)[:,:,3].astype(np.float32)/255
def main():
    cv2.setNumThreads(1)
    doc=geometry()
    reference=load_rgb(REF)
    S=6
    for tag,cx,cy,w,h,col in REGIONS:
        x0,y0=cx-w//2,cy-h//2
        roi=np.s_[y0:y0+h,x0:x0+w]
        ref=reference[roi][:,:,0]
        base=np.array(list(bytes.fromhex(col)),dtype=np.float32)[0]
        fg=245 if base<130 else (18 if tag in ['photo','blank','poll','smile','calendar','pin','globe','down'] else 57)
        if tag in ['blank','globe']:continue
        # Measure horizontal and vertical contrast from each symbol's unmarked edges.
        lin=np.linspace(0,1,w).astype(np.float32)
        if tag in ['gear','more','profile','side-down']:
            lin[:]=.5
        bg=ref[:,0:1]*(1-lin)+lin*ref[:,-1:]
        obs=((ref-bg)/(fg-bg)).clip(0,1).astype('float32')
        supersampled=render(doc,x0,y0,w,h,S)
        Y,X=np.indices(supersampled.shape,dtype=np.float32)
        Y=Y+0.5-h*S/2
        X=X+0.5-w*S/2
        def score(x):
            dx,dy,sw,sh,k=x
            tx=(X-dx*S)/(1+sw/w)+w*S/2-.5
            ty=(Y-dy*S)/(1+sh/h)+h*S/2-.5
            v=cv2.remap(supersampled,tx,ty,cv2.INTER_LINEAR)
            out=cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA)
            out+=k*cv2.Laplacian(out,cv2.CV_32F)
            return float(np.sum((out-obs)**2))
        x=[0.,0.,0.,0.,.055]
        fit=minimize(score,x,method='Powell',bounds=[(-.6,.6),(-.6,.6),(-1,1),(-1,1),(0,.15)],options={'xtol':.005,'ftol':.0005})
        print(f'{tag:12}  {score(x):6.2f} -> {fit.fun:6.2f}  dx dy dw dh lap',fit.x.round(3),flush=True)
if __name__=='__main__':
    main()
