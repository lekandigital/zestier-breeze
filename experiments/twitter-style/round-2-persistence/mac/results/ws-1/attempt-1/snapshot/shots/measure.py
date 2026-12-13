from PIL import Image
import numpy as np
import sys
a=np.array(Image.open('reference/reference-full.png'), dtype=float)[...,:3]
b=np.array(Image.open(sys.argv[1]), dtype=float)[...,:3]
def s(pt, n=3):
 x,y=pt
 aa=np.mean(a[y-n:y+n+1,x-n:x+n+1], axis=(0,1))
 bb=np.mean(b[y-n:y+n+1,x-n:x+n+1], axis=(0,1))
 u=lambda k: ','.join(f'{i:3.0f}' for i in k)
 return f'{x:4},{y:3} {u(aa)} / {u(bb)} ({u(aa-bb)})'
def row(name,xs,ys,n=3):
 print('\n'+name)
 for y in ys: print('     '.join(s((x,y),n) for x in xs))
row('header', [430,520,620,700,800,870,940,1020,1100,1200,1330,1455], [38,62,90], 2)
row('pill', [1061,1104,1160,1225,1302,1360,1380], [39,42,44,49,60,70,78,81,83,85,89], 0)
row('sidebar', [45,140,220,315,345,373], [38,69,100,176,297,400,500,650,724,811,925,970], 4)
row('middle', [415,490,650,800,905,975,1055,1100], [119,160,241,265,285,323,385,500,620,730,802,850,896,943,977], 5)
row('right', [1119,1150,1220,1300,1380,1443,1455,1474], [120,150,213,262,300,343,395,486,570,672,751,802,853,881,936,967], 5)
for n,(x,y,X,Y) in {'pill':(1046,42,1395,84),'main':(402,275,1087,997),'right':(1116,110,1458,826),'nav':(34,33,354,826),'all':(0,0,1535,1024)}.items():
 d=np.abs(a[y:Y,x:X]-b[y:Y,x:X])
 print(n, np.round(d.mean(axis=(0,1)),1).tolist(), np.round(d.mean(),1))
