"""Write fitted glyphs (tools/fit-glyph-NAME.json) into their <symbol> in index.html.
The colour is measured, not assumed: the reference's RGB is regressed on the fitted coverage (per channel,
around each instance's local background), giving the glyph's effective colour. For a spec with several instances
(the feed rows) each occurrence of <use href="#SYMBOL"/> in document order gets its row offset (--tx/--ty) and the
colour inline; for a single instance the colour is printed (the toolbar keeps its colours on its spans).
  python3 -I tools/apply_glyph.py NAME:SYMBOL_ID[:attr=value for the first shape] ..."""
import sys, json, re
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import fit_glyph as fg

ROOT = fg.ROOT
refrgb = np.asarray(Image.open(ROOT + '/reference/reference-full.png').convert('RGB')).astype(float)
html = open(ROOT + '/index.html').read()
for a in sys.argv[1:]:
    name, sym, *extra = a.split(':')
    sp = fg.SPECS[name]
    prims = json.load(open(ROOT + '/tools/fit-glyph-%s.json' % name))
    insts = fg.instances(sp)
    d = fg.offsets(prims, len(insts))
    targets, bgs = zip(*[fg.ink_of(fg.REF, it['box'], sp.get('light', False)) for it in insts])
    l, A = fg.loss_all(prims, sp, targets)
    num, den, bgc_all = np.zeros(3), 0.0, []
    for k, it in enumerate(insts):
        x0, y0, x1, y1 = it['box']
        cov = fg.render(prims, [it['map'][0] + d[k][0], it['map'][1] + d[k][1]] + it['map'][2:], sp['vc'], it['box'])
        rgb = refrgb[y0:y1, x0:x1]
        bgc = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), axis=0)
        num += (cov[..., None] * (rgb - bgc)).sum(axis=(0, 1)); den += (cov * cov).sum(); bgc_all.append(bgc)
    bgc = np.mean(bgc_all, axis=0)
    col = tuple(int(round(v)) for v in np.clip(bgc + num / den, 0, 255))
    body = fg.svg(prims).split('\n')
    if extra:   # e.g. square:i-square:fill=rgba(255,255,255,0.45) sets the first shape's fill
        k_, v_ = extra[0].split('=', 1)
        body[0] = re.sub(r'%s="[^"]*"' % k_, '%s="%s"' % (k_, v_), body[0]) if ('%s="' % k_) in body[0] else body[0].replace('/>', ' %s="%s"/>' % (k_, v_))
    m = re.search(r'(<symbol id="%s" viewBox="[^"]*">)(.*?)(\n\s*</symbol>)' % re.escape(sym), html, re.S)
    assert m, sym
    html = html[:m.start(2)] + '\n      ' + '\n      '.join(body) + html[m.end(2):]
    if len(insts) > 1:
        uses = list(re.finditer(r'<svg class="icon"( style="[^"]*")?><use href="#%s"/>' % re.escape(sym), html))
        assert len(uses) == len(insts), (sym, len(uses))
        for k, mm in reversed(list(enumerate(uses))):
            st = ' style="--tx:%.2fpx; --ty:%.2fpx; color: rgb(%d, %d, %d)"' % (d[k][0], d[k][1], *col)
            html = html[:mm.start()] + '<svg class="icon"%s><use href="#%s"/>' % (st, sym) + html[mm.end():]
    print('%-9s loss %.1f  ink %.1f  colour rgb(%d, %d, %d)  panel %s  offsets %s' % (name, l, A, *col, tuple(int(v) for v in bgc), [[round(a_, 2), round(b_, 2)] for a_, b_ in d] if len(insts) > 1 else '-'))
open(ROOT + '/index.html', 'w').write(html)
