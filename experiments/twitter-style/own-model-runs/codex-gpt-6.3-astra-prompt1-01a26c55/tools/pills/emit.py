"""Compile the fitted blue control materials to readable fragment functions."""
import json
from pathlib import Path
src=Path('tools/pills/fitted')
def f(x): return ('%.6f'%x)
def v(a): return 'vec'+str(len(a))+'('+', '.join(map(f,a))+')'
def emit(name):
    post=name=='post'
    a=json.loads((src/(name+'.json')).read_text())
    def vals(k):return list(map(f,a[k]))
    l,t,r,b=vals('glass')
    l0,l1,l2,r0,r1,r2=vals('perspective')
    z=a['shadowColor']
    sx,sy0,sr,sl=vals('shadowAmbient')
    s0,s1,w0,w1,g0,g1,g2,g3=vals('roundingLight')
    tt,bt,tc,bc=vals('highlightTilt')
    h0=a['reflectGradient']
    A,B,C,D,E,F=vals('rounding')
    sy,sd,alpha,edge,ed,es=vals('shadow')[:6]
    k,m,n=vals('shadeTilt')
    sd0,sw,off,aa=vals('face')
    i,j,k1,m1,n1=vals('refraction')
    al,ar,wl,wr,tl,tr,bl,br=vals('rimAngle')
    spill='''    // The pale sky reflects onto the bevel over the green part of the wallpaper.
    under+=ppGlare(p,vec4(212.,736.3,39.,2.45),-.015,vec3(3.,5.,17.));
    under+=ppGlare(p,vec4(115.,739.0,31.,1.3),.012,vec3(-4.,-1.,-8.));
    under+=ppGlare(p,vec4(154.,807.,85.,4.3),-.005,vec3(-7.,-5.,-4.));
    under+=ppGlare(p,vec4(283.,805.,34.,3.),.01,vec3(-4.,-4.,-1.));
''' if post else '''    // A diffuse blue reflection cast by the raised glass on the navigation panel.
    under+=ppGlare(p,vec4(218.,117.,79.,2.1),-.012,vec3(-8.,0.,0.));
    under+=ppGlare(p,vec4(110.,174.4,36.,3.4),.013,vec3(16.,9.,3.));
    under+=ppGlare(p,vec4(176.,173.7,28.,3.4),-.01,vec3(1.,5.,3.));
'''
    out=f'''vec3 pp{name.title()}(vec2 p,vec3 bg){{
    const vec4 bounds={v(a['glass'])};
    vec2 delta=p-0.5*(bounds.xy+bounds.zw);
    float rad=0.5*(bounds.w-bounds.y);
    float h=0.5*(bounds.z-bounds.x)-rad;
    float ex=max(0.,abs(delta.x)-h);
    float X=delta.x/140., Y=delta.y/rad;
    float nx=min(1.,ex/rad),ny=clamp(Y,-1.,1.);
    bool L=delta.x<0.;
    float diag=4.*nx*nx*ny*ny;
    float upper=smoothstep(0.,.78,-ny),lower=smoothstep(0.,.78,ny);
    float d=rad-length(vec2(ex,delta.y))+(L ? {A}:{B})*nx+(L ? {C}:{D})*nx*ny+(L ? {E}:{F})*diag;
    d+=diag*((L ? {l0}:{r0})*ny+(L ? {l1}:{r1})*ny*ny+(L ? {l2}:{r2})*ny*ny*ny);
    if(d < -20.) return bg;
    // Soft contact and narrow dark seam underneath the lens.
    float ds=max(0.,length(vec2(ex,delta.y-{sy}))-rad);
    float shade=({alpha}+({k})*X+({m})*ny+({n})*X*X)*ppG(ds/{sd})+{edge}*ppG((d+{ed})/{es});
    vec3 under=mix(bg*255.,{v(a['shadow'][6:])},shade*(1.-smoothstep(14.,20.,-d)));
    under+=upper*ppG((d+{f(z[0])})/{f(z[1])})*({v(z[2:5])}+X*{v(z[5:])}+X*X*vec3({sx},{sy0},{sr})*64.);
    under+=lower*({sl})*ppG((d+3.)/4.)*(vec3(25.,90.,67.)-bg*255.);
{spill}    if (d < -5.) return under/255.;
    // Base tint and curved studio lighting.
    vec3 c={v(a['body'])}+X*{v(a['xTint'])}+Y*{v(a['yTint'])}
          +X*Y*{v(a['crossTint'])}+Y*Y*{v(a['bowl'])}
          +Y*Y*Y*{v(a['curvature'])}+X*X*{v(a['sideTint'])};
    c+={f(a['transmission'][0])}*(bg*255.-{v([81.,164.,102.] if post else [16.,133.,220.])});
'''
    for k0 in ('leftLight','rightLight','sky','foot','fill','rightEnd','leftEnd','rightCaustic','leftReflection','rightReflection'):
        z=a[k0]
        out+=f'    c+=ppGlare(p,{v(z[:4])},{f(z[4])},{v(z[5:])}); // {k0}\n'
    if not post:
        z=a['reflection']
        out+=f'''    float cutoff={f(z[0])}+({f(z[1])})*X+({f(z[2])})*X*X+({f(h0[4])})*X*X*X+({f(h0[5])})*X*X*X*X;
    float fade={f(z[3])}*max(.32,1.+({f(h0[3])})*X);
    c+=smoothstep(-fade,fade,cutoff-p.y)*({v(z[4:])}+X*{v(h0[:3])});
'''
    out+=f'''    c=clamp(c,{f(a['saturation'][0])},255.);
    c+=(({i})*upper+({j})*nx+({k1})*lower+({m1})*X+({n1})*ny)*ppG((d-{sd0})/{sw})*(vec3(6.,151.,247.)-c);
    c=mix(under,c,smoothstep(({off})-{aa},({off})+{aa},d));
    // Project specular bands along the normal of the polished bevel.
    float shift=(L ? {al}:{ar})*diag;
    float width=1.+(L ? {wl}:{wr})*diag;
    float gain=1.+diag*((L ? {tl}:{tr})*upper+(L ? {bl}:{br})*lower);
    shift+=(L ? {s0}:{s1})*nx*ny;
    width*=1.+(L ? {w0}:{w1})*nx*ny;
    gain+=nx*((L ? {g0}:{g1})*ny+(L ? {g2}:{g3})*ny*ny);
    float q=d-shift;
    float upperD=q-({tt})*X-({tc})*X*X;
    float lowerD=q-({bt})*X-({bc})*X*X;
'''
    for k0 in ('topMain','topInner','bottomMain','bottomInner','lowerSpread','sideRim','edgeGlow','topFilm','bottomFilm'):
        z=a[k0]; side='upper' if k0.startswith('top') else 'lower'
        if k0 in ('sideRim','edgeGlow'):side='(1.-upper-lower)'
        line='upperD' if k0.startswith('top') else 'lowerD'
        out+=f'    c+={side}*gain*ppG(({line}-({f(z[0])}))/max(.20,{f(z[1])}*width))*({v(z[2:5])}+X*{v(z[5:])}); // {k0}\n'
    out+='    vec2 bevel=vec2(p.x,d);\n'
    for k0 in ('topArcL','topArcR','bottomArcL','bottomArcR','topFlareL','topFlareR','bottomFlareL','bottomFlareR','topRayL','topRayR','topRaySide','bottomRayL','bottomRayR','bottomTint','topBright','topDim','topCool'):
        if k0 not in a:continue
        z=a[k0]; side='upper' if k0.startswith('top') else 'lower'
        out+=f'    c+={side}*ppGlare(bevel,{v(z[:4])},{f(z[4])},{v(z[5:])}); // {k0}\n'
    return out+'    return clamp(c/255.,0.,1.);\n}\n'
out='''// Blue navigation lenses generated by tools/pills/emit.py, colors in sRGB.
float ppG(float t){ return exp(-.5*t*t); }
vec3 ppGlare(vec2 p,vec4 spot,float tilt,vec3 intensity){
    vec2 z=p-spot.xy;
    z.y-=z.x*tilt;
    z/=spot.zw;
    return intensity*exp(-.5*dot(z,z));
}
'''
out+=emit('home')+emit('post')+'''vec3 action(vec2 p,vec3 c,bool tweet) {
    if(tweet) return ppPost(p,c);
    return ppHome(p,c);
}
'''
Path('public/pills.glsl').write_text(out)
