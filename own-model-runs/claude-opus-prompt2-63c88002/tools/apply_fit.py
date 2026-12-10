#!/usr/bin/env python3
"""Write a fitted material (tools/fit-<name>.json) into js/materials.js as MATERIALS.<name>.

  python3 -I tools/apply_fit.py pill [--comment "text"]

Only fields that differ from the BASE mirror in tools/fit.py are written, plus the solved
colours. The block between the markers  // <fit:NAME>  and  // </fit:NAME>  is replaced;
if there are no markers the existing `  NAME: { ...BASE, ... },` entry is replaced.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fit import BASE  # noqa: E402


def fmt(v):
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(fmt(x) for x in v) + "]"
    if isinstance(v, float):
        r = round(v, 3)
        return str(int(r)) if r == int(r) else repr(r)
    return repr(v)


def col(v, lo=-1e9):
    # not clamped to 0..255: the shader mixes in float, and a fitted haze brighter than white before its weight
    # (e.g. the right column's red, 287) is how the fit reaches the reference; clamping it here cost 15 levels
    return [int(round(max(lo, x))) for x in v]


def main():
    name = sys.argv[1]
    comment = sys.argv[sys.argv.index("--comment") + 1] if "--comment" in sys.argv else f"fitted by tools/fit.py {name}"
    d = json.loads((ROOT / f"tools/fit-{name}.json").read_text())
    M, lin = d["material"], d["linear_0_255"]
    fields = {}
    for k, v in M.items():
        b = BASE.get(k)
        if isinstance(v, list):
            v = tuple(v)
        if b is None or (tuple(b) if isinstance(b, (list, tuple)) else b) != v:
            fields[k] = v
    fields.pop("oglowAmp", None)
    names = {"b": "bias", "bu": "biasU", "bv": "biasV", "glow2": "glow2", "glow": "glow", "line2": "line2",
             "inner": "inner", "outer": "outer", "haze": "haze", "spotCol": "spotCol"}
    for k, target in names.items():
        if k in lin:
            v = lin[k]
            fields[target] = [round(x, 1) for x in v] if k in ("b", "bu", "bv") else col(v)
    for k, target in (("g", "gain"), ("gu", "gainU"), ("gv", "gainV")):
        if k in lin:
            fields[target] = [round(x / 255, 4) for x in lin[k]]
    if "oglow" in lin:
        fields["oglow"] = col(lin["oglow"], 0.0)   # added light: WebGL cannot draw a negative one
        fields["oglowAmp"] = 1
    geo = d.get("geometry", {})
    if abs(geo.get("dr", 0)) >= 0.5:
        print(f"note: the fit wants the corner radius {geo['dr']:+.2f} px (change it in css/aero.css)")
    if geo:
        fields["inset"] = [round(geo.get("rx0", 0), 3), round(geo.get("ry0", 0), 3),
                           round(-geo.get("rx1", 0), 3), round(-geo.get("ry1", 0), 3)]
    lines = [f"  // <fit:{name}> {comment}"]
    key = name if name.isidentifier() else repr(name)
    lines.append(f"  {key}: {{ ...BASE,")
    items = [f"{k}: {fmt(v)}" for k, v in fields.items()]
    row = "   "
    for it in items:
        if len(row) + len(it) + 2 > 110:
            lines.append(row.rstrip())
            row = "   "
        row += " " + it + ","
    lines.append(row.rstrip())
    lines.append("  },")
    lines.append(f"  // </fit:{name}>")
    block = "\n".join(lines) + "\n"
    p = ROOT / "js/materials.js"
    s = p.read_text()
    marked = re.compile(rf"  // <fit:{name}>.*?  // </fit:{name}>\n", re.S)
    if marked.search(s):
        s = marked.sub(lambda _: block, s)
    else:
        start = s.index(f"  {key}: {{ ...BASE,")
        # back up over the comment lines directly above the entry
        while True:
            prev = s.rfind("\n", 0, start - 1)
            if s[prev + 1:start].lstrip().startswith("//"):
                start = prev + 1
            else:
                break
        end = s.index("\n  },\n", start) + len("\n  },\n")
        s = s[:start] + block + s[end:]
    p.write_text(s)
    print(block)


if __name__ == "__main__":
    main()
