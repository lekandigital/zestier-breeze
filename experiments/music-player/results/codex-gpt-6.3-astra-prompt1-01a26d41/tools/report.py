"""Write a concise companion to the screenshots after a successful run."""
import json,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'artifacts'/sys.argv[1]
digest=hashlib.sha256((root/'index.html').read_bytes()).hexdigest()
assert (out/'build.sha256').read_text().split()[0]==digest
assert not json.loads((out/'browser-issues.json').read_text())
assert 'PASS\nreleased' in (out/'verification.log').read_text()
metrics=json.loads((out/'metrics.json').read_text())
checks=json.loads((out/'checks.json').read_text())
renderer=(out/'renderer.txt').read_text()
hashes=[line.split()[-1] for line in (out/'stability.txt').read_text().splitlines()]
assert len(hashes)==2 and hashes[0]==hashes[1]
lines=['# Offline verification','',f'Chrome reported `{renderer}`. The two untouched 3840 × 2160 PNGs have the same SHA-256 digest. The Playwright context was offline and loaded the HTML directly from disk. The harness captured no page errors, shader failures or network requests.','',
'## Image comparisons','',
'[Full resolution](side-by-side.png) · [Overview](overview.png) · [Absolute difference](difference.png) · [8× difference](amplified.png) · [Playback crop](playback-pair.png)','',
'The reference is on the left. Mean error uses 8-bit RGB levels, and SSIM uses luminance. The designated interface rectangle includes both the plaque and the overlapping controls.','',
'| Region | Mean absolute error | SSIM |','|---|---:|---:|']
for name,label in [('frame','Full frame'),('interface','Player area'),('list','Track recess'),('header','Header'),('current','Current lyric'),('mic','Microphone'),('transport','Playback crop'),('rail','Progress rail')]:
 m=metrics[name];lines.append(f"| {label} | {m['mae']:.3f} | {m['ssim']:.5f} |")
lines+=['','## Browser checks','',
'[Input and focus screenshots](states-1.png) · [Background screenshots](states-2.png) · [Recovery and resize screenshots](states-3.png)','']
lines+=['- '+check[0]+(' at '+str(check[1])+' × '+str(check[2])+', DPR '+str(check[3]) if check[0].startswith('Viewport') else '') for check in checks]
lines+=['','The frozen view is reproducible. Some differences persist in letter contours, grain, reflections and the reconstructed rim when magnified. Hardware testing covered Linux with the NVIDIA GPU. Apple Silicon was not exercised.','',f'Build SHA-256 is `{digest}`.']
(out/'report.md').write_text('\n'.join(lines)+'\n')
