// Tinted light returned at a grazing angle by the outer faces and the
// recessed card. Keep the small radius profiles in each local light pool.
float pool(vec2 p,vec4 bounds){
 vec2 d=min(p-bounds.xy,bounds.zw-p);
 return ramp(0.,3.,min(d.x,d.y));
}
vec3 glassCast(vec2 p,vec3 c){
 vec3 light=vec3(0.);
 if(p.x<57.){
   light=leafSun(p,T_SunRail,pool(p,vec4(12.,253.,44.,814.)));
   light+=leafSun(p,T_SunReturn,pool(p,vec4(15.,809.,57.,1002.)));
 }else if(p.x>384. && p.x<400.){
   light=leafSun(p,T_SunPassage,pool(p,vec4(384.,534.,400.,955.)));
 }else if(p.x>1091. && p.x<1111.){
   light=leafSun(p,T_SunSeam,pool(p,vec4(1091.,84.,1111.,958.)));
 }else if(p.x>1290. && p.x<1460.){
   light=leafSun(p,T_SunGlaze,pool(p,vec4(1381.,176.,1460.,316.)));
   float ring=ramp(19.,25.,length(p-vec2(1421.,793.)));
   light+=leafSun(p,T_SunStem,ring*pool(p,vec4(1290.,789.,1445.,896.)));
 }
 return c+(light.x*vec3(.96,.22,-.24)-light.y*c+light.z*(1.-c))/255.;
}
float groundSpark(vec2 p,int index){
 int i=T_GroundSparks+1+3*index;
 vec4 center=param(i),r=param(i+1),beam=param(i+2);
 vec2 d=p-center.xy;
 if(dot(d,d)>1024.)return 0.;
 vec2 u=acRotate(d/beam.y,vec2(cos(center.z),sin(center.z)));
 float spot=.31*acG(u,r.x)+.38*acG(u,r.y)+.22*acG(u,r.z);
 return center.w*(spot+r.w*acG(u,vec2(9.,.74))+beam.x*acG(u,vec2(.83,8.)));
}
