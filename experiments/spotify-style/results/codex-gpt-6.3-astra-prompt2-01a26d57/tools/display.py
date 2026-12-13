"""Build the original, limited display lettering used for the album heading.

The paths below are hand-authored in cap-height coordinates. No image input.
Keep the title as one native text run, with ordinary fonts for smaller headings.
"""
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import parse_path

# Letter advances include optical spacing for this one display size.
LETTERS = {
    ".notdef": (60, ""),
    "space": (27, ""),
    # A flat-topped numeral for the counters and time readouts.
    "3": (73.5, """M7 2 H62 V12 L38 36 C54 36 66 46 66 63
          C66 81 53 93 34 93 C17 93 4 83 3 67 L15 65
          C16 76 23 82 34 82 C46 82 54 74 54 63 C54 52 46 46 34 46
          Q29 46 26 47 L21 38 L47 13 H7 Z"""),
    "A": (89, """M0 91 L33.5 .5 H56.5 L89.5 91 H68.5 L62.3 72.5 H27.1 L20.9 91 Z
                  M44.7 22 L33.3 55 H56.1 Z"""),
    "G": (98, """M88 91 H73.3 L72.5 82.6 C66.6 89.3 57.8 93 46.8 93
                  C19.5 93 0 73.6 0 46.2 C0 18.3 20 -1.5 47 -1.5
                  C68 -1.5 83.8 10 88.3 26.7 L70.1 32.9
                  C66.8 22.3 58.4 16.3 47.3 16.3 C31.6 16.3 20.8 28.2 20.8 46
                  C20.8 63.5 31.8 75.4 47.9 75.4 C59.6 75.4 67.9 69.8 70.4 59.3
                  H45 V43.2 H88 Z"""),
    "i": (34.5, """M11 -1.5 C17.5 -1.5 22.5 3.1 22.5 9.2 C22.5 15.4 17.5 20.1 11 20.1
                  C4.9 20.1 0 15.4 0 9.2 C0 3 4.9 -1.5 11 -1.5 Z
                  M1.7 28 H20.8 V91 H1.7 Z"""),
    "r": (48, """M0 28 H18.1 V37.4 C21.7 30.9 27.2 27.3 35.7 27.3
                  Q38.4 27.3 40.4 27.8 V46.6 Q37.5 46 34.6 46
                  C23.7 46 19.3 52.1 19.3 63.4 V91 H0 Z"""),
    "l": (34, "M0 0 H19.5 V91 H0 Z"),
    "L": (67, "M0 .5 H20.5 V72.6 H60.4 V91 H0 Z"),
    "k": (64.7, """M0 0 H19.3 V50.4 L40.5 28 H64.2 L40 54.6 L65.2 91 H42 L26.2 67.5
                   L19.3 75 V91 H0 Z"""),
    "e": (76, """M64 63.9 H19.4 C20.6 72.9 26.7 77.3 34.3 77.3 C40.9 77.3 45.1 74.6 47.7 68.8
                  L63.6 73 C59.4 85.6 48.4 93 33.7 93 C13.5 93 0 79.6 0 59.3
                  C0 40.3 13.7 25.8 32.2 25.8 C52.4 25.8 65.1 39.5 64 63.9 Z
                  M19.8 52.2 H46.2 C45.4 44.8 40.1 40.5 32.6 40.5 C26 40.5 21.3 44.8 19.8 52.2 Z"""),
    "M": (114, """M0 .5 H26.1 L51.4 63 L76.8 .5 H103.2 V91 H83.6 V31 L59.2 91 H43.3
                   L19.2 31.1 V91 H0 Z"""),
}

def build():
    font = FontBuilder(1280, isTTF=True)
    font.setupGlyphOrder(list(LETTERS))
    font.setupCharacterMap({ord(' ' if k == 'space' else k):k for k in LETTERS if k != '.notdef'})
    shapes,metrics = {},{}
    for name, (advance, paths) in LETTERS.items():
        pen = TTGlyphPen(None)
        out = TransformPen(Cu2QuPen(pen, 0.5), (10,0,0,-10,0,910))
        if paths:
            parse_path(paths, out)
        shapes[name]=pen.glyph()
        metrics[name]=(round(advance*10),40 if name=="3" else 0)
    font.setupGlyf(shapes)
    font.setupHorizontalMetrics(metrics)
    font.setupHorizontalHeader(ascent=1020,descent=-260)
    font.setupNameTable(dict(familyName='Aero Display',styleName='Regular',fullName='Aero Display',psName='AeroDisplay'))
    font.setupOS2(sTypoAscender=1020,sTypoDescender=-260,usWinAscent=1020,usWinDescent=260,fsSelection=64,sCapHeight=910,sxHeight=630)
    font.setupPost()
    font.font.flavor='woff2'
    font.save(Path(__file__).resolve().parents[1]/'assets/fonts/aero-display.woff2')

if __name__ == '__main__':
    build()
