import numpy as np, sys
from PIL import Image
exec(open('/Users/lekan/Dev/aero-glass-own-model-2026-12-09/work/scratch-2026-12-10/texen.py').read().split("ref = np.asarray")[0])
ref = np.asarray(Image.open('targets/reference.png').convert('L')).astype(float)
shot = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.asarray(Image.open('background.png').convert('L')).astype(float)
def bands(a, box):
    x0, y0, x1, y1 = box
    f = (a - blur(a, 1.5))[y0:y1, x0:x1].std(); m = (blur(a, 1.5) - blur(a, 4))[y0:y1, x0:x1].std(); c = (blur(a, 4) - blur(a, 10))[y0:y1, x0:x1].std()
    return f, m, c
for b in sys.argv[2:]:
    box = tuple(map(int, b.split(',')))
    print(box, 'ref fine/mid/coarse %.2f %.2f %.2f' % bands(ref, box), ' mine %.2f %.2f %.2f' % bands(shot, box))
    for s in (0, 1, 2, 3, 4, 6):
        f, m, c = bands(blur(bg, s), box)
        print('   bg sigma %d: %.2f %.2f %.2f   fine/coarse %.3f mid/coarse %.3f' % (s, f, m, c, f/c, m/c))
    f, m, c = bands(ref, box); print('   ref ratios fine/coarse %.3f mid/coarse %.3f' % (f/c, m/c))
