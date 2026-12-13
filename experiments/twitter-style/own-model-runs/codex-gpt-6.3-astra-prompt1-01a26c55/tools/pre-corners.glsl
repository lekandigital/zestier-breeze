// Native wallpaper with lens registration, haze and differential focus.
vec3 wall(vec2 p) {
 float x=p.x,y=p.y;
 float grass=ramp(635.,855.,y);
 float left=glow(p,vec2(227.,480.),vec2(174.,139.));
 float right=glow(p,vec2(1450.,488.),vec2(240.,55.));
 vec2 offset=vec2(-3.1,-2.)*left+vec2(.25,3.)*right;
 offset+=vec2(-1.6,.5)*glow(p,vec2(0.,566.),vec2(67.,94.));
 offset.y+=3.9*glow(p,vec2(141.,713.),vec2(223.,39.));
 offset+=grass*vec2(2.-3.3*ramp(145.,408.,x),-2.84);
 offset.x-=1.9*ramp(878.,1004.,y)*ramp(337.,23.,x);
 offset.y+=2.2*ramp(1440.,1505.,x)*gauss(y-676.,137.);
 offset-=vec2(.8,1.)*glow(p,vec2(1502.,621.),vec2(56.,64.));
 vec2 q=p+offset;
 float focus=mix(.56,.92,grass)-.54*glow(p,vec2(1518.,915.),vec2(46.,72.));
 vec3 c=mix(scene(q),soft(q),focus);
 float side=ramp(265.,0.,x);
 c+=vec3(.0,-.028,-.038)*ramp(231.,10.,y);
 c-=vec3(0.,.009,.069)*glow(p,vec2(101.,1.),vec2(215.,111.));
 c-=vec3(.0,.013,.032)*glow(p,vec2(1280.,65.),vec2(210.,101.));
 c+=vec3(.035,.018,.0)*glow(p,vec2(0.,394.),vec2(120.,205.));
 c.b-=.004;
 c+=vec3(.057,.035,.0)*glow(p,vec2(16.,515.),vec2(32.,88.));
 c+=vec3(.0,-.022,-.007)*glow(p,vec2(1507.,335.),vec2(166.,168.));
 c+=vec3(.005,.036,.028)*glow(p,vec2(955.,20.),vec2(183.,21.));
 c+=vec3(.04,.035,.018)*glow(p,vec2(1424.,739.),vec2(133.,75.));
 c+=vec3(.006,-.005,.017)*grass;
 c+=vec3(-.095,-.063,.005)*glow(p,vec2(227.,885.),vec2(121.,99.));
 c+=vec3(-.07,-.05,.01)*glow(p,vec2(1432.,863.),vec2(128.,122.));
 c+=vec3(.016,.028,.018)*glow(p,vec2(670.,1010.),vec2(308.,46.));
 // Remove the excess white light from cloud banks that only occur on the clean plate.
 if(x<541. && y<745.){
   float vignette=ramp(30.,78.,x)*ramp(365.,282.,y);
   float veil=ramp(20.,126.,x)*ramp(462.,330.,y);
   float skyR=clamp(-.22+.00107*y,.007,.8);
   vec3 sky=vec3(skyR, .365+.00073*y, .809+.00033*y);
   c=mix(c,min(c,sky),max(vignette,veil)*.91);
   float cloud=ramp(291.,350.,x)*ramp(495.,403.,x)*ramp(445.,533.,y)*ramp(688.,608.,y);
   c=mix(c,min(c,sky+vec3(.017,.004,0.)),.795*cloud);
   float light=glow(p,vec2(373.,391.),vec2(43.,119.))*.31
          +glow(p,vec2(374.,502.),vec2(35.,149.))*.077
          +glow(p,vec2(375.,669.),vec2(48.,24.))*.22;
   c=shine(c,light);
   c=shine(c,.11*glow(p,vec2(99.,462.),vec2(47.,48.)));
   float arc=length(p-vec2(414.,388.))-428.;
   c+=vec3(-.09,.015,-.003)*ramp(-1.,.35,arc)*gauss(y-487.,81.)*ramp(75.,28.,x);
 }
 if(x>1260. && y<498.){
    float wing=length(p-vec2(1304.,-157.))-364.;
    vec3 sky=vec3(.01,.318+.00084*y,.69+.00062*y);
    float fade=glow(p,vec2(1517.,127.),vec2(66.,52.));
    c=mix(c,sky,.86*fade);
    c+=vec3(.203,.195,.083)*ramp(.7,-1.,wing)*gauss(wing,13.)*fade;
    c=shine(c,.087*glow(p,vec2(1499.,98.),vec2(3.,3.)));
 }
 // Darker, softer tufts behind the account plate, with the original field at the edges.
 if(y>727.&&x<411.){
   float deep=glow(p,vec2(198.,870.),vec2(123.,55.));
   vec3 tuft=soft(vec2(133.,937.)+(p-vec2(153.,853.))*.69);
   c=mix(c,tuft+vec3(.017,.041,.034),.61*deep);
   c+=vec3(-.042,-.037,-.023)*glow(p,vec2(132.,876.),vec2(115.,45.));
 }
 if(x>1450.){
    float sideSky=glow(p,vec2(1531.,514.),vec2(39.,51.));
    c-=vec3(.11,.052,.024)*sideSky;
    c+=vec3(.101,.051,.024)*reflection(p,vec2(1517.,558.),vec2(27.,8.),-.721);
    c-=vec3(.053,.021,.005)*glow(p,vec2(1515.,649.),vec2(26.,40.));
    c+=vec3(.047,.034,.027)*glow(p,vec2(1512.,776.),vec2(48.,63.));
 }
 c+=vec3(.002,.012,.044)*glow(p,vec2(888.,22.),vec2(228.,21.));
 c-=vec3(.0,.026,.001)*glow(p,vec2(1353.,11.),vec2(83.,31.));
 c-=vec3(.004,.004,.021)*glow(p,vec2(1467.,538.),vec2(143.,267.));
 c+=vec3(.012,.014,.015)*glow(p,vec2(373.,498.),vec2(19.,58.));
 c-=vec3(.047,.022,.003)*glow(p,vec2(377.,420.),vec2(15.,74.));
 c+=vec3(.015,.015,.012)*vapor(p)*glow(p,vec2(382.,459.),vec2(29.,212.));
 return meadow(p,c);
}
const vec4 outerBounds=vec4(383.02,24.94,1485.21,1001.62);
const vec4 navBounds=vec4(27.89,27.13,361.76,832.36);
const vec4 accountBounds=vec4(31.29,886.43,361.66,988.54);
vec3 frame(vec2 p){
 float x=p.x,y=p.y;
 vec3 c=scene(p);
 vec4 b=x>372.?outerBounds:(y<860.?navBounds:accountBounds);
 bool nav=x<=372.&&y<860.;
 bool account=x<=372.&&!nav;
 float rad=x>372.?31.5:nav?31.1:24.6;
 float d=rr(p,b,rad);
 if(d>22.)return c;
 vec2 n=normalAt(p,b,rad);
 float top=max(0.,-n.y),bot=max(0.,n.y),right=max(0.,n.x),l=max(0.,-n.x);

 if(d>7.)return c;
 vec3 t=soft(p+n*(1.2*band(d,-4.,3.5)-2.*band(d,0.,1.45)));
 vec3 a;
 float bend=abs(n.x*n.y)*2.;
 if(nav||account){
   if(nav){
     float edge=glow(p,vec2(246.,505.),vec2(84.,46.));
     vec3 detail=scene(p);
     t+=.73*edge*(detail-t);
     t+=(t-vec3(.314,.739,.98))*.51*edge;
     a=skyInNav(p,navLight(p,t));
   }else a=accountLight(p,t);
   #ifdef FLAT
   return a;
   #endif
   vec4 inner=nav?vec4(33.94,33.48,356.12,826.43):vec4(37.44,891.34,355.49,982.66);
   float e=rr(p,inner,nav?25.5:19.52);
   
   a=bevel(nav?1:2,c,a,n,d,e,p);
   a=shine(a,bend*(.24*band(d,-1.5,.54)+.34*band(d,-3.4,.73)+.37*band(e,.0,.86)));
   if(nav){
    a=shine(a,.34*glow(p,vec2(353.,66.),vec2(4.3,15.)));
    a=shine(a,.27*glow(p,vec2(98.,27.),vec2(58.,1.29)));
    a=shine(a,.29*glow(p,vec2(320.,27.),vec2(28.,1.04)));
    a=shine(a,.29*glow(p,vec2(109.,829.),vec2(39.,1.87)));
    a=shine(a,.28*gauss(y-437.,117.)*band(e,-.1,.74));
    a=shine(a,.23*band(d,.0,.67)*right*gauss(y-381.,283.));
    a=shine(a,.30*glow(p,vec2(352.,43.),vec2(4.6,5.6)));
    a=shine(a,.21*reflection(p,vec2(348.,43.),vec2(8.,1.06),.89));
    a=shine(a,.26*band(d,-3.04,.5)*bot*gauss(x-309.,53.));
    a=ink(a,.12*band(e,.1,.75)*l*gauss(y-742.,95.));
    a+=vec3(-.035,-.021,.015)*glow(p,vec2(291.,66.),vec2(41.,21.));
    a+=vec3(-.029,-.02,.004)*glow(p,vec2(142.,37.),vec2(95.,9.));
   }else{
    a=shine(a,.42*glow(p,vec2(349.,897.),vec2(10.,9.)));
    a=shine(a,.28*glow(p,vec2(116.,887.),vec2(72.,1.68)));
   }
 } else {
   // Grass texture resolves through the clear bottom of the frame.
   t=mix(t,scene(p),.89*ramp(741.,867.,p.y));
   a=prism(p,t);
   float face=ramp(393.,447.,p.x)*ramp(1096.,1056.,p.x)*ramp(282.,336.,p.y)*ramp(991.,931.,p.y);
   float wing=ramp(1111.,1146.,p.x)*ramp(1465.,1427.,p.x)*ramp(106.,139.,p.y)*ramp(830.,788.,p.y);
   a=mix(a,t,max(face,wing)*.82);
   a=shine(a,.16*glow(p,vec2(390.,651.),vec2(31.,16.)));
   #ifdef FLAT
   return a;
   #endif
   float e=rr(p,vec4(388.2,30.42,1480.67,996.1),26.6);
   a=bevel(0,c,a,n,d,e,p);
   a=ink(a,.096*top*band(d,-4.48,.48));
   a=shine(a,.33*band(e,.1,.63)*glow(p,vec2(493.,30.),vec2(159.,55.)));
   a=shine(a,(.36*band(d,.0,.64)+.24*band(e,-.05,.54)+.19*band(d,-2.,.7))*bend);
   a=shine(a,.15*glow(p,vec2(426.,30.),vec2(24.,2.8)));
   if(y<98.){
     a=ink(a,.23*band(d,-4.39,.51)*ramp(1237.,1122.,x)*ramp(412.,495.,x));
     a=shine(a,.39*glow(p,vec2(670.,25.),vec2(32.,.89)));
     a=shine(a,.22*glow(p,vec2(1005.,25.4),vec2(33.,.9)));
     a=ink(a,.19*glow(p,vec2(1289.,30.7),vec2(86.,.65)));
     a+=vec3(-.105,-.034,.002)*glow(p,vec2(1461.,61.),vec2(8.,18.));
     a=shine(a,.18*glow(p,vec2(1475.,58.),vec2(7.,21.)));
     a+=vec3(.018,-.013,-.02)*glow(p,vec2(1007.,41.),vec2(76.,14.));
   }
   a-=vec3(.053,.024,.034)*glow(p,vec2(1308.,837.),vec2(105.,27.));
   a-=vec3(.042,.027,.04)*glow(p,vec2(1345.,839.),vec2(83.,13.));
   a+=vec3(.025,.009,.003)*glow(p,vec2(385.,799.),vec2(19.,81.));
   a+=vec3(.01,.014,.008)*glow(p,vec2(378.,889.),vec2(15.,85.));
   if(p.y>813.)a=mix(a,t,.09*ramp(829.,889.,y));
 }
 return mix(c,a,ramp(2.34,.5,d));
}
vec3 plate(vec2 p,vec3 c,vec4 b,float r,vec4 ib,float ir,int kind){
 float d=rr(p,b,r);
 if(d>20.)return c;
 vec2 n=normalAt(p,b,r);
 float bend=abs(n.x*n.y)*2.;

 if(d>7.)return c;
 float e=rr(p,ib,ir);
 vec3 t=soft(p+n*band(d,-3.,3.)*1.4);
 if(kind==1||kind==2||kind==3)t=mix(t,scene(p),.83*ramp(729.,857.,p.y));
 vec3 a=kind==0?composerLight(p,t):kind==1?feedLight(p,t):kind==2?sideLight(p,t):lowerLight(p,t);
 #ifdef FLAT
 return a;
 #endif
 a=bevel(3+kind,c,a,n,d,e,p);
 float low=ramp(760.,1000.,p.y);
 a=shine(a,(.35*band(d,-1.,1.55)+.38*band(e,-.8,.94)+.16*band(d,-3.3,.65))*bend);
 if(kind==1){
   a=shine(a,.44*glow(p,vec2(1083.,275.),vec2(11.,5.)));
   a=shine(a,.17*glow(p,vec2(401.,298.),vec2(5.,13.)));
   vec3 grass=scene(p)-soft(p);
   float fleck=vapor(p);
   a+=ramp(806.,969.,p.y)*(.038*grass+.004*fleck);
   if(p.y>798.)a=feedMeadow(p,a);
   else a=feedSky(p,a);
   a+=vec3(.011,.005,.003)*fleck*(glow(p,vec2(986.,596.),vec2(125.,105.))+.67*glow(p,vec2(500.,511.),vec2(152.,211.)));
 }
 if(kind==2){
   a=wingSky(p,a);
   a=shine(a,.68*glow(p,vec2(1461.,621.),vec2(3.7,2.2)));
   a=shine(a,.44*glow(p,vec2(1448.,108.),vec2(9.,3.2)));
   a=shine(a,.25*band(e,-1.,1.14)*glow(p,vec2(1121.,117.),vec2(19.,20.)));
   a=shine(a,.32*glow(p,vec2(1458.,116.),vec2(2.65,6.9)));
   a+=vec3(.012,.007,.006)*vapor(p)*glow(p,vec2(1348.,497.),vec2(205.,170.));
 }
 if(kind==3){
    a=wingMeadow(p,a);
    a=shine(a,.19*glow(p,vec2(1128.,852.),vec2(41.,13.)));
    a=shine(a,.08*glow(p,vec2(1119.,965.),vec2(32.,20.)));
    a=shine(a,.42*glow(p,vec2(1451.,852.),vec2(3.,1.28)));
    a=shine(a,.41*glow(p,vec2(1122.,970.),vec2(3.2,1.66)));
 }
 return mix(c,a,ramp(3.64,.4,d));
}
vec3 panels(vec2 p){
 vec3 c=scene(p);
 if(p.x<375.)return c;
 if(p.x<1117.){
 c=plate(p,c,vec4(397.87,96.99,1093.93,258.08),22.,vec4(403.63,102.47,1087.64,254.74),18.,0);
 c=plate(p,c,vec4(397.83,271.76,1093.91,1001.49),21.65,vec4(402.89,274.12,1088.9,996.58),18.68,1);
 }
 if(p.x>1089.){
 c=plate(p,c,vec4(1109.55,102.43,1465.67,833.14),22.3,vec4(1116.66,111.46,1457.62,824.64),17.9,2);
 c=plate(p,c,vec4(1109.47,847.43,1465.42,977.58),21.9,vec4(1114.03,851.49,1461.44,973.43),18.5,3);
 }
 return c;
}
