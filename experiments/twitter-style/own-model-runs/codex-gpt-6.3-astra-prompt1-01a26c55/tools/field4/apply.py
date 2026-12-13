"""Install the displacement knots and original-only wallpaper pass."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[2]
pub=root/'public'
dest=root/'artifacts/fix4/grass'
def save(name,groups):
    lines=[]
    for group,records in groups.items():
        block=',\n    '.join(json.dumps(r,separators=(',',':')) for r in records)
        lines.append(f'  "{group}": [\n    {block}\n  ]')
    name.write_text('{\n'+',\n'.join(lines)+'\n}\n')
def install():
    mat=json.loads((pub/'materials.json').read_text())
    for name in ('West','Low','Bank','East'):
        rows=json.loads((dest/(name+'.json')).read_text())
        mat['Wind'+name]=[[round(v,3) for v in row] for row in rows]
    save(pub/'materials.json',mat)
    (pub/'bend.glsl').write_text(Path(__file__).with_name('bend.glsl').read_text())
    file=pub/'main.js'; js=file.read_text()
    if 'const field=stage' not in js:
        js=js.replace('meadow wall extend','meadow wall bend extend')
        js=js.replace("  const original=[","  const field=stage('bend','bend','bentField(p)');\n  const original=[")
        js=js.replace('    draw(wallpaper,bg.key,bg.code,blurred.texture);',
          '''    // Reuse the temporary buffer after the two scattering passes.
    draw(horizontal,bg.key,bg.code,blurred.texture);
    src=horizontal.texture;
    draw(wallpaper,field.key,field.code);''')
    file.write_text(js)
if __name__=='__main__':install()
