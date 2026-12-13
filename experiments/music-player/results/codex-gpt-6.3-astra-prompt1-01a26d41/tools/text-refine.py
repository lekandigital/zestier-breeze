exec(open('tools/text-fit.py').read().split('if __name__')[0])
cases=[
 ('want to wanna come back',[984,1220,1730,1316],56.6,700,1),
 ('Oklou',[1294,446,1467,542],56.6,590,.5),
 ('want to wanna come back',[1290,362,2130,458],64.6,750,1),
 ('I want to wanna want',[2475,1010,3188,1106],67.5,760,1),
 ('0:54',[784,1650,929,1746],53,700,1),
 ('2:46',[2200,1650,2335,1746],53,590,.5),
 ('Hm, yeah',[2477,893,2754,989],56.6,800,.5),
 ('2:46',[2155,1220,2305,1316],56.6,590,.5),
 ('12',[829,1220,924,1316],56.6,810,.5),
 ('choke enough',[1520,446,1930,542],56.6,590,.5),
 ('blade bird',[984,1436,1730,1532],56.6,700,1),
 ('harvest sky',[984,1004,1730,1100],56.6,700,.95),
 ('I took a walk through',[2477,1237,3078,1333],56.6,800,.5),
 ('my neighborhood',[2477,1308,3078,1404],56.6,800,.5),
 ('street',[2477,1378,3078,1474],56.6,800,.5)]
if __name__=='__main__':
 cfg=[]
 for text,roi,s,wt,alpha in cases:
  cfg.append(dict(geometric=True,text=text,roi=roi,alpha=alpha,params=[[sz,w] for sz in np.arange(s-1,s+1.01,.25) for w in range(wt-60,wt+61,20)]))
 fit(cfg)
