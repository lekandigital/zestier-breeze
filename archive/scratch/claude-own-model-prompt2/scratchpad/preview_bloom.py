import json, sys, importlib.util
import numpy as np
from PIL import Image
ROOT = '/Users/lekan/Dev/aero-glass-demo-2026-12-09'
spec = importlib.util.spec_from_file_location('fb', f'{ROOT}/tools/fit_bloom.py'); fb = importlib.util.module_from_spec(spec)
sys.argv = ['x']; spec.loader.exec_module(fb)
P = json.load(open(f'{ROOT}/tools/fit-bloom.json'))
X, Y = fb.xs.ravel(), fb.ys.ravel()
U = fb.UNDER.reshape(-1, 3); Rr = fb.R.reshape(-1, 3)
out, _ = fb.predict(P, X, Y, U, Rr, fixed=P['C1'])
H, W = fb.Y1 - fb.Y0, fb.X1 - fb.X0
img = (out.reshape(H, W, 3) * 255).round().astype(np.uint8)
ref = (fb.R * 255).round().astype(np.uint8)
x0, y0, x1, y1 = 20, 0, 135, 95
z = 5
a = Image.fromarray(ref[y0:y1, x0:x1]).resize(((x1 - x0) * z, (y1 - y0) * z), Image.NEAREST)
b = Image.fromarray(img[y0:y1, x0:x1]).resize(a.size, Image.NEAREST)
sh = Image.new('RGB', (a.width * 2 + 8, a.height), (24, 24, 24)); sh.paste(a, (0, 0)); sh.paste(b, (a.width + 8, 0))
sh.save('/private/tmp/claude-501/s/684658851591/scratchpad/m/bloom-model.png')
