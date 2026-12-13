"""Verify the local server boundary, allowed image assets, and clean reload."""
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
import numpy as np
import hashlib,json,sys
root=Path(__file__).resolve().parents[1]
out=root/'artifacts'/sys.argv[1]
public=root/'public'
resources=Path.home()/'aero-twitter-glass-lab/public'
targets=[resources/'reference.png',resources/'reference-images/e7-glass-pill-search-bar.png']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pixels(p):
 with Image.open(p) as im:
  return np.asarray(im.convert("RGB")).astype(np.int16)
files={str(f.relative_to(public)):sha(f) for f in public.rglob('*') if f.is_file()}
for f in files:
 assert not (public/f).is_symlink()
 assert 'reference' not in f.lower()
 assert (public/f).resolve().is_relative_to(public)
assert not set(sha(t) for t in targets).intersection(files.values())
assert files['assets/aero-bg.png']==sha(resources/'aero-bg.png')
assert files['assets/checkerboard.png']==sha(Path.home()/'aero-glass-runs-2026-12-12/before-fix4/public/assets/checkerboard.png')
with Image.open(public/'assets/icons@2x.png') as im:
 assert im.size==(3070,2048) and im.mode=='RGBA'
gif_files={'assets/'+n+'.gif' for n in ['sunrise','bubbles','starlight']}
assert set(f for f in files if f.startswith('assets/'))==gif_files|{'assets/aero-bg.png','assets/icons.png','assets/checkerboard.png','assets/icons@2x.png'}
with Image.open(public/'assets/icons.png') as im:
 assert im.size==(1535,1024) and im.mode=='RGBA'
 transparent=(np.array(im)[:,:,3]==0).mean()
 assert transparent>.9
allowed=set(files)-gif_files-{'assets/icons@2x.png','icons.svg','vendor/three.LICENSE'}
for folder in [out,out/'reload']:
 capture=json.loads((folder/'capture.json').read_text())
 assert not capture['errors']
 status=capture['status']
 assert status['dpr']==1 and '3090 Ti' in status['gpu'] and status['pass']=='complete'
 assert status['width']==1535 and status['height']==1024 and not status['glError']
 assert capture['viewport']==[1535,1024,1,1]
 origins=set()
 requests=set()
 for url in capture['requests']:
  u=urlparse(url)
  assert u.scheme=='http' and u.hostname=='127.0.0.1' and not u.query
  origins.add(u.netloc)
  requests.add(u.path.lstrip('/'))
 assert len(origins)==1 and requests==allowed,(requests-allowed,allowed-requests)
base=pixels(out/'browser.png')
again=pixels(out/'reload/browser.png')
target=pixels(targets[0])
assert base.shape==again.shape==target.shape==(1024,1535,3)
d=np.abs(base-target)
metrics=json.loads((out/'metrics.json').read_text())['full']
different=int((d.max(2)>0).sum())
assert different==metrics['differingPixels']
reload_changed=int(((base!=again).any(2)).sum())
assert not reload_changed
samples=[(1110,42),(1110,62),(1215,42),(1215,62),(1215,80),(1215,83),(1340,62),(1340,83)]
result=dict(metrics=metrics,exactRGBPixels=int((d.max(2)==0).sum()),totalPixels=1535*1024,referencePixelEqual=not different,
 cleanReloadDifferentPixels=reload_changed,captureStatus=status,viewport=capture['viewport'],
 searchCalibration=[dict(at=[x,y],ref=target[y,x].tolist(),actual=base[y,x].tolist()) for x,y in samples],
 sha256First=sha(out/'browser.png'),sha256Reload=sha(out/'reload/browser.png'),publicFileHashes=files,
 cleanWallpaperByteEqual=True,referenceHashInPublic=False,requests=sorted(requests),
 externalRequests=0,transparentIconLayerPercent=round(100*transparent,2))
(out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print('Checked %d requests in each capture, 0 external, 0 reference assets.'%len(requests))
print('Reload different pixels:',reload_changed,'\nReference different pixels:',different)
print(json.dumps(metrics,indent=2))
