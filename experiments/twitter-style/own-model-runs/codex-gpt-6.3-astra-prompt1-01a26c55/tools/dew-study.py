"""Edit and measure last-plane speculars. Input guides describe illuminated blades, sunspots and bokeh in artboard space."""
from pathlib import Path
from PIL import Image
import numpy as np,json
from scipy.optimize import least_squares
from shutil import copytree
root=Path(__file__).resolve().parents[1]
out=root/'artifacts/fix3/dew'
stage=out/'public'
out.mkdir(exist_ok=True)
copytree(root/'public',stage,dirs_exist_ok=True)
before=np.asarray(Image.open(root/'artifacts/fix3/detail/browser.png').convert('RGB'),float)
target=np.asarray(Image.open(Path.home()/'aero-twitter-glass-lab/public/reference.png').convert('RGB'),float)
def sunlight(name,box,spots,drift=1.85):
    # Widths are axial and transverse radii. The fifth parameter is
    # the direction of the blade on which each reflection falls.
    x,y,X,Y=box
    yy,xx=np.mgrid[y:Y,x:X]+.5
    a,b=target[y:Y,x:X],before[y:Y,x:X]
    masked=np.zeros_like(xx,dtype=bool)
    guide=np.asarray(spots,float)
    for u,v,w,h,s in spots:
        masked |= ((xx-u)/w)**2+((yy-v-s*(xx-u))/h)**2 < 24
    x0=xx[masked][None]
    y0=yy[masked][None]
    def shape(l):
        u,v,w,h,s=l.T[:,:,None]
        return np.exp(-.5*(((x0-u)/w)**2+((y0-v-s*(x0-u))/h)**2)).T
    # Parameterize specular intensity, including a warm or cool cast.
    hues=np.array([[1,.78,.98],[1,.86,.13],[.48,.62,1.]])
    def intensity(g):
        return (g@hues)
    def err(k):
        q=k.reshape(-1,8)
        shift=q[:,:5]
        lobes=guide+shift*scale
        rgb=intensity(q[:,5:])
        e=shape(lobes)@rgb+b[masked]-a[masked]
        return np.r_[e.ravel(),shift.ravel()*7,q[:,5:].ravel()*.5]
    scale=np.array([drift,drift,.46,.46,.23])*np.c_[np.ones((len(guide),2)),guide[:,2:4],np.ones(len(guide))]
    q=np.zeros((len(guide),8))
    q[:,5]=15
    limit=np.repeat([[1.1,1.,1.,1.,1.,51,45,31]],len(q),axis=0)
    lo=-limit.copy()
    lo[:,5:]=0.
    o=least_squares(err,q.ravel(),bounds=(lo.ravel(),limit.ravel()),ftol=1e-5,max_nfev=45)
    q=o.x.reshape(q.shape)
    l=guide+q[:,:5]*scale
    rgb=intensity(q[:,5:])
    rows=np.c_[l,rgb]
    c=b.copy()
    c[masked]+=shape(l)@rgb
    print(name,'MAE',abs(b-a).mean(),abs(c-a).mean(),'RMSE',(np.mean((a-b)**2))**.5,(np.mean((a-c)**2))**.5)
    return [list(row.round(4))for row in rows if row[5:].max()>=5.]
bottom=sunlight('floor',(390,1002,1491,1024),[
 (411,1008,3.1,1.9,.83),(459,1011,2.41,2.1,-.61),(540,1013,5.7,2.25,.44),
 (685,1008,3.8,2.4,-.5),(699,1006,3.51,2.55,.26),(695,1021,2.56,4.1,.78),
 (774,1005,2.23,2.42,.62),(779,1012,2.93,1.29,.25),(791,1022,2.67,1.6,1.12),
 (832,1009,3.42,3.57,.05),(841,1011,2.55,3.8,.25),(860,1006,3.24,2.2,-.74),
 (954,1005,1.8,1.84,-.45),(1250,1015,4.36,1.38,.36),(1452,1016,5.2,1.47,1.2)])
west=sunlight('west',(0,740,27,840),[(13,762,2.6,2.3,.72),(3,789,2.7,1.3,.78),(10,802,1.3,5.3,.28),(19,805,1.15,1.34,1.1),(2,818,2.1,1.39,.85)])
east=sunlight('east',(1490,736,1535,1000),[(1516,768,3.8,2.8,1.12),(1522,839,1.21,1.17,.15),(1526,846,1.17,1.03,.2),(1511,869,2.7,1.29,-.61),(1499,861,2.5,1.36,.66),(1501,942,3.21,2.06,-.61),(1499,997,1.06,.85,.05)])
gap=sunlight('gap',(23,833,356,886),[(52,881,1.55,1.88,-.44),(64,869,1.08,3.7,-.6),(135.6,858.78,1.64,.95,.58),(146,846,2.7,1.92,.68),(195,850,1.93,3.4,-.92),(197,873,3.36,1.9,-.69),(220,883,2.24,8.12,-.35),(239,858,2.87,1.4,-.77),(244,850,1.15,.94,.71),(251,863,3.,1.23,.92),(259,881,2.4,3.3,1.24),(339,884,2.2,1.85,-.66)])
header=stage/'highlights.json'
s=header.read_text().rstrip()[:-1].rstrip()
for tag,lights in zip(['Foot','Shore','BankSun','GapSun'],[bottom,west,east,gap]):
    s+=',\n  "'+tag+'Light": [\n    '+',\n    '.join(json.dumps(l) for l in lights)+'\n  ]'
header.write_text(s+'\n}\n')
shader=stage/'accents.glsl'
s=shader.read_text()
s=s.replace('// The grass enters the three low bubbles from different directions.\n// The brighter blade tips and shaded reflections cross the lower rims.','''// A narrow curved wedge follows the lit rib of the far-right leaf.
vec3 leafFace(vec2 p,vec3 c) {
    vec2 q=p-vec2(1430.,987.);
    float v=q.y+.41*q.x-.003*q.x*q.x;
    float face=2.31+.048*q.x;
    float t=ramp(-32.,-12.,q.x)*ramp(19.,5.,q.x);
    float border=ramp(face+.8,face-.9,abs(v));
    float sky=t*border*(.13+.12*gauss(q.x-4.,4.9));
    vec3 grass=c-vec3(.092,.046,.067)*glow(p,vec2(1428.,988.),vec2(13.,5.));
    return mix(grass,vec3(.88,.932,.866),sky);
}
vec3 farDew(vec2 p,vec3 c){
    if(p.y>1002. && p.x>390. && p.x<1492.)c+=lights(vec3(0.),p,T_FootLight)/255.;
    if(p.x<27. && p.y>740. && p.y<840.)c+=lights(vec3(0.),p,T_ShoreLight)/255.;
    if(p.x>1490. && p.y>736.)c+=lights(vec3(0.),p,T_BankSunLight)/255.;
    if(p.x<356. && p.y>833. && p.y<886.)c+=lights(vec3(0.),p,T_GapSunLight)/255.;
    if(p.x>1390. && p.x<1475. && p.y>978. && p.y<1002.)c=leafFace(p,c);
    return c;
}''')
s=s.replace('bg=fieldGlints(p,bg);','bg=farDew(p,fieldGlints(p,bg));')
shader.write_text(s)

