   // Polished upper edge. Three different facets carry the sky, the
   // broken blue streak and the narrow caustic just above the inner face.
   if(y<43. && x>399. && x<1472.) {
      float along=ramp(407.,419.,x)*ramp(1457.,1408.,x);
      vec3 extinction=along*gauss(y-24.37,.55)*vec3(14.,9.,4.);
      extinction+=along*gauss(y-23.72,.5)*vec3(0.,8.,12.);
      extinction+=vec3(41.,24.,14.)*(
         1.14*glow(p,vec2(429.,24.26),vec2(23.,.53))+
         .61*glow(p,vec2(507.,24.48),vec2(39.,.52))+
         glow(p,vec2(676.,24.1),vec2(29.,.68))+
         glow(p,vec2(945.,24.41),vec2(34.,.47)));
      extinction+=vec3(3.,16.,12.)*glow(p,vec2(520.,25.6),vec2(90.,1.15));
      extinction+=vec3(4.,18.,23.)*glow(p,vec2(1044.,25.8),vec2(44.,1.43));
      extinction+=vec3(98.,35.,6.)*(glow(p,vec2(1232.,25.),vec2(53.,.57))+
                              .70*glow(p,vec2(1383.,25.),vec2(32.,.57)));
      extinction+=vec3(21.,6.,3.)*glow(p,vec2(1257.,25.24),vec2(15.,.45));
      extinction+=vec3(23.,18.,6.)*glow(p,vec2(974.,25.63),vec2(11.,.57));

      // Blue channel stays bright within the concave shadow.
      extinction+=vec3(64.,31.,9.)*glow(p,vec2(612.,27.54),vec2(31.,.95));
      extinction+=vec3(72.,32.,11.)*glow(p,vec2(783.,27.32),vec2(54.,.86));
      extinction+=vec3(114.,52.,12.)*glow(p,vec2(1139.,27.46),vec2(45.,1.07));
      extinction+=vec3(64.,32.,14.)*glow(p,vec2(1304.,27.6),vec2(38.,.84));
      extinction+=vec3(53.,13.,6.)*glow(p,vec2(1403.,27.88),vec2(10.,.87));
      extinction+=vec3(38.,4.,0.)*(glow(p,vec2(1226.,30.46),vec2(58.,.54))+
                          glow(p,vec2(1384.,30.6),vec2(39.,.59)));
      extinction+=vec3(49.,35.,19.)*glow(p,vec2(442.,29.46),vec2(43.,.46));
      extinction+=vec3(26.,24.,14.)*glow(p,vec2(1062.,27.11),vec2(41.,.95));
      extinction+=vec3(22.,28.,14.)*glow(p,vec2(456.,27.79),vec2(12.,.67));
      extinction+=vec3(5.,24.,23.)*glow(p,vec2(568.,26.55),vec2(135.,.43));
      extinction+=vec3(0.,12.,18.)*(glow(p,vec2(1080.,31.5),vec2(18.,3.27))+
          .50*glow(p,vec2(1006.,31.),vec2(18.,2.6))+.5*glow(p,vec2(673.,31.6),vec2(18.,2.7))+
          .4*glow(p,vec2(443.,31.7),vec2(15.,1.9)));

      vec3 caustic=vec3(128.,39.,4.)*glow(p,vec2(447.,26.08),vec2(26.,.54));
      caustic+=vec3(137.,104.,55.)*glow(p,vec2(525.,27.74),vec2(32.,.67));
      caustic+=vec3(28.,8.,4.)*glow(p,vec2(572.,28.55),vec2(11.,.47));
      caustic+=vec3(113.,57.,7.)*glow(p,vec2(680.,28.19),vec2(22.,.69));
      caustic+=vec3(62.,14.,6.)*glow(p,vec2(1008.,26.25),vec2(13.,.5));
      caustic+=vec3(66.,24.,7.)*glow(p,vec2(1077.,25.9),vec2(18.,.61));
      caustic+=vec3(97.,23.,6.)*glow(p,vec2(1089.,26.85),vec2(9.,1.34));
      caustic+=vec3(10.,74.,34.)*(glow(p,vec2(1225.,27.39),vec2(20.,.74))+
                    .62*glow(p,vec2(1262.,27.43),vec2(13.,.95)));
      caustic+=vec3(10.,34.,19.)*glow(p,vec2(1338.,27.41),vec2(12.,1.05));
      caustic+=vec3(54.,44.,20.)*glow(p,vec2(1373.,29.7),vec2(14.,1.51));
      caustic+=vec3(44.,21.,8.)*glow(p,vec2(1418.,29.),vec2(5.,.6));
      caustic+=vec3(69.,44.,22.)*glow(p,vec2(1448.,25.17),vec2(20.,.694));
      caustic+=vec3(19.,10.,2.)*glow(p,vec2(703.,26.9),vec2(33.,.89));
      caustic+=vec3(5.,16.,11.)*glow(p,vec2(848.,28.36),vec2(76.,1.26));

      vec3 bounce=vec3(0.,17.,23.)*along*gauss(y-29.32,.64)*ramp(480.,690.,x)*ramp(1295.,1063.,x);
      bounce+=vec3(34.,29.,19.)*glow(p,vec2(892.,29.59),vec2(33.,.47));
      bounce+=vec3(63.,13.,2.)*glow(p,vec2(1009.,29.33),vec2(42.,.83));
      bounce+=vec3(31.,6.,0.)*glow(p,vec2(1082.,29.31),vec2(6.,.79));
      bounce+=vec3(69.,36.,12.)*glow(p,vec2(447.,31.),vec2(37.,.675));
      bounce+=vec3(2.,14.,12.)*glow(p,vec2(605.,30.43),vec2(71.,.43));
      bounce+=vec3(2.,5.,22.)*glow(p,vec2(1272.,30.84),vec2(113.,1.07));
      a+=(caustic+bounce-extinction)*(ramp(401.,418.,x)*ramp(1471.,1458.,x)/255.);
   }
