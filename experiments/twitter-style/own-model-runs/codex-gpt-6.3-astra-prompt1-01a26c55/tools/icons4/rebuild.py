"""Recreate all 47 edited symbol boxes in a single operation."""
import json
from pathlib import Path
from render import export

if __name__ == '__main__':
    source = Path(__file__).parent
    combined = {}
    for name in ('drawing.json', 'actions.json', 'needle.json'):
        combined.update(json.loads((source / name).read_text()))
    export(combined, Path('artifacts/fix4/needle/rebuilt'))
