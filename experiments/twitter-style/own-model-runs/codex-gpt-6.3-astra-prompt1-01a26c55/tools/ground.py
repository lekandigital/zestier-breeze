from pathlib import Path
p=Path('public/meadow.glsl')
s=p.read_text().replace('distant+vec3(.013,.032,.007),.51*fade','distant-vec3(.048,.033,.033),.40*fade').replace('vec3(.02,-.017,.016)*glow','vec3(-.012,-.013,-.029)*glow').replace('vec3(.033,.008,-.009)*glow','vec3(.014,-.005,-.009)*glow')
s=s.replace('   if(x>1074.){','''   // At the base of the frame the glass ends in a scattering of
   // overlapping tufts. The sharpest blades are nearest to the viewer.
   if(y>973. && x<1100.){
     vec3 base=c;
     c=mdBlade(c,p,vec2(387.,979.),vec2(431.,1036.),-6.2,5.2,2.5,vec3(.18,.49,.037),.92);
     c=mdBlade(c,p,vec2(436.,1030.),vec2(442.,980.),1.1,9.,3.9,vec3(.118,.388,.031),.87);
     c=mdBlade(c,p,vec2(470.,986.),vec2(449.,1033.),-1.6,5.1,2.,vec3(.224,.536,.042),.73);
     c=mdBlade(c,p,vec2(459.,960.),vec2(500.,1048.),-4.2,11.4,9.13,vec3(.19,.484,.004),.87);
     c=mdBlade(c,p,vec2(510.,983.),vec2(531.,1046.),5.,14.4,6.,vec3(.043,.265,.017),.74);
     c=mdBlade(c,p,vec2(516.,985.),vec2(544.,1027.),.85,4.6,2.64,vec3(.263,.576,.019),.86);
     c=mdBlade(c,p,vec2(553.,1037.),vec2(569.,977.),4.8,8.2,4.5,vec3(.046,.262,.012),.83);
     c=mdBlade(c,p,vec2(575.,984.),vec2(585.,1041.),-7.3,13.4,5.5,vec3(.241,.534,.015),.76);
     c=mdBlade(c,p,vec2(598.,987.),vec2(567.,1046.),2.1,4.,2.3,vec3(.244,.507,.022),.78);
     c=mdBlade(c,p,vec2(637.,977.),vec2(608.,1041.),8.,6.7,3.,vec3(.204,.527,.039),.72);
     c=mdBlade(c,p,vec2(643.,978.),vec2(671.,1036.),-7.,10.3,6.,vec3(.074,.293,.012),.9);
     c=mdBlade(c,p,vec2(751.,973.),vec2(704.,1040.),6.,5.,4.6,vec3(.164,.456,.072),.56);
     c=mdBlade(c,p,vec2(789.,977.),vec2(813.,1040.),-.7,8.8,5.1,vec3(.105,.352,.019),.87);
     c=mdBlade(c,p,vec2(868.,978.),vec2(899.,1031.),-5.3,5.2,2.4,vec3(.27,.534,.022),.78);
     c=mdBlade(c,p,vec2(890.,978.),vec2(914.,1041.),-.25,4.7,3.,vec3(.208,.501,.011),.88);
     c=mdBlade(c,p,vec2(918.,969.),vec2(947.,1041.),-2.7,6.4,3.4,vec3(.051,.291,.016),.77);
     c=mdBlade(c,p,vec2(936.,974.),vec2(962.,1040.),2.6,5.7,2.3,vec3(.221,.486,.014),.88);
     c=mdBlade(c,p,vec2(1027.,969.),vec2(1059.,1034.),5.3,9.,6.2,vec3(.255,.551,.017),.81);
     c=mdBlade(c,p,vec2(1063.,979.),vec2(1097.,1039.),-3.2,11.7,5.1,vec3(.22,.52,.008),.84);
     c=mix(base,c,ramp(973.,1002.,y));
   }
   if(x>1074.){''')
s=s.replace('vec2(1247.,1019.),-11.4,8.6,3.54,vec3(.362,.617,.061),.97','vec2(1253.,1038.),-8.4,8.3,1.47,vec3(.36,.598,.03),.94').replace('vec2(1312.,1017.),vec2(1249.,920.),6.5,5.6,3.43','vec2(1312.,1032.),vec2(1247.,920.),2.7,5.6,2.4')
s=s.replace('     c=mdBlade(c,p,vec2(1488.,983.)','''     c=mdBlade(c,p,vec2(1207.,933.),vec2(1239.,1037.),-5.2,5.2,2.43,vec3(.29,.559,.009),.85);
     c=mdBlade(c,p,vec2(1328.,943.),vec2(1373.,1035.),4.4,7.7,4.3,vec3(.069,.309,.026),.72);
     c=mdBlade(c,p,vec2(1438.,946.),vec2(1371.,1049.),3.2,7.3,1.83,vec3(.236,.521,.018),.68);
     c=mdBlade(c,p,vec2(1488.,983.)''')
p.write_text(s)
p=Path('public/accents.glsl')
s=p.read_text().replace('.57*acGlint(p-vec2(438.,1013.3),.43','.76*acGlint(p-vec2(438.4,1013.3),.49').replace('.25*acGlint(p-vec2(535.5,1014.1),.42','.29*acGlint(p-vec2(535.6,1015.1),.58').replace('.33*acGlint(p-vec2(777.6,1012.4),.71','.46*acGlint(p-vec2(778.6,1012.4),.85').replace('.26*acGlint(p-vec2(685.,1006.),.46','.46*acGlint(p-vec2(685.,1006.),.69').replace('bg=mix(bg,vec3(.4,.64,.71),.23*acG(p-vec2(732.,1015.),vec2(95.,17.)));','''bg=mix(bg,vec3(.4,.64,.71),.175*acG(p-vec2(732.,1015.),vec2(95.,17.)));
       bg=mix(bg,vec3(.92,.99,.16),.55*acG(p-vec2(535.5,1015.),2.5));
       bg=mix(bg,vec3(.85,.82,1.),.41*acG(acRotate(p-vec2(778.,1012.7),vec2(1.,.54)),vec2(4.4,1.7)));
       bg=mix(bg,ivory,.34*acBlade(p,vec2(771.,999.),vec2(797.,1029.),-4.,2.7,.51)
              +.21*acBlade(p,vec2(687.,991.),vec2(695.,1034.),.22,3.6,.65)
              +.18*acBlade(p,vec2(394.,990.),vec2(428.,1032.),-3.1,2.3,.37));''')
s=s.replace('vec2(1385.,1015.),vec2(1472.,977.),-5.2,2.33,.52','vec2(1388.,1016.),vec2(1463.,978.),-8.9,2.,.556')
s=s.replace('    if(p.y>998.){','''    if(p.x>1210. && p.x<1350. && p.y>928.){
       float glint=.24*acBlade(p,vec2(1245.,1001.),vec2(1311.,971.),-3.88,3.6,.42)
                  +.16*acBlade(p,vec2(1227.,1009.),vec2(1256.,1026.),-4.1,1.96,.62);
       bg=mix(bg,ivory,glint);
    }
    if(p.y>998.){''')
p.write_text(s)
p=Path('public/main.js')
p.write_text(p.read_text().replace('grainAt(p)+1.08*vapor(p);','.71*grainAt(p)+.86*vapor(p);'))
