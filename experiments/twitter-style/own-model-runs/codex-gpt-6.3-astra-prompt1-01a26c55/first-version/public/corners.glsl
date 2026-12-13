// Curved finishes on the thickest edges. The ambient term samples the
// already composited interior and exterior along the radial normal.
float arcRay(vec3 basis,float d,vec3 position,float width,vec3 intensity){
 return gauss(d-dot(position,basis),width)*dot(intensity,basis);
}
vec3 arcLight(vec3 c,float energy){
 return c+max(0.,energy)*(1.-c)+min(0.,energy)*c;
}
// Each row carries bounds, radial wall optics, flash and six reflected rays.
float rayAt(int i,vec3 basis,float d){
  vec4 l=param(i);
  return arcRay(basis,d,l.xyz,l.w,param(i+1).xyz);
}
vec3 corners(vec2 p){
  vec3 c=scene(p);
  int end=last(T_Corners);
  for(int i=T_Corners+1;i<end;i+=19){
    vec4 h=param(i),k=param(i+1);
    vec2 offset=p-h.xy;
    if(max(abs(offset.x),abs(offset.y))>=k.z)continue;
    vec2 v=h.z-offset*k.xy;
    float dist=max(.00001,length(v)),d=h.z-dist;
    v/=dist;
    float fade=ramp(-.155,.179,min(v.x,v.y))*ramp(-2.3,-.5,d)*ramp(h.w+2.7,h.w+.45,d);
    if(fade<=0.) continue;
    vec2 n=v*k.xy;
    vec3 sky=.5*(scene(p-(2.65+d)*n)+scene(p-(3.8+d)*n));
    vec3 body=.5*(scene(p+(h.w+2.5-d)*n)+scene(p+(h.w+3.8-d)*n));
    float z=v.x-v.y;
    vec3 basis=vec3(1.,z,z*z);
    vec3 wall=mix(sky,body,clamp(dot(basis,param(i+2).xyz),0.,1.));
    wall+=param(i+3).xyz+z*param(i+4).xyz;
    vec3 base=mix(sky,wall,ramp(-.76923,.76923,d));
    base=mix(base,body,ramp(-.76923,.76923,d-h.w));
    vec4 f=param(i+5);
    float flash=f.x*gauss(d-f.y,f.z)*gauss(z-f.w,param(i+6).x);
    float rays=0.;
    for(int j=i+11;j<i+19;j+=2) rays+=rayAt(j,basis,d);
    base=arcLight(base,rays);
    base=arcLight(arcLight(arcLight(base,rayAt(i+7,basis,d)),rayAt(i+9,basis,d)),flash);
    return mix(c,base,fade);
  }
  return c;
}
