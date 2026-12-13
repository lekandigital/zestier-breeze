// Small CPU implementation of the arithmetic used by accents.glsl.
// Uses the browser's pre-highlight framebuffer for fast local tuning.
#include <cmath>
#include <algorithm>
using std::min;
using std::max;
using std::exp;
using std::cos;
using std::sqrt;
using std::abs;
float clamp(float v,float l,float h){return std::clamp(v,l,h);}
float step(float e,float v){return v<e?0.f:1.f;}
float atan(float y,float x){ return std::atan2(y,x); }
float smoothstep(float lo,float hi,float v){
 float t=std::clamp((v-lo)/(hi-lo),0.f,1.f);
 return t*t*(3.f-2.f*t);
}
struct vec2 {float x,y;vec2(){} vec2(float a):x(a),y(a){} vec2(float a,float b):x(a),y(b){} };
struct vec3 {float r,g,b;vec3(){} vec3(float a):r(a),g(a),b(a){} vec3(float a,float c,float d):r(a),g(c),b(d){}
 vec3& operator+=(vec3 a){r+=a.r;g+=a.g;b+=a.b;return *this;}
 vec3& operator-=(vec3 a){r-=a.r;g-=a.g;b-=a.b;return *this;}
};
#define OP(op) inline vec2 operator op(vec2 a,vec2 b){return vec2(a.x op b.x,a.y op b.y);} inline vec3 operator op(vec3 a,vec3 b){return vec3(a.r op b.r,a.g op b.g,a.b op b.b);}
OP(+) OP(-) OP(*) OP(/)
float dot(vec2 a,vec2 b){return a.x*b.x+a.y*b.y;}
float length(vec2 a){return std::sqrt(dot(a,a));}
vec2 normalize(vec2 a){return a/length(a);}
template<class T>T mix(T a,T b,float t){return a+(b-a)*t;}
vec3 clamp(vec3 a,float l,float h){return vec3(std::clamp(a.r,l,h),std::clamp(a.g,l,h),std::clamp(a.b,l,h));}
const vec3 *src;
vec3 get(int x,int y){
 return src[std::clamp(x,0,1534)+std::clamp(y,0,1023)*1535];
}
vec3 scene(vec2 p){
 float px=p.x-.5f,py=p.y-.5f;
 int x=std::floor(px),y=std::floor(py);
 return mix(mix(get(x,y),get(x+1,y),px-x),mix(get(x,y+1),get(x+1,y+1),px-x),py-y);
}
#include "../../public/accents.glsl"
extern "C" void render(const vec3 *pixels,vec3 *out){
 src=pixels;
 for(int y=0;y<1024;y++)for(int x=0;x<1535;x++)
  out[y*1535+x]=accents(vec2(x+.5f,y+.5f),get(x,y));
}
extern "C" void sphere(const vec3 *pixels,vec3 *out,const float *v,int x0,int y0,int w,int h){
 src=pixels;
 for(int y=y0;y<y0+h;y++)for(int x=x0;x<x0+w;x++){
  vec2 p(x+.5f,y+.5f);
  *out++=clamp(acBubble(get(x,y),p,vec2(v[0],v[1]),vec2(v[2],v[3]),
   v[4],v[5],v[6],v[7],v[8],v[9],vec3(v[10],v[11],v[12]),v[13],v[14],
   vec2(v[15],v[16]),vec2(v[17],v[18]),vec2(v[19],v[20]),vec2(v[21],v[22])),0.,1.);
 }
}
