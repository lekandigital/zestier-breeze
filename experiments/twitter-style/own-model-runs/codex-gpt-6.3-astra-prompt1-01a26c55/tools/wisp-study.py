"""Thin sunlit wisps and shade around the larger cumulus and cirrus banks."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'artifacts/fix3/scenery'))
import sky
from multiprocessing import Pool
sky.B=Image.open(root/'artifacts/fix3/detail/browser.png').convert('RGB')
def wisps(bbox,skyColor,strokes):
    return bbox,skyColor,(.00168,.00069,.00021),(.992,.992,.976),(.81,.954,.99),strokes
sky.groups={
    'SunCrest': wisps((178,446,307,554),(.202,.701,.92),[
        (231,458,4,3,-30,.03),(216,466,3,2.4,-24,.04),(237,464,5,2.4,33,-.045),
        (249,468,3,2,26,.047),(235,481,5,2,-13,-.06),(250,478,4,3,29,.055),
        (206,478,6,3,45,.06),(202,482,5,2.2,34,-.05),(217,495,6,3,16,.065),
        (227,491,7,2.1,25,.056),(243,497,8,2,51,.054),(255,493,6,3,52,-.067),
        (263,504,6,3,-18,.046),(273,503,5,2,5,.05),(276,513,6,2.5,-17,-.061),
        (263,518,4,2.8,-17,.051),(253,524,6,2,-51,.048),(282,528,7,2.6,32,.047),
        (294,533,4,2.4,47,-.06),(273,542,5,2.4,12,-.045)]),
    'SunVeil':wisps((174,348,325,435),(.07,.617,.88),[
        (195,372,7,2.1,35,.06),(212,378,5,1.8,17,-.035),(223,389,12,1.9,11,.054),
        (230,393,5,2,31,.05),(252,401,6,2,21,.04),(254,407,8,2,31,-.044),
        (278,413,12,2,24,.032),(286,422,9,2,17,-.03),(296,389,5,2,-28,.03)]),
    'SunSpume':wisps((1487,467,1535,679),(.342,.695,.91),[
        (1515,487,5,2,49,.05),(1511,498,5,2.5,-39,.055),(1516,501,4,2.1,-35,-.06),
        (1499,503,5,3,-34,.04),(1507,509,4,3,23,-.05),(1496,515,7,3,-41,.06),
        (1511,534,7,2,-26,-.064),(1492,542,6,3,-43,.07),(1507,550,8,3,-43,-.07),
        (1496,554,6,2,-39,-.055),(1503,563,7,2,-23,.037),(1523,573,6,2,-20,.041),
        (1511,612,5,3,-39,.044),(1525,602,5,2,-33,-.043),(1520,616,6,2,-31,.04),
        (1499,617,6,2,-22,.065),(1508,628,8,2,-26,-.06),(1495,655,6,3,-47,.046),
        (1505,664,7,3,-32,-.051),(1510,661,6,3,-31,.047),(1523,663,7,2,-29,.054)])}
if __name__=='__main__':
    with Pool(3)as pool: result=dict(pool.map(sky.fit,sky.groups))
    out=root/'artifacts/fix3/dew/public'
    file=out/'highlights.json'
    data=json.loads(file.read_text())
    data.update(result)
    file.write_text('{\n'+',\n'.join('  "'+k+'": [\n    '+',\n    '.join(json.dumps(l) for l in v)+'\n  ]' for k,v in data.items())+'\n}\n')
    file=out/'accents.glsl'
    s=file.read_text()
    s=s[:s.index('#ifndef LIVE\n// A narrow curved wedge')]+'''#ifndef LIVE
vec3 wisps(vec2 p,vec3 c,int row){
    vec4 sky=param(row+1);
    vec3 air=sky.rgb+(p.y-sky.a)*param(row+2).rgb;
    vec3 sun=param(row+3).rgb,shade=param(row+4).rgb;
    int end=last(row);
    for(int i=row+5;i<end;i+=2){
        vec4 arc=param(i),tilt=param(i+1);
        vec2 d=p-arc.xy;
        vec2 v=vec2(dot(d,tilt.yx),dot(d,vec2(-tilt.x,tilt.y)))/arc.zw;
        vec3 mist=tilt.z<0.?air:mix(sun,shade,tilt.w);
        c=mix(c,mist,abs(tilt.z)*exp(-.5*dot(v,v)));
    }
    return c;
}
vec3 sunlitMist(vec2 p,vec3 c){
    if(p.x>1479. && p.y>453. && p.y<698.)
        return mix(c,wisps(p,c,T_SunSpume),ramp(1483.,1489.,p.x));
    if(p.x>150. && p.x<342. && p.y>332. && p.y<572.)
        return wisps(p,c,p.y>440.?T_SunCrest:T_SunVeil);
    return c;
}
'''+s[s.index('// A narrow curved wedge'):]
    s=s.replace('bg=acDew(p,bg);','bg=sunlitMist(p,acDew(p,bg));')
    file.write_text(s)

