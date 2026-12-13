    // The curved narrow polished face at the top of the navigation pane.
    // The specular line climbs a fraction of a pixel toward the right.
    if (y<35.5 && x>50. && x<342.) {
      float slope=ramp(100.,320.,x);
      float sparkle=gauss(x-175.,11.);
      float lip=27.537-.693*slope+.452*gauss(x-66.,23.)+.029*gauss(x-232.,24.);
      float gloss=1.052-.387*slope-.16*gauss(x-205.,10.)+.10*sparkle
                 -.189*gauss(x-142.,21.)+.033*gauss(x-274.,17.)-.088*gauss(x-229.,14.);
      float spread=.590-.122*slope-.114*gauss(x-109.,20.);
      float tint=20.08-15.77*slope;
      vec3 faceColor=vec3(76.,170.,221.)+tint*vec3(1.,.37,.11);
      faceColor+=vec3(1.,.32,.08)*(21.2*gauss(x-187.,43.)-82.5*gauss(x-104.,45.));
      faceColor+=vec3(1.,.4,.12)*10.3*gauss(x-216.,25.);
      faceColor+=vec3(28.64,11.3,6.2)*gauss(y-28.15,.67);
      faceColor+=vec3(1.,.53,.29)*(28.5*gauss(x-93.,25.)+80.4*sparkle)*gauss(y-28.24,.65);
      faceColor+=vec3(40.74,18.92,17.82)*glow(p,vec2(314.28,31.237),vec2(17.,.72));
      faceColor-=vec3(1.,.68,.43)*(45.2+29.92*gauss(x-276.,24.))*gauss(y-32.6,.45);
      faceColor-=vec3(27.7,16.,7.2)*glow(p,vec2(303.,28.7),vec2(13.,1.3));
      faceColor-=vec3(16.,10.,8.)*glow(p,vec2(322.,28.22),vec2(22.,.51));
      vec3 skyEdge=vec3(30.3,113.26,181.3)+(x-177.)*vec3(.006,-.047,.034);
      vec3 strip=mix(skyEdge,faceColor,ramp(26.,28.8,y));
      strip=mix(strip,vec3(249.,253.,255.),gauss(y-lip,spread)*gloss);
      strip=mix(strip,vec3(161.,207.,241.)+(x-206.)*vec3(.18,.066,.039),ramp(33.,35.,y));
      float innerGloss=.788+.164*gauss(x-218.,39.)-.142*gauss(x-144.,19.);
      strip=mix(strip,vec3(247.,260.,257.),gauss(y-33.24-.102*slope,.527)*innerGloss);
      strip=mix(strip,vec3(248.,255.,255.),.91*gauss(x-65.,2.82)*gauss(y-28.8+.115*(x-64.),.65));
      strip=mix(strip,vec3(248.,255.,255.),.16*glow(p,vec2(170.,26.8),vec2(5.,1.3)));
      a=mix(a,strip/255.,ramp(53.,65.,x)*ramp(341.,330.,x)*ramp(25.5,26.5,y)*ramp(35.5,34.5,y));
    }
