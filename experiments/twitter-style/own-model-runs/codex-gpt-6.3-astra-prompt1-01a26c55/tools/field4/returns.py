"""Thin outer shadows and illumination shoulders on the vertical glass faces.
Models striations in tangent-normal coordinates, clear of scrolling content.
"""
import fins as f
from fins import np,Image,json,dest,get_context
from apply import pub,save
from scipy.optimize import least_squares
f.A=f.img(dest.parent/'pin/browser.png')
f.sun=np.array([.96,.22,-.24])
def segment(x,y,x1,y1,w=3,b=0):return (x,y,x1,y1,w,b)
f.axes={
'Rail':[(22,265,24,333,1.7,0),(24,267,25,349,2,0),(23,285,24,370,2,0),(23,330,27,436,2,1),
(35,318,36,391,1.8,0),(37,324,35,404,3,2),(19,408,27,485,4,2),(22,576,24,674,4,-1),
(19,665,26,729,2,-2),(24,659,23,714,1,0),(17,689,25,740,3,1),(22,741,22,835,2,1),
(25,745,24,810,1,0),(35,652,36,726,2,0),(35,714,39,789,3,0)],
'Return':[(22,811,41,845,2,-2),(29,815,51,831,1,2),(28,823,39,837,3,0),
 (26,820,39,833,1,-1),(26,948,36,991,5,2),(25,968,48,997,1,-3),
 (30,970,50,988,2,1),(32,976,47,993,4,-2)],
'Passage':[(382,575,397,643,5,1),(390,581,392,698,3,-1),(395,578,396,683,1,0),
 (395,645,391,746,2,1),(389,650,390,746,4,-1),(389,711,397,775,2,-3),
 (394,695,394,775,1.2,0),(391,717,397,739,3,0),(388,747,395,822,4,0),
 (394,797,392,882,2,0),(388,872,397,950,4,2)],
'Seam':[(1098,96,1100,123,4,2),(1093,95,1106,110,3,-1),
 (1103,111,1104,176,4,0),(1099,152,1106,281,5,-1),(1095,236,1103,269,2,-1),
 (1094,262,1106,284,5,2),(1098,290,1101,381,4,0),(1104,359,1105,451,4,0),
 (1100,400,1101,463,5,1),(1098,430,1111,442,4,0),(1102,455,1101,529,5,0),
 (1103,492,1102,576,4,-1),(1101,532,1103,630,6,0),(1100,625,1106,707,4,2),
 (1099,703,1105,769,5,-1),(1101,721,1100,835,4,-1),(1097,794,1106,848,4,-2),
 (1097,804,1106,826,3,0),(1095,833,1104,860,4,-1),(1102,796,1103,888,3,0),
 (1095,836,1114,854,4,1),(1099,847,1096,952,2,0),(1103,839,1103,931,3,2)],
'Glaze':[(1444,188,1456,234,5,2),(1447,215,1457,277,3,-2),
 (1451,184,1452,284,3,-1),(1450,198,1451,236,3,1),(1454,218,1455,292,3,2),
 (1390,314,1436,276,4,0),(1417,277,1433,317,6,-2),(1409,277,1445,296,5,0)],
'Stem':[(1303,871,1339,850,3,0),(1309,871,1327,856,1.4,0),(1324,848,1341,880,3,0),
 (1321,843,1351,863,4,1),(1406,810,1439,824,4,-1),(1420,801,1424,827,2,2)]}
def model(key):
    x0,y0,X,Y=box[key]
    sl=np.s_[y0:Y,x0:X]
    fg=f.A[sl]; y,x=np.mgrid[y0:Y,x0:X]+.5
    margin=np.minimum.reduce([x-x0,y-y0,X-x,Y-y])
    weight=f.ramp(0.,3.,margin)
    if key=='Stem':weight*=f.ramp(19.,25.,np.hypot(x-1421,y-793))
    return sl,fg,weight[:,:,None],x0,y0,Y-y0,X-x0
box=dict(Rail=[12,253,44,814],Return=[15,809,57,1002],Passage=[384,534,400,955],
  Seam=[1091,84,1111,958],Glaze=[1381,176,1460,316],Stem=[1290,789,1445,896])
f.guides=lambda k:f.axes[k]
f.model=model
def glints():
 def glow(x,y,w,h):return np.exp(-.5*((x/w)**2+(y/h)**2))
 result=[]
 for cx,cy,size,v,ax,ay in [(438.4,1013.3,.49,.76,1,.56),(535.6,1015.1,.58,.29,.54,.48)]:
    x0,y0=int(cx)-8,int(cy)-8
    y,x=np.mgrid[y0:y0+16,x0:x0+16]+.5
    src=f.A[y0:y0+16,x0:x0+16].astype(float);goal=f.R[y0:y0+16,x0:x0+16]
    def prop(t):
       p,q,a,amp,s,m,l,r,b=t
       u=((x-p)*np.cos(a)+(y-q)*np.sin(a))/size
       z=((y-q)*np.cos(a)-(x-p)*np.sin(a))/size
       return amp*(.31*glow(u,z,s,s)+.38*glow(u,z,m,m)+.22*glow(u,z,l,l)+r*glow(u,z,9.,.74)+b*glow(u,z,.83,8.))
    vars=np.array([cx,cy,np.arctan2(ay,ax),v,1.58,4.1,7.8,.096,.079])
    old=prop(vars)
    # Approximate the incident color prior to the glint, in the same
    # display RGB space as acGlint. The second light also receives warm bloom.
    attenuation=1. if cx<500 else 1-.55*glow(x-535.5,y-1015,2.5,2.5)
    tint=np.array([255.,253.,240.])
    under=(src-(1-np.asarray(attenuation))[:,:,None]*np.array([235,252,41]))/attenuation[:,:,None] if cx>500 else src
    direct=(tint-under)/np.maximum(.2,1-old[:,:,None])*np.broadcast_to(attenuation,x.shape)[:,:,None]
    def err(v):return (src-goal+direct*(prop(v)-old)[:,:,None]).ravel()
    lo=[cx-1,cy-1,-.2,.2,.95,2.1,5.,0.,0.]
    hi=[cx+1,cy+1,1.8,.93,3.1,6.7,12.,.20,.17]
    sol=least_squares(err,vars,bounds=(lo,hi))
    print(cx,np.abs(err(vars)).mean(),np.abs(sol.fun).mean(),np.abs(sol.fun).max(),sol.x)
    result.append([*sol.x[:4],*sol.x[4:],size,0,0])
 save(dest/'spec.json',dict(GroundSparks=np.round(result,5).tolist()))
if __name__=='__main__':
 with get_context('fork').Pool(6) as pool:pool.map(f.fit,list(f.axes))
 f.combine('transmit')
 glints()
