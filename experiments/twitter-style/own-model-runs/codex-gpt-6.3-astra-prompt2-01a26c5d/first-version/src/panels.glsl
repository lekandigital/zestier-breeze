// Main panes. Each material mixes its transmitted image with broad, soft
// reflections. The outer ridge and inner lip have independent light responses.
vec3 railLight(vec3 c,vec2 uv) {
  float x=uv.x,y=uv.y;
  if(!checker) {
    float fog=.85*bell((y-.22)/.211);
    c=mix(c,vec3(.0,.478+.227*y,.852+.125*y),fog);
    c+=vec3(.0,.073,.036)*bell((y-.084)/.18)*(1.-x);
    c=mix(c,vec3(.0,.67,.775),.267*bell((y-.751)/.184));
    c+=vec3(.06,.038,.005)*bell((y-.559)/.107);
  }
  c=mix(c,vec3(.674,.892,1.),.321*glow(uv,vec2(-.08,.127),vec2(.419,.101)));
  c=mix(c,vec3(.805,.923,1.),.74*glow(uv,vec2(.65,.012),vec2(.843,.063)));
  c=mix(c,white,.237*glow(uv,vec2(.84,.023),vec2(.191,.029)));
  c=mix(c,vec3(.86,.98,1.),.32*glow(uv,vec2(1.,.744),vec2(.265,.364)));
  c=mix(c,vec3(.91,.99,1.),.195*glow(uv,vec2(.0,.31),vec2(.116,.462)));
  c=mix(c,vec3(.75,.9,1.),.173*glow(uv,vec2(1.,.21),vec2(.074,.32)));
  c=mix(c,white,.84*glow(uv,vec2(.99,.054),vec2(.036,.045)));
  if(!checker){
    // Tint along the edge and a sliver of light catching the slope of the sky.
    c=mix(c,vec3(.47,.815,.965),.75*glow(uv,vec2(.966,.686),vec2(.1,.062)));
    c=mix(c,vec3(.007,.529,.859),.548*glow(uv,vec2(.29,.33),vec2(.294,.083)));
    float w=point.y-.445*point.x-286.+5.*cloud(point/14.);
    c+=vec3(.169,.078,.023)*bell(w/5.42)*bell((point.x-223.)/69.);
    c=mix(c,vec3(.018,.569,.914),.536*glow(uv,vec2(.454,.384),vec2(.199,.054)));
    c+=vec3(.094,.047,.013)*glow(uv,vec2(.85,.648),vec2(.099,.05));
    c-=vec3(.03,.022,.004)*glow(uv,vec2(.35,.573),vec2(.58,.218));
    c-=vec3(.087,.028,.015)*glow(uv,vec2(.87,.376),vec2(.22,.232));
    c+=vec3(.139,.06,.026)*glow(uv,vec2(.967,.63),vec2(.067,.256));
    c+=vec3(.17,.036,.008)*glow(uv,vec2(.009,.725),vec2(.093,.092));
    c-=vec3(.067,.036,.052)*glow(uv,vec2(.542,.84),vec2(.657,.094));
    c+=vec3(.032,.043,.209)*bell((y-1.001)/.042);
    c-=vec3(.027,.032,.02)*glow(uv,vec2(.56,.945),vec2(.379,.034));
    c+=vec3(.063,.028,.014)*glow(uv,vec2(.984,.972),vec2(.111,.058));
    c+=vec3(.067,.049,.023)*glow(uv,vec2(.178,.452),vec2(.323,.133));
    c-=vec3(.036,.041,.034)*glow(uv,vec2(.241,.224),vec2(.714,.062));
    c+=vec3(.059,.025,.009)*glow(uv,vec2(.303,.761),vec2(.771,.12));
    c+=vec3(.016,.027,.001)*glow(uv,vec2(.47,.048),vec2(.53,.074));
    c-=vec3(.088,.046,.01)*glow(uv,vec2(.938,.649),vec2(.156,.05));
    c+=vec3(.067,.043,.008)*glow(uv,vec2(1.,.336),vec2(.045,.322));
    c-=vec3(.043,.019,.015)*glow(uv,vec2(.146,.241),vec2(.081,.086));
    c-=vec3(.064,.009,.002)*glow(uv,vec2(.846,.081),vec2(.09,.044));
    c.b+=.084*glow(uv,vec2(.592,.888),vec2(.133,.034));
  }
  return c;
}
vec3 milk(vec3 c,vec2 uv,vec2 p) {
  float x=uv.x,y=uv.y;
  vec3 tint=vec3(.951,.972,.993);
  float density;
  if(kind==SURFACE_COMPOSER){
    density=.927-.102*glow(uv,vec2(.962,.749),vec2(.172,.59));
    tint+=vec3(.092,.055,.012)*glow(uv,vec2(.75,.0),vec2(.151,.45));
    tint-=vec3(.032,.021,.008)*glow(uv,vec2(.38,.06),vec2(.214,.566));
  } else if(kind==SURFACE_FEED){
    float fall=smoothstep(690.,1022.,p.y);
    float shade=glow(uv,vec2(.824,.21),vec2(.16,.41));
    density=.907-.211*shade-.235*fall;
    tint-=vec3(.0,.014,.011)*bell((y-.142)/.254);
    tint-=vec3(.023,.02,.039)*glow(uv,vec2(.606,.726),vec2(.54,.061));
    tint-=vec3(.038,.028,.016)*bell((y-.65)/.241);
    tint+=vec3(.021,.006,.005)*bell((y-.1)/.184);
    tint-=vec3(.028,.009,.008)*bell((y-.47)/.43);
    tint+=vec3(.049,.021,.009)*glow(uv,vec2(.008,.097),vec2(.24,.161));
    tint-=vec3(.146,.025,.018)*fall;
    tint+=vec3(.071,.045,.091)*glow(uv,vec2(.49,.887),vec2(.74,.061));
    density-=.055*bell((y-1.)/.032);
    tint+=vec3(.039,.022,.074)*glow(uv,vec2(.385,.861),vec2(.78,.175));
    tint-=vec3(.039,.011,.007)*glow(uv,vec2(.776,.123),vec2(.185,.137));
    tint+=vec3(.017,.007,.021)*bell((x-.43)/.312)*smoothstep(.72,.932,y);
    tint+=vec3(.01,.009,.009)*glow(uv,vec2(.46,.9),vec2(.19,.25));
  } else {
    float left=bell((x+.055)/.436);
    density=.657+.232*left-.182*glow(uv,vec2(.579,.251),vec2(.87,.178))
      +.072*bell(y/.119)+.112*bell((x-1.04)/.148);
    density-=.016*smoothstep(.877,1.,y);
    tint-=vec3(.069,.034,.026)*smoothstep(.398,.93,y);
    tint-=vec3(.068,.029,.004)*glow(uv,vec2(.828,.073),vec2(.166,.133));
    tint+=vec3(.009,.022,.042)*bell((y-.22)/.126);
    tint+=vec3(.013,0.,.04)*smoothstep(.83,1.,y);
  }
  if(checker) density*=.78;
  c=mix(c,tint,density);
  if(!checker&&kind==SURFACE_FEED) {
    // A weak secondary reflection in the thickest part of the pane.
    
    float band=point.y+.38*point.x-1007.+mist(point*.87)*27.;
    c+=vec3(.038,.022,.01)*bell(band/18.)*bell((x-.702)/.316);
    c-=vec3(.023,.01,.004)*glow(uv,vec2(.81,.563),vec2(.211,.108));
    c+=vec3(.031,.019,.018)*glow(uv,vec2(.035,.781),vec2(.221,.102));
    c.b+=.016*bell((y-.875)/.077)-.046*glow(uv,vec2(.96,.98),vec2(.195,.045));
  }
  if(!checker&&kind==SURFACE_ASIDE){
    c.b+=.054*smoothstep(-15.,15.,point.y-(862.-uv.x*156.));
    c+=vec3(.059,.026,.012)*glow(uv,vec2(.576,.041),vec2(.176,.096));
    c-=vec3(.028,.014,.022)*glow(uv,vec2(.462,.963),vec2(.46,.08));
    c-=vec3(.024,.011,.003)*glow(uv,vec2(.707,.51),vec2(.104,.084));
    c+=vec3(.017,.006,.003)*mist(p*1.6);
    c-=vec3(.021,.01,.003)*glow(uv,vec2(.335,.553),vec2(.175,.093));
    c-=vec3(.06,.01,.004)*glow(uv,vec2(.965,.091),vec2(.088,.086));
    c+=vec3(.018,.004,.004)*glow(uv,vec2(.346,.705),vec2(.145,.052));
    c+=vec3(.026,.009,.0)*glow(uv,vec2(.02,.693),vec2(.144,.431));
    c-=vec3(.051,.015,.007)*glow(uv,vec2(.25,.545),vec2(.164,.092));
    c+=vec3(.03,.016,.001)*glow(uv,vec2(.604,.352),vec2(.122,.07));
  }
  return c;
}
vec3 bevelled(vec3 c,vec3 under,vec2 uv,float d,vec2 n){
  float x=uv.x,y=uv.y;
  bool frost=kind==SURFACE_COMPOSER||kind==SURFACE_FEED||kind==SURFACE_ASIDE;
  float gap=kind==SURFACE_RAIL?6.65:kind==SURFACE_ASIDE?8.4:kind==SURFACE_BASE?4.45:5.64;
  gap+=.24*mist(point*.67);
  if(kind==SURFACE_ASIDE)gap-=.86*max(-n.x,0.);
  if(kind==SURFACE_COMPOSER)gap+=.6*max(n.x,0.);
  if(kind==SURFACE_FEED)gap-=2.18*max(0.,-n.y);
  if(kind==SURFACE_COMPOSER)gap-=2.42*max(0.,n.y);
  float light=(.71-.175*n.x-.237*n.y);
  float fall=1.-.63*smoothstep(.44,1.,y);
  float corner=abs(n.x*n.y)*2.;
  float lamp=bell((x-.987)/.023)*bell((point.y-rect.y-5.)/11.);
  if(frost) {
    float fade=kind==SURFACE_FEED?smoothstep(.62,.998,y):0.;
    float bevelOpacity=kind==SURFACE_ASIDE?.343:.665;
    if(kind!=SURFACE_ASIDE) bevelOpacity-=.101*max(n.x,0.)*bell(d/7.);
    else bevelOpacity-=.068*max(-n.y,0.);
    bevelOpacity+=.042*mist(point*.46);
    vec3 channel=mix(under,vec3(.844,.919,1.),(bevelOpacity-.046*x-.26*fade));
    channel+=vec3(.054,.021,.012)*mist(point*.55);
    channel-=vec3(.037,.047,.024)*bell((d-gap+.85)/.49);
    channel+=vec3(.06,.046,.03)*bell((d-1.6)/1.3);
    c=mix(channel,c,smoothstep(gap-1.3,gap-.2,d));
    c=mix(c,white,(.42*fall+.175)*bell((d-gap)/.693));
    c=mix(c,white,(.71*fall+.23)*bell((d-.59)/.777));
    c=mix(c,white,.068*bell((d-6.7)/7.)*fall);
    c=mix(c,white,.67*lamp*bell((d-3.)/3.3));
    c=mix(c,white,.44*corner*bell((d-4.)/4.6)*fall);
    if(kind==SURFACE_FEED)c=mix(c,under,.56*max(n.y,0.)*bell((point.y-1001.)/1.93));
    c-=vec3(.044,.026,.008)*bell((d-1.97)/.702)*(1.-fall);
    c+=vec3(.28,.126,.037)*lamp*bell((d-2.98)/1.25)*corner;
    c-=vec3(.053,.04,.028)*bell((d-8.)/1.12)*lamp;
  }else{
    float low=bell((d-3.)/2.65);
    if(kind==SURFACE_RAIL){
      c=mix(c,under,.493*low*bell(y/.207));
      c-=vec3(.15,.082,.029)*low*max(n.x,0.)*bell((y-.393)/.206);
      c+=vec3(.056,.047,.007)*low*bell((y-.44)/.26)*max(0.,-n.x);
    } else if(kind==SURFACE_SHELL){
      c=mix(c,under,.59*low*bell(y/.018)*bell((x-.465)/.34));
      c+=vec3(.01,.07,.076)*low*bell(y/.045);
    } else c=mix(c,vec3(.7,.871,.97),.097*bell((d-2.8)/3.65));
    c=mix(c,white,min(.99,.152+.575*light+.61*max(n.x,0.)*float(kind==SURFACE_RAIL))*bell((d-.716)/.8));
    c-=vec3(.083,.068,.049)*bell((d-1.83)/.639);
    c-=vec3(.045,.069,.075)*bell((d-gap+1.21)/.77);
    float ridge=.13+light*.503;
    if(kind==SURFACE_RAIL){
      float facing=max(-n.x,0.);
      ridge=mix(ridge,.035+.878*bell((y-.488)/.201),facing);
      ridge+=.49*max(n.x,0.)*bell((y-.626)/.319);
    } else if(kind==SURFACE_SHELL) {
      ridge*=1.-.88*abs(n.x);
      ridge*=1.-.978*smoothstep(.012,.14,x);
    } else ridge*=.65+.335*bell((x-.19)/.587);
    c=mix(c,white,ridge*bell((d-gap)/.69));
    if(kind==SURFACE_SHELL) {
      float overhead=bell(y/.06);
      c+=vec3(.083,.072,.04)*bell((d-3.08)/1.31)*overhead;
      c-=vec3(.071,.086,.056)*bell((d-4.91)/.733)*overhead;
      c+=vec3(.051,.062,.019)*bell((d-5.95)/.579)*overhead;
    }
    if(kind==SURFACE_RAIL||kind==SURFACE_PROFILE||kind==SURFACE_BASE){
      float lowLight=(.84+.16*cloud(point*.063))*bell((1.-y)/.213);
      c+=vec3(.183,.118,.118)*lowLight*bell((d-1.37)/.66);
      c-=vec3(.135,.104,.104)*lowLight*bell((d-2.71)/.653);
      c+=vec3(.136,.086,.107)*lowLight*bell((d-3.56)/.88);
      c=mix(c,white,.49*corner*bell((d-gap)/.696));
      c=mix(c,white,.096*corner*bell((d-6.1)/8.2));
      if(kind==SURFACE_PROFILE||kind==SURFACE_BASE)c=mix(c,white,.411*bell((d-.488)/.721)*bell((y-1.)/.054));
      c-=vec3(.099,.067,.038)*bell((d-1.76)/.858)*corner;
    }
    c=mix(c,white,.076*bell((d-gap-1.5)/5.)*light);
    if(kind==SURFACE_SHELL){
      float side=abs(n.x)*bell(d/7.);
      c=mix(c,under,.207*side);
      c+=vec3(.097,.055,.024)*side*max(-n.x,0.)*bell((point.y-441.)/198.);
      c=mix(c,white,.607*bell((d-.61)/.578)*max(n.x,0.));
    }
    if(kind==SURFACE_RAIL || kind==SURFACE_PROFILE || kind==SURFACE_BASE) {
      c=mix(c,white,.52*bell((d-gap)/.676)*bell(y/.129));
      c=mix(c,white,.76*bell((d-.79)/.727)*bell(y/.113)*bell((x-.267)/.281));
    }
  }
  return c;
}
vec3 buttonGlass(vec3 c,vec2 uv,float d,vec2 n){
  float x=uv.x,y=uv.y;
  float edge=bell((d-.56)/.64), ridge=bell((d-2.68)/.776);
  float left=glow(uv,vec2(.06,.083),vec2(.506,.438));
  float right=glow(uv,vec2(.976,.614),vec2(.116,.756));
  float reflection=glow(uv,vec2(.924,.082),vec2(.047,.098));
  if(kind==SURFACE_ACTIVE || kind==SURFACE_POST) {
    bool home=kind==SURFACE_ACTIVE;
    vec3 paint=home?vec3(.0,.319,.89):vec3(.0,.456,.854);
    if(home) {
      paint+=vec3(.06,.338,.086)*bell(y/.357);
      paint+=vec3(.087,.309,.098)*bell((y-1.023)/.231);
      paint+=vec3(.119,.0,.022)*right;
    } else {
      paint+=vec3(.0,.301,.105)*bell(y/.465);
      paint+=vec3(.034,.228,.032)*bell((y-1.08)/.193);
      paint+=vec3(.0,.071,.023)*right;
    }
    paint=mix(paint,vec3(.69,.875,1.),.596*left);
    paint=mix(paint,white,.166*bell(y/.121));
    paint-=vec3(.115,.08,.011)*left+vec3(.012,home?.057:.041,.0);
    paint.r-=.045*bell((x-.432)/.427);
    paint.r+=.084*bell((x-.962)/.084);
    paint.b+=.032*bell((y-.535)/.311);
    if(home){
      paint+=vec3(.074,.058,.015)*bell((y-.146+.226*x)/.176);
      paint-=vec3(.048,.032,.029)*smoothstep(.535,.711,y+x*.227);
    }
    paint.b-=.039*bell((y-.496)/.393);
    if(home){
      paint.g+=.062*bell((y-.657)/.149);
      float sweep=smoothstep(-.033,.042,.514-y-.09*x-.371*x*x);
      paint+=vec3(.036,.042,.016)*sweep;
      paint-=vec3(.017,.046,.016)*(1.-sweep)*bell((y-.274)/.123);
    } else paint+=vec3(.073,.028,.015)*glow(uv,vec2(.32,.16),vec2(.216,.138));
    c=mix(c,paint,checker?.805:.988);
    c+=vec3(.063,.094,.04)*bell(d/4.58);
    c-=vec3(.017,.084,.047)*bell((d-1.54)/.61);
    c=mix(c,white,edge*(.176+.706*(1.-y))+.74*ridge*bell(y/.155)+.345*ridge*reflection);
    c=mix(c,vec3(.216,1.,1.),ridge*(.43+.32*(1.-x))*smoothstep(.66,1.,y));
    c=mix(c,white,1.11*ridge*bell((abs(n.x)-.678)/.201)*bell((y-.19)/.162));
    return c;
  }
  if(kind==SURFACE_BADGE) {
    c=mix(c,vec3(.105,.498,.958),.91);
    c=mix(c,white,.53*bell((y+.054)/.22)+.32*ridge*bell((y-.17)/.123));
  }
  if(kind==SURFACE_GEAR) {
    c=mix(c,vec3(.364,.614,.921),.387);
    c=mix(c,white,.328*bell(y/.35)+.198*bell((y-1.)/.25));
  }
  if(kind==SURFACE_USERPIC)c=mix(c,vec3(.776,.898,.895),.364);
  if(kind==SURFACE_AVATAR) {
    c=mix(c,vec3(.62,.823,.948),.334);
    c=mix(c,vec3(.294,.657,1.),edge*.628);
    c=mix(c,white,.51*bell((d-1.475)/.68));
    return c;
  }
  if(kind==SURFACE_WORLD) {
    c=mix(c,vec3(.738,.845,.99),.233);
    c=mix(c,white,.766*bell(y/.483));
  }
  if(kind==SURFACE_SEND) {
    c=mix(c,vec3(.469,.668,.964),.808);
    c=mix(c,vec3(.747,.893,.999),.93*bell(y/.421));
  }
  if(kind==SURFACE_PROMO||kind==SURFACE_TILE) {
    c=mix(c,vec3(.551,.803,.948),.48);
    c=mix(c,vec3(.905,.94,.98),.641*glow(uv,vec2(.08,.0),vec2(.704,.842)));
    c=mix(c,white,.23*bell(y/.066)+.092*bell((y-1.)/.139));
    c=mix(c,white,.705*glow(uv,vec2(1.034,1.049),vec2(.156,.326)));
    c+=vec3(.008,.008,.006)*bell((d-1.)/4.);
    if(kind==SURFACE_PROMO) {
      c+=vec3(.049,.038,.012)*glow(uv,vec2(.55,.217),vec2(.257,.28));
      c+=vec3(.015,.029,.0)*glow(uv,vec2(.829,.467),vec2(.257,.44));
      c-=vec3(.044,.011,.0)*glow(uv,vec2(.464,.84),vec2(.606,.295));
    }
  }
  if(kind==SURFACE_TILE) {
    c-=vec3(.034,.024,.019)*glow(uv,vec2(.127,.82),vec2(.599,.352));
  }
  if(kind==SURFACE_DOWN){
    c=mix(c,vec3(.89,.957,1.),.545);
    c=mix(c,white,.492*bell(y/.379));
    c-=vec3(.098,.064,.01)*bell((y-.68)/.35);
  }
  c=mix(c,white,(.534+.322*(1.-y))*edge*(kind==SURFACE_BADGE?.466:1.));
  if(kind==SURFACE_GEAR||kind==SURFACE_SEND){
    c-=vec3(.096,.071,.051)*bell((d-1.61)/.62);
    c=mix(c,white,(.103+.557*bell(y/.244))*ridge);
  }
  return c;
}
