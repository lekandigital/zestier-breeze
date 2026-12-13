"""Confirm the origin of embedded files, record their hashes and check browser diagnostics."""
from pathlib import Path
import sys, json, base64, hashlib, re
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1])
public=Path.home()/'spotify-glass-lab/public'
runtime=(root/'dist/aero.js').read_bytes()+(root/'dist/index.html').read_bytes()
files=[Path('background.jpeg')]+sorted(p.relative_to(root/'assets') for p in (root/'assets/images').glob('*.png'))
def sha(b):
    return hashlib.sha256(b).hexdigest()
sources={}
for f in files:
    raw=(public/f).read_bytes()
    assert raw==(root/'assets'/f).read_bytes(),f
    assert base64.b64encode(raw) in runtime,f
    sources[sha(raw)]=str(f)
embedded=[sha(base64.b64decode(data)) for data in re.findall(rb'data:image/(?:png|jpeg);base64,([a-zA-Z0-9+/]+=*)',runtime)]
assert set(embedded)==set(sources)
for f in [Path('reference.jpeg'),Path('reference-images/player-bar.png')]:
    raw=(public/f).read_bytes()
    assert raw not in runtime and base64.b64encode(raw) not in runtime and f.name.encode() not in runtime
assert Image.open(out/'full.png').size==(2368,1750)
assert not json.loads((out/'errors.json').read_text())
audit=dict(image_sources=sources,images=len(embedded),reference_files_embedded=False,
           runtime={str(f.relative_to(root)):sha(f.read_bytes()) for f in (root/'dist').rglob('*') if f.is_file()})
(out/'assets.json').write_text(json.dumps(audit,indent=2))
print(f"Verified {len(embedded)} embedded images against the supplied wallpaper and art. No comparison images or capture errors.")
