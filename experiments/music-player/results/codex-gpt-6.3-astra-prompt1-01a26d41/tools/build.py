from pathlib import Path
import json,base64,mimetypes,re
base=Path(__file__).resolve().parents[1]
src=base/'src'
def read(name): return (src/name).read_text()
def data(name):
 p=base/'assets'/name
 return 'data:'+mimetypes.guess_type(p.name)[0]+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
def bundle():
 css=read('player.css')+'\n'+read('text.css')
 css=re.sub(r"url\(['\"]?(?:\.\./)?assets/([\w.\-]+)['\"]?\)",lambda m:'url("'+data(m[1])+'")',css)
 shaders={f.stem:f.read_text() for f in src.glob('*.glsl')}
 images={k:data(k+'.png') for k in ('background','album-cover','glyphs')}
 code='"use strict";\nconst shaderFiles='+json.dumps(shaders)+';\nconst imageData='+json.dumps(images)+';\n'
 code+='\n'.join(read(f) for f in ('text.js','renderer.js','player.js'))
 html=read('page.html').replace('/*STYLES*/',css).replace('/*SCRIPT*/',code)
 assert not re.search('reference.png|playback-buttons.png|music-player-glass-lab',html)
 (base/'index.html').write_text(html)
 print('Offline index:',len(html),'characters')
if __name__=='__main__':bundle()
