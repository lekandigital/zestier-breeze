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
    float wing=length((p-vec2(1325.,-118.))*vec2(1.,1.14))-359.;
    c+=vec3(.061,.087,.073)*ramp(2.,-2.,wing)*gauss(wing,6.)*glow(p,vec2(1496.,153.),vec2(127.,82.));
 }
 // Darker, softer tufts behind the account plate, with the original field at the edges.
 if(y>727.&&x<411.){
   float deep=glow(p,vec2(198.,870.),vec2(123.,55.));
   vec3 tuft=soft(vec2(133.,937.)+(p-vec2(153.,853.))*.69);
   c=mix(c,tuft+vec3(.017,.041,.034),.61*deep);
   c+=vec3(-.042,-.037,-.023)*glow(p,vec2(132.,876.),vec2(115.,45.));
 }
 return c;
}
// A light falloff below the plate and a narrow, darker contact seam.
vec3 below(vec3 c,float d,float n,float depth){
 float a=gauss(max(0.,d-3.*n),6.)*(.066+.045*n)+band(d,1.04,.7)*.101;
 return ink(c,depth*a);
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
 c=below(c,d,n.y,.92);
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
     a=navLight(p,t);
   }else a=accountLight(p,t);
   #ifdef FLAT
   return a;
   #endif
   vec4 inner=nav?vec4(33.94,33.48,356.12,826.43):vec4(37.44,891.34,355.49,982.66);
   float e=rr(p,inner,nav?25.5:19.52);
   
   float broad=band(d,-2.9,1.8);
   vec3 filterTint=mix(t,vec3(.16,.59,.92),.32);
   if(y>665.)filterTint=mix(t,vec3(.21,.64,.39),.15);
   a=mix(a,filterTint,cover(-e)*(.47+.19*top));
   a=ink(a,.093*band(d,-1.62,.68)+.10*band(e,.8,.46));
   a=shine(a,broad*(.067+.102*bot+.05*bend)+.27*band(d,-1.15,.51)*bend);
   a=shine(a,band(d,-3.1,.56)*(.024+(nav?.23:.0)*bot+.255*bend));
   a=shine(a,band(e,0.,.53)*min(.97,.43+(nav?.36:.22)*top-(nav?.21:.04)*bot+.40*bend+.27*gauss(y-444.,91.)-.35*l*gauss(y-722.,127.)));
   a=shine(a,.41*band(e,-.77,.8)*bend);
   a=shine(a,band(d,.0,.6)*min(1.,.76+.21*right+.12*l+.24*bend-.26*bot-.13*top));
   a=shine(a,(.083+.27*bend)*band(d,-1.6,.71)*top);
   a=shine(a,.57*glow(p,vec2(331.,27.),vec2(50.,1.41)));
   a=shine(a,.22*band(d,-.27,.93)*top*ramp(881.,887.,y));
   a=shine(a,.24*band(d,-1.04,.96)*bot*glow(p,vec2(108.,834.),vec2(47.,9.)));
   if(nav){
    a=shine(a,.15*glow(p,vec2(351.,72.),vec2(8.,13.)));
    a=shine(a,.49*glow(p,vec2(355.,55.),vec2(5.,16.)));
    a=shine(a,.45*glow(p,vec2(98.,27.),vec2(66.,1.35)));
   }else{
    a=shine(a,.38*glow(p,vec2(349.,897.),vec2(11.,8.)));
    a=shine(a,.42*glow(p,vec2(116.,887.),vec2(72.,2.)));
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
   float fade=1.-.93*ramp(614.,957.,y)*l;
   a=mix(a,mix(t,vec3(.02,.42,.91),.28*ramp(740.,342.,y)),.35*cover(-e)*fade);
   a=ink(a,band(d,-1.06,.59)*.07*fade);
   a=shine(a,fade*band(d,-2.3,.73)*(.23*bend+.18*top));
   a=shine(a,fade*band(e,0.,.57)*(.037+.20*right+.24*bend+.26*top)*ramp(1274.,817.,x)+.188*right*band(e,0.,.81));
   a=shine(a,fade*band(d,0.,.66)*(.37+.39*top+.11*right+.33*bend+.16*bot));
   a=shine(a,.16*band(d,-5.,3.5)*bend);
   a=shine(a,top*.15*band(d,-2.46,.46));
   a=ink(a,top*.18*band(d,-4.46,.55));
   a=shine(a,top*.28*band(d,-.04,.55)*gauss(x-498.,245.));

   if(y>829.)a=mix(a,t,.09*ramp(829.,889.,y));
 }
 float aa=cover(d-.37);
 return mix(shine(c,band(d,.44,.36)*.42),a,aa);
}
vec3 plate(vec2 p,vec3 c,vec4 b,float r,vec4 ib,float ir,int kind){
 float d=rr(p,b,r);
 if(d>20.)return c;
 vec2 n=normalAt(p,b,r);
 float bend=abs(n.x*n.y)*2.;
 c=below(c,d,n.y,kind==3?.72:.92);
 if(d>7.)return c;
 float e=rr(p,ib,ir);
 vec3 t=soft(p+n*band(d,-3.,3.)*1.4);
 if(kind==1||kind==2||kind==3)t=mix(t,scene(p),.83*ramp(729.,857.,p.y));
 vec3 a=kind==0?composerLight(p,t):kind==1?feedLight(p,t):kind==2?sideLight(p,t):lowerLight(p,t);
 #ifdef FLAT
 return a;
 #endif
 float bot=max(0.,n.y),top=max(0.,-n.y),left=max(0.,-n.x),right=max(0.,n.x);
 float low=ramp(760.,1000.,p.y);
 vec3 bevel=mix(t,a,kind==2?.19:.55);
 bevel=mix(bevel,vec3(.32,.72,1.),.10*(1.-low));
 if(kind==1||kind==0)bevel+=vec3(.031,.02,.042)*(1.-low);
 if(kind==3)bevel=mix(t,a,.43);
 float amp=kind==3?.72:1.;
 bevel=ink(bevel,.106*band(e,.92,.53)+.054*band(d,-2.,.68));
 bevel=shine(bevel,amp*(.112+.21*bend+.068*bot+.081*left) * (1.-low*.54)*band(d,-1.92,1.18));
 bevel=shine(bevel,amp*.39*band(d,-3.5,.51)*bend);
 if(kind==2)bevel=shine(bevel,(.073+.07*left)*ramp(553.,190.,p.y));
 if(kind==1)bevel=shine(bevel,.19*right*ramp(473.,661.,p.y));
 if(kind==3)bevel=ink(bevel,.056);
 a=mix(a,bevel,cover(-e-.13));
 a=shine(a,(.55+.16*top+.13*bend-.14*bot-.27*low)*band(e,0.,.58));
 a=shine(a,band(e,-1.,1.28)*(.32*bend+.032*top+.065*left)*(1.-low));
 a=shine(a,band(d,.0,.59)*(.89+.17*bend+.125*top-.36*right-.32*low)*amp);
 a=shine(a,.20*band(d,-3.,2.)*bend);
 if(kind==1){
   vec3 grass=scene(p)-soft(p);
   float fleck=vapor(p);
   a+=ramp(806.,969.,p.y)*(.24*grass+.016*fleck);
   a+=vec3(.024,.01,.005)*fleck*(glow(p,vec2(986.,596.),vec2(125.,105.))+.67*glow(p,vec2(500.,511.),vec2(152.,211.)));
 }
 if(kind==2){
   a+=vec3(.019,.012,.008)*vapor(p)*glow(p,vec2(1348.,497.),vec2(205.,170.));
 }
 if(kind==3){
    a=shine(a,.29*glow(p,vec2(1128.,852.),vec2(41.,13.)));
    a=shine(a,.24*glow(p,vec2(1119.,965.),vec2(32.,20.)));
 }
 if(kind==1)a=shine(a,.22*right*band(e,.81,.59));
 if(kind==3)a=ink(a,.052*band(e,.0,.94));
 return mix(shine(c,band(d,.65,.48)*(.34+.09*right)),a,cover(d-.47));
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
