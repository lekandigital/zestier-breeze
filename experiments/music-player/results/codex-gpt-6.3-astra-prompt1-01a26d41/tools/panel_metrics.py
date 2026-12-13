"""Compare browser captures to the reference using non-content glass areas.
This is an analysis-only tool. No images or differences enter the build.
"""
from pathlib import Path
import argparse
import cv2
import numpy as np

REF = Path.home() / 'music-player-glass-lab/public/reference.png'
cv2.setNumThreads(2)

def read(path):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    assert im is not None and im.shape == (2160,3840,3), path
    return im[:,:,::-1]

def metrics(diff, region, name, report=True):
    d = diff[region].reshape(-1,3).astype(float)
    e = np.abs(d)
    if report:
        avg=' '.join('%5.1f'%v for v in d.mean(axis=0))
        print(f'{name:18} {avg}    {e.mean():6.2f}  {np.percentile(e,95):6.2f}  {np.sqrt(np.mean(e*e)):6.2f}')
    return d.mean(axis=0), e.mean(), np.percentile(e,95), np.sqrt(np.mean(e*e))

def zones():
    return {
      'main top':[ (1320,347,2160,373),(1300,534,2080,559),(1945,448,2190,559) ],
      'main bottom':[ (740,1640,2130,1662), (750,1730,1380,1755), (750,1760,1020,1850) ],
      'main left':[ (735,900,754,1630) ],
      'main right':[ (2362,570,2378,1630) ],
      'list left':[ (801,900,964,1008),(800,1090,961,1183),(803,1520,953,1590) ],
      'list center':[ (1370,610,2080,950),(1210,950,2050,1000),(1330,1010,2050,1180),(1300,1435,2060,1590) ],
      'list right':[ (2100,608,2150,1180),(2100,1430,2150,1590), (2170,680,2320,788),(2170,870,2320,1010),
                    (2170,1090,2320,1183),(2170,1520,2320,1590) ],
      'wing top':[ (2480,457,3170,470) ],
      'wing bottom':[ (2480,1732,3170,1744) ],
      'wing left':[ (2401,551,2421,1680) ],
      'wing right':[ (3250,540,3264,1660) ],
      'lyrics':[ (3060,655,3200,982),(2458,670,3200,685),(2458,865,3200,888),(2460,1225,3200,1240),
                 (2460,1458,3200,1485),(3100,1270,3200,1680),(2700,1400,3100,1458),(2800,900,3200,960) ],
      'body top rim':[ (1320,321,2190,329) ],
      'body bottom rim':[ (821,1884,1030,1889),(2090,1884,2300,1889) ],
      'body L rim':[ (720,895,728,1770) ],
      'body R rim':[ (2389,541,2397,1770) ],
      'wing top rim':[ (2510,445,3140,454) ],
      'wing bottom rim':[ (2460,1752,3140,1757) ],
      'wing R rim':[ (3266,552,3275,1640) ],
      'list top lip':[ (1310,570,2280,575) ],
      'list bottom lip':[ (825,1623,2290,1628) ],
      'list L lip':[ (766,900,771,1566) ],
      'list R lip':[ (2350,630,2355,1566) ],
      'lyrics top lip':[ (2480,477,3170,481) ],
      'lyrics bottom lip':[ (3130,1724,3195,1729) ],
      'lyrics L lip':[ (2424,536,2429,1665) ],
      'lyrics R lip':[ (3239,536,3244,1665) ],
      'body corners':[ (719,1780,823,1890),(2290,1780,2398,1890) ],
      'wing corners':[ (3164,442,3277,556),(3164,1646,3277,1758) ],
      'list corners':[ (2296,570,2355,631),(2296,1569,2355,1629),(765,1569,823,1629) ],
      'lyrics corners':[ (3178,476,3244,543),(3178,1666,3244,1729),(2423,477,2465,518) ],
      'album plain':[ (650,250,1170,772) ],
      'album rim top':[ (675,180,1140,189) ],
      'album rim L':[ (579,295,588,735) ],
      'album rim R':[ (1235,295,1243,735) ],
      'album rim bottom':[ (675,840,1140,844) ],
      'album corners':[ (578,180,675,290),(1140,180,1245,290),(578,735,675,845),(1140,735,1245,845) ],
      'album shadow':[ (525,277,578,729),(677,123,1120,180),(1244,325,1294,775),(777,860,1150,883) ],
      'body shadow':[ (1340,255,2180,321),(655,981,719,1730),(870,1889,980,1940) ],
      'wing shadow':[ (2540,393,3080,445),(2550,1757,3180,1810),(3275,535,3330,1650) ]
    }

def compare(path):
    a = read(path).astype(np.int16)
    b = read(REF)
    diff = a-b
    print(path)
    print('                   mean R  G     B        MAE      p95    RMSE')
    for key,boxes in zones().items():
        d=np.concatenate([diff[y:v,x:u].reshape(-1,3) for x,y,u,v in boxes])
        metrics(d,slice(None),key)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('image',type=Path,nargs='+')
    args=parser.parse_args()
    for f in args.image:compare(f)
