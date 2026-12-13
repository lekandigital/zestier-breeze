from capture import root, session, snap
from shutil import copytree
from pathlib import Path
d=root/'artifacts/fix3/frost'
private=d/'public'
copytree(root/'public',private,dirs_exist_ok=True)
source=(d/'old.glsl').read_text()
# Isolate the diffusing material from foreground stems.
base=source[:source.index('// Defocused foreground')]+"""
vec3 reedBank(vec2 p,int row){return vec3(0.);}
vec3 feedMeadow(vec2 p,vec3 c){
 float t=ramp(814.,985.,p.y);
 c-=t*vec3(.009,.005,.002);
 c-=vec3(.03,.021,.014)*glow(p,vec2(461.,983.),vec2(55.,39.));
 c=shine(c,.26*reflection(p,vec2(549.,980.),vec2(6.8,3.14),-.5)+.20*glow(p,vec2(578.,937.),vec2(2.8,4.7)));
 c=shine(c,.47*glow(p,vec2(568.,972.),vec2(2.8,2.3))+.24*glow(p,vec2(846.,949.),vec2(3.8,2.9)));
 return c;
}
vec3 wingMeadow(vec2 p,vec3 c) {
 return lights(c,p,T_cLight3);
}
"""
(private/'landscape.glsl').write_text(base)
with session(private) as sess:snap(sess,d)

