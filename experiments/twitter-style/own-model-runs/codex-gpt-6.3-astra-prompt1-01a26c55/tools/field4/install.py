from apply import pub,dest,save
import json,sys
main=pub/'main.js';js=main.read_text()
accents=pub/'accents.glsl';text=accents.read_text()
def stage(name,anchor,callback):
 global js,text
 if name not in js.split('const shaders = ')[1].split('.split(')[0].split():
    js=js.replace(' accents live',' '+name+' accents live')
    js=js.replace("stage('accents','accents'", "stage('accents','"+name+" accents'") if "'accents','accents'" in js else js.replace("stage('accents','sun accents'","stage('accents','sun "+name+" accents'")
 if callback not in text:
    assert anchor in text
    text=text.replace(anchor,anchor+'\n    '+callback)
if 'sun' in sys.argv:
 stage('sun','if(p.y>640.)bg=farDew(p,fieldGlints(p,bg));','if(p.y>640.)bg=lowSun(p,bg);')
 mat=json.loads((pub/'materials.json').read_text())
 mat.update(json.loads((dest/'sun.json').read_text()))
 save(pub/'materials.json',mat)
if 'polish' in sys.argv:
 b=dest.parent/'borders/calibrated'
 (pub/'polish.glsl').write_text((b/'polish.glsl').read_text())
 stage('polish','if(p.y>640.)bg=lowSun(p,bg);','bg=polishedPane(p,clamp(bg,0.,1.));')
 mat=json.loads((pub/'highlights.json').read_text())
 mat.update(json.loads((b/'sun.json').read_text()))
 save(pub/'highlights.json',mat)
main.write_text(js)
accents.write_text(text)
