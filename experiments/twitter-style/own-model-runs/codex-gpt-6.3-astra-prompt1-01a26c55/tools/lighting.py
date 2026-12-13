"""Fit artistic gradient colors and diffuse lighting to the reference.
Only physical/art parameters are exported. Every lobe is placed by hand."""
from study import *
import cv2, sys
cv2.setNumThreads(2)
out=open('public/lighting.glsl','w')
def emit(s):print(s,file=out)
def vec(z):
 return 'vec%d('%len(z)+','.join('%.5f'%v for v in z)+')'
def soft(a,sigma):
 return cv2.GaussianBlur(a,(0,0),sigma)
def take(passname,default):
 if len(sys.argv)<2:return default
 p=Path('artifacts')/sys.argv[1]/passname/'browser.png'
 return np.asarray(Image.open(p).convert('RGB'),float) if p.exists() else default
wall=take('wall',B)
outer=take('frame',wall)
panels=take('panels',outer)
material=take('controls',panels)
frost=soft(wall,2.5)
tissue=soft(outer,3.)
Y,X=np.mgrid[.5:1024.,.5:1535.]
def step(t):
 t=np.clip(t,0,1)
 return (t*t*(3-2*t))[...,None]
tissue+=.83*step((Y-729.)/128.)*(outer-tissue)
frost+=.89*step((Y-741.)/126.)*step((X-375.)/10.)*(wall-frost)
cloud=np.exp(-.5*(((X-246.)/84.)**2+((Y-505.)/46.)**2))[...,None]
cloud*=step((369.-X)/5.)
frost+=.73*cloud*(wall-frost)
frost+=.51*cloud*(frost-np.array([80,188,250]))
wash=soft(panels,2.4)
emit('''// Gradients and reflection strengths calibrated with tools/lighting.py.
float reflection(vec2 p,vec2 c,vec2 w,float skew){
  vec2 q=p-c;q.y-=q.x*skew;q/=w;
  return exp(-.5*dot(q,q));
}''')
def paint(name,rect,blur,through,lights,cut=[],discs=[],selection=None,degree=1,extra=[],step=2,limit=14):
 x0,y0,x1,y1=rect
 j,i=np.mgrid[y0:y1:step,x0:x1:step]
 mask=np.ones(i.shape,bool) if selection==None else selection(i,j)
 for l,t,r,b in cut: mask &= (i<l)|(i>r)|(j<t)|(j>b)
 for cx,cy,rad in discs: mask &= (i-cx)**2+(j-cy)**2>rad**2
 i,j=i[mask],j[mask]
 x,y=i+.5,j+.5
 w,h=(x1-x0)*.5,(y1-y0)*.5
 u,v=(x-x0)/w-1,(y-y0)/h-1
 emit('\nvec3 '+name+'(vec2 p,vec3 under){')
 emit(' vec2 q=(p-'+vec([x0+w,y0+h])+')/'+vec([w,h])+';')
 emit(' vec3 c=under*255.*'+vec(through)+';')
 rgb=R[j,i]-blur[j,i]*through
 terms=[(np.ones_like(u),'1.',.001),(u,'q.x',.03),(v,'q.y',.03)]
 if degree>=2:terms.extend([(u*v,'q.x*q.y',.1),(u*u,'q.x*q.x',.1),(v*v,'q.y*q.y',.1)])
 for spec in lights:
  cx,cy,sx,sy=spec[:4];k=spec[4] if len(spec)>4 else 0
  expr='reflection(p,'+vec([cx,cy])+','+vec([sx,sy])+',%.5f)'%k
  terms.append((np.exp(-.5*(((x-cx)/sx)**2+((y-cy-(x-cx)*k)/sy)**2)),expr,.2))
 for t,expr in extra: terms.append((t(x,y),expr,.05))
 M=np.stack([t[0] for t in terms],1)
 scale=np.diag([t[2] for t in terms])
 weights=np.ones((len(i),1))
 for it in range(6):
  Q=M.T*weights.T
  coef=np.linalg.solve(Q@M+scale,Q@rgb)
  delta=rgb-M@coef
  weights=1/(1+(np.linalg.norm(delta,axis=1,keepdims=True)/limit)**2)
 for (_,expr,_),c in zip(terms,coef):
  emit(' c+='+vec(c)+'*'+expr+';')
 emit(' return c/255.;\n}')
 print(name,'median',np.round(np.median(abs(delta),0),2),'p85',np.round(np.percentile(abs(delta),85,axis=0),2),'max gain',round(abs(coef[1:]).max()))
def ease(a,b):
 def t(x,y):
  f=np.clip((y-a)/(b-a),0,1)
  return f*f*(3-2*f)
 return t,'ramp(%.1f,%.1f,p.y)'%(a,b)
paint('prism',(387,32,1481,998),frost,[.59,.70,.73],[
 (588,98,139,16),(808,87,77,24),(505,72,152,41),(392,45,26,18),
 (1215,80,104,26),(1130,38,79,15),(1385,50,45,16),(1369,34,19,6),
 (1414,58,22,41),(1476,82,18,38),(960,100,104,19),(692,86,109,36),(392,100,63,76),
 (410,30,85,18),(586,30,165,7),(630,4,182,60),(891,24,140,47),(956,41,72,33),(971,25,97,13),
 (1047,54,107,45),(1095,11,90,39),(1290,34,206,21),(1465,56,41,76),(1461,110,36,28),
 (647,108,270,23),(395,327,56,130),(385,579,100,158),(780,251,220,32),
 (1095,153,92,108),(1110,356,51,126),(1124,562,119,145),(1467,195,50,93),
 (1481,321,94,54),(1465,465,73,46),(1447,537,81,80),
 (380,780,85,110),(1042,870,197,109),(1443,774,190,135),(1131,980,310,87),(1494,1030,181,50)],
 cut=[(397,94,1095,258),(397,269,1095,1003),(1106,99,1467,837),(1106,845,1467,981),(1044,39,1397,86),(1409,38,1461,89),(1452,27,1486,51)],
 discs=[(935,30,19),(446,28,14)],degree=2,step=1)
paint('navLight',(37,36,354,825),frost,[.66,.75,.77],[
 (51,45,27,31),(87,39,107,12),(182,126,81,29),(40,293,19,36),(120,297,51,43),
 (69,392,18,38),(99,451,54,38),(232,387,65,5,.425),(206,388,59,13,.446),
 (332,562,27,27),(354,271,20,61),(93,705,69,34,.27),(129,821,34,27),
 (125,20,210,48),(324,31,109,33),(314,44,45,19),(354,77,13,15),(330,98,16,44),
 (38,114,22,144),(69,145,65,106),(184,107,132,58),(319,181,85,82),
 (355,180,14,115),(355,418,23,121),(323,506,39,62),(374,592,72,115),
 (65,326,85,87),(160,388,106,117),(150,517,98,103),(27,531,22,183),
 (220,622,102,87),(77,698,39,70),(198,701,99,82),(340,735,59,99),
 (37,771,61,51),(348,812,38,75),(104,853,90,49),(219,850,92,60)],
 cut=[(61,55,116,101),(50,117,342,175),(70,184,104,723),(53,738,331,805)],
 discs=[(308,257,16),(279,640,17),(324,606,12)],degree=2,extra=[ease(615,751),ease(710,825)])
paint('accountLight',(39,894,354,981),frost,[.28,.32,.30],
 [(58,887,78,32),(186,917,116,73),(311,895,69,36),(359,906,20,50),(327,981,54,32),(141,992,86,38)],
 discs=[(87,936,37)],cut=[(296,930,333,944)],degree=2,step=1)
paint('composerLight',(404,104,1087,254),tissue,[.075,.084,.07],[
 (445,160,130,79),(611,93,165,78),(887,133,77,75),(958,84,97,56),(1005,93,80,44),
 (1047,180,46,63),(1087,100,60,42),(1085,238,50,41),(602,211,118,42),(432,249,86,40)],
 cut=[(496,196,791,233),(823,188,1078,244)],degree=2,limit=6)
paint('feedLight',(404,276,1087,995),tissue,[.056,.071,.064],[
 (478,342,40,28,1.1),(484,523,95,32,.5),(1015,413,55,16,-.6),
 (1037,477,54,21,-.68),(919,640,137,20,-.40),(1075,660,78,21,-.5),(447,736,60,18,.55),
 (840,818,251,30),(934,929,197,52),(458,328,106,102),(780,441,159,129),(962,376,118,94),(1053,273,112,59),
 (593,495,141,86),(492,588,169,135),(591,659,93,78),(941,525,97,135),
 (1102,469,97,70),(978,695,102,143),(692,719,156,101),(423,708,95,116),
 (425,800,72,117),(586,851,143,110),(828,888,252,95),(1096,796,145,106),(441,995,82,43),(1092,1009,68,61)],
 cut=[(413,402,1094,413),(423,573,1094,583),(413,787,1094,795)],
 discs=[(451,324,34),(451,457,34),(451,627,34)],degree=2,limit=7,
 extra=[ease(340,763),ease(687,840),ease(784,898),ease(890,1040),ease(960,1011)])
paint('sideLight',(1118,114,1457,823),tissue,[.13,.16,.16],[
 (1197,502,72,23,-.65),(1380,528,45,28,.31),(1422,540,45,36,-.73),
 (1381,642,96,23,-.56),(1241,645,77,39,-.5),(1410,601,51,30),
 (1117,102,41,43),(1300,109,179,38),(1438,124,57,62),(1145,346,48,145),
 (1357,327,100,132),(1278,432,104,106),(1450,441,81,125),(1125,564,39,166),
 (1282,570,77,189),(1437,547,63,78),(1455,695,46,86),(1161,726,123,102),
 (1218,786,149,112),(1408,781,116,76),(1458,799,41,80)],
 cut=[(1125,171,1449,317)],discs=[(1421,793,23)],degree=2,limit=8,extra=[ease(678,827)])
paint('lowerLight',(1116,854,1459,972),tissue,[.235,.25,.235],
 [(1104,846,54,61),(1246,860,145,77),(1372,865,70,61),(1458,913,67,45),(1237,981,130,33),(1105,978,39,51)],degree=2)
paint('tileLight',(1134,181,1440,307),wash,[.19,.22,.2],
 [(1137,183,64,57),(1282,167,88,60),(1418,285,43,32,.0),(1446,300,33,42,-.75),(1449,198,27,48),(1151,315,82,22)],
 cut=[(1138,188,1250,303)],discs=[(1404,192,16),(1427,214,9)],degree=2,step=1)
paint('squareLight',(1144,194,1244,295),wash,[.095,.095,.095],[(1141,204,45,62),(1244,285,46,70)],degree=2)
for key,box,base,mask in [('home',(57,125,335,168),148,[(68,129,110,164)]),('tweet',(57,743,327,798),775,[(136,752,175,788)])]:
 x,y,r,b=box
 paint(key+'Light',box,wash,[.025,.035,.032],
 [(89,y,122,13),(219,y,102,7),(315,y,41,10),(281,base,71,12),
 (56,base,29,17),(330,base,22,22),(210,b+3,96,7),(65,b+4,69,10),(330,b+4,50,8)],
 cut=mask,degree=2,selection=lambda X,Y: ((Y-(y+b)/2)**2+np.maximum.reduce([x+23-X,X-r+23,X*0])**2 <((b-y)/2)**2),step=1,limit=11)
