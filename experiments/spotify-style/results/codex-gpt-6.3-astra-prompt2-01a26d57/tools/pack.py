"""Assemble a file://-compatible copy. Only include the demo and its local assets."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]
pages=['index.html','aero.css','header.css','player.css','album.css','header.js','player.js','album.js','controls.js']
with ZipFile(root/'spotify-aero.zip','w',compression=ZIP_DEFLATED,compresslevel=9) as out:
    for name in pages:
        out.write(root/name,name)
    for folder in ('assets','vendor'):
        for file in sorted((root/folder).rglob('*')):
            if file.is_file():
                out.write(file,file.relative_to(root))
