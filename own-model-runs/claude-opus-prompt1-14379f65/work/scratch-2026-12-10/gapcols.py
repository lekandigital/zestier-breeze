import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
ref = np.asarray(Image.open('targets/reference.png').convert('RGB')).astype(float)
def lab(a):
    a = a/255.0
    a = np.where(a > 0.04045, ((a+0.055)/1.055)**2.4, a/12.92)
    M = np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz = a @ M.T / np.array([0.95047,1,1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787*xyz + 16/116)
    return np.stack([116*f[...,1]-16, 500*(f[...,0]-f[...,1]), 200*(f[...,1]-f[...,2])], -1)
L = lab(ref)
for n in sys.argv[1:]:
    s = np.asarray(Image.open(f'iterations/{n}/shot.png').convert('RGB')).astype(float)
    d = np.linalg.norm(lab(s)-L, axis=-1)
    print(n, 'cols 363..381:', ' '.join(f'{d[30:1000, x].mean():.1f}' for x in range(363, 382)))
    for y0 in range(30, 1000, 100):
        print('   y', y0, f'{d[y0:y0+100, 363:382].mean():.2f}', end='')
    print()
