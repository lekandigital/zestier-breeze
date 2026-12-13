vec3 westSky(vec2 p,vec3 c){
 float x=p.x,y=p.y;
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
   c=shine(c,.18*glow(p,vec2(16.,295.),vec2(12.,16.)));
   c=shine(c,.13*glow(p,vec2(25.,328.),vec2(9.,13.)));
   c=shine(c,.12*glow(p,vec2(18.,666.),vec2(25.,8.)));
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
 return c;
}
vec3 eastSky(vec2 p,vec3 c){
 float x=p.x,y=p.y;
 if(x>1450.){
    float sideSky=glow(p,vec2(1531.,514.),vec2(39.,51.));
    c-=vec3(.115,.054,.024)*sideSky;
    c=lights(c,p,T_cLight11);
    if(y>413. && y<730.){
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
    c+=vec3(.047,.034,.027)*glow(p,vec2(1512.,776.),vec2(48.,63.));
 }
 return c;
}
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
 c=lights(c,p,T_cLight8);
 c.b-=.004;
 c=lights(c,p,T_cLight9);
 c+=vec3(.006,-.005,.017)*grass;
 c=lights(c,p,T_cLight10);
 c=westSky(p,c);
 // Darker, softer tufts behind the account plate, with the original field at the edges.
 if(y>727.&&x<411.){
   float deep=glow(p,vec2(198.,870.),vec2(123.,55.));
   vec3 tuft=soft(vec2(133.,937.)+(p-vec2(153.,853.))*.69);
   c=mix(c,tuft+vec3(.017,.041,.034),.61*deep);
   c+=vec3(-.042,-.037,-.023)*glow(p,vec2(132.,876.),vec2(115.,45.));
 }
 c=eastSky(p,c);
 c=lights(c,p,T_cLight12);
 c+=vec3(.015,.015,.012)*vapor(p)*glow(p,vec2(382.,459.),vec2(29.,212.));
 if(x<36. && y>627.){
    float weave=cos(x*1.674+y*1.474)+cos(x*1.665-y*1.506);
    c+=ramp(36.,15.,x)*gauss(y-786.,61.)*(.015*weave+.029*grainAt(p)+.014*vapor(p));
    c+=ramp(30.,13.,x)*.060*gauss(y-786.,22.)*vec3(.71,1.,.46);
 }
 return foreground(p,meadow(p,c));
}
