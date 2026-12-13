"""Compare named elements on the latest untampered 1× Chromium capture."""
from pathlib import Path
import sys, json, numpy as np
from PIL import Image,ImageFont,ImageDraw
from compare import root, ref,regions
parts={
'gap':(22,833,390,886),'west edge':(0,690,26,987),'east edge':(1487,689,1535,1002),
'west floor':(0,989,390,1024),'lower strip':(390,1002,1535,1024),'account face':(30,886,362,988),
'account glass':(43,895,350,980),'side glass':(1118,856,1455,966),'nav foot':(28,801,362,833),
'channel':(362,697,385,1000),'shelf':(1109,833,1465,847),'headland':(1100,979,1485,1002),
'compass cloud':(64,325,121,359),'nav corner':(320,21,373,77),'nav west':(22,21,75,77),
'lower feed left':(391,972,429,1005),'lower feed right':(1061,972,1098,1005),
'outer arc':(1450,969,1492,1006),'inset corner':(1392,168,1449,213),
'avatar edge':(46,900,123,972),'gear glyph':(1423,51,1448,75),'tools':(503,196,782,235),
'globe':(848,201,874,228),'X':(72,576,106,609),'feather':(137,752,174,787),
'search icon':(1066,49,1097,76),'west dew':(63,855,108,886),'ground dew':(111,988,257,1024),
'glass bubble':(127,833,157,867),'east bubble':(1495,847,1532,883),'left bubble':(219,849,252,879)}
sheets={
 'grass':[(0,813,199,904),(199,813,398,904),(0,935,199,1024),(199,935,398,1024)],
 'upper':[(0,650,45,825),(1482,684,1535,853),(1491,851,1535,1024)],
 'account':[(21,871,200,1000),(200,871,379,1000)],
 'lower':[(1090,823,1290,979),(1290,823,1490,979)],
 'strip':[(i,973,min(i+192,1535),1024) for i in range(0,1535,192)],
 'cloud':[(21,292,165,405),(140,350,297,443),(297,283,383,427)],
 'rims':[(19,17,113,93),(302,19,398,95),(23,758,119,838),(301,758,397,838),(369,933,465,1013),(1032,933,1128,1013),(1396,933,1492,1013)],
 'icons':[(500,198,581,231),(602,198,683,231),(701,198,782,231),(830,198,911,231),(49,573,130,608),(121,751,202,787),(1395,39,1476,87)],
 'tiny':[(66,854,111,886),(121,830,164,869),(215,841,256,883),(1495,845,1535,884),(0,991,45,1024),(327,21,372,67),(1060,963,1105,1006)],
 'sky':[(899,0,995,80),(1407,0,1503,80),(267,449,360,527),(199,459,295,539),(1493,339,1535,403)]}
def metrics(path,prev):
 out=path/'proof';out.mkdir(exist_ok=True)
 sources=[Image.open(i).convert('RGB') for i in [ref,prev/'browser.png',path/'browser.png']]
 a,b,c=[np.asarray(i).astype(np.float32) for i in sources]
 d,e=abs(a-b),abs(a-c)
 amp=Image.fromarray(np.minimum(255,8*e).astype(np.uint8));amp.save(path/'difference-8x.png')
 imgs=sources+[amp]
 stats={}
 for k,(x,y,X,Y) in {**regions,**parts}.items():
    z=np.s_[y:Y,x:X]
    row=[round(float(fn(m[z])),5) for fn in (np.mean,lambda v:np.sqrt(np.mean(v*v)),np.max) for m in (d,e)]
    stats[k]=row
    if k=='full' or (row[0]!=row[1] and (k in parts or row[1]>row[0]+.0001)):
       print(f'{k:18s} {row[0]:.4f} -> {row[1]:.4f}   RMS {row[2]:.3f} -> {row[3]:.3f}', '*' if row[1]>row[0] else '')
 (path/'comparison.json').write_text(json.dumps(dict(previous=prev.name,columns=['old MAE','new MAE','old RMSE','new RMSE','old peak','new peak'],regions=stats),indent=2))
 font=ImageFont.truetype('DejaVuSans.ttf',14)
 for name,crops in sheets.items():
    widest=max(X-x for x,y,X,Y in crops)
    s=min(9,400//widest)
    w=widest*s+6
    total=sum((Y-y)*s+24 for x,y,X,Y in crops)
    board=Image.new('RGB',(4*w,total+26),'#132137');pen=ImageDraw.Draw(board)
    for i,label in enumerate(['Reference',prev.name+'   /   earlier build',path.name+'   /   Chrome','Absolute difference ×8']):
        pen.text((i*w+3,4),label,font=font)
    top=26
    for box in crops:
        x,y,X,Y=box;z=np.s_[y:Y,x:X]
        pen.text((3,top+2),f'({x}, {y})    ×{s}       Mean channel error    {d[z].mean():.2f} → {e[z].mean():.2f}',font=font, fill='#c0e7ff')
        for i,img in enumerate(imgs):
            tile=img.crop(box).resize(((X-x)*s,(Y-y)*s),Image.Resampling.NEAREST)
            board.paste(tile,(i*w+3,top+22))
        top+=(Y-y)*s+24
    board.save(out/(name+'.png'),compress_level=2)
if __name__=='__main__':
 p=root/'artifacts'/sys.argv[1]; metrics(p,p.parent/(sys.argv[2] if len(sys.argv)>2 else 'base'))

