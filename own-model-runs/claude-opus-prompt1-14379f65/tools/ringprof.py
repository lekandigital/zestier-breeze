"""ringprof.py shot.png cx cy [r0 r1]: ring profile of a round button by side (T/R/B/L sectors of +-40 deg),
reference vs shot, mean RGB at 0.25 px radial steps. Measurement only."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import bilinear
shot = sys.argv[1]; cx, cy = float(sys.argv[2]), float(sys.argv[3])
r0, r1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (16, 25)
R = np.asarray(Image.open('targets/reference.png').convert('RGB'), dtype=float)
M = np.asarray(Image.open(shot).convert('RGB'), dtype=float)
rs = np.arange(r0, r1 + .01, .5)
print('r     ' + ' '.join('%5.1f' % v for v in rs))
for name, a0 in (('T', -90), ('R', 0), ('B', 90), ('L', 180)):
    for lab, img in (('ref ', R), ('mine', M)):
        acc = np.zeros(len(rs))
        angs = np.radians(np.arange(a0 - 40, a0 + 41, 4))
        for t in angs:
            acc += bilinear(img, cx + rs * np.cos(t) - .5, cy + rs * np.sin(t) - .5).mean(-1)
        print('%s %s' % (name, lab) + ' '.join('%5.0f' % v for v in acc / len(angs)))
