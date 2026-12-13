from common import *
import cv2 as cv, numpy as np, sys, json
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
target=cv.imread(str(Path.home()/'spotify-glass-lab/public/reference.jpeg')).astype('float32')
regions={'#albumView h1':(1060,347,1892,476),'#brand span':(115,52,281,110),'#query':(780,67,1145,108),'#upgrade':(1596,68,1715,109),'#profile span':(1960,66,2083,112),'#home':(125,195,244,248),'#searchNav':(125,288,256,339),'#library':(125,378,320,430),'#playlistRegion h2':(57,492,174,541),'#kind':(1066,280,1197,339),'#metadata':(1066,561,1505,618),'#nowSong':(205,1598,353,1640),'#nowArtist':(204,1642,344,1686),'#elapsed':(650,1676,721,1714),'#duration':(1648,1673,1725,1715),'#columns':[(639,868,780,919),(1578,867,1660,924)]}
for i,y in enumerate([585,720,856,991,1127,1260,1394]):
 regions[f'.list:nth-child({i+1}) .listTitle']=(155,y-6,445,y+33)
 regions[f'.list:nth-child({i+1}) .listMeta']=(157,y+39,454,y+82)
for i,y in enumerate([961,1076,1188,1302,1416]):
 regions[f'.track:nth-child({i+1}) .trackTitle']=(703,y-8,1110 if i==4 else 937,y+35)
 regions[f'.track:nth-child({i+1}) .plays']=(1571,y+10,1730,y+57)
 regions[f'.track:nth-child({i+1}) .time']=(2124,y+11,2203,y+57)
regions['.track .rowArtist']=[(703,y+33,820,y+68) for y in [961,1076,1188,1302,1416]]
for k in ['#albumView h1','#brand span']: del regions[k]
for i,y in enumerate([989,1103,1216,1329,1442]):regions[f'.track:nth-child({i+1}) .num']=(625,y-20,677,y+21)
settings={k:{} for k in regions}
def report(el):
 t=out/'typography.json'; t.write_text(json.dumps(settings,indent=2))
def render(page):
 page.evaluate('''settings=>{
   const style=document.getElementById('opt')
   style.textContent=Object.entries(settings).map(([s,r])=>s+'{'+Object.entries(r).map(([k,v])=>k+':'+v+'!important;').join('')+'}').join('\\n')
 }''',settings)
 return cv.imdecode(np.frombuffer(page.screenshot(type='png'),np.uint8),cv.IMREAD_COLOR)
def metric(img,key):
 region=regions[key]
 boxes=region if isinstance(region,list) else [region]
 score=[]
 for x,y,X,Y in boxes:
  d=img[y:Y,x:X]-target[y:Y,x:X]
  score.append(float(np.abs(d).mean()+np.sqrt(np.square(d).mean())*.57))
 return np.mean(score)
with sync_playwright() as p:
 b=launch(p)
 page=b.new_page(viewport=dict(width=1184,height=875),device_scale_factor=2,offline=True)
 page.goto((ROOT/'dist/index.html').as_uri())
 page.wait_for_selector('body.ready')
 page.evaluate("""()=>{const st=document.createElement('style');st.id='opt';document.head.append(st)}""")
 page.add_style_tag(content='.track .rowPlay,nav,#brand,#profile{filter:none!important}')
 fields=['filter','letter-spacing','font-weight','translate','word-spacing','letter-spacing']
 properties=page.evaluate('''sels=>Object.fromEntries(sels.map(sel=>{
 const el=document.querySelector(sel==='#query'?'#search':sel);const cs=getComputedStyle(el);
 return [sel,[parseFloat(cs.letterSpacing)||0,Number(cs.fontWeight),parseFloat(cs.fontSize)]]}))''',list(settings))
 def iterate(field,vals,formatter,exclude=[]):
  best={};saved={k:v.copy() for k,v in settings.items()}
  for v in vals:
   for k in regions:
    if k not in exclude: settings[k][field]=formatter(k,v)
   img=render(page)
   if field=='filter':
    cv.imwrite(str(out/('blur-'+str(v)+'.png')),img[347:476,1060:1892])
    print(field,v,round(metric(img,'#albumView h1'),4),flush=True)
   for k in regions:
    if k in exclude: continue
    curr=metric(img,k)
    if k not in best or best[k][0]>curr: best[k]=(curr,v)
  for k,(score,v) in best.items():
   settings[k][field]=formatter(k,v)
  print(field,round(float(np.mean([s for s,v in best.values()])),3),flush=True)
  report(None)
 iterate('transform',[(0,0),(.5,0),(-.5,0),(1,0),(-1,0),(0,.5),(0,-.5),(0,1),(0,-1),(.5,.5),(.5,-.5),(-.5,.5),(-.5,-.5)],lambda k,v:'translate(%spx,%spx)'%v)
 iterate('scale',[(1,1),(.99,1),(1.01,1),(.98,1),(1.02,1),(1,1.03),(1,1.055),(1,.97),(.985,1.04),(1.01,1.04)],lambda k,v:'%s %s'%v)
 iterate('letter-spacing',[0,-.08,.08,-.16,.16],lambda k,v:str(round(properties[k][0]+v,3))+'px',['#query'])
 iterate('font-weight',[0,-14,14,-28,28],lambda k,v:str(properties[k][1]+v),['#query'])
 iterate('word-spacing',[0,-.4,.4,-.8,.8],lambda k,v:f'{v}px',['#query'])
 img=render(page)
 cv.imwrite(str(out/'typefit.png'),img)
 b.close()
