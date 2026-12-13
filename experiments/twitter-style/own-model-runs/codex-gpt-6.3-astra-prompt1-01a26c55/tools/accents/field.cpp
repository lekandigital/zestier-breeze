#include "preview.cpp"
float gauss(float x,float width){return acBand(x,width);}
float glow(vec2 p,vec2 center,vec2 radius){return acG(p-center,radius);}
#include "../../public/meadow.glsl"
extern "C" void field(const vec3 *pixels,vec3 *out){
 for(int y=777;y<1024;y++)for(int x=0;x<386;x++){
  int i=y*1535+x;
  out[i]=clamp(meadow(vec2(x+.5f,y+.5f),pixels[i]),0.f,1.f);
 }
}
