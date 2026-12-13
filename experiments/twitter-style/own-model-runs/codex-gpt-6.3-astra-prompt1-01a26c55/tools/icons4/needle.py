"""Render three final vector refinements over the current icon atlases."""
import json
from pathlib import Path
from render import export

if __name__=='__main__':
    records=json.loads(Path(__file__).with_name('needle.json').read_text())
    export(records, Path('artifacts/fix4/needle'))
