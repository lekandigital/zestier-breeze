varying vec2 point;
uniform vec4 rect;
uniform float radius;
uniform sampler2D field;
uniform int kind, level;
uniform float ratio;
uniform bool checker;
uniform highp vec4 glowShape[GLOW_CAPACITY], glowColor[GLOW_CAPACITY];
uniform highp ivec4 glowEnd;
const vec2 frame=vec2(1535.,1024.);
const vec3 white=vec3(1.);
float bell(float x){return exp(-x*x);}
float glow(vec2 p,vec2 center,vec2 spread){
  vec2 q=(p-center)/spread; return exp(-dot(q,q));
}
float tableGlow(vec2 p, vec4 shape){
  vec2 q=(p-shape.xy)*shape.zw; return exp(-dot(q,q));
}
// Use material-supplied loop bounds to keep long chains of color updates
// out of the compiled shader even when ANGLE inlines these functions.
vec3 addGlows(vec3 c,vec2 p,int first,int stop){
  for(int i=first;i<stop;++i){
    c+=glowColor[i].rgb*tableGlow(p,glowShape[i]);
  }
  return c;
}
vec3 mixGlows(vec3 c,vec2 p,int stop){
  for(int i=0;i<stop;++i){
    vec4 tint=glowColor[i];
    c=mix(c,tint.rgb,tint.a*tableGlow(p,glowShape[i]));
  }
  return c;
}
vec3 tap(vec2 p,float lod) {
  vec2 uv=p/frame;
  return textureLod(field,vec2(uv.x,1.-uv.y),lod).rgb;
}
float rounded(vec2 q,float r){
  return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
vec3 header(vec3 base,vec2 p){
  // Cool transmitted light below the top lip and a wide softbox reflection.
  float left=1.-smoothstep(595.,1160.,p.x);
  float band=bell((p.y-39.)/72.);
  vec3 c=base+vec3(8.*left,14.+32.*left,11.+8.*left)*band/255.;
  c+=vec3(0.,.06,.045)*bell((p.y-31.)/12.);
  c+=vec3(.117,.09,.042)*bell((p.y-109.)/33.);
  float dx=p.x-922.+.42*(p.y-30.);
  float bloom=bell(dx/(dx<0.?194.:169.))*bell((p.y-18.)/70.);
  bloom*=1.-.8*smoothstep(1035.,1206.,p.x);
  c=mix(c,vec3(.98,.99,1.),min(1.,bloom));
  c=addGlows(c,p,0,glowEnd.x);
  // Skylight falls off to the right, with a stronger cobalt tint under the edge.
  float edgeBlue=smoothstep(1150.,1300.,p.x);
  c-=vec3(.0,.076,.068)*edgeBlue*bell((p.y-53.)/72.);
  return addGlows(c,p,glowEnd.x,glowEnd.y);
}
vec3 capsule(vec3 c,vec2 uv,float d,vec2 n){
  float x=uv.x,y=uv.y;
  // A soft convex clear center, and two different light sources at the bevel.
  float left=glow(uv,vec2(-.065,-.07),vec2(.29,.81));
  float right=glow(uv,vec2(1.04,1.07),vec2(.195,.54));
  float end=glow(uv,vec2(.94,.02),vec2(.17,.25));
  c=mix(c,vec3(.52,.815,1.),.13*left);
  c=mix(c,vec3(.69,.887,1.),.567*right);
  c=mix(c,vec3(.75,.88,1.),.19*end);
  c=mix(c,vec3(.69,.865,1.),.145*bell((y-.10)/.16)+.184*bell((y-.994)/.22));
  c=addGlows(c,uv,checker?glowEnd.x:0,glowEnd.y);
  // Rim intensity is angular. The two glass-air interfaces are separated by a blue trough.
  float hot=glow(uv,vec2(.052,.092),vec2(.041,.127))+
            glow(uv,vec2(.938,.081),vec2(.083,.132))+
            glow(uv,vec2(.030,.918),vec2(.044,.11))+
            glow(uv,vec2(.956,.929),vec2(.04,.115));
  float top=1.-smoothstep(.35,.65,y);
  float shine=mix(.535+.291*smoothstep(.43,.69,x)-.135*bell((x-.956)/.095),.23+.739*(1.-smoothstep(.345,.679,x))+.311*bell((x-.802)/.055),top);
  shine+=.199*abs(n.x)+.095*hot+.196*max(n.x,0.)*top;
  shine-=.178*abs(n.x)*smoothstep(.9,1.,x)*smoothstep(.34,.6,y);
  c-=vec3(.014,.013,.009)*abs(n.x)*bell((d-1.77)/1.23);
  c+=vec3(.021,.062,.061)*bell((d-2.6)/1.83);
  c=addGlows(c,uv,glowEnd.y,glowEnd.z);
  c-=vec3(.035,.055,.07)*bell((d-1.55)/.61);
  float split=mix(2.54+.55*x,3.33-.52*x,top)+.34*abs(n.x);
  float glint=bell((n.x+.31)/.36)*top+bell((n.x-.348)/.335)*top+bell((abs(n.x)-.61)/.214)*(1.-top);
  split+=.915*top*max(n.x,0.)-.386*max(n.x,0.)*(1.-top);
  glint*=mix(.58+.506*top,1.081,step(.5,x));
  float fine=(.009+.114*abs(n.x)+.149*hot+.666*glint*smoothstep(.865,.901,abs(x-.5)*2.))*bell((d-split)/.855);
  c=mix(c,vec3(.94,.986,1.),clamp(fine,0.,1.));
  float side=pow(abs(n.x),4.);
  shine*=1.-.235*side*bell((y-.496)/.315);
  shine-=.125*bell((x-.935)/.043)*top;
  float edge=bell((d-.504-.16*max(0.,-n.x))/max(.611+.406*side,.48/ratio));
  c=mix(c,vec3(.944,1.,1.),min(1.,shine*edge));
  c+=vec3(.001,.016,.016)*bell((d-.8)/1.16)*y;
  c+=vec3(.138,.107,.069)*glow(uv,vec2(.947,.077),vec2(.012,.026));
  c+=vec3(.101,.065,.02)*glow(uv,vec2(.97,.171),vec2(.015,.09))*bell((d-.67)/.955);
  return addGlows(c,uv,glowEnd.z,glowEnd.w);
}
// Small-scale ripples soften the polished surfaces without blurring the controls.
float randomCell(vec2 p){
  vec3 f=fract(p.xyx*vec3(.1031,.11369,.13787));
  f+=dot(f,f.yzx+19.19);
  return fract((f.x+f.y)*f.z);
}
float cloud(vec2 p){
  vec2 q=floor(p),t=fract(p); t=t*t*(3.-2.*t);
  return mix(mix(randomCell(q),randomCell(q+vec2(1,0)),t.x),
    mix(randomCell(q+vec2(0,1)),randomCell(q+1.),t.x),t.y)-.5;
}
float mist(vec2 p){
  mat2 rot=mat2(.82,.57,-.57,.82);
  return cloud(rot*p/12.)*.43+cloud(p/7.)*.22+cloud(rot*p/3.)*.19+cloud(p/20.)*.55+cloud(p/35.)*.52;
}
vec3 diffuse(vec2 p,float lod,float spread) {
  vec3 c=tap(p,lod)*.24;
  for(int i=0;i<8;++i){
    float a=float(i)*2.39996;
    c+=tap(p+spread*sqrt((float(i)+1.)/8.)*vec2(cos(a),sin(a)),lod)*.095;
  }
  return c;
}
// PANELS
float grain(vec2 pos){return fract(52.982*fract(dot(pos,vec2(.06711,.00583))))-.5;}
void main(){
  vec2 p=point;
  vec3 original=tap(p,0.);
  if(kind==SURFACE_COPY){
    if(level==1&&!checker){
      float lawn=smoothstep(646.,833.,p.y);
      original-=vec3(.0,.02,.064)*bell(p.y/123.);
      original=mix(original,diffuse(p,1.87,3.32),.92*lawn);
      original+=vec3(.269,.15,.041)*glow(p,vec2(376.,415.),vec2(26.,198.));
      original-=vec3(.04,.018,.004)*glow(p,vec2(370.,578.),vec2(28.,41.));
      original+=vec3(.02,.10,.184)*glow(p,vec2(871.,15.),vec2(267.,47.));
      original+=vec3(.004,.056,.139)*glow(p,vec2(1095.,18.),vec2(87.,23.));
      original+=vec3(-.008,-.009,.004)*lawn;
      original-=vec3(.081,.057,-.032)*glow(p,vec2(197.,864.),vec2(114.,33.));
      original+=vec3(.038,.024,.044)*glow(p,vec2(137.,1003.),vec2(171.,16.));
      original+=vec3(.03,.013,.001)*mist(p);
      original=mix(original,vec3(.588,.846,.968),.96*glow(p,vec2(375.,585.),vec2(23.,50.)));
      original+=vec3(.074,.073,.042)*glow(p,vec2(378.,651.),vec2(28.,14.));
      original+=vec3(.108,.086,.015)*smoothstep(479.,522.,p.y-p.x*2.44)*(1.-smoothstep(580.,619.,p.y))*bell(p.x/46.);
    }
    gl_FragColor=vec4(original,1.);return;
  }
  vec2 h=rect.zw*.5, local=p-rect.xy, uv=local/rect.zw, centered=local-h;
  vec2 q=abs(centered)-h+radius;
  // The hand-polished ends taper a little differently at each side.
  if(kind==SURFACE_SEARCH) q.x+=centered.x<0.?.037:.31;
  float d=-rounded(q,radius);
  vec2 n=sign(centered)*(max(q.x,q.y)>0.?normalize(max(q,0.)):q.x>q.y?vec2(1.,0.):vec2(0.,1.));
  if(d < -12. || (level==1&&d<-.51))discard;
  float aa=max(.5,.5/ratio);
  float mask=smoothstep(-aa,aa,d);
  float bevel=kind==SURFACE_SEARCH?8.:kind>=SURFACE_ACTIVE?6.:11.;
  float depth=clamp(d/bevel,0.,1.);
  // Normal of the curved meniscus rolls rapidly into a flat sheet in the interior.
  float lens=pow(1.-depth,2.)*(kind==SURFACE_SEARCH?9.8:kind>=SURFACE_ACTIVE?6.:11.);
  vec2 offset=n*lens;
  if(kind!=SURFACE_SEARCH)offset+=.56*lens*(centered/h)*(1.-abs(n));
  if(kind==SURFACE_SEARCH){
    // The oblique end faces pull transverse lines toward the curved caps.
    offset.x+=.94*centered.x/h.x*lens;
  }
  float blur=kind==SURFACE_SEARCH?2.05:2.45;
  if(kind==SURFACE_SHELL)blur=mix(2.45,1.38,smoothstep(105.,680.,p.y))+1.336*smoothstep(741.,850.,p.y)*smoothstep(1090.,1250.,p.x);
  if(kind==SURFACE_RAIL) blur=1.74;
  if(kind==SURFACE_FEED)blur=1.95;
  if(kind==SURFACE_PROFILE||kind==SURFACE_BASE) blur=2.67;
  if(kind==SURFACE_COMPOSER||kind==SURFACE_ASIDE)blur=2.38;
  if(kind>=SURFACE_ACTIVE) blur=2.;
  if(checker)blur=(kind>=SURFACE_COMPOSER&&kind<=SURFACE_ASIDE)?1.61:0.;
  float lod=blur+log2(level==1?1.:ratio);
  vec3 c=tap(p-offset,lod);
  if(!checker&&(kind==SURFACE_PROFILE||kind==SURFACE_BASE)) {
    vec3 haze=diffuse(p-offset,lod+1.48,23.);
    c=mix(haze,tap(p-offset,lod-1.39),kind==SURFACE_PROFILE?.131:.208);
  }
  if(kind==SURFACE_SEARCH) {
    c=capsule(c,uv,d,n);
  } else if(kind<=SURFACE_BASE) {
    vec3 under=c;
    if(kind==SURFACE_SHELL&&!checker){
      c=header(c,p);
      c=mix(c,vec3(.701,.899,1.),.148*bell((p.y-452.)/260.)*smoothstep(98.,142.,p.y));
      c=mix(c,vec3(.73,.96,1.),.492*smoothstep(129.,244.,p.y)*glow(p,vec2(777.,254.),vec2(635.,132.))*(1.-smoothstep(1110.,1360.,p.x)));
      c=mix(c,vec3(.802,.938,1.),.23*glow(p,vec2(1089.,484.),vec2(86.,164.)));
      c=mix(c,vec3(.79,.91,1.),.27*glow(p,vec2(387.,447.),vec2(72.,144.)));
      c=addGlows(c,p,glowEnd.y,glowEnd.z);
      c=mix(c,vec3(.607,.87,.979),.927*glow(p,vec2(386.,566.),vec2(19.,31.)));
      c=addGlows(c,p,glowEnd.z,glowEnd.w);
    } else if(kind==SURFACE_RAIL)c=railLight(c,uv);
    else if(kind==SURFACE_PROFILE||kind==SURFACE_BASE){
      c=mix(c,vec3(.531,.851,.831),kind==SURFACE_PROFILE?.258:.139);
      c=mix(c,white,.267*glow(uv,vec2(.107,-.18),vec2(.355,.639)));
      c=mix(c,white,(kind==SURFACE_PROFILE?.307:.122)*glow(uv,vec2(.956,.146),vec2(.156,.463)));
      if(kind==SURFACE_PROFILE){
        c+=vec3(.011,.026,.009);
        c+=vec3(.08,.053,.064)*glow(uv,vec2(.159,.23),vec2(.229,.346));
      }
      if(kind==SURFACE_BASE){
        c+=vec3(.091,.084,.058)*bell((uv.y-.946)/.204)-vec3(.054,.061,.091)*bell((uv.y-.205)/.461);
        c-=vec3(.069,.062,.055)*glow(uv,vec2(.311,.09),vec2(.267,.198));
        c+=vec3(.036,.026,.031)*bell(uv.x/.169);
        c+=vec3(.087,.07,.045)*glow(uv,vec2(.054,.893),vec2(.18,.33));
        c+=vec3(.084,.063,.069)*glow(uv,vec2(.983,.011),vec2(.18,.44));
      }
    } else if(kind>=SURFACE_COMPOSER) c=milk(c,uv,p);
    c=bevelled(c,under,uv,d,n);
  } else c=buttonGlass(c,uv,d,n);
  if(!checker) {
    float fogging=kind==SURFACE_RAIL?.045:kind==SURFACE_COMPOSER||kind==SURFACE_FEED?.016:kind==SURFACE_ASIDE?.021:.009;
    c+=mist(p)*fogging*vec3(1.,.765,.694);
    c+=grain(floor(p))*.007;
  }
  float shadow=.065*bell((d+.25+max(0.,n.y)*1.)/2.8)+.019*bell(d/6.5);
  if(kind>=SURFACE_RAIL && kind!=SURFACE_AVATAR)shadow=.158*bell((d+1.)/3.4)+.107*bell(d/8.9);
  if(kind==SURFACE_AVATAR)shadow=-.009*bell(d/2.);
  if(kind==SURFACE_ACTIVE||kind==SURFACE_POST||kind==SURFACE_BADGE||kind==SURFACE_GEAR||kind==SURFACE_WORLD||kind==SURFACE_SEND||kind==SURFACE_PROMO||kind==SURFACE_TILE)shadow*=.54;
  if(kind==SURFACE_TILE)shadow*=.48;
  if(kind==SURFACE_WORLD||kind==SURFACE_SEND||kind==SURFACE_DOWN)shadow*=.56;
  if(kind==SURFACE_PROMO||kind==SURFACE_TILE||kind==SURFACE_SEND||kind==SURFACE_WORLD) shadow+=.071*bell((d+.64)/1.47);
  if(kind==SURFACE_ACTIVE||kind==SURFACE_POST||kind==SURFACE_USERPIC||kind>=SURFACE_WORLD)shadow*=.572+.469*n.y;
  if(kind==SURFACE_COMPOSER||kind==SURFACE_FEED||kind==SURFACE_ASIDE)shadow*=.325;
  if(kind==SURFACE_SEARCH)shadow+=.015*bell(d/4.);
  original=mix(original,vec3(.005,.18,.38),shadow);
  if(kind==SURFACE_SEARCH){
    original+=vec3(.63,.485,.25)*bell((d+.466)/.58)*((.082+.056*(1.-uv.x))+.113*(1.-uv.y))*abs(n.y);
    original-=vec3(.05,.066,.063)*bell((d+1.)/.87)*abs(n.x);
    original-=vec3(.038,.026,.012)*bell((d+1.55)/.834)*uv.y*smoothstep(.379,.745,uv.x);
    original+=vec3(.174,.127,.065)*bell((d+.142)/.4)*max(n.x,0.);
  }
  gl_FragColor=vec4(mix(original,c,mask),1.);
}
