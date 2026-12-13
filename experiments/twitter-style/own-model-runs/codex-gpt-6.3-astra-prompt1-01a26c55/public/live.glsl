// These are the materials of the glass alone. Every sampler reads a current
// compositing pass, never the original paper, landscape or a saved render.

// An inward-facing meniscus changes to outward bending just inside the lip.
// Keep sharp rays through the thickest part of the edge, even on frosted glass.
vec3 transmitted(vec2 p,vec2 n,float d,float depth,float haze,vec2 pos){
    float lip=gauss(d+1.8,2.4);
    float slope=gauss(d+4.1,5.6);
    // The faces are slightly convex along the pane. A grazing ray bends
    // towards the optical centre as well as along the bevel normal.
    vec2 tangent=pos-n*dot(n,pos);
    vec2 bend=n*(.77*gauss(d+9.5,5.3)-1.23*lip-.35*slope)
             -tangent*(.73*gauss(d+5.,5.5)+.15*lip);
    vec2 z=p+depth*(bend*ramp(-18.,-12.,d)-.14*pos);
    return mix(scene(z),soft(z),haze*(1.-.67*lip));
}

float frameGlare(vec2 p,float spec){
    spec+=.61*glow(p,vec2(932.,27.),vec2(101.,46.));
    spec+=.22*glow(p,vec2(823.,30.),vec2(159.,32.));
    spec+=.22*glow(p,vec2(1477.,52.),vec2(27.,49.));
    return spec;
}

vec3 liveFrame(vec2 p,vec2 n,float d,bool nav,bool account){
    float edge=gauss(d+4.,8.);
    vec2 pos=nav?(p-vec2(195.,430.))/vec2(167.,403.):
        account?(p-vec2(196.,938.))/vec2(165.,52.):(p-vec2(934.,513.))/vec2(551.,489.);
    vec3 t=transmitted(p,n,d,nav?8.5:6.,nav?.88:account?.92:.73,pos);
    vec3 c=mix(t,vec3(.38,.72,.99),nav?.19:account?.15:.085);
    c*=vec3(.96,.982,1.);
    float spec=.045*edge;
    if(nav){
        spec+=.48*glow(p,vec2(168.,36.),vec2(183.,42.));
        spec+=.28*glow(p,vec2(309.,39.),vec2(54.,21.));
        spec+=.28*glow(p,vec2(352.,70.),vec2(8.,42.));
        spec+=.14*glow(p,vec2(46.,103.),vec2(23.,68.));
        spec+=.09*glow(p,vec2(337.,700.),vec2(22.,209.));
    }else if(account){
        spec+=.31*glow(p,vec2(78.,896.),vec2(67.,31.));
        spec+=.16*glow(p,vec2(350.,909.),vec2(23.,40.));
    }else{
        spec=frameGlare(p,spec);
        spec+=.10*glow(p,vec2(418.,33.),vec2(77.,14.));
    }
    return shine(c,spec);
}

vec3 livePanel(vec2 p,vec2 n,float d,int kind){
    bool frost=kind<2;
    float haze=frost?.97:kind==2?.88:.63;
    float milk=kind==0?.76:kind==1?.695:kind==2?.43:.12;
    vec3 light=frost?vec3(.948,.971,1.):vec3(.82,.92,1.);
    if(kind==3)light=vec3(.82,.95,.99);
    vec2 pos=kind==0?(p-vec2(746.,177.))/vec2(348.,81.):
        kind==1?(p-vec2(746.,636.))/vec2(348.,365.):
        kind==2?(p-vec2(1287.,468.))/vec2(178.,365.):(p-vec2(1287.,912.))/vec2(178.,65.);
    vec3 t=transmitted(p,n,d,6.5,haze,pos);
    // The polished edge transmits a stronger, less scattered ray.
    vec3 c=mix(t,light,milk*(1.-.54*gauss(d+3.,2.25)));
    float spec=(.13*max(-n.y,0.)*gauss(d+7.,11.)+.04*max(0.,-n.x))*ramp(-18.,-9.,d);
    spec+=.085*gauss(d+4.,9.);
    if(kind==2) spec+=.13*glow(p,vec2(1125.,119.),vec2(75.,113.));
    if(kind==0) spec+=.21*glow(p,vec2(946.,100.),vec2(90.,54.));
    return shine(c,spec);
}

vec3 liveTile(vec2 p,float d){
    vec2 n=normalAt(p,vec4(1131.08,177.68,1442.53,308.84),21.28);
    vec3 t=transmitted(p,n,d,6.,.78,(p-vec2(1287.,243.))/vec2(156.,66.));
    vec3 c=mix(t,vec3(.16,.68,.98),.17);
    return shine(c,.09+.22*ramp(293.,179.,p.y));
}

// The inset square is one level deeper than its card. Sample the card in
// the next pass, including its highlights and its refracted view of the side.
vec3 liveSquare(vec2 p,vec3 c){
    vec4 b=vec4(1141.33,190.63,1245.83,297.66);
    float d=rr(p,b,13.57);
    if(d>13.)return c;
    float off=rr(p-vec2(.45,2.4),b,13.57);
    c=ink(c,.064*gauss(max(0.,off),2.81)+.067*band(d,.79,.58));
    vec2 n=normalAt(p,b,13.57);
    vec2 z=p+n*ramp(-13.,-10.,d)*(2.6*gauss(d+6.,3.)-4.4*gauss(d+1.,2.));
    vec3 a=.4*scene(z)+.15*(scene(z+vec2(2.,0.))+scene(z-vec2(2.,0.))
           +scene(z+vec2(0.,2.))+scene(z-vec2(0.,2.)));
    a=mix(a,vec3(.78,.87,.97),.20);
    a=shine(a,.81*band(d,.0,.57)+.094*band(d,-1.,2.)+.07*max(0.,-n.y)*ramp(-13.,-7.,d));
    return mix(c,a,cover(d-.32));
}

vec2 lensPoint(vec2 p,vec2 delta,float halfLength,float radius,float inside){
    vec2 q=delta-vec2(clamp(delta.x,-halfLength,halfLength),0.);
    vec2 n=q/max(length(q),.001);
    vec2 z=p-q*.11-n*(5.3*gauss(inside-2.1,2.65)-1.9*gauss(inside-8.,3.5));
    z.x-=delta.x/(halfLength+radius)*3.8*gauss(inside-4.,5.);
    return z;
}
vec3 lensRay(vec2 p,vec2 delta,float halfLength,float radius,float inside){
    vec2 z=lensPoint(p,delta,halfLength,radius,inside);
    return mix(scene(z),soft(z),.55+.2*clamp(inside/radius,0.,1.));
}

vec3 liveInlay(vec2 p,vec2 center,vec2 radius,float d,vec3 base,int row,bool pill){
    vec2 q=p-center;
    vec3 ray=lensRay(p,q,pill?radius.x-radius.y:0.,radius.y,-d);
    if(row==T_Profile || row==T_Down){
        vec3 a=mix(ray,vec3(.79,.89,.98),row==T_Profile?.23:.42);
        return 255.*shine(a,.11+.24*gauss(q.y+.84*radius.y,.46*radius.y));
    }
    if(row==T_AvatarA || row==T_AvatarB || row==T_AvatarC){
        return 255.*mix(ray,vec3(.57,.80,.97),.19);
    }
    float trans=row==T_Dot?.30:pill?.52:.36;
    return mix(base,255.*ray,trans);
}

#ifdef LIVE
// Each lens obscures the reflection on the frame directly beneath it.
// Remove that layer of white light before adding the lens's own glare.
// Limit the subtraction where a bent ray crosses a dark feature.
vec3 headerRay(vec2 p,vec2 z,float light){
    // The frame has already scattered the background. Keep more of the
    // sharp ray here so small moving details still show through the lens.
    vec3 t=mix(scene(z),soft(z),.42);
    float low=min(t.r,min(t.g,t.b)),high=max(t.r,max(t.g,t.b));
    float veil=min(.95*low,frameGlare(p,.032));
    vec3 v=(t-veil)/(1.-veil);
    float chroma=smoothstep(.09,.54,high-low);
    return v+chroma*v*(1.-v)*(light-.28*(v-.5));
}
float headerBrightness(vec3 v){return dot(v,vec3(.2126,.7152,.0722));}
// Project the fitted reflection energies onto their intensity axis.
// Positive energy reflects white light, negative energy attenuates the ray.
float headerEnergy(vec3 light){return dot(light,vec3(.003,.00135,.00050));}
vec3 headerLight(vec3 v,float f){
    return shine(v*(1.+clamp(f,-1.,0.)),f);
}
#endif
