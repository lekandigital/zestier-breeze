
// Sunlit distant stems visible through the lower navigation glass.
// The selected navigation lens may move down in front of this view.
uniform float uSelectedY;
vec3 hillSun(vec2 p){
 float x=p.x,y=p.y;
 float face=ramp(34.,45.,x)*ramp(355.,348.,x)*ramp(620.,645.,y)*ramp(826.,822.,y);
 if(face<=0.)return vec3(0.);
 float edge=length(vec2(max(abs(x-192.)-106.,0.),y-770.35))-30.7;
 face*=ramp(2.,5.,edge);
 face*=ramp(15.,19.,length(p-vec2(87.7,702.3)))*ramp(14.,20.,length(p-vec2(88.,648.)));
 face*=ramp(15.,21.,length(p-vec2(279.,640.)));
 float lens=length(vec2(max(abs(x-196.)-118.,0.),y-uSelectedY));
 face*=ramp(24.,31.,lens);
 return leafSun(p,T_SunHorizon,face*ramp(760.,730.,y))+leafSun(p,T_SunHill,face*ramp(730.,760.,y));
}
vec3 clearDew(vec2 p){
 float x=p.x,y=p.y;
 float w=ramp(18.,39.,x)*ramp(357.,345.,x)*ramp(833.,837.,y)*ramp(886.,884.,y);
 w*=ramp(14.,18.,length(p-vec2(142.,849.)))*ramp(14.,18.,length(p-vec2(236.,863.)));
 float e=ramp(1485.,1492.,x)*ramp(724.,742.,y)*ramp(16.,19.,length(p-vec2(1514.,865.)));
 return leafSun(p,T_SunWater,w)+leafSun(p,T_SunCreek,e)+leafSun(p,T_SunDrops,ramp(1001.,1004.,y));
}
vec3 sunReturns(vec2 p,vec3 c){
 float x=p.x,y=p.y;
 vec3 light=vec3(0.);
 if(x<384.){
   light=hillSun(p);
   light+=leafSun(p,T_SunTrace,ramp(25.,19.,x)*ramp(532.,568.,y)*ramp(917.,882.,y));
   light+=leafSun(p,T_SunPass,ramp(362.,366.,x)*ramp(382.,377.,x)*ramp(511.,564.,y)*ramp(816.,792.,y));
 }
 if(y>724.)light+=clearDew(p);
 return c+(light.x*vec3(.85,.79,.085)-light.y*c+light.z*(1.-c))/255.;
}
