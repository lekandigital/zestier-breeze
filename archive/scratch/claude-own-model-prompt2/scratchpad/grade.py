import sys, json, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
import fit as F
ref = np.asarray(Image.open('reference/reference-full.png').convert('RGB')).astype(float)/255
plate = F.WALL
H,W = 1024,1535
b = json.load(open('tools/boxes.json'))
def bare(m):
    mask = np.ones((H,W),bool)
    for e in b['glass']:
        x,y,w,h = [int(round(v)) for v in e['rect']]
        mask[max(0,y-m):y+h+m, max(0,x-m):x+w+m] = False
    return mask
for m in (16, 10):
    mask = bare(m)
    yy,xx = np.nonzero(mask)
    u = xx/W*2-1; v = yy/H*2-1
    P = plate[yy,xx]; R = ref[yy,xx]
    print(f'margin {m}: {mask.sum()} px; MAE plate {np.abs(P-R).mean()*255:.2f}')
    for name, basis in {'gain(1,v,v2)': [np.ones_like(u), v, v*v],
                        'gain(1,u,v,v2,uv)': [np.ones_like(u), u, v, v*v, u*v],
                        'gain(1,u,v,u2,v2,uv)': [np.ones_like(u), u, v, u*u, v*v, u*v]}.items():
        B = np.stack(basis, 1)
        out = np.zeros_like(R); coefs=[]
        for c in range(3):
            A = B * P[:,c:c+1]
            # gain field + constant bias
            A2 = np.concatenate([A, np.ones((len(u),1))], 1)
            x, *_ = np.linalg.lstsq(A2, R[:,c], rcond=None)
            out[:,c] = A2 @ x; coefs.append(np.round(x,3))
        print(f'  {name:22s} MAE {np.abs(out-R).mean()*255:.2f}  mean err {((out-R).mean(0)*255).round(2)}', [list(c) for c in coefs])
    # per-region mean residual of plate
    for nm,(x0,x1,y0,y1) in {'top':(0,1535,0,22),'left':(0,22,0,1024),'right':(1490,1535,0,1024),'bottom':(0,1535,1006,1024)}.items():
        mm = mask[y0:y1,x0:x1]
        d = (ref-plate)[y0:y1,x0:x1][mm].mean(0)*255
        print(f'  {nm:6s} n={mm.sum():6d} mean ref-plate {d.round(1)}')
