"""Offline optical parameter fitting for the small, layered glass controls.
Its output consists only of analytic shader functions and editable physical
parameters. The image inputs remain offline and have no runtime counterpart.
"""
from inspect_regions import root,ref,read,boxes,compare
bg=read(root/'artifacts/two/panels/browser.png')
img=read(root/'artifacts/three/browser.png')
import numpy as np
import cv2 as cv
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import minimize
import os
from pathlib import Path

# Initial estimates are rim centerlines in CSS coordinates. An ellipse has two
# radii. Capsules instead use the last radius for their semicircular endcaps.
seeds={
   'gear':(1435.26,63.04,22.76,21.55),
   'bell':(309.53,257.38,13.7,13.26),
   'arrow':(1421.18,793.41,18.08,17.56),
   'account':(87.04,936.32,30.51,30.55),
   'first':(451.73,323.94,30.03,30.21),
   'second':(451.73,457.51,30.09,30.49),
   'third':(451.73,627.38,30.05,30.38),
   'pale':(902.49,214.44,66.97,20.24),
   'blue':(1027.39,214.52,43.36,20.89),
}
anchors={'gear':(1435.39,63.17,22.72,21.64),'bell':(309.52,257.61,13.83,13.48),
         'arrow':(1421.12,793.35,18.13,17.63),'account':(87.02,936.34,30.65,30.63)}
avatars=('first','second','third')
pills=('pale','blue')
jewels=('gear','bell','arrow','account')
def dfield(name,x,y,rx,ry):
    if name in pills:
        return np.hypot(np.maximum(0,np.abs(x)-(rx-ry)),y)-ry
    return (np.hypot(x/rx,y/ry)-1)*ry

def falloff(v,sig=1): return np.exp(-.5*(v/sig)**2)
def cover(d):
    z=np.clip((.71-d)/1.42,0,1)
    return z*z*(3.-2.*z)
def vec(v):
    return 'vec'+str(len(v))+'('+','.join(fl(z) for z in v)+')'
def fl(s):
    return ('%.4f'%float(s)).rstrip('0') if abs(s)>.00005 else '0.'
def fit(name):
    x0,y0,w,h=boxes[name]
    row,col=np.mgrid[y0:y0+h,x0:x0+w]
    px,py=col.ravel()+.5,row.ravel()+.5
    rgb=ref[row,col].reshape(-1,3).astype('float64')
    base=bg[row,col].reshape(-1,3).astype('float64')
    # Estimate the pre-pass background for the shadow fit from the actual
    # earlier browser pass. The source is only a measurement, never exported.
    original=img[row,col].reshape(-1,3).astype('float64')
    cx,cy,rx,ry=seeds[name]
    outer=dfield(name,px-cx,py-cy,rx,ry)
    glyph=np.zeros(len(px),bool)
    if name=='gear': glyph=np.hypot(px-cx,py-cy)<11.65
    if name=='arrow': glyph=(abs(px-1421)<7.91)&(abs(py-794.5)<5.54)
    if name=='pale':
        glyph=(np.hypot(px-860.61,py-214.71)<10.4)|((abs(px-952)<6.21)&(abs(py-215.12)<3.9))
    good=(~glyph)&(outer<8.8)
    if name in jewels:
        cx,cy,rx,ry=anchors[name]
        dy=1.5 if name=='bell' else 3.3
        ds=dfield(name,px-cx,py-cy-dy,rx,ry)
        shadow=(.065 if name=='gear' else .138 if name=='account' else .144)*falloff(np.maximum(0,ds),1.84 if name=='bell' else 3.12)+.065*falloff(outer-1,.46)
        under=(original-shadow[:,None]*np.array([1.28,31.9,73.95]))/(1-shadow[:,None])
    elif name in pills:
        ds=dfield(name,px-cx,py-cy-2.5,rx,ry)
        shadow=.117*falloff(np.maximum(0,ds),2.94)+.093*falloff(outer-.69,.59)
        under=(original-shadow[:,None]*np.array([47.18,111.18,202.98]))/(1-shadow[:,None])
    else: under=original
    outside=(outer>1.5)
    base[outside]=under[outside]
    # Use aggregate differences between passes to refine the estimated color
    # at the exposed contact line. No residual field is used by the shader.
    adj=(under-bg[row,col].reshape(-1,3))[outside & (outer<4)].mean(0)
    base[~outside]+=adj
    av=name in avatars
    pill=name in pills
    tr=.045 if av else .11 if name=='account' else .075
    def solve(values,full=False):
        ox,oy,dx,dy,shear,corner,outerWidth,innerDist,innerWidth,edgeOffset,edgeWidth,aa=values
        cx,cy,rx,ry=np.array(seeds[name])+values[:4]
        x=(px-cx)/rx
        y=(py-cy)/ry
        t=np.clip(-y,0,1)
        b=np.clip(y,0,1)
        d=dfield(name,px-cx,py-cy,rx,ry)
        u=np.clip(x,-1,1)
        v=np.clip(y,-1,1)
        d+=u*v*shear+u*u*v*v*corner
        inside=cover(d-aa)
        weights=[]
        def add(key,term,reg=.22):weights.append((key,term,reg))
        add('1.',inside,.002)
        add('z.x',inside*x)
        add('z.y',inside*y)
        add('sq(z.y)',inside*y*y)
        add('sq(z.x)',inside*x*x)
        add('z.x*z.y',inside*x*y)
        if not av:
            add('z.y*sq(z.y)',inside*y**3)
            add('sq(sq(z.y))',inside*y**4)
            add('sq(sq(z.x))',inside*x**4)
        if name=='gear':
            add('glow(z,vec2(-.46,.05),vec2(.57,.42))',inside*falloff(x+.46,.57)*falloff(y-.05,.42))
            add('glow(z,vec2(.58,-.61),vec2(.39,.33))',inside*falloff(x-.58,.39)*falloff(y+.61,.33))
        if name=='arrow':
            add('glow(z,vec2(.18,.35),vec2(.44,.2))',inside*falloff(x-.18,.44)*falloff(y-.35,.2))
        if name=='second':
            add('band(z.y,-.74,.22)',inside*falloff(y+.74,.22))
        if name=='third':
            add('band(z.y,.58,.24)',inside*falloff(y-.58,.24))
        nbody=len(weights)
        line=falloff(d,outerWidth)
        edge=falloff(d-edgeOffset,edgeWidth)
        lip=falloff(d+innerDist,innerWidth)
        # Main rim, its contact line and the narrower internal reflection.
        add('rim',line)
        add('rim*t',line*t)
        add('rim*b',line*b)
        add('rim*u',line*u)
        add('rim*u*v',line*u*v,.7)
        add('contact',edge)
        add('contact*t',edge*t,.6)
        add('contact*b',edge*b,.6)
        add('lip',lip)
        add('lip*t',lip*t,.6)
        add('lip*b',lip*b,.6)
        if name=='account':
            # Pixel coverage of fine strokes varies subtly between cardinal and
            # diagonal normals around the ellipse.
            add('rim*sq(u*v)',line*(u*v)**2,.29)
            add('contact*sq(u*v)',edge*(u*v)**2,.38)
            add('lip*sq(u*v)',lip*(u*v)**2,.38)
            add('rim*sq(v)*u',line*v*v*u,.46)
            add('rim*sq(u)*v',line*u*u*v,.46)
            add('contact*u',edge*u,.44)
        if not av:
            add('lip*u',lip*u,.6)
            add('lip*u*v',lip*u*v,.65)
            if name in ('bell','gear','blue'):
                add('rim*t*t*t*t',line*t**4)
                add('lip*t*t*t*t',lip*t**4)
            if name in pills:
                add('lip*u*u*t',lip*u*u*t)
                add('lip*u*u*b',lip*u*u*b)
                add('rim*u*u*t',line*u*u*t)
            if name=='account':
                add('rim*sq(sq(b))',line*b**4,.68)
                add('rim*sq(sq(t))',line*t**4,.68)
                add('lip*sq(u)*v',lip*u*u*v,.68)
                add('band(d,-1.02,.45)*sq(u)',falloff(d+1.02,.45)*u*u,.59)
                add('band(d,-1.02,.45)*u',falloff(d+1.02,.45)*u,.59)
                for px0,py0,sx,sy in [(0.,-.93,.42,.18),(.72,-.53,.23,.19),(-.92,-.07,.08,.49),(-.21,.72,.31,.23)]:
                    add(f'glow(z,{vec((px0,py0))},{vec((sx,sy))})',falloff(x-px0,sx)*falloff(y-py0,sy),1.3)
            if name in ('arrow','account','gear'):
                add('lip*sq(u)',lip*u*u)
                add('rim*sq(u)',line*u*u)
            if name=='gear':
                # The milled setting ring has a second facet on its internal lip
                # and two distinct, off-axis strips of overhead illumination.
                def patch(cx,cy,sx,sy,reg=.52):
                    add(f'glow(z,{vec((cx,cy))},{vec((sx,sy))})',falloff(x-cx,sx)*falloff(y-cy,sy),reg)
                def facet(key,val,cx,cy,spread):
                    add(f'{key}*glow(z,{vec((cx,cy))},vec2({fl(spread)}))',val*falloff(x-cx,spread)*falloff(y-cy,spread),.59)
                add('band(d,-4.26,.71)*t*t',falloff(d+4.26,.71)*t*t)
                add('band(d,-1.06,.51)',falloff(d+1.06,.51))
                add('band(d,-1.06,.51)*u',falloff(d+1.06,.51)*u)
                add('band(d,-1.06,.51)*v',falloff(d+1.06,.51)*v)
                add('lip*b*b*b*b',lip*b**4)
                facet('lip',lip,-.54,-.74,.21)
                facet('lip',lip,-.88,-.16,.24)
                facet('lip',lip,.51,-.75,.16)
                facet('rim',line,.46,-.88,.15)
                facet('rim',line,-.58,-.84,.18)
                facet('rim',line,-.94,.21,.21)
                facet('contact',edge,.52,-.89,.18)
                patch(.47,-.807,.097,.075)
                patch(-.76,.422,.166,.15)
                patch(-.56,-.544,.29,.17)
                patch(-.5,.467,.316,.205)
                patch(.70,.179,.26,.256)
                patch(.42,.79,.083,.062)
                patch(-.36,.796,.16,.071)
                patch(.965,-.291,.16,.24)
                patch(.982,.34,.17,.25)
                add('lip*glow(z,vec2(.52,-.71),vec2(.19,.16))',lip*falloff(x-.52,.19)*falloff(y+.71,.16))
                add('glow(z,vec2(.53,-.697),vec2(.126,.057))',falloff(x-.53,.126)*falloff(y+.697,.057))
                add('glow(z,vec2(-.55,-.72),vec2(.19,.089))',falloff(x+.55,.19)*falloff(y+.72,.089))
            if name=='blue':
                sides=falloff(np.abs(x)-.76,.126)
                add('lip*b*gauss(abs(z.x)-.76,.126)',lip*b*sides)
                add('rim*b*gauss(abs(z.x)-.76,.126)',line*b*sides)
            if name=='arrow':
                add('glow(z,vec2(-.465,-.766),vec2(.143,.097))',falloff(x+.465,.143)*falloff(y+.766,.097))
                add('glow(z,vec2(.377,-.791),vec2(.136,.085))',falloff(x-.377,.136)*falloff(y+.791,.085))
            if name=='bell':
                add('lip*glow(z,vec2(-.16,-.84),vec2(.35,.17))',lip*falloff(x+.16,.35)*falloff(y+.84,.17))
            for sig in ([1.68,4.34] if name!='bell' else [1.35,2.5]):
                shade=falloff(np.maximum(d,0.),sig)*(1-inside)
                key='gauss(max(0.,d),'+fl(sig)+')*(1.-a)'
                add(key,shade,.7)
                add(key+'*v',shade*v,.7)
                if name=='account':add(key+'*u',shade*u,.7)
        terms=np.array([q[1] for q in weights])
        ridge=np.array([q[2] for q in weights])**2
        source=base*(1.-(1.-tr)*inside[:,None])
        goal=rgb-source
        matrix=terms[:,good]
        params=np.linalg.solve(matrix@matrix.T+np.diag(ridge),matrix@goal[good])
        approximation=source+terms.T@params
        err=approximation.clip(0,255)-rgb
        if not full:
            return np.sqrt((np.sum(err[good]**2)+np.sum(ridge[:,None]*params**2))/good.sum())
        text=[]
        def out(v):text.append('  '+v)
        if name in jewels:
            shift=np.array([cx,cy,rx,ry])-np.array(anchors[name])
            assert max(abs(shift))<1.6,shift
            out(f'center+={vec(shift[:2])}; radius+={vec(shift[2:])};')
        elif av:
            out(f'vec2 center=vec2({fl(cx)},y+({fl(oy)})), radius={vec([rx,ry])};')
        else:
            out(f'vec2 center={vec((cx,cy))}, radius={vec((rx,ry))};')
        out('vec2 z=(p-center)/radius;')
        out('float u=clamp(z.x,-1.,1.), v=clamp(z.y,-1.,1.);')
        if name in pills: out('float d=rr(p,vec4(center-radius,center+radius),radius.y);')
        else: out('float d=(length(z)-1.)*radius.y;')
        out(f'd+=u*v*({fl(shear)}+u*v*({fl(corner)}));')
        out('if(d>'+('2.3' if av else '12.')+')return c;')
        out('float t=max(0.,-v), b=max(0.,v);')
        out(f'float a=cover(d-({fl(aa)}));')
        out(f'float rim=gauss(d,{fl(outerWidth)}), lip=band(d,-{fl(innerDist)},{fl(innerWidth)}), contact=band(d,{fl(edgeOffset)},{fl(edgeWidth)});')
        out('// Transmitted color and smoothly varying reflection.')
        out('vec3 color='+vec(params[0])+';')
        for k,(key,_,reg) in enumerate(weights[1:],1):
            if k==nbody:
                out(f'color=mix(c*255.,color+{fl(tr*255)}*c,a);')
                out('// Light on the outer bead, inner lip and cast shadow.')
            if np.max(np.abs(params[k]))>.21:
                out('color+='+vec(params[k])+'*('+key+');')
        out('return clamp(color/255.,0.,1.);')
        print(name,'x,y,rx,ry',np.array([cx,cy,rx,ry]).round(3),'other coefficients',values[4:].round(3),'mask MAE',np.mean(np.abs(err[good])).round(2),'p95',np.percentile(np.abs(err[good]),95).round(2),'max',np.max(np.abs(err[good])).round(1),flush=True)
        approximation=approximation.clip(0,255)
        approximation[glyph]=original[glyph]
        return (name,'\n'.join(text),approximation.reshape(h,w,3))
    initial=np.array([0,0,0,0,0,0,.45,1.3 if av else 1.9,.53,.93,.54,.0])
    bounds=[(-.67,.67)]*4+[(-.34,.34),(-.91,.91),(.28,.72),(.82,2.85),(.32,.97),(.58,1.43),(.26,.82),(-.4,.49)]
    result=minimize(solve,initial,method='L-BFGS-B',bounds=bounds,options=dict(maxiter=70,ftol=2e-8,eps=.00015))
    return solve(result.x,True)

def write(entries):
    fragments={}
    preview=img.copy()
    for name,source,rgb in entries:
        x,y,w,h=boxes[name]
        preview[y:y+h,x:x+w]=rgb
        fragments[name]=source
    compare(preview,'fit')
    out=['''// Small glass surfaces. The broad reflection is a low-order color gradient
// in local coordinates. Distances for the rims and contact shadows are CSS
// pixels. Prismatic edge terms use display-encoded RGB units (0 to 255).
// Refit offline with tools/small/fit.py and inspect artifacts/small/fitted.glsl.''']
    for sig,var,keys in [('avatar(vec2 p,vec3 c,float y,int idx)','idx',avatars),('frostedPill(vec2 p,vec3 c,bool blue)','blue',pills),('jewel(vec2 p,vec3 c,vec2 center,vec2 radius,int type)','type',jewels)]:
        out.append('vec3 '+sig+'{')
        for i,n in enumerate(keys):
            test='!blue' if var=='blue' else var+'=='+str(i)
            out.append(' // '+n)
            out.append((' if('+test+')' if i<len(keys)-1 else ' ')+'{')
            out.append(fragments[n])
            out.append(' }')
        out.append('}')
    (root/'artifacts/small/fitted.glsl').write_text('\n'.join(out)+'\n')

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        write(list(pool.map(fit,seeds)))
