varying vec2 point;
uniform vec4 rect;
uniform float radius;
uniform sampler2D field;
uniform int kind, level;
uniform float ratio;
uniform bool checker;
const vec2 frame=vec2(1535.,1024.);
const vec3 white=vec3(1.);
float bell(float x){return exp(-x*x);}
float glow(vec2 p,vec2 center,vec2 spread){
  vec2 q=(p-center)/spread; return exp(-dot(q,q));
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
  c+=vec3(.1,.064,.03)*glow(p,vec2(935.,30.),vec2(32.,26.));
  c+=vec3(.276,.203,.135)*glow(p,vec2(1471.,48.),vec2(28.,87.));
  c+=vec3(.293,.151,.069)*glow(p,vec2(1475.,77.),vec2(9.,34.));
  c+=vec3(.118,.048,.014)*glow(p,vec2(415.,33.),vec2(39.,12.));
  c+=vec3(.014,.041,.077)*glow(p,vec2(644.,32.),vec2(69.,21.));
  c+=vec3(.069,.043,.012)*glow(p,vec2(583.,93.),vec2(193.,16.));
  c+=vec3(.046,.036,.016)*glow(p,vec2(883.,70.),vec2(84.,19.));
  // Skylight falls off to the right, with a stronger cobalt tint under the edge.
  float edgeBlue=smoothstep(1150.,1300.,p.x);
  c-=vec3(.0,.076,.068)*edgeBlue*bell((p.y-53.)/72.);
  c+=vec3(.07,.041,.039)*glow(p,vec2(1102.,32.),vec2(84.,23.));
  c+=vec3(.0,.022,.034)*glow(p,vec2(1090.,53.),vec2(155.,56.));
  c-=vec3(.008,.034,.025)*glow(p,vec2(1203.,30.),vec2(91.,11.));
  c-=vec3(.0,.049,.037)*glow(p,vec2(1398.,40.),vec2(21.,22.));
  c-=vec3(.033,.025,.0)*glow(p,vec2(1240.,36.),vec2(112.,6.8));
  c+=vec3(.04,.025,.036)*glow(p,vec2(1369.,35.),vec2(11.,4.5));
  c-=vec3(.085,.022,.016)*glow(p,vec2(1030.,83.),vec2(66.,22.));
  c-=vec3(.092,.044,.008)*glow(p,vec2(670.,75.),vec2(86.,62.));
  c+=vec3(.024,.057,.017)*glow(p,vec2(930.,87.),vec2(36.,24.));
  c+=vec3(.015,.03,.006)*glow(p,vec2(1170.,90.),vec2(123.,11.));
  return c;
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
  if(!checker) {
    c+=vec3(.105,.058,.017)*glow(uv,vec2(.076,.091),vec2(.19,.258));
    c-=vec3(.023,.021,.008)*glow(uv,vec2(.202,.47),vec2(.113,.332));
    c-=vec3(.055,.005,.003)*glow(uv,vec2(.1,.775),vec2(.21,.22));
    c+=vec3(.0,.012,.006)*glow(uv,vec2(.23,.37),vec2(.32,.6));
    c-=vec3(.056,.048,.02)*glow(uv,vec2(.93,.445),vec2(.069,.292));
    c+=vec3(.089,.05,.007)*glow(uv,vec2(.617,.932),vec2(.224,.1));
  }
  c+=vec3(.05,.056,.005)*glow(uv,vec2(.876,.7),vec2(.084,.22));
  c-=vec3(0.,.006,.022)*glow(uv,vec2(.35,.83),vec2(.36,.55));
  c-=vec3(.102,.097,.043)*glow(uv,vec2(.296,.051),vec2(.26,.035));
  c+=vec3(.064,.031,.004)*glow(uv,vec2(.38,.958),vec2(.32,.046));
  c+=vec3(.036,.04,.014)*glow(uv,vec2(.083,.442),vec2(.15,.196));
  c+=vec3(0.,.038,.033)*glow(uv,vec2(.57,.38),vec2(.19,.54));
  c-=vec3(.038,.004,.006)*glow(uv,vec2(.785,.516),vec2(.09,.379));
  c+=vec3(.043,.018,.012)*glow(uv,vec2(.988,.63),vec2(.035,.265));
  // Rim intensity is angular. The two glass-air interfaces are separated by a blue trough.
  c-=vec3(.047,.025,.018)*glow(uv,vec2(.577,.85),vec2(.12,.071));
  c+=vec3(.058,.035,.01)*glow(uv,vec2(.807,.895),vec2(.08,.105));
  c+=vec3(.065,.042,.021)*glow(uv,vec2(.11,.934),vec2(.056,.082));
  c+=vec3(.069,.04,.016)*glow(uv,vec2(.675,.949),vec2(.163,.073));
  c-=vec3(.038,.024,.035)*glow(uv,vec2(.926,.913),vec2(.058,.087));
  float hot=glow(uv,vec2(.052,.092),vec2(.041,.127))+
            glow(uv,vec2(.938,.081),vec2(.083,.132))+
            glow(uv,vec2(.030,.918),vec2(.044,.11))+
            glow(uv,vec2(.956,.929),vec2(.04,.115));
  float top=1.-smoothstep(.35,.65,y);
  float shine=mix(.535+.291*smoothstep(.43,.69,x)-.135*bell((x-.956)/.095),.23+.739*(1.-smoothstep(.345,.679,x))+.311*bell((x-.802)/.055),top);
  shine+=.199*abs(n.x)+.095*hot+.196*max(n.x,0.)*top;
  shine-=.178*abs(n.x)*smoothstep(.9,1.,x)*smoothstep(.34,.6,y);
  c+=vec3(.464,.224,.113)*glow(uv,vec2(.913,.044),vec2(.068,.04));
  c+=vec3(.116,.085,.029)*glow(uv,vec2(.135,.036),vec2(.22,.018));
  c+=vec3(.085,.055,.016)*glow(uv,vec2(.061,.089),vec2(.027,.085));
  c+=vec3(.056,.038,.009)*glow(uv,vec2(.1,.197),vec2(.034,.096));
  c+=vec3(.027,.022,.016)*glow(uv,vec2(.017,.277),vec2(.026,.246));
  c+=vec3(.115,.085,.025)*glow(uv,vec2(.673,.039),vec2(.116,.015));
  c+=vec3(.101,.05,.027)*glow(uv,vec2(.117,.078),vec2(.042,.027));
  c-=vec3(.014,.013,.009)*abs(n.x)*bell((d-1.77)/1.23);
  c+=vec3(.021,.062,.061)*bell((d-2.6)/1.83);
  c+=vec3(.057,.032,.018)*glow(uv,vec2(.945,.117),vec2(.028,.046));
  c+=vec3(.01,.009,.0)*glow(uv,vec2(.061,.311),vec2(.035,.223));
  c+=vec3(.076,.055,.022)*glow(uv,vec2(.016,.73),vec2(.02,.14));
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
  c+=vec3(.092,.053,.024)*glow(uv,vec2(.956,.933),vec2(.013,.054));
  c+=vec3(.087,.044,.017)*glow(uv,vec2(.044,.071),vec2(.021,.031));
  c-=vec3(.049,.02,.009)*glow(uv,vec2(.054,.164),vec2(.041,.084));
  c-=vec3(.031,.022,.016)*glow(uv,vec2(.081,.096),vec2(.022,.019));
  return c;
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
      c+=vec3(.069,.071,.158)*glow(p,vec2(1341.,929.),vec2(247.,131.));
      c+=vec3(.122,.026,.001)*glow(p,vec2(709.,264.),vec2(396.,26.));
      c+=vec3(.157,.08,.021)*glow(p,vec2(391.,424.),vec2(31.,203.));
      c+=vec3(.139,.113,.044)*glow(p,vec2(1090.,150.),vec2(68.,34.));
      c=mix(c,vec3(.607,.87,.979),.927*glow(p,vec2(386.,566.),vec2(19.,31.)));
      c+=vec3(.106,.048,.019)*glow(p,vec2(388.,653.),vec2(21.,11.));
      c+=vec3(.113,.049,.014)*glow(p,vec2(1095.,648.),vec2(32.,53.));
      c+=vec3(.058,.05,.143)*glow(p,vec2(1476.,772.),vec2(29.,113.));
      c-=vec3(.035,.034,.021)*glow(p,vec2(1323.,840.),vec2(194.,11.));
      c+=vec3(.08,.069,.076)*glow(p,vec2(1474.,862.),vec2(45.,210.));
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
