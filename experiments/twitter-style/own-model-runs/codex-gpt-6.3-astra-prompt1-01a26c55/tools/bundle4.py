"""Bundle only the already verified local page. No measurements or studies."""
from pathlib import Path
import sys,hashlib,json
from zipfile import ZipFile,ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
out=root/'artifacts'/sys.argv[1]
hashes=json.loads((out/'verification.json').read_text())['publicFileHashes']
path=out/'aero-glass.zip'
with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=7) as archive:
    for name,sha in sorted(hashes.items()):
        data=(root/'public'/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==sha,name
        archive.writestr(name,data)
with ZipFile(path) as archive:
    assert set(archive.namelist())==hashes.keys()
    for name,sha in hashes.items():
        assert hashlib.sha256(archive.read(name)).hexdigest()==sha
print(f'{path} ({len(hashes)} verified files)')
