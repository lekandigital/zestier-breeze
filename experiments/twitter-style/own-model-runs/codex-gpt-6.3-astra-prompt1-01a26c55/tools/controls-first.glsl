vec3 avatar(vec2 p,vec3 c,float y,int idx){
 float d=length(p-vec2(451.74,y))-30.15;
 if(d>2.)return c;
 vec3 fill=idx==0?vec3(210.,232.,248.):idx==1?vec3(203.,230.,248.):vec3(206.,230.,246.);
 fill+=vec3(10.,5.,1.)*ramp(y-13.,y+27.,p.y)*(idx==1?.08:1.);
 vec3 a=mix(c,fill/255.,.94);
 c=mix(c,a,cover(d));
 c=mix(c,vec3(.385,.672,.996),band(d,.01,.38)*(.60-.10*float(idx)));
 return shine(c,.59*band(d,.88,.46));
}
vec3 frostedPill(vec2 p,vec3 c,bool blue){
 vec4 b=blue?vec4(983.87,193.82,1070.92,235.32):vec4(835.14,193.76,969.86,235.33);
 float d=rr(p,b,20.78);
 if(d>14.)return c;
 float ds=rr(p-vec2(0.,2.5),b,20.78);
 c=mix(c,vec3(.185,.436,.796),.117*gauss(max(ds,0.),2.94)+.093*band(d,.69,.59));
 if(d>1.4)return c;
 float y=p.y;
 vec3 a=blue?vec3(.514,.706,.978):vec3(.841,.907,.977);
 a=mix(a,blue?vec3(.765,.896,.995):vec3(.99,.998,1.),ramp(224.,191.,y));
 a=mix(a,soft(p),.057);
 a=shine(a,(blue?.065:.14)*gauss(p.x-(blue?991.:848.),32.));
 a=shine(a,ramp(225.,237.,y)*(blue?.23:.35));
 a=shine(a,band(d,-1.89,.63)*.79*ramp(207.,196.,y)+band(d,-.2,.49)*(blue?.25:.72));
 a=mix(a,vec3(.15,.435,.97),band(d,.0,.63)*(blue?.43:.068));
 return mix(c,a,cover(d-.06));
}
vec3 jewel(vec2 p,vec3 c,vec2 center,vec2 radius,int type){
 vec2 delta=p-center;
 vec2 z=delta/radius;
 float d=(length(z)-1.)*radius.y;
 if(d>21.)return c;
 float top=max(0.,-z.y),bot=max(0.,z.y);
 float ds=(length((delta-vec2(0.,type==1?1.5:3.3))/radius)-1.)*radius.y;
 c=ink(c,(type==0?.065:type==3?.138:.144)*gauss(max(ds,0.),type==1?1.84:3.12)+.065*band(d,1.,.46));
 if(d>1.4)return c;
 vec3 a;
 if(type==0){
   a=vec3(.141,.475,.813)+vec3(.095,.04,.03)*z.x;
   a=mix(a,soft(p),.09);
   a=shine(a,.416*ramp(.10,-1.,z.y)+.37*bot*bot+.22*pow(abs(z.x),3.));
   a=shine(a,.5*glow(z,vec2(.48,-.72),vec2(.26,.14)));
 }else if(type==1){
   a=vec3(.10,.48,.937)+vec3(.026,.016,.022)*z.y;
   a=shine(a,.41*ramp(-.04,-.95,z.y)+.13*bot*bot);
 }else if(type==2){
   a=mix(soft(p),vec3(.66,.803,.775),.655);
   a=shine(a,.61*ramp(.22,-.97,z.y)+.09*bot);
 }else{
   a=mix(soft(p),vec3(.659,.814,.784),.424);
   a=shine(a,.20*ramp(.45,-1.,z.y));
 }
 a=shine(a,band(d,-2.,.61)*(.078+top*.46)*float(type<=1));
 a=shine(a,band(d,-.06,.515)*(.49+.26*top+.09*bot)*(type==1?.58:1.));
 a=shine(a,glow(z,vec2(.27,-.82),vec2(.17,.08))*(type==2?.86:.22));
 return mix(c,a,cover(d-.23));
}
vec3 inset(vec2 p,vec3 c){
 float d=rr(p,vec4(1131.08,177.68,1442.53,308.84),21.28);
 if(d>23.)return c;
 float ds=rr(p-vec2(-.4,3.6),vec4(1131.08,177.68,1442.53,308.84),21.28);
 c=mix(c,vec3(.08,.47,.8),gauss(max(0.,ds),4.51)*.165+band(d,.98,.91)*.165);
 if(d>1.25)return c;
 vec3 a=tileLight(p,soft(p));
 float y=ramp(256.,182.,p.y);
 a=shine(a,band(d,-1.35,3.37)*(.13+.28*y)+band(d,-.1,.61)*(.68+.19*y));
 a=shine(a,.42*glow(p,vec2(1139.,184.),vec2(10.,9.))+.54*glow(p,vec2(1431.,302.),vec2(17.,13.)));
 c=mix(c,a,cover(d-.04));
 vec4 bounds=vec4(1141.33,190.63,1245.83,297.66);
 float e=rr(p,bounds,13.57);
 if(e>13.)return c;
 float off=rr(p-vec2(.45,2.4),bounds,13.57);
 c=ink(c,.034*gauss(max(0.,off),2.81)+.027*band(e,.79,.58));
 a=mix(squareLight(p,soft(p)),tileLight(p,soft(p)),.12);
 a=shine(a,.811*band(e,.0,.57)+.094*band(e,-1.,2.));
 return mix(c,a,cover(e-.32));
}
vec3 controls(vec2 p){
 vec3 c=scene(p);
 if(p.x<370.){
  if(p.y<192.)return action(p,c,false);
  if(p.y<720.)return jewel(p,c,vec2(309.52,257.61),vec2(13.83,13.48),1);
  if(p.y<839.)return action(p,c,true);
  return jewel(p,c,vec2(87.02,936.34),vec2(30.65,30.63),3);
 }
 if(p.x<1097.){
  if(p.y<270.)return frostedPill(p,c,p.x>976.);
  if(p.x<490.)return p.y<396.?avatar(p,c,323.94,0):p.y<548.?avatar(p,c,457.52,1):avatar(p,c,627.38,2);
 }else{
  if(p.y<112.)return jewel(p,c,vec2(1435.39,63.17),vec2(22.72,21.64),0);
  if(p.y>754.)return jewel(p,c,vec2(1421.12,793.35),vec2(18.13,17.63),2);
  return inset(p,c);
 }
 return c;
}
