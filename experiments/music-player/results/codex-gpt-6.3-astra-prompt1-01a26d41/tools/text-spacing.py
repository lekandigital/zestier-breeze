exec(open('tools/text-diff.py').read().split("if __name__==")[0].replace(' v=np.array(vals)',' v=np.array(vals)\n return v'))
import collections
t=np.array(Image.open('tmp/text-orig.png'))[:,:,:3].astype(float)
meta=['meta','bullet','album','title','track','track','meta','track','track','track']+['']*13+['cue','active','active','cue','cue','cue']
sizes={'meta':57,'album':57,'title':65.1,'track':57,'cue':57.25,'active':67.5}
prior={'t':-36,'w':-50,'l':-52,'a':-10,'e':9,'n':2,'o':10,'k':5,'b':12,'d':7,'h':0,'m':10,' ':0}
rows=[]
def equation(terms,result,weight=1):
 rows.append(({k:q*weight for k,q in terms.items()},result*weight))
for i in (0,2,3,7,8,9,23,24,25,26,27,28):
 name=meta[i]; size=sizes[name]
 d=diff(cases[i],t)[:,0]*1000/size
 text=cases[i][0]
 j=0
 totals=collections.defaultdict(float)
 totals['x'+name]+=1
 for ch in text:
  if ch!=' ':
   terms=totals.copy()
   terms[ch]+=.5
   terms['s'+ch]+=1
   equation(terms,d[j])
   j+=1
  totals[ch]+=1
  totals['tracking'+name]+=1
chars=sorted(set(k for row in rows for k in row[0]))
for k in chars:
 if k.startswith('tracking'):equation({k:1},0,.35)
 elif len(k)==2:equation({k:1},0,.55)
 elif len(k)==1:equation({k:1},prior.get(k,0),.38)
 elif k.startswith('x'):equation({k:1},0,.32)
matrix=np.array([[terms.get(k,0) for k in chars]+[d] for terms,d in rows])
x=np.linalg.lstsq(matrix[:,:-1],matrix[:,-1],rcond=None)[0]
p=dict(zip(chars,x.round().astype(int)))
print(p)
print('mean',np.abs(matrix[:123,:-1]@x-matrix[:123,-1]).mean())
