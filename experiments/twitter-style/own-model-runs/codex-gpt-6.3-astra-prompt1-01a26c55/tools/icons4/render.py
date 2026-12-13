"""Offline procedural ink for Aero glyphs. All lengths are artboard pixels.
Every entry is a vector drawing and a compact description of its illumination.
Unedited glyphs, dividers and dots are retained from each existing atlas.
"""
from pathlib import Path
import json
import math
import cairo
from PIL import Image
import cv2 as cv
import numpy as np
HERE=Path(__file__).parent
cv.setNumThreads(1)
GRADIENTS={
    'url(#bird)':[(0,'#f9fcff'),(.28,'#fff'),(.7,'#e6effa'),(1,'#d1e0f4')],
    'url(#porcelain)':[(0,'#f6fafd'),(.23,'#fff'),(.66,'#ebf0fa'),(1,'#cbdcf3')],
    'url(#frost)':[(0,'#fafcfe'),(.2,'#fff'),(1,'#dceaf9')],
    'url(#blank)':[(0,'#edf4fa'),(.23,'#fff'),(.86,'#f8fafd'),(1,'#ebf3fb')]
}

def color(c):
    if c=='white':return 1.,1.,1.
    code=c.lstrip('#')
    if len(code)==3: code=''.join(t*2 for t in code)
    return tuple(v/255 for v in bytes.fromhex(code))

def paint(c,code):
    if code in GRADIENTS:
        x,y,z,w=c.path_extents()
        gradient=cairo.LinearGradient(0,y,0,w)
        for t,hexcolor in GRADIENTS[code]:gradient.add_color_stop_rgb(t,*color(hexcolor))
        c.set_source(gradient)
    else:c.set_source_rgb(*color(code))

def variable_stroke(c, info):
    """Ink an open pen path with a width at each Bézier joint."""
    def normal(start, end, radius):
        dx,dy=end[0]-start[0],end[1]-start[1]
        t=radius/max(.001,math.hypot(dx,dy))
        return dy*t,-dx*t
    def side(p,n,d=1):
        return p[0]+n[0]*d,p[1]+n[1]*d
    def edge(points):
        if len(points)==2:
            c.line_to(*points[-1])
        elif len(points)==3:
            (x,y),(u,v),(a,b)=points
            c.curve_to((x+2*u)/3,(y+2*v)/3,(a+2*u)/3,(b+2*v)/3,a,b)
        else:
            c.curve_to(*points[1],*points[2],*points[3])
    c.new_path()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    nodes=info['path']
    widths=info['widths']
    closed=nodes[-1][0]=='Z'
    for i,node in enumerate(nodes):
        if node[0]=='Z':
            break
        tip=node[-2:]
        r=widths[i]*.5
        if i:
            start=nodes[i-1][-2:]
            points=[start,*zip(node[1::2],node[2::2])]
            a=normal(start,points[1],widths[i-1]*.5)
            b=normal(points[-2],tip,r)
            if len(points)==3:
                middle=(.5*(a[0]+b[0]),.5*(a[1]+b[1]))
                normals=[a,middle,b]
            else:
                normals=[a,b] if len(points)==2 else [a,a,b,b]
            if info['cap']=='square':
                if i==1:
                    points[0]=side(points[0],(a[1],-a[0]))
                if i==len(nodes)-1:
                    points[-1]=side(points[-1],(-b[1],b[0]))
            outer=[side(p,n) for p,n in zip(points,normals)]
            inner=[side(p,n,-1) for p,n in zip(points,normals)][::-1]
            c.move_to(*outer[0])
            edge(outer)
            c.line_to(*inner[0])
            edge(inner)
            c.close_path()
        if closed or info['cap']=='round' or 0<i<len(nodes)-1:
            c.move_to(tip[0]+r,tip[1])
            c.arc(*tip,r,0,math.tau)
            c.close_path()
    paint(c,info['stroke'])
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)

def shape(c,info):
    if 'widths' in info:
        return variable_stroke(c,info)
    c.new_path()
    for op,*p in info['path']:
        if op=='M':c.move_to(*p)
        elif op=='C':c.curve_to(*p)
        elif op=='Q':
            x,y=c.get_current_point()
            u,v,a,b=p
            c.curve_to((x+2*u)/3,(y+2*v)/3,(a+2*u)/3,(b+2*v)/3,a,b)
        elif op=='L':c.line_to(*p)
        elif op=='Z':c.close_path()
        else:raise ValueError(op)
    if info['fill']!='none':
        paint(c,info['fill'])
        c.fill_preserve()
    if info['stroke']!='none':
        c.set_line_cap({'square':cairo.LINE_CAP_SQUARE, 'butt':cairo.LINE_CAP_BUTT}.get(info['cap'],cairo.LINE_CAP_ROUND))
        c.set_line_width(info['width'])
        paint(c,info['stroke'])
        c.stroke()

def soft(a,sx,sy=None):
    if sy is None:sy=sx
    return cv.GaussianBlur(a,(0,0),sigmaX=sx,sigmaY=sy,borderType=cv.BORDER_CONSTANT)

def shifted(a,dx,dy):
    h,w=a.shape
    return cv.warpAffine(a,np.array([[1,0,dx],[0,1,dy]],np.float32),(w,h))

class Renderer:

    def __init__(self,region,scale=1):
        name,x,y,w,h,_=region
        w+=8;h+=8
        self.w=w;self.h=h; self.s=scale
        self.hi=cairo.ImageSurface(cairo.FORMAT_ARGB32,w*6,h*6)
        self.c=cairo.Context(self.hi)
        self.c.scale(6,6);self.c.translate(w/2,h/2)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        self.c.set_tolerance(.025)
        self.rgba=np.frombuffer(self.hi.get_data(),np.uint8).reshape(h*6,w*6,4)
        self.v,self.u=np.meshgrid((np.arange(2*h,dtype='float32')+.5-h)/(h*.61),(np.arange(2*w,dtype='float32')+.5-w)/(w*.61),indexing='ij')
        self.v=np.clip(self.v,-1.,1.)
        self.u=np.clip(self.u,-1.,1.)
        u,v=self.u,self.v
        self.pressure=np.array([u,v,u*v,u*u-v*v,u*u+v*v-.6,u*(u*u-3*v*v),v*(3*u*u-v*v)])
        self.tilt=np.array([u,v,u*v,u*u-v*v,u*u+v*v-.6])
        if scale==1:self.tilt=self.tilt.reshape(5,h,2,w,2).mean((2,4))

    def render(self,info):
        w,h,s=self.w,self.h,self.s
        light=info['light']
        # A single ink also uses coverage directly. The original toolbar
        # model distinguishes blue strokes from their white inner fills.
        plain=light or 'ink' in info
        self.hi.flush()
        self.rgba.fill(0)
        self.hi.mark_dirty()
        for path in info['paths']:shape(self.c,path)
        self.hi.flush()
        # Start at 2x with 3x3 coverage. Hold the geometry and line shape
        # at fixed CSS coordinates when drawing on a high DPI display.
        src=cv.resize(self.rgba,(2*w,2*h),interpolation=cv.INTER_AREA).astype('float32')*.003921568627
        src[:,:,:3]=src[:,:,2::-1]
        m=info['material']
        u,v=self.u,self.v
        # A tapered nib, with direction-dependent pressure at the stroke edges.
        pressure=m['weight']+np.einsum('k,kij->ij',np.array([m[tag]for tag in ['east','south','twist','aspect','radial','trefoilX','trefoilY']],np.float32),self.pressure)
        if plain:
            src*=1+(pressure*(1.-src[:,:,3]))[:,:,None]
        else:
            ink=np.clip((src[:,:,3]-src[:,:,0])*1.09,0.,1.)
            color=np.array([.067,.38,.895,1.],np.float32)
            src+=(pressure*ink)[:,:,None]*(color-src)
        # Bidirectional optical filter, then mild local contrast recovery.
        sharp=1. if s==1 else .64
        src=soft(src,m['blurX']*2*sharp,m['blurY']*2*sharp)
        src=src+min(1.,sharp*1.2)*m['focus']*(src-soft(src,1.38*sharp))
        if 'relief' in m:
            # Directional nib cut and edge definition. The gradient comes from
            # our own path coverage and therefore stays attached to its outline.
            coverage=src[:,:,3] if plain else src[:,:,3]-src[:,:,0]
            dx=cv.Sobel(coverage,cv.CV_32F,1,0,scale=.125)
            dy=cv.Sobel(coverage,cv.CV_32F,0,1,scale=.125)
            slope=.5*cv.Laplacian(coverage,cv.CV_32F)
            taper=(m['relief']+m['towards']*u+m['below']*v)*slope
            cut=(dx*dx-dy*dy)*m['chisel']+dx*dy*(2*m['diagonal'])
            stroke=taper+cut
            if light:src+=stroke[:,:,None]
            elif plain:src+=stroke[:,:,None]*np.asarray(info['ink'],np.float32)
            else:
                src+=(stroke/np.maximum(.12,1-coverage))[:,:,None]*(color-src)
        src*=m['opacity']
        if s==1:src=cv.resize(src,(w,h),interpolation=cv.INTER_AREA)
        alpha=np.clip(src[:,:,3],0,1)
        rgb=src[:,:,:3]
        ink=alpha if plain else np.clip((alpha-rgb[:,:,0])*1.09,0.,1.)
        shade=np.einsum('k,kij->ij',np.array([m[tag] for tag in ['shadeX','shadeY','shadeXY','shadeAspect','shadeRadial']],np.float32),self.tilt)
        rgb+=np.array([m['r'],m['g'],m['b']],np.float32)*ink[:,:,None]
        rgb+=np.array([1.,.8,.56],np.float32)*(shade*ink)[:,:,None]
        # Keep color variation away from unpainted background. An edge wash
        # introduces a slightly cooler outline where coverage tapers off.
        rgb+=np.array([m['edgeR'],m['edgeG'],m['edgeB']],np.float32)*(ink*(1.-ink))[:,:,None]
        if 'hueX' in m:
            # Soft chromatic fringe and shallow reflected color in the inset.
            fine=soft(ink,.80*s)-ink
            rgb+=fine[:,:,None]*np.array([m['edgeContrast'],m['hueX'],m['hueY']],np.float32)
            if not light:
                facing=ink*(1.-ink)
                colorwash=np.einsum('k,kij->ij',np.array([m['washX'],m['washY']],np.float32),self.tilt[:2])
                rgb+=(facing*colorwash)[:,:,None]
        rgb=np.minimum(alpha[:,:,None],np.maximum(0.,rgb))
        bloom=soft(alpha,m['softness']*s)
        strength=m['spread']*shifted(bloom,m['offsetX']*s,m['offsetY']*s)
        if light:
            contact=soft(alpha,m['contactWidth']*s)
            strength+=m['contact']*shifted(contact,m['offsetX']*s*.4,m['contactY']*s)
            shade=np.array([.005,m['green'],m['blue']],np.float32)
        else:
            shade=1.
            if 'rimX' in m:
                # White bounce just outside the cobalt stamps. A compact
                # anisotropic lobe sharpens the crest of their diffuse bloom.
                beamX=np.maximum(0.,soft(ink,1.02*s,.36*s)-ink)
                beamY=np.maximum(0.,soft(ink,.36*s,1.02*s)-ink)
                strength+=(m['rimX']*beamX+m['rimY']*beamY)/s
        if 'ink' in info and s>1:
            strength*=.70
        strength=np.clip(strength,0.,1.)*(1-alpha)
        rgb+=strength[:,:,None]*shade
        alpha=alpha+strength
        if 'pigment' in m:
            # Slight blue-gray penumbra behind the action ink, kept
            # independent of the much narrower white light around it.
            penumbra=soft(ink,m['radius']*s)
            penumbra=shifted(penumbra,m['shadeLiftX']*s,m['shadeLiftY']*s)
            amount=np.clip(penumbra*m['pigment'],0.,1.)*(1.-alpha)
            rgb+=amount[:,:,None]*np.asarray(info['ink'][:3],np.float32)
            alpha+=amount
        if 'accentShadow' in info:
            # Distinct contact reflection under the internal mark, such
            # as the three small inset dots in the More button.
            accent=info['accentShadow']
            self.rgba.fill(0)
            self.hi.mark_dirty()
            for part in info['paths'][1:]:shape(self.c,part)
            self.hi.flush()
            a=cv.resize(self.rgba[:,:,3],(w*s,h*s),interpolation=cv.INTER_AREA).astype('float32')/255.
            if 'contact' in accent:
                edge=soft(a,accent['softness']*s)
                edge=shifted(edge,accent['contactX']*s,accent['contactY']*s)
                edge=np.power(np.maximum(0.,edge),accent.get('falloff',1.))
                edge*=np.maximum(0.,accent['contact']+accent['slope']*self.tilt[0])/(s**.38)
            a=soft(a,accent['sx']*s,accent['sy']*s)
            a=shifted(a,accent['dx']*s,accent['dy']*s)
            a=np.clip(a*accent['density'],0.,1.)*(1-alpha)
            rgb+=a[:,:,None]*np.array([accent['r'],accent['g'],accent['b']],np.float32)
            alpha=alpha+a
            if 'contact' in accent:
                amount=np.clip(edge,0.,1.)*(1.-alpha)
                rgb+=amount[:,:,None]*np.array([.025,.15,.18],np.float32)
                alpha+=amount
        if 'reflected' in info:
            # Fresnel-like return light on the inside wall of a round stamp.
            light=info['reflected']
            r=np.hypot(self.tilt[0],self.tilt[1])
            band=np.exp(-.5*((r-light['distance'])/light['width'])**2)
            direction=light['gain']+light['east']*self.tilt[0]+light['south']*self.tilt[1]
            amount=np.clip(band*direction,0.,.24)*(1-alpha)
            rgb+=amount[:,:,None]
            alpha+=amount
        return rgb,alpha

    def stamp(self,info):
        rgb,a=self.render(info)
        rgba=np.concatenate((rgb/(np.maximum(1e-5,a)[:,:,None]),a[:,:,None]),2)
        return np.clip(np.rint(255*rgba),0,255).astype('uint8')


def export(records, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for scale,filename in ((1,'icons.png'),(2,'icons@2x.png')):
        atlas=np.array(Image.open(Path('public/assets')/filename).convert('RGBA'))
        for name,record in records.items():
            x,y,w,h=record['box']
            dx=w//2+4
            dy=h//2+4
            region=(name,x,y,w,h,None)
            stamp=Renderer(region,scale).stamp(record)
            atlas[(y-dy)*scale:(y+dy)*scale,(x-dx)*scale:(x+dx)*scale]=stamp
        Image.fromarray(atlas).save(dest/filename)

if __name__=='__main__':
    export(json.loads((HERE/'drawing.json').read_text()), Path('artifacts/fix4/glyphs'))
