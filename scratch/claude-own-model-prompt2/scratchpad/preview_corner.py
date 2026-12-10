# Render the fitted corner model (tools/fit-corner.json) over the probe for the whole crop, beside the reference.
import json, sys
import numpy as np
from PIL import Image
sys.argv = [sys.argv[0]]
ROOT = '/Users/lekan/Dev/aero-glass-demo-2026-12-09'
src = open(f'{ROOT}/tools/fit_corner.py').read()
# reuse the model: build it with every pixel unmasked
src = src.replace("idx = np.nonzero(m)", "idx = np.nonzero(np.ones_like(m))")
src = src[:src.index("P = dict(P0)")]
g = {'__file__': f'{ROOT}/tools/fit_corner.py', '__name__': 'x'}
exec(src, g)
F = json.load(open(f'{ROOT}/tools/fit-corner.json'))
P = {k: v for k, v in F.items() if k not in ('C1', 'C2')}
g['FIXED_C'] = (F['C1'], F['C2'])
out, C1, C2 = g['predict'](P, True)
H, W = g['Y1'] - g['Y0'], g['X1'] - g['X0']
img = (out.reshape(H, W, 3) * 255).round().clip(0, 255).astype(np.uint8)
ref = (g['R'] * 255).round().astype(np.uint8)
x0, y0, x1, y1 = 40, 0, 155, 95
z = 5
a = Image.fromarray(ref[y0:y1, x0:x1]).resize(((x1 - x0) * z, (y1 - y0) * z), Image.NEAREST)
b = Image.fromarray(img[y0:y1, x0:x1]).resize(a.size, Image.NEAREST)
sh = Image.new('RGB', (a.width * 2 + 8, a.height), (24, 24, 24)); sh.paste(a, (0, 0)); sh.paste(b, (a.width + 8, 0))
sh.save(sys.argv[0].rsplit('/', 1)[0] + '/m/bloom-model.png'); print('C1', (C1 * 255).round(), 'C2', (C2 * 255).round())
