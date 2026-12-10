# regmae.py SHOT [SHOT2 ...] -> region MAE (compare.py boxes) for the given regions
import sys, numpy as np
from PIL import Image
sys.path.insert(0, '/Users/lekan/Dev/aero-glass-demo-2026-12-09/tools')
REG = {"sidebar-top": (18, 14, 362, 230), "sidebar-mid": (18, 240, 362, 340), "sidebar-bot": (14, 580, 370, 260),
       "account": (14, 870, 370, 140), "frame-header": (383, 25, 660, 72), "composer": (388, 84, 720, 186),
       "feed-bottom": (388, 780, 720, 244), "right-bottom": (1096, 740, 439, 284), "right-edge": (1380, 0, 155, 520),
       "left-edge": (0, 0, 40, 1024), "feed-row1": (388, 262, 720, 160), "right-top": (1098, 88, 382, 250)}
R = np.asarray(Image.open('/Users/lekan/Dev/aero-glass-demo-2026-12-09/reference/reference-full.png').convert('RGB')).astype(float)
for p in sys.argv[1:]:
    S = np.asarray(Image.open(p).convert('RGB')).astype(float)
    out = {k: round(float(np.abs(R[y:y + h, x:x + w] - S[y:y + h, x:x + w]).mean()), 2) for k, (x, y, w, h) in REG.items()}
    print(p.rsplit('/', 1)[-1], out)
