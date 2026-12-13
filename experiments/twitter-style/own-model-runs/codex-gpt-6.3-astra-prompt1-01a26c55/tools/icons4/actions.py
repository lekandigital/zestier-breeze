"""Add the feed and menu emblems to the current transparent icon sheets.

Run from the project root. This tool only reads editable vectors and the
current icon assets, so subsequent exports preserve all unrelated symbols.
"""
import json
from pathlib import Path
from render import export

if __name__ == '__main__':
    paths = json.loads(Path(__file__).with_name('actions.json').read_text())
    export(paths, Path('artifacts/fix4/actions'))
