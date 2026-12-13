    // Small dispersion of the upper and lower reflections as the light
    // crosses the bluish interior. Positions use the local lens bevel.
    c+=srSky(p,vec2(1117.,62.),vec2(27.,4.7),.024,vec3(.96,-1.36,-.81));
    c+=srSky(p,vec2(1216.,54.),vec2(31.,9.),.0,vec3(-1.67,-1.42,-1.14));
    c+=srSky(p,vec2(1329.,63.),vec2(46.,8.),.018,vec3(.66,1.22,.7));
    c+=srSky(p,vec2(1369.,53.),vec2(9.,3.6),.023,vec3(2.19,1.9,1.3));
    c+=srArc(bevel,vec2(1085.,1.92),vec2(20.,1.04),upper,vec3(-1.3,-3.3,-4.7));
    c+=srArc(bevel,vec2(1105.,0.),vec2(33.,.48),upper,vec3(1.3,-1.8,.0));
    c+=srArc(bevel,vec2(1106.,4.6),vec2(23.,1.48),upper,vec3(3.4,3.3,2.1));
    c+=srArc(bevel,vec2(1223.,2.8),vec2(28.,1.65),upper,vec3(-1.9,-2.1,-.9));
    c+=srArc(bevel,vec2(1285.,.82),vec2(18.,.46),upper,vec3(3.5,4.6,3.1));
    c+=srArc(bevel,vec2(1339.,0.),vec2(19.,.51),upper,vec3(-2.2,1.44,2.26));
    c+=srArc(bevel,vec2(1078.,2.8),vec2(9.,1.28),lower,vec3(4.33,2.1,.43));
    c+=srArc(bevel,vec2(1110.,1.4),vec2(13.,.73),lower,vec3(-7.2,-1.3,1.97));
    c+=srArc(bevel,vec2(1119.,5.7),vec2(29.,3.92),lower,vec3(-2.6,-1.8,-.75));
    c+=srArc(bevel,vec2(1223.,.7),vec2(23.,.94),lower,vec3(1.51,.63,.77));
    c+=srArc(bevel,vec2(1288.,3.14),vec2(20.,.5),lower,vec3(-.36,2.35,1.24));
    c+=srArc(bevel,vec2(1340.,2.6),vec2(17.,.89),lower,vec3(2.88,2.12,1.65));
