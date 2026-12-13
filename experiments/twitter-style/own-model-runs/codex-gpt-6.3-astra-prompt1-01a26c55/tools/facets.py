from pathlib import Path
p=Path('public/glass.glsl')
s=p.read_text().replace("mix(c,core,.61*cover(d-.8)),.88*fade","mix(c,core,.64*ramp(4.,-5.,d)),.986*fade")
s=s.replace('   }else a=accountLight(p,t);','''     a+=vec3(.022,.014,.009)*ramp(624.,748.,y)*vapor(p*1.12);
     // The low angle sunlight is refracted onto the flash at the foot.
     a=shine(a,.16*glow(p,vec2(338.,806.),vec2(5.9,5.2)));
     a=shine(a,.39*glow(p,vec2(341.,804.),vec2(2.6,2.6)));
     a=shine(a,.081*reflection(p,vec2(93.,815.),vec2(9.4,3.1),1.07));
   }else{
     a=accountLight(p,t);
     a+=.012*vapor(p*1.21)+.043*(scene(p)-t);
   }''')
s=s.replace('    a=shine(a,.28*glow(p,vec2(116.,887.),vec2(72.,1.68)));','''    a=shine(a,.28*glow(p,vec2(116.,887.),vec2(72.,1.68)));
    // Two fine glancing rays separated by the dark face of the bevel.
    a=shine(a,.25*bot*band(e,.03,.41)*gauss(x-261.,68.));
    a=shine(a,.20*bot*band(d,-3.40,1.18)*gauss(x-195.,56.));
    a=shine(a,.38*bot*band(d,-3.19,.57)*gauss(x-74.,22.));
    a=shine(a,.28*bot*band(d,-3.03,.76)*gauss(x-336.,14.));
    a=ink(a,.14*bot*band(d,-.11,.6)*gauss(x-83.,35.));
    a=ink(a,.16*bot*band(d,-.15,.57)*gauss(x-321.,33.));
    a=shine(a,.21*bot*band(d,-.01,.48)*gauss(x-151.,57.));
    a=ink(a,.28*bot*band(d,-1.16,.47)*gauss(x-52.,32.));
    a=shine(a,.45*band(d,-.24,.52)*glow(p,vec2(349.,979.),vec2(9.,6.)));
    a=shine(a,.25*band(d,-2.83,.5)*glow(p,vec2(351.,977.),vec2(7.,6.)));
    a=shine(a,.34*band(d,-.15,.51)*glow(p,vec2(48.,984.),vec2(9.,4.)));
    a=ink(a,.25*band(d,-1.44,.53)*glow(p,vec2(337.,986.),vec2(13.,4.)));''')
s=s.replace('    c+=vec3(.047,.034,.027)*glow','''    if(y>413. && y<730.){
      vec2 wisps=p+vec2(2.94*fog(p*.17),1.9*vapor(p));
      float flank=ramp(1469.,1497.,x);
      vec3 cloud=vec3(.933,.958,.987);
      vec3 sky=vec3(.333,.742,.926)+vec3(.00083,.00029,.00028)*(y-478.);
      float strokes=.61*reflection(wisps,vec2(1511.1,497.),vec2(6.1,4.),-1.36)
                   +.44*reflection(wisps,vec2(1497.,515.),vec2(9.,6.),-.86)
                   +.39*reflection(wisps,vec2(1496.,545.),vec2(8.2,7.5),-1.29)
                   +.46*reflection(wisps,vec2(1510.,534.),vec2(12.,3.),-.85)
                   +.39*reflection(wisps,vec2(1520.,555.),vec2(18.,7.),-.73)
                   +.52*reflection(wisps,vec2(1526.,579.),vec2(11.,3.1),-.38)
                   +.51*reflection(wisps,vec2(1515.,606.),vec2(9.,6.6),-.51)
                   +.48*reflection(wisps,vec2(1504.,621.),vec2(11.,5.),-.44)
                   +.32*reflection(wisps,vec2(1499.,667.),vec2(13.,9.5),-.69);
      float blueGap=.37*reflection(p,vec2(1513.,542.),vec2(21.,6.),-1.07)
                  +.26*reflection(p,vec2(1519.,567.),vec2(20.,4.3),-.72)
                  +.28*glow(p,vec2(1525.,623.),vec2(33.,25.))
                  +.34*glow(p,vec2(1495.,652.),vec2(17.,17.))
                  +.37*glow(p,vec2(1516.,516.),vec2(14.,10.));
      c=mix(c,sky,blueGap*flank);
      c=mix(c,cloud,strokes*flank*(.7+.22*vapor(p*1.3)));
      c+=vec3(.017,.009,.003)*vapor(p)*flank*gauss(y-553.,57.);
    }
    c+=vec3(.047,.034,.027)*glow''')
s=s.replace('   a-=vec3(.053','''   if(p.x>1068. && p.y>733.){
      a+=vec3(.012,.008,.017)*vapor(p*1.51)*gauss(y-843.,22.);
      a-=vec3(.061,.056,.041)*glow(p,vec2(1318.,989.),vec2(119.,11.));
      a+=vec3(.025,.004,.034)*glow(p,vec2(1224.,998.),vec2(94.,3.5));
      a=shine(a,.22*band(d,0.,.54)*gauss(x-1170.,51.));
   }
   a-=vec3(.053''')
p.write_text(s)
p=Path('public/main.js')
s=p.read_text().replace('.71*grainAt(p)+.86*vapor(p);','1.12*grainAt(p)+1.14*vapor(p);')
p.write_text(s)
p=Path('public/landscape.glsl')
s=p.read_text().replace('c+=.27*t*field;',"""c+=.38*t*field;
 float reeds=fog(vec2((p.x-.387*p.y)/4.1,p.y/16.))+
             fog(vec2((p.x+.31*p.y)/3.53,p.y/12.));
 c+=vec3(.034,.017,.009)*t*reeds;""")
s=s.replace(' c+=.17*(scene(p*.56',''' c+=.013*vapor(p*1.31);
 c+=.020*fog(vec2((p.x-.56*p.y)/3.,p.y/15.));
 c+=.28*(scene(p*.56''')
p.write_text(s)
