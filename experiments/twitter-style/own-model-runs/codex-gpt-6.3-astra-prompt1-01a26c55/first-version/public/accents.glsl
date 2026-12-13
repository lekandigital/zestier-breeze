// Local optical effects, evaluated after the interface is composited.
// Distances are in artboard pixels except for normalized bubble optics.
float acG(vec2 d, vec2 widths) {
    vec2 u = d / widths;
    return exp(-0.5 * dot(u,u));
}
float acG(vec2 d, float radius) { return acG(d,vec2(radius)); }
float acBand(float d, float w) { return exp(-0.5*d*d/(w*w)); }
vec2 acRotate(vec2 d, vec2 axis){
    vec2 u = normalize(axis);
    return vec2(dot(d,u),dot(d,vec2(-u.y,u.x)));
}
float acRay(vec2 d, vec2 axis, float reach, float width, float spread){
    vec2 uv = acRotate(d,axis);
    float w = width + spread*abs(uv.x);
    return acG(uv,vec2(reach,w)) * smoothstep(-width*2.,0.,uv.x);
}
float starRays(vec2 d,int row){
    int end=last(row);
    float sum=0.;
    for(int i=row+1;i<end;i+=2){
        vec4 a=param(i),b=param(i+1);
        sum+=a.x*acRay(d,a.yz,a.w,b.x,b.y);
    }
    return sum;
}
float acGlint(vec2 d, float size, vec2 axis){
    vec2 u = acRotate(d/size, axis);
    return .31*acG(u,1.58) + .38*acG(u,4.1) + .22*acG(u,7.8)
         + .096*acG(u,vec2(9.,.74)) + .079*acG(u,vec2(.83,8.));
}

// Each sphere samples the actual glass or landscape at a displaced location.
// A cool internal caustic wraps about the bottom of the sphere, opposed
// by a dark grazing reflection on the side walls.
uniform int uCoats;
vec3 caustics(vec3 bubble,vec2 u,vec2 sun,float r,float south,float grass,float frost,float pale,float large){
    // Side caustics turn in toward the center as the rim leaves the sun.
    float blue=1.-min(1.,frost+grass);
    float curve=large*blue;
    float edgeGlow=acBand(r-.914,.062);
    bubble+=vec3(.0,.067,.048)*edgeGlow*curve*south;
    bubble+=vec3(.0,.046,.031)*edgeGlow*curve*pale;
    bubble-=vec3(.052,.023,.0)*edgeGlow*curve*(1.-south);
    bubble+=vec3(.12,.089,.053)*acG(acRotate(u-vec2(.602,-.408),vec2(.61,-.75)),vec2(.166,.027))*curve;
    bubble+=vec3(.057,.032,.023)*acG(u-vec2(.64,.16),.083)*curve;
    bubble-=vec3(.074,.041,.012)*acG(u-vec2(-.18,.49),vec2(.26,.118))*curve*(1.-pale);
    float sunlet=acG(acRotate(u-sun,vec2(1.,.55)),vec2(.066,.029));
    bubble=mix(bubble,vec3(1.),min(.83,sunlet)*.74);
    if(grass>.5 && frost<.5){
       bubble-=vec3(.009,.009,.107)*acBand(r-.916,.066)*(1.-south);
       bubble+=vec3(.038,.044,.075)*acBand(r-.989,.041)*south;
       bubble=mix(bubble,vec3(.97,.99,.97),.54*acG(acRotate(u-vec2(.445,.626),vec2(.74,-.65)),vec2(.084,.042)));
       bubble+=vec3(.005,.024,.046)*acG(u-vec2(-.16,.43),vec2(.45,.21));
       bubble-=vec3(.058,.066,.029)*acG(u-vec2(.12,.16),vec2(.21,.26));
    }
    return bubble;
}

float glints(vec2 u,float a,float hot,float left,float bounce,float right,
             vec2 sun,vec2 fleck,vec2 glimmer,vec2 secondaryPos,float large,float grass){
    vec2 q = acRotate(u-sun,vec2(.85,.53));
    float primary = .68*acG(q,vec2(.104,.084))+.45*acG(q,vec2(.215,.137));
    vec2 l = acRotate(u-fleck,vec2(.79,-.61));
    float secondary = .93*acG(l,vec2(.094,.03+.28*a))+.10*acG(l,.16);
    vec2 z = acRotate(u-glimmer,vec2(.73,.68));
    float bounceL = .97*acG(z,vec2(.106,.052+.14*a))+.29*acG(z,vec2(.177,.12));
    float bounceR = .96*acG(acRotate(u-secondaryPos,vec2(.7,-.7)),vec2(.095,.043+.21*a));
    float shine = hot*primary + left*secondary + bounce*bounceL + right*bounceR;
    shine += .42*large*(1.-grass)*acG(u-vec2(-.09,.89),vec2(.20,.039));
    shine += .19*large*(1.-grass)*acG(u-vec2(.725,.128),vec2(.051,.097));
    return shine;
}
vec3 acBubble(vec3 bg,vec2 p,vec2 center,vec2 axes,float strength,float grass,
              float hot,float left,float bounce,float right,
              vec3 tint,float wall, float falloff, vec2 sun,vec2 fleck,
              vec2 glimmer,vec2 secondaryPos){
    vec2 d=p-center;
    float radius=(axes.x+axes.y)*.5;
    if (dot(d,d) > (radius+2.)*(radius+2.)) return bg;
    vec2 u = d/axes;
    float rr = dot(u,u);
    float r = sqrt(rr);
    float a = 1./radius;
    float outer = 1.-smoothstep(1.-.7*a,1.+.86*a,r);
    float large = smoothstep(8.,15.,radius);
    float pale = smoothstep(.69,.80,bg.g)*(1.-min(1.,grass));
    float frost = step(1.5,grass);
    grass=min(1.,grass);
    vec3 refracted = scene(center + d*(.61-.50*rr)
                           + radius*vec2(.09,-.12)*rr);
    vec3 b = mix(bg,refracted,.64);
    #ifdef LIVE
    grass=0.;
    vec3 body=b*vec3(.83,.92,.99)+vec3(.015,.05,.088);
    #else
    vec3 sky = b*vec3(.75,.95,.97)+vec3(0.,.085,.043)*(1.-smoothstep(.43,.80,b.g));
    sky = mix(sky,b*(vec3(1.)-large*vec3(.28,.07,.02)),pale);
    vec3 meadow = mix(b,vec3(.18,.51,.32),.34)+vec3(.005,.024,.035);
    vec3 body = mix(sky,meadow,grass)+tint/255.;
    #endif
    // Calculate independent color/coverage pairs, then composite in order.
    vec4 layers[13];
    float halo = .12*acBand(r-.84,.13)+.10*acBand(r-.95,.048);
    layers[0]=vec4(vec3(.55,.85,1.),halo*(.64+.36*grass));
    float edge = acBand(r-(.924+.029*pale),.029+.29*a);
    float side = .61+.39*abs(u.x)-.28*u.y;
    float dark = side*(edge*(.22+.46*large+.15*pale)+.13*acBand(r-.84,.10));
    dark += .43*acG(u-vec2(-.66,-.59),.28)*acBand(r-.926,.049);
    dark += .21*pale*acBand(r-.901,.064)*smoothstep(.4,1.,u.y);
    layers[1]=vec4(mix(vec3(.0,.245,.584),vec3(.055,.22,.19),grass),
              min(.95,dark*wall)*(1.-.47*grass));
    dark=large*(1.-grass)*(.28*acBand(r-.97,.035)+.12*acBand(r-.87,.065));
    layers[2]=vec4(vec3(.016,.28,.685),dark);
    float sparkle=.53+.47*cos(6.*atan(u.y,u.x)+1.57);
    float rim=(1.-.40*grass)*(.26+.28*large)*acBand(r-.982,.39*a+.011)*sparkle;
    rim+=.62*(1.-grass)*(1.-pale)*large*acBand(r-.98,.030)*smoothstep(.42,.75,u.y);
    rim+=.20*(1.-grass)*(1.-pale)*large*acBand(r-.927,.029)*smoothstep(.38,.88,u.y);
    layers[3]=vec4(vec3(.79,.94,1.),rim);
    float bottom = acG(u-vec2(-.14,.62),vec2(.52,.225));
    layers[4]=vec4(mix(vec3(.81,.965,1.),vec3(.81,.90,.50),grass),
               bottom*falloff*(.57-.43*grass)*(.43+.57*large));
    float cap = acG(u-vec2(.13,-.76),vec2(.44,.16));
    layers[5]=vec4(vec3(.83,.92,1.),cap*(.50-.14*pale-.09*grass));
    float shine=glints(u,a,hot,left,bounce,right,sun,fleck,glimmer,secondaryPos,large,grass);
    layers[6]=vec4(vec3(1.),min(1.,shine));
    // Fine, opposed glints where the sphere catches a direct source.
    float pin=acG(u-sun,vec2(.064,.059))+.62*acG(u-glimmer,vec2(.067,.06));
    layers[7]=vec4(vec3(1.),.46*pin*large);
    // The lower lip is a thin blue meniscus. The rim exposed to daylight
    // catches a second, much smaller white reflection at grazing angles.
    float south=smoothstep(.10,.55,u.y);
    float cloudRim=.64*acBand(r-.949,.037)*(.56+.44*south)+.18*acBand(r-.85,.064)*(1.-south);
    float deepRim=.76*acBand(r-.965,.029)*south*(1.-acBand(u.x,.20));
    float meniscus=large*(1.-grass)*mix(deepRim,cloudRim,pale);
    layers[8]=vec4(vec3(.012,.404,.795),meniscus);
    float opposite=.55*acG(u-vec2(.80,-.52),vec2(.084,.172))*acBand(r-.90,.081);
    float bow=.19*acG(u-vec2(.13,-.74),vec2(.31,.081))
             +.18*acG(u-vec2(-.51,.53),vec2(.22,.13));
    layers[9]=vec4(vec3(.82,.98,1.),(opposite+bow)*large*(1.-grass));
    // Frosted glass nearly eliminates blue transmission in the faint pair above the inset.
    layers[10]=vec4(mix(bg,vec3(1.),clamp(.69*shine+.19*bottom+.19*rim+.22*acBand(r-.91,.084),0.,.92)),frost);
    layers[11]=vec4(vec3(.013,.244,.546),.21*large*acBand(r-.935,.028)*(1.-frost));
    layers[12]=vec4(vec3(1.),.51*large*acBand(r-.963,.024)*acG(u-vec2(.46,-.8),.39)*(1.-frost));
    for(int i=0;i<uCoats;i++)body=mix(body,layers[i].rgb,layers[i].a);
    vec3 bubble=mix(bg,body,outer*strength);
    float fringe=large*(1.-grass)*(1.-pale)*acBand(r-1.012,.019);
    bubble=mix(bubble,vec3(.95,.97,1.),fringe*(.05+.014*south)*strength);
    return caustics(bubble,u,sun,r,south,grass,frost,pale,large);
}

float acShoulder(float x){
    return x<.74?x:1.-.26*exp(-3.846*(x-.74));
}
vec3 acTop(vec2 p,vec3 bg){
    vec2 d;
    vec3 white = vec3(1.,.997,1.);
    if(p.x < 394.){
        d=p-vec2(354.9,40.5);
        bg+=vec3(.01,.13,.20)*acG(d,7.0);
        bg=mix(bg,white,.90*acG(acRotate(d,vec2(.6,.8)),vec2(4.,2.1)));
        bg=mix(bg,white,.70*acG(acRotate(p-vec2(358.,49.),vec2(.4,1.)),vec2(3.9,1.16)));
        bg+=vec3(.076,.051,.024)*acG(p-vec2(54.,67.),vec2(15.,16.));
        d=p-vec2(62.,55.);
        bg=mix(bg,white,.40*acG(acRotate(d,vec2(1.,1.)),vec2(9.,2.1)));
    } else if (p.x < 815.){
        d=p-vec2(449.5,26.15);
        bg+=vec3(0.,.12,.156)*acG(d,vec2(19.6,6.9));
        bg=mix(bg,vec3(1.035,.96,1.),min(1.,.60*acG(d,vec2(6.84,2.61))+.55*acG(d,vec2(3.55,1.91))));
        d=p-vec2(675.5,25.56);
        bg+=vec3(.0,.054,.207)*acG(d,vec2(20.6,7.34));
        bg=mix(bg,vec3(1.04,1.02,1.),.31*acG(d,vec2(17.3,1.33))+.40*acG(d,vec2(5.7,.44)));
    } else if(p.x < 1180.) {
        d=p-vec2(935.4,26.9);
        float above=1.-smoothstep(23.,27.,p.y);
        bg+=vec3(.0,.087,.115)*acG(d,vec2(45.,8.6))*above;
        float bloom=.73*acG(d,vec2(7.52,5.91))+.46*acG(d,vec2(14.1,5.20))+.17*acG(d,vec2(24.,14.2));
        float beams= starRays(d,T_Rays);
        bg=mix(bg,white,acShoulder((bloom+beams)*(1.-.57*above)));
        d=p-vec2(1007.5,24.1);
        bg+=vec3(.0,.105,.179)*acG(d,vec2(27.,8.5));
        bg=mix(bg,vec3(1.04,.96,1.),.29*acG(d,vec2(6.42,1.29))+.08*acG(d,vec2(3.5,.84)));
        d=p-vec2(1083.35,24.88);
        bg+=vec3(0.,.128,.207)*acG(d,vec2(15.,8.96));
        bg=mix(bg,vec3(1.04,.95,1.),min(1.,.54*acG(d,vec2(3.1,1.7))+.42*acG(d,vec2(4.75,2.34))));
    } else if(p.x>1360.) {
        d=p-vec2(1471.24,30.13);
        float aura = .46*acG(d,vec2(12.46,8.22))+.22*acG(d,vec2(18.,15.9));
        bg=mix(bg,vec3(.913,.74,1.),aura);
        float rays = starRays(d,T_Rays2);
        float core=.40*acG(acRotate(d,vec2(.89,1.)),vec2(9.2,5.))+.43*acG(d,vec2(6.75,5.53));
        rays+=.094*acRay(d,vec2(-1.,-.95),21.7,.86,.033)
             +.061*acRay(d,vec2(1.,-.84),20.1,.7,.036)
             +.12*acRay(d,vec2(-1.,1.),13.1,.43,.079);
        bg=mix(bg,white,acShoulder(core+rays));
        d=p-vec2(1519.,36.4);
        bg=mix(bg,white,.64*acG(d,vec2(.65,.88))+.09*acG(d,2.4));
    }
    return bg;
}

#ifndef LIVE
// Narrow reflections on the curved foreground grass. The spine follows a
// quadratic arc. A softer lobe catches the sky along each blade's edge.
float acBlade(vec2 p,vec2 start,vec2 end,float bow,float breadth, float peak){
    vec2 v=end-start;
    vec2 q=acRotate(p-start,v);
    float t=q.x/length(v);
    float envelope=smoothstep(0.,.18,t)*(1.-smoothstep(.83,1.,t));
    float d=q.y-4.*bow*t*(1.-t);
    float w=breadth*(.29+.93*clamp(t,0.,1.));
    return envelope*(.33+.73*acBand(t-peak,.076))*
           (.51*acBand(d,w)+.34*acBand(d,w*.67)+.15*acBand(d,2.*w));
}
float dewLines(float v,vec2 p,int row){
    int end=last(row);
    for(int i=row+1;i<end;i+=2){
        vec4 a=param(i),b=param(i+1);
        v+=a.x*acBlade(p,a.yz,vec2(a.w,b.x),b.y,b.z,b.w);
    }
    return v;
}
vec3 acDew(vec2 p,vec3 bg){
    vec3 light=vec3(.99,1.,.949);
    if (p.x<420. && p.y>763.){
        float v=0.;
        if(p.y>930.){
            v=dewLines(v,p,T_Dew);
        } else {
            v+=.51*acBlade(p,vec2(-14.,779.),vec2(32.,813.),-2.44,1.01,.742);
            v+=.33*acG(acRotate(p-vec2(18.4,804.1),vec2(.22,1.)),vec2(2.1,1.02));
            v+=.26*acG(p-vec2(18.4,804.13),.93);
            v+=.16*acG(acRotate(p-vec2(10.4,801.1),vec2(-.34,1.)),vec2(3.7,.61));
            v+=.28*acG(p-vec2(1.4,787.36),2.67);
            v=dewLines(v,p,T_Dew2);
            v+=.46*acG(p-vec2(354.,896.),4.);
        }
        bg=mix(bg,light,min(.82,v));
    }
    if(p.y>802. && p.x<401.){
       float gleam=.39*acG(acRotate(p-vec2(51.6,985.5),vec2(1.,.36)),vec2(1.82,.74))
                  +.38*acG(acRotate(p-vec2(64.7,834.6),vec2(.31,1.)),vec2(3.77,.98))
                  +.25*acG(acRotate(p-vec2(384.35,850.1),vec2(.65,.77)),vec2(6.7,1.17))
                  +.19*acG(acRotate(p-vec2(385.2,850.),vec2(.52,.76)),vec2(4.1,2.26));
       float lit=clamp((p.x-352.)*.78-(p.y-890.)+.55,0.,1.);
       gleam+=.56*acG(acRotate(p-vec2(355.,890.),vec2(1.,.79)),vec2(7.8,3.9))*(.39+.61*lit);
       bg=mix(bg,light,gleam);
    }
    if(p.y>810. && p.x<363. && p.y<920.){
        float flecks=acG(acRotate(p-vec2(92.2,874.2),vec2(.812,.68)),vec2(9.2,1.26))*.21
             +acG(acRotate(p-vec2(101.3,881.2),vec2(.5,.72)),vec2(6.,2.12))*.25
             +.27*acG(p-vec2(86.3,868.6),1.13);
        bg=mix(bg,light,flecks);
        bg-=vec3(.073,.038,.003)*acG(p-vec2(140.,872.),vec2(14.2,11.7));
        bg-=vec3(.071,.054,.014)*acG(acRotate(p-vec2(299.,857.),vec2(.45,1.)),vec2(21.,5.1));
        bg+=vec3(.064,.048,.002)*acG(acRotate(p-vec2(260.,842.),vec2(.73,1.)),vec2(17.,3.3));
        bg+=vec3(.05,.021,.009)*acG(p-vec2(54.,879.),vec2(11.6,10.8));
        bg+=vec3(.079,.072,.073)*acG(p-vec2(342.,883.),vec2(7.9,6.3));
    }
    if(p.y>824. && p.y<895. && p.x<389.){
        vec3 leaf=vec3(.54,.72,.086);
        float mask=smoothstep(828.,836.,p.y)*(1.-smoothstep(882.,887.,p.y));
        float lightPatch=.095*acG(p-vec2(251.,854.),vec2(41.,24.));
        bg=mix(bg,vec3(.84,.91,.59),mask*lightPatch);
        float lines=.46*acBlade(p,vec2(62.,819.),vec2(76.,911.),-3.8,4.1,.62)
                   +.44*acBlade(p,vec2(140.,816.),vec2(152.,912.),-.35,3.5,.51)
                   +.41*acBlade(p,vec2(221.,824.),vec2(236.,902.),-7.5,2.1,.75)
                   +.52*acBlade(p,vec2(302.,807.),vec2(327.,900.),-2.,3.7,.29);
        bg=mix(bg,leaf,mask*lines);
        float gleam=.15*acBlade(p,vec2(175.,889.),vec2(231.,862.),-6.2,2.48,.75)
                   +.25*acBlade(p,vec2(202.,840.),vec2(232.,870.),-2.3,1.75,.62)
                   +.12*acBlade(p,vec2(249.,829.),vec2(288.,876.),-.04,1.62,.39);
        bg=mix(bg,light,mask*gleam);
    }
    if(p.x>1290. && p.x<1360. && p.y>831. && p.y<896.){
        bg=mix(bg,light,.25*acG(acRotate(p-vec2(1326.,862.),vec2(.77,-.64)),vec2(6.4,2.2)));
    }
    if(p.x>1482. && p.y>841.){
        vec3 blade=vec3(.54,.76,.05);
        float glow=.85*acBlade(p,vec2(1483.,856.),vec2(1532.,923.),-8.,3.5,.36);
        bg=mix(bg,blade,min(.95,glow));
    }
    if (p.x>1340. && p.y>918.){
        float v=.45*acBlade(p,vec2(1387.,1018.),vec2(1465.,977.),-6.46,2.24,.61)
               +.09*acBlade(p,vec2(1393.,981.),vec2(1465.,1013.),-10.,2.5,.46);
        bg=mix(bg,light,v);
    }
    return bg;
}

#endif
vec3 sphereAt(vec3 bg,vec2 p,int i){
    vec4 h=param(i);
    vec4 a=param(i+1),b=param(i+2),c=param(i+3),d=param(i+4),e=param(i+5);
    return acBubble(bg,p,h.xy,h.zw,a.x,a.y,a.z,a.w,b.x,b.y,
             vec3(b.zw,c.x),c.y,c.z,vec2(c.w,d.x),d.yz,vec2(d.w,e.x),e.yz);
}
vec3 leftGlints(vec2 p,vec3 bg,vec3 ivory){
    if(p.x<390.){
        if(p.y<550. && p.y>420.){
            vec2 d=p-vec2(326.25,490.);
            vec2 u=acRotate(d,vec2(1.,-.38));
            float glow=.98*acG(u,1.31)+.19*acG(u,4.2)+.072*acG(u,vec2(20.,.49))+
                       .097*acG(u,vec2(.61,8.5))+.094*acG(acRotate(d,vec2(.97,.46)),vec2(9.,.5));
            bg=mix(bg,vec3(1.,.99,1.),min(.995,glow));
        } else if(p.y>680. && p.y<740.){
            float r=length(p-vec2(299.,705.));
            bg=mix(bg,ivory,.068*(1.-smoothstep(21.,24.,r))+.021*acBand(r-22.,.88));
            bg=mix(bg,ivory,.84*acGlint(p-vec2(213.33,735.54),1.14,vec2(1.,.49)));
        } else if(p.y>799. && p.y<898.){
            bg=mix(bg,ivory,min(.985,1.08*acGlint(p-vec2(138.7,813.9),1.10,vec2(.89,.74))));
            bg=mix(bg,ivory,.44*acGlint(p-vec2(81.25,825.),1.41,vec2(.30,1.)));
            bg=mix(bg,ivory,.82*acGlint(p-vec2(51.96,881.52),1.23,vec2(.048,1.)));

        } else if(p.y>936.){
            bg=mix(bg,ivory,min(.945,1.04*acGlint(p-vec2(299.45,983.58),1.36,vec2(-.16,-1.))));
            bg=mix(bg,vec3(.96,.95,1.),.51*acGlint(p-vec2(22.4,1010.6),.81,vec2(1.,.84)));
        }
    }
    return bg;
}
vec3 rightGlints(vec2 p,vec3 bg){
    if (p.x > 1360.) {
        if(p.y<250.){

            vec2 d=acRotate(p-vec2(1406.,191.),vec2(1.,.86));
            vec2 e=acRotate(p-vec2(1427.8,213.3),vec2(.94,1.));
            float g=.60*acG(d,vec2(5.3,3.3))+.54*acG(d,vec2(15.,9.6))+
                    .15*acG(e,vec2(16.,2.3))+.44*acG(e,vec2(9.,5.))+.58*acG(e,vec2(3.1,1.7));
            bg=mix(bg,vec3(1.),min(.992,g));
        } else if(p.y<485.){

            float caustic=acBand(length((p-vec2(1510.45,369.06))*vec2(.97,1.))-16.12,.43);
            bg=mix(bg,vec3(.943,.99,1.),.57*caustic*acG(p-vec2(1504.5,383.7),3.61));
            bg=mix(bg,vec3(.936,.973,1.),.46*acG(p-vec2(1500.32,447.14),.87));
            bg=mix(bg,vec3(.85,.968,1.),.084*acG(p-vec2(1500.,449.5),3.82));
            bg=mix(bg,vec3(1.),1.03*acGlint(p-vec2(1498.62,282.85),.25,vec2(.24,1.)));
            bg=mix(bg,vec3(1.),.94*acGlint(p-vec2(1499.21,321.31),.175,vec2(.33,1.)));
        } else if (p.y>800.){
#ifndef LIVE
            vec2 blade=acRotate(p-vec2(1505.,879.),vec2(.63,.78));
            bg=mix(bg,vec3(.84,.93,.38),.53*acG(blade,vec2(8.4,1.27)));
            vec2 d=p-vec2(1447.,1007.);
            float arc=acBand(length(d)-56.,2.6)*acG(d+vec2(17.,45.),vec2(25.,30.));
            bg=mix(bg,vec3(.91,1.,.48),.16*arc);
#endif
        }
    }
    return bg;
}
vec3 lowerGlints(vec2 p,vec3 bg,vec3 ivory){
    if (p.x>=390. && p.x<1360. && p.y>800.) {
        float g=.62*acGlint(p-vec2(441.05,953.34),.86,vec2(1.,-.16))
               +.94*acGlint(p-vec2(841.58,984.97),1.61,vec2(1.,.285))
               +.61*acGlint(p-vec2(835.12,998.36),1.36,vec2(.08,-1.))
               +.80*acGlint(p-vec2(952.04,941.88),.61,vec2(.31,1.))
               +1.12*acGlint(p-vec2(959.12,858.22),.74,vec2(1.,.37))
               +.75*acGlint(p-vec2(1192.42,847.9),.61,vec2(.092,1.))
               +.23*acGlint(p-vec2(791.4,909.5),.68,vec2(.6,1.))
               +.31*acGlint(p-vec2(810.5,920.4),.81,vec2(1.,.16));
        g+=.13*acG(acRotate(p-vec2(841.1,985.1),vec2(1.,.31)),vec2(17.6,1.44));
        g+=.18*acG(acRotate(p-vec2(836.1,996.1),vec2(-.4,1.)),vec2(8.7,1.51));
        bg=mix(bg,ivory,min(.994,g));
    }
#ifndef LIVE
    if(p.x>1210. && p.x<1350. && p.y>928.){
       float glint=.24*acBlade(p,vec2(1245.,1001.),vec2(1311.,971.),-3.88,3.6,.42)
                  +.16*acBlade(p,vec2(1227.,1009.),vec2(1256.,1026.),-4.1,1.96,.62);
       bg=mix(bg,ivory,glint);
    }
#endif
    if(p.y>998.){
       float glints=.76*acGlint(p-vec2(438.4,1013.3),.49,vec2(1.,.56))
                   +.29*acGlint(p-vec2(535.6,1015.1),.58,vec2(.54,.48))
                   +.46*acGlint(p-vec2(778.6,1012.4),.85,vec2(1.,.43))
                   +.46*acGlint(p-vec2(685.,1006.),.69,vec2(.37,1.));
       bg=mix(bg,ivory,glints);
#ifndef LIVE
       bg=mix(bg,vec3(.4,.64,.71),.175*acG(p-vec2(732.,1015.),vec2(95.,17.)));
       bg=mix(bg,vec3(.92,.99,.16),.55*acG(p-vec2(535.5,1015.),2.5));
#endif
       bg=mix(bg,vec3(.85,.82,1.),.41*acG(acRotate(p-vec2(778.,1012.7),vec2(1.,.54)),vec2(4.4,1.7)));
#ifndef LIVE
       bg=mix(bg,ivory,.22*acBlade(p,vec2(767.,1002.),vec2(793.,1028.),-1.7,2.6,.48)
              +.21*acBlade(p,vec2(687.,991.),vec2(695.,1034.),.22,3.6,.65)
              +.18*acBlade(p,vec2(394.,990.),vec2(428.,1032.),-3.1,2.3,.37));
#endif
    }
    return bg;
}
vec3 accents(vec2 p,vec3 bg){
#ifndef LIVE
    bg=acDew(p,bg);
#endif
    if(p.y<133.) bg=acTop(p,bg);
    vec3 ivory=vec3(1.,.991,.94);
    if(p.x<390.)bg=leftGlints(p,bg,ivory);
    if(p.x<350. || p.x>1410.){
        int end=last(T_Bubbles);
        for(int i=T_Bubbles+1;i<end;i+=6){
            vec4 h=param(i);
            if(all(lessThan(abs(p-h.xy),h.zw+3.))){
                bg=sphereAt(bg,p,i);
                break;
            }
        }
    }
#ifndef LIVE
    // The two lower left spheres sit in front of three glints and behind
    // this single illuminated blade.
    if(p.x<390. && p.y>799. && p.y<898.){
        vec2 blade=acRotate(p-vec2(231.,866.),vec2(.22,1.));
        bg=mix(bg,vec3(.61,.77,.078),.54*acG(blade,vec2(10.2,1.63)));
    }
#endif
    if(p.x>1360.)bg=rightGlints(p,bg);
    if(p.y>800.)bg=lowerGlints(p,bg,ivory);
    return clamp(bg,0.,1.);
}
