// Geometry is measured in the native 2368 x 1750 design space, origin top left.
uniform vec2 res,uvScale;
uniform vec4 rect;
uniform float radius;
uniform int kind;
uniform bool checker;
uniform sampler2D bg;
const vec2 design = vec2(2368.,1750.);
float sq(float a){return a*a;}
float bell(float a,float width){return exp(-sq(a/width));}
float spot(vec2 p,vec2 pos,vec2 radii){vec2 d=(p-pos)/radii;return exp(-dot(d,d));}
float sat(float a){return clamp(a,0.,1.);}
float ramp(float a,float b,float x){float k=sat((x-a)/(b-a));return k*k*(3.-2.*k);}
vec3 paper(vec2 p,float lod){
  vec2 uv=(p/design-.5)*uvScale+.5;
  return textureLod(bg,vec2(uv.x,1.-uv.y),lod).rgb;
}
// Exact inward distance, and outward unit normal, for a rounded rectangle.
float lens(vec2 p,vec2 extent,float r,out vec2 n){
  vec2 e=abs(p)-extent+r;
  vec2 a=max(e,0.);
  float l=length(a);
  n=sign(p)*(l>0.?a/l:(e.x>e.y?vec2(1.,0.):vec2(0.,1.)));
  return r-l-min(max(e.x,e.y),0.);
}
vec3 refractGlass(vec2 p,vec2 n,float d,float width,float amount,float blur){
  float t=sat(d/width);
  float bend=(1.-sqrt(t))*(1.-t*t);
  // The broad face is slightly domed. The tangential component comes from the
  // off-axis view of the curved bevel and vanishes entirely on the flat face.
  vec2 pos=(p-rect.xy)/rect.zw-.5;
  vec2 tangent=vec2(-n.y,n.x);
  float lateral=dot(pos,tangent)*1.75+.14;
  vec2 q=p-amount*(n*bend+tangent*lateral*sq(1.-t)*1.18);
  float softness=ramp(0.,width*.77,d);
  vec3 sharp=paper(q,0.);
  return mix(sharp,paper(q,checker?min(blur,1.15):blur),softness);
}
vec3 flare(vec2 p){
  vec2 r=p-vec2(1434.5,28.5);
  vec2 diag=mat2(.7071,-.7071,.7071,.7071)*r;
  float wide=spot(r,vec2(0),vec2(66,21))*.219+spot(r,vec2(0),vec2(19,38))*.142;
  float line=bell(r.x,1.9)*bell(r.y,69.)*.197+bell(r.y,2.4)*bell(r.x,87.)*.144;
  float cross=(bell(diag.x,2.2)*bell(diag.y,35.)+bell(diag.y,1.8)*bell(diag.x,38.))*.126;
  float heart=spot(r,vec2(0.),vec2(7.4,5.8))*.605;
  return vec3(.634,.786,.99)*(wide+line+cross)+vec3(.97,1.,1.)*heart;
}
vec3 bead(vec2 p,vec2 center,vec2 size,float tilt){
  vec2 q=p-center;q.y+=tilt*q.x;q/=size;
  float dist=length(q);
  vec3 a=vec3(-.018,-.064,-.07)*bell(dist-.91,.31)*ramp(0.,.9,q.y);
  a+=vec3(.025,.072,.087)*ramp(1.08,.82,dist);
  a+=vec3(.161,.261,.268)*spot(q,vec2(-.02,.79),vec2(.42,.21));
  a+=vec3(.065,.135,.183)*spot(q,vec2(.03,-.72),vec2(.7,.22));
  a+=vec3(1.124,1.23,1.24)*spot(q,vec2(-.073,-.614),vec2(.163,.136));
  return a;
}
vec3 transport(vec2 p,vec3 src,vec2 n,float d){
  float x=p.x,y=p.y,u=x/2368.;
  float left=ramp(950.,385.,x),right=ramp(1340.,2350.,x);
  float edge=exp(-max(d,0.)/15.);
  float top=ramp(125.,31.,y);
  // Translucent body with a cooler, more saturated right-hand end.
  vec3 body=mix(vec3(.0,.28,.305),vec3(.0,.305,.414),ramp(746.,1240.,x));
  body+=left*vec3(.0,.028,-.004);
  body+=vec3(0.032,0.025,0.037)*right;
  body+=vec3(0.007,0.017,0.045)*bell(x-178.,180.);
  body+=vec3(0.053,0.103,0.060)*spot(p,vec2(577,89),vec2(243,44));
  body-=vec3(0.020,0.038,0.043)*spot(p,vec2(977,98),vec2(194,58));
  body-=vec3(0.034,0.087,0.101)*spot(p,vec2(1420,96),vec2(242,60));
  body+=vec3(0.132,0.118,0.171)*bell(x-2368.,82.);
  float cap=ramp(106.,26.,y);
  body+=mix(vec3(.174,.193,.192),vec3(.28,.181,.10),u)*pow(cap,1.62);
  body+=left*mix(vec3(.0,.02,.008),vec3(.067,.048,.031),top);
  body+=vec3(.07,.105,.153)*edge;
  // Curving horizon of the reflected environment.
  float stripe=160.5-.000066*sq(x-1260.);
  body+=vec3(.021,.079,.053)*(ramp(stripe+1.,stripe-1.,y)-.5)*bell(x-567.,284.)*bell(y-123.,33.);
  body+=vec3(0.066,0.099,0.079)*spot(p,vec2(248,70),vec2(278,46));
  body+=vec3(0.079,0.144,0.103)*spot(p,vec2(39,90),vec2(198,47));
  // A fan of curved blue window reflections at the upper right.
  float sweep=33.+.00015*sq(x-2210.)+.00043*sq(min(0.,x-1710.));
  float band=ramp(sweep-1.,sweep+1.,y)*ramp(1510.,1700.,x)*ramp(177.,48.,y);
  float slant=y+0.338*(x-2200.);
  body+=vec3(0.023,0.047,0.047)*spot(p,vec2(1571,51),vec2(118,37));
  body+=vec3(0.017,0.056,0.094)*band;
  body+=vec3(0.064,0.057,0.043)*spot(p,vec2(1897,89),vec2(122,54));
  body+=vec3(0.011,0.026,0.032)*spot(p,vec2(1815,150),vec2(239,38));
  body+=vec3(.062,.114,.159)*spot(p,vec2(2127,68),vec2(139,35));
  body+=vec3(0.121,0.115,0.224)*spot(p,vec2(2242,87),vec2(125,49));
  body+=vec3(0.030,0.026,0.046)*spot(p,vec2(2281,125),vec2(172,61));
  float innerSweep=39.+.000288*sq(x-2220.);
  body+=vec3(0.035,0.022,0.018)*ramp(innerSweep-1.,innerSweep+1.,y)*bell(y-innerSweep,23.)*bell(x-1993.,225.);
  body+=vec3(0.067,0.048,0.052)*spot(p,vec2(2050,82),vec2(72,35));
  body-=vec3(0.072,0.074,0.066)*ramp(63.,66.,slant)*bell(slant-72.,21.)*bell(x-2129.,144.);
  body+=vec3(0.023,0.016,0.000)*ramp(61.,59.,slant)*bell(slant-46.,27.)*bell(x-2138.,122.);
  float streak=72.-.935*(x-2195.)+.014*sq(x-2195.);
  float deep=92.-.373*(x-2182.);
  body+=vec3(.078,.069,.064)*ramp(streak-1.3,streak+1.9,y)*ramp(deep+2.8,deep-1.6,y)*bell(x-2192.,19.);
  body-=vec3(.023,.043,.041)*ramp(deep-1.5,deep+1.8,y)*bell(y-deep,11.)*bell(x-2193.,52.);
  body+=vec3(0.066,0.037,0.015)*ramp(95.,92.,y+.39*(x-2182.))*bell(y+.39*(x-2182.)-93.,14.)*bell(x-2217.,54.);
  float low=y+.257*(x-1910.)+.000026*sq(x-1910.);
  body+=vec3(.077,.069,.057)*ramp(205.,208.,low)*bell(low-207.,12.)*bell(x-1993.,139.);
  body+=vec3(.069,.071,.072)*ramp(196.,193.,low)*bell(low-185.,16.)*bell(x-2053.,112.);
  body+=vec3(0.056,0.068,0.076)*spot(p,vec2(2046,164),vec2(133,40));
  body+=vec3(.082,.098,.102)*spot(vec2(x,y-.087*(x-1836.)),vec2(1834,184),vec2(25,3.1));
  body+=vec3(0.025,0.039,0.052)*spot(p,vec2(1843,194),vec2(33,9));
  // Transmission stays crisp inside the rim; softer in the thicker middle.
  body+=vec3(0.048,0.044,-0.011)*spot(p,vec2(1110,80),vec2(189,33));
  body-=vec3(-0.020,0.027,0.077)*spot(p,vec2(1541,83),vec2(210,44));
  body-=vec3(0.027,0.043,0.028)*spot(p,vec2(450,151),vec2(475,57));
  body+=vec3(0.038,0.039,0.092)*spot(p,vec2(32,154),vec2(96,52));
  body-=vec3(0.037,0.054,0.052)*spot(p,vec2(194,84),vec2(205,68));
  body+=vec3(0.002,0.049,0.042)*spot(p,vec2(726,151),vec2(162,38));
  body-=vec3(0.067,0.026,0.022)*spot(p,vec2(1850,40),vec2(152,38));
  body+=vec3(0.092,0.068,0.031)*spot(p,vec2(2324,68),vec2(39,29));
  body-=vec3(0.025,0.043,0.012)*spot(p,vec2(2098,74),vec2(169,65));
  body+=vec3(0.017,0.060,0.068)*spot(p,vec2(1445,91),vec2(233,43));
  body+=vec3(0.010,0.005,-0.007)*spot(p,vec2(1093,152),vec2(586,46));
  body+=vec3(0.054,0.022,0.060)*spot(p,vec2(1206,185),vec2(178,29));
  body-=vec3(-0.004,-0.006,0.015)*spot(p,vec2(1299,67),vec2(131,59));
  body-=vec3(-0.015,-0.008,-0.007)*spot(p,vec2(1824,118),vec2(96,69));
  body-=vec3(0.057,0.041,0.025)*spot(p,vec2(563,56),vec2(118,35));
  body+=vec3(0.036,0.043,0.056)*spot(p,vec2(875,48),vec2(142,37));
  body+=vec3(0.017,0.001,0.033)*spot(p,vec2(106,172),vec2(201,16));
  body+=vec3(0.015,0.019,0.012)*spot(p,vec2(1347,112),vec2(143,49));
  body+=vec3(0.015,0.009,-0.004)*spot(p,vec2(1255,51),vec2(256,20));
  body+=vec3(0.041,0.026,0.002)*spot(p,vec2(1901,116),vec2(65,32));
  body-=vec3(0.020,0.052,0.060)*spot(p,vec2(1692,109),vec2(71,26));
  body+=vec3(-0.010,0.041,0.094)*spot(p,vec2(1920,39),vec2(149,12));
  body-=vec3(0.013,0.055,0.100)*spot(p,vec2(2074,82),vec2(103,32));
  body+=vec3(0.074,0.044,0.026)*spot(p,vec2(2038,87),vec2(93,21));
  body+=vec3(0.083,0.050,0.046)*spot(p,vec2(2307,82),vec2(39,24));
  body-=vec3(0.050,0.040,0.025)*spot(p,vec2(2270,151),vec2(118,47));
  body-=vec3(0.023,0.035,0.050)*spot(p,vec2(2010,145),vec2(57,26));
  body+=vec3(0.020,0.032,0.028)*spot(p,vec2(2013,183),vec2(59,21));
  float transmission=.061+.20*top-.057*edge;
  body+=transmission*(src-vec3(.093,.31,.045));
  if(checker)body+=mix(.47,.18,ramp(1.,21.,d))*(src-.39);
  // Light gathered at the lower bevel.
  body+=mix(vec3(.024,.118,.172),vec3(.085,.172,.175),ramp(800.,1175.,x))*ramp(168.,215.,y)*ramp(0.,13.,d);
  body+=vec3(0.211,0.167,0.169)*spot(p,vec2(1182,207),vec2(106,11));
  body+=vec3(0.023,0.045,0.051)*spot(p,vec2(1180,191),vec2(194,61));
  body+=vec3(.29,.189,.126)*spot(p,vec2(2226,52),vec2(98,22));
  body+=vec3(.036,.03,.023)*spot(p,vec2(2222,62),vec2(37,11));
  body-=vec3(.036,.026,.018)*spot(p,vec2(2281,62),vec2(34,9));
  body+=vec3(0.126,0.083,0.051)*spot(p,vec2(2227,50),vec2(27,12));
  // The two wet rims separate at the corners and nearly merge in the middle.
  float rimDistance=mix(7.99+.74*bell(x-824.,180.)-.36*bell(x-1975.,206.)+.45*bell(x-2220.,275.),7.62-2.96*bell(x-1260.,511.)+.44*bell(x-555.,138.),ramp(120.,40.,y));
  float rim=bell(d-rimDistance,mix(1.32,1.43,ramp(140.,65.,y)));
  float bright=bell(d-1.31,1.72);
  float atten=ramp(.8,1.,abs(n.y))*bell(x-1160.,840.)*ramp(65.,38.,y);
  vec3 edgeColor=mix(vec3(.0,.326,.355),vec3(.021,.287,.441),u);
  edgeColor+=mix(vec3(.075,.188,.13),vec3(.112,.135,.134),u)*ramp(130.,26.,y);
  edgeColor+=vec3(.065,.097,.128)*bell(x-1180.,623.);
  body=mix(body,edgeColor,ramp(rimDistance+1.,rimDistance-1.,d)*.94);
  body+=mix(vec3(.068,.062,.079),vec3(.222,.21,.225),ramp(146.,26.,y))*bright;
  body+=vec3(.17,.164,.174)*rim*(1.-.409*atten);
  float center=bell(x-1150.,756.);
  float topEdge=ramp(89.,31.,y);
  body+=vec3(.077,.102,.109)*rim*bell(x-118.,271.)*mix(.1,.87,topEdge);
  body+=vec3(.091,.135,.127)*bell(d-3.45,1.69)*topEdge*(1.-center);
  body+=vec3(.103,.129,.114)*bell(d-4.42,1.09)*topEdge*center;
  body+=vec3(.024,.042,.046)*bell(d-9.,8.2)*topEdge*center;
  body+=vec3(.084,.096,.118)*bell(d-5.04,1.12)*bell(x-581.,151.)*(1.-topEdge);
  body+=vec3(.086,.062,.039)*bell(d-1.26,1.1)*spot(p,vec2(1582,24),vec2(241,9));
  body+=vec3(.033,.042,.064)*bell(d-5.57,1.45)*spot(p,vec2(1673,215),vec2(217,13));
  body+=vec3(.099,.125,.148)*bell(d-1.08,1.69)*spot(p,vec2(1154,215),vec2(182,16));
  body+=vec3(.173,.155,.124)*(.81*rim+.5*bright)*spot(p,vec2(2302,38),vec2(131,47));
  body+=vec3(.076,.09,.13)*spot(p,vec2(2051,211),vec2(166,2.5));
  body+=vec3(.071,.075,.081)*bell(d-5.56,1.23)*bell(x-1207.,455.)*ramp(171.,215.,y);
  body+=vec3(.055,.068,.071)*bell(d-6.54,1.97)*bell(x-588.,286.)*ramp(171.,215.,y);
  body+=vec3(.096,.119,.116)*bell(d-4.02,1.76)*bell(x-2141.,216.)*ramp(171.,215.,y);
  body+=vec3(0.088,0.044,0.035)*spot(p,vec2(1183,206),vec2(130,4.5));
  body+=vec3(.417,.369,.342)*spot(p,vec2(1184,206),vec2(20,2.45));
  body+=vec3(0.067,0.073,0.077)*spot(p,vec2(1834,205),vec2(54,12));
  body+=vec3(.346,.319,.33)*spot(p,vec2(1834,206),vec2(11,3.32));
  body+=vec3(.083,.108,.135)*spot(p,vec2(1836,214),vec2(10,4));
  body+=vec3(.13,.105,.122)*spot(p,vec2(916,27),vec2(41,6));
  body+=vec3(.185,.187,.189)*spot(p,vec2(919,26),vec2(21,2.3));
  body+=vec3(0.084,0.055,0.039)*spot(p,vec2(921,27),vec2(75,22));
  body+=vec3(0.053,0.057,0.048)*spot(p,vec2(1044,32),vec2(11,19));
  body+=vec3(0.162,0.088,0.087)*spot(p,vec2(2230,47),vec2(52,9));
  body+=vec3(0.191,0.090,0.033)*spot(p,vec2(2213,61),vec2(37,11));
  body+=vec3(0.081,0.022,0.039)*spot(p,vec2(2225,50),vec2(20,8));
  body+=vec3(0.039,0.028,0.027)*spot(p,vec2(2240,51),vec2(85,3));
  body+=vec3(0.006,0.039,0.056)*spot(p,vec2(2110,75),vec2(125,38));
  body+=bead(p,vec2(1693,88),vec2(40,14),.232)*.696;
  body-=vec3(.074,.107,.167)*spot(p,vec2(1854,83),vec2(27,8));
  vec2 drop=vec2((p.x-1863.)/37.,(p.y-57.)/26.);
  body+=vec3(.102,.142,.156)*ramp(1.033,.95,length(drop))*ramp(.35,1.,drop.y);
  body+=vec3(.148,.183,.201)*spot(p,vec2(1861,80),vec2(9,2.6));
  body+=bead(p,vec2(663,48),vec2(27,26),-.024)*.33;
  body+=vec3(.43,.43,.39)*spot(p,vec2(659,69),vec2(3.12,1.52));
  body+=bead(p,vec2(688,38),vec2(5.3,7),.04)*.62;
  body-=vec3(.032,.084,.092)*bell(length((p-vec2(688,39))/vec2(5.9,7.1))-1.,.22);
  body+=vec3(.03,.09,.085)*bell(length((p-vec2(702,82))/vec2(7.7,8.6))-1.,.144)*ramp(89.,77.,p.y);
  body-=vec3(.011,.039,.03)*bell(length((p-vec2(702,82))/vec2(9.,10.))-1.,.26);
  body+=vec3(.07,.056,.061)*spot(p,vec2(703,78),vec2(2.95,1.26));
  body+=vec3(.029,.081,.107)*spot(p,vec2(1853,78),vec2(17,6));
  body-=vec3(.057,.088,.096)*spot(p,vec2(1867,85),vec2(28,4));
  body+=vec3(.145,.169,.185)*spot(p,vec2(700,87),vec2(3.6,2.2));
  body+=bead(p,vec2(702,82),vec2(8,9),.12)*.36;
  body+=vec3(.71,.72,.76)*spot(p,vec2(1883,32),vec2(4.4,2.99));
  // Crisp corner glints and the little dark seam along the underside of the molding.
  body+=vec3(.223,.189,.221)*rim*spot(p,vec2(2303,194),vec2(92,34));
  body+=vec3(.027,.032,.025)*spot(p,vec2(2270,49),vec2(84,11));
  body-=vec3(.035,.049,.057)*spot(p,vec2(1678,112),vec2(44,11));
  body+=vec3(.09,.104,.096)*spot(vec2(x,y+.205*(x-1690.)),vec2(1690,79),vec2(8.4,1.68));
  body+=vec3(.115,.136,.133)*rim*spot(p,vec2(64,179),vec2(106,55));
  body+=vec3(.052,.081,.059)*bright*spot(p,vec2(51,48),vec2(111,49));
  body-=vec3(.023,.038,.042)*bell(d-2.54,1.23)*ramp(143.,202.,y);
  body+=vec3(.096,.019,-.061)*bell(d-2.7,2.82)*spot(p,vec2(231,26),vec2(306,36));
  body+=vec3(.148,.098,.079)*bright*spot(p,vec2(18,137),vec2(15,57));
  body-=vec3(.035,.084,.132)*spot(p,vec2(31,49),vec2(41,41));
  body+=vec3(.101,.099,.068)*rim*spot(p,vec2(89,34),vec2(227,34));
  body-=vec3(.014,.072,.074)*bell(d-5.47,1.16)*spot(p,vec2(335,32),vec2(236,15));
  body+=vec3(.039,.037,.04)*bell(d-1.39,1.29)*spot(p,vec2(1602,27),vec2(202,11));
  body-=vec3(.019,.042,.054)*bright*spot(p,vec2(2051,28),vec2(227,18));
  body+=vec3(.066,.062,.073)*rim*spot(p,vec2(2043,34),vec2(217,21));
  body+=vec3(.054,.081,.102)*bell(d-1.89,1.1)*spot(p,vec2(1014,25),vec2(425,12));
  body+=vec3(.115,.092,.084)*spot(p,vec2(917,25.4),vec2(27,2.13));
  body-=vec3(.076,.071,.105)*bell(d-4.58,2.07)*spot(p,vec2(2312,48),vec2(101,56));
  body+=vec3(.105,.128,.148)*bright*spot(p,vec2(2339,46),vec2(42,35));
  body+=vec3(.157,.171,.183)*bright*spot(p,vec2(2347,104),vec2(6,39));
  body-=vec3(.061,.062,.061)*bell(d-4.,1.97)*spot(p,vec2(2339,121),vec2(25,68));
  body+=vec3(.139,.127,.11)*rim*spot(p,vec2(2336,107),vec2(29,74));
  body+=vec3(.062,.048,.033)*rim*spot(p,vec2(2267,205),vec2(163,11));
  body-=vec3(.01,.011,.017)*spot(p,vec2(2067,202),vec2(98,19));
  // Cool light through the transparent sides of the rim.
  body+=vec3(.038,.069,.10)*spot(p,vec2(42,56),vec2(42,45));
  body+=vec3(.068,.052,.039)*spot(p,vec2(2226,62),vec2(28,11));
  body+=vec3(.049,.032,.005)*spot(p,vec2(2152,53),vec2(49,10));
  body+=vec3(.031,.027,.019)*spot(p,vec2(2103,66),vec2(54,10));
  body+=vec3(.032,.014,.0)*spot(p,vec2(2199,130),vec2(65,17));
  body-=vec3(.031,.053,.067)*spot(p,vec2(1910,156),vec2(41,16));
  body-=vec3(.023,.041,.033)*spot(p,vec2(2210,84),vec2(26,8));
  body-=vec3(.015,.019,.015)*spot(p,vec2(1649,96),vec2(61,11));
  body-=vec3(.119,.063,.035)*spot(p,vec2(2307,50),vec2(38,8));
  body-=vec3(.051,.054,.037)*spot(p,vec2(2180,78),vec2(44,14));
  body+=vec3(.048,.031,.014)*spot(p,vec2(2195,119),vec2(77,21));
  body-=vec3(.043,.023,.016)*spot(p,vec2(2210,41),vec2(68,3));
  body+=vec3(.041,.074,.079)*spot(p,vec2(2071,37),vec2(72,6));
  body+=vec3(.116,.104,.109)*spot(p,vec2(1851,26),vec2(1.63,3));
  body+=vec3(.104,.137,.121)*spot(p,vec2(660,24),vec2(6.1,1.85));
  body-=vec3(.074,.084,.105)*spot(p,vec2(669,28),vec2(18,3));
  body+=vec3(.114,.121,.123)*spot(p,vec2(703,74),vec2(2.44,.96));
  body+=vec3(.101,.074,.097)*spot(p,vec2(687,38),vec2(1.84,1.38));
  body-=vec3(.049,.022,-.079)*bell(d-4.,2.8)*spot(p,vec2(2182,30),vec2(151,22));
  body+=vec3(.057,.07,.06)*bell(d-1.89,1.29)*spot(p,vec2(1572,26),vec2(233,12));
  body+=vec3(.071,.087,.092)*bell(d-3.7,2.37)*spot(p,vec2(253,209),vec2(192,28));
  body+=vec3(.037,.063,.079)*bell(d-1.8,1.38)*spot(p,vec2(1180,216),vec2(180,41));
  body-=vec3(.026,.029,.019)*spot(p,vec2(1322,195),vec2(387,11));
  body+=vec3(.02,.039,.023)*spot(p,vec2(278,138),vec2(160,24));
  body-=vec3(.01,.023,.021)*spot(p,vec2(696,101),vec2(117,19));
  return body;
}
// Large surfaces share the same refraction model, with a softer library pane.
vec3 pane(vec2 p,vec3 src,vec2 n,float d,bool library){
  float x=p.x,y=p.y;
  vec3 color=src;
  float light=bell(y-146.,57.);
  float side=exp(-max(0.,d)/22.)*abs(n.x);
  float edge=bell(d-1.42,1.82);
  float under=bell(d-5.2,1.);
  if(library){
    color=mix(src,vec3(.68,.94,1.),light*.409+.018);
    color+=vec3(.053,.023,.006)*side;
    color+=vec3(.285,.112,.026)*bell(y-158.,44.)*(.65+.5*bell(x-221.,190.));
    color+=vec3(.1,.064,.028)*spot(p,vec2(487,292),vec2(73,128));
    color+=vec3(.042,.036,.03)*spot(p,vec2(427,191),vec2(141,61));
    color+=vec3(.038,.002,.0)*spot(p,vec2(421,352),vec2(82,68));
    color-=vec3(.028,.035,.01)*ramp(1190.,1375.,y);
    color+=vec3(.076,.045,.035)*spot(p,vec2(288,157),vec2(174,78));
    color+=vec3(.028,.022,.07)*ramp(1060.,1480.,y);
    color=mix(color,vec3(.78,.98,1.),.12*spot(p,vec2(503,1153),vec2(96,562)));
    float innerEdge=mix(.62,.225,ramp(1484.,1518.,y));
    color=mix(color,vec3(.87,1.,1.),edge*innerEdge+under*(.04+light*.43));
    color+=vec3(.157,.156,.144)*bell(d-10.,1.34)*ramp(1464.,1514.,y);
    color+=vec3(.077,.079,.068)*bell(d-4.,1.2)*ramp(1466.,1504.,y);
    color+=vec3(.017,.045,.069)*ramp(1420.,1518.,y);
    color+=vec3(.019,.025,.011)*spot(p,vec2(368,1511),vec2(360,30));
    color-=vec3(.064,.043,.029)*spot(p,vec2(471,171),vec2(114,16));
    color-=vec3(.061,.031,.008)*spot(p,vec2(449,313),vec2(39,27));
    color-=vec3(.019,.006,.001)*spot(p,vec2(357,286),vec2(78,74));
    color+=vec3(.041,.021,.008)*spot(p,vec2(329,349),vec2(76,28));
    color-=vec3(.025,.01,.001)*spot(p,vec2(251,872),vec2(173,274));
    color+=vec3(.008,.005,.013)*spot(p,vec2(454,833),vec2(64,196));
    color+=vec3(.021,.013,.009)*spot(p,vec2(468,1201),vec2(97,99));
    color+=vec3(.009,.006,.026)*spot(p,vec2(309,1245),vec2(214,44));
    color+=vec3(.014,.013,-.036)*spot(p,vec2(469,1401),vec2(93,151));
    color-=vec3(.018,.008,.004)*spot(p,vec2(259,1341),vec2(101,90));
    color+=vec3(.011,.01,-.008)*spot(p,vec2(477,518),vec2(38,85));
    color-=vec3(.043,.047,.016)*spot(p,vec2(338,1496),vec2(71,21));
    color+=vec3(.022,.027,.023)*spot(p,vec2(151,481),vec2(110,21));
  }else{
    // Thin clear center, and the blue-white sunlight caught along the top edge.
    color+=vec3(.006,-.004,-.009);
    color+=vec3(.121,.075,.03)*side;
    color+=vec3(.009,.018,.01)*ramp(1183.,1475.,y);
    color+=vec3(.044,.073,.082)*spot(p,vec2(1882,1196),vec2(342,139));
    color-=vec3(.007,.012,.026)*spot(p,vec2(877,1259),vec2(561,172));
    color-=vec3(.034,.017,.009)*spot(p,vec2(729,1472),vec2(348,119));
    color+=vec3(-.001,.048,.095)*ramp(1460.,1521.,y);
    color-=vec3(.036,.027,.01)*spot(p,vec2(570,1153),vec2(40,185));
    color-=vec3(.014,.019,.015)*spot(p,vec2(1680,1051),vec2(425,79));
    color+=vec3(.004,.028,.071)*spot(p,vec2(2317,1226),vec2(79,331));
    color=mix(color,vec3(.071,.382,.379),.14*bell(y-1504.,15.)*ramp(1460.,2170.,x));
    color=mix(color,vec3(.706,.881,1.),light*(.50-.072*ramp(1710.,2240.,x)));
    vec2 sun=p-vec2(1052,157);
    float region=spot(p,vec2(858,155),vec2(475,244));
    color+=vec3(.196,.149,.103)*region;
    color+=vec3(.067,.046,.028)*spot(p,vec2(1330,221),vec2(494,201));
    color+=vec3(.059,.056,.039)*spot(p,vec2(709,164),vec2(215,78));
    color+=vec3(.207,.12,.047)*spot(sun,vec2(0.),vec2(92.,55.));
    color+=vec3(.142,.109,.051)*spot(sun,vec2(0.),vec2(38.,27.));
    color+=vec3(.104,.08,.061)*bell(sun.x+16.+sun.y*.013,8.)*bell(sun.y,123.);
    color+=vec3(.087,.063,.042)*bell(sun.x-21.-sun.y*.687,12.)*bell(sun.y,161.);
    color+=vec3(.079,.052,.024)*bell(sun.y+13.-.405*sun.x,12.)*bell(sun.x,264.);
    // The cloud behind the album sleeve is seen through the frosted end of the bevel.
    if(!checker){
      float frost=ramp(700.,591.,x)*ramp(434.,311.,y);
      vec3 sky=vec3(.045,.513,.842)+vec3(.441,.284,.135)*bell(y-155.,155.);
      sky-=vec3(.038,.013,.0)*bell(y-202.,44.);
      color=mix(color,sky+vec3(.064,.048,.021)*side,frost*.93);
      color+=vec3(.197,.106,.049)*spot(p,vec2(570,301),vec2(27,38));
      color-=vec3(.082,.054,.018)*spot(p,vec2(551,246),vec2(34,104));
      color+=vec3(.024,.014,.007)*spot(p,vec2(574,199),vec2(166,25));
      color-=vec3(.052,.024,.019)*spot(p,vec2(784,204),vec2(71,15));
    }
    color+=vec3(.056,.047,.046)*spot(p,vec2(1062,296),vec2(159,107));
    color-=vec3(.068,.03,.018)*spot(p,vec2(1314,173),vec2(318,72));
    color+=vec3(.07,.05,.015)*spot(p,vec2(2160,159),vec2(313,51));
    color=mix(color,vec3(.83,.984,1.),edge*mix(.582,.33,ramp(1220.,1512.,y)));
    color+=vec3(.061,.065,.039)*ramp(76.,177.,y)*bell(d-3.38,1.3)*abs(n.x);
    color+=vec3(.138,.119,.116)*under*light;
    color-=vec3(.096,.07,.067)*spot(p,vec2(1057,161),vec2(64,21));
    color-=vec3(.009,.017,.028)*spot(p,vec2(1056,180),vec2(89,47));
    color-=vec3(.103,.027,.033)*spot(p,vec2(568,693),vec2(18,348));
    color+=vec3(.111,.061,.028)*spot(p,vec2(555,737),vec2(4,348));
  }
  if(!library&&!checker&&y>860.){
    // Haze inside thick glass lowers contrast across the grass, while the
    // sharp texture keeps the dew and blade details visible.
    float ground=ramp(897.,1130.,y)*ramp(5.,24.,d);
    float right=ramp(1190.,1570.,x), low=ramp(1210.,1409.,y);
    vec3 soft=paper(p,3.95)-paper(p,0.);
    color+=soft*ground*mix(vec3(.032,.016,.079),vec3(.118,.105,.191),right);
    vec3 cool=mix(vec3(.265,.601,.277),vec3(.177,.45,.067),low);
    vec3 warm=mix(vec3(.296,.59,.66),vec3(.268,.466,.246),low);
    color=mix(color,mix(warm,cool,right),ground*mix(vec3(.116,.132,.116),vec3(.107,.176,.075),right));
    color+=vec3(.003,.007,.01)*spot(p,vec2(1270,1116),vec2(493,137));
    color-=vec3(.02,.031,.024)*spot(p,vec2(1969,1431),vec2(553,78));
    color+=vec3(.015,.023,.049)*spot(p,vec2(2150,1088),vec2(154,62));
    color-=vec3(.014,.01,.005)*spot(p,vec2(2071,914),vec2(378,129));
    color+=vec3(.029,.018,.011)*spot(p,vec2(1466,1327),vec2(411,56));
    color+=vec3(.007,.019,.006)*spot(p,vec2(1784,1244),vec2(199,81));
    color+=vec3(.018,.011,.004)*spot(p,vec2(852,1310),vec2(361,139));
    color=mix(color,paper(p,0.),.27*ramp(1420.,1517.,y)*ramp(16.,4.,d));
    color+=vec3(.086,.105,.079)*bell(d-1.5,1.53)*ramp(1491.,1519.,y);
  }
  color+=vec3(.031,.04,.041)*ramp(1450.,1516.,y)*bell(d-5.,11.);
  return color;
}
vec3 pill(vec2 p,vec3 src,vec2 n,float d){
  float v=(p.y-rect.y)/rect.w;
  float shine=pow(abs(2.*v-1.),1.6);
  float rim=bell(d-1.75,2.05);
  float edge=exp(-max(0.,d)/9.);
  float weight=kind==4?.78:kind==5?.51:.98;
  vec3 base=src;
  if(kind==7)base=mix(base,vec3(.124,.604,.943),.37);
  else if(kind==6)base-=vec3(.008,.013,.006);
  else base+=vec3(.015,.019,.003);
  base+=vec3(.276,.189,.107)*shine*weight;
  base+=vec3(.037,.054,.062)*edge*weight;
  base+=vec3(.097,.077,.053)*rim*weight;
  if(kind==7)base-=vec3(.017,.028,.054)*shine;
  if(kind==7)base+=vec3(.071,.066,.013)*bell(v-.406,.35);
  if(kind==6)base+=vec3(.091,.062,.007)*bell(v-.242,.32)-vec3(.066,.052,.072)*sq(v);
  if(kind==4){
    if(rect.x>1700.)base-=vec3(.157,.12,.087)*sq(v);
    else base+=vec3(.034,.029,.0)*bell(v-.304,.24)-vec3(.013,.047,.032)*sq(v);
  }
  return base;
}
// A biconvex button with a reflected sky cap, deep seam and lower caustic.
vec3 buttonGlass(vec2 p,vec3 src,vec2 n,float d,bool green){
  vec2 q=(p-rect.xy)/rect.zw*2.-1.;
  float R=length(q);
  float border=bell(d-2.13,2.36);
  float softness=sq(q.y);
  vec2 shine=(q+vec2(0,.434))/(green?vec2(.73,.438):vec2(.703,.423));
  float cap=length(shine);
  float top=ramp(.065,-.81,q.y);
  float bottom=ramp(.0,.959,q.y);
  vec3 c;
  if(green){
    c=mix(vec3(.306,.778,.156),vec3(.494,.849,.309),top*.74);
    c+=vec3(.058,.026,.123)*bottom;
    c+=vec3(.007,.018,.011)*bell(R-.698,.174)+vec3(.076,.053,.018)*bell(R,.564);
    c+=.093*(src-vec3(.134,.58,.836));
    c=mix(c,vec3(.082,.452,.316)+.28*src,ramp(.844,.96,R));
    c+=vec3(.172,.12,.209)*spot(q,vec2(0.,.84),vec2(.39,.328));
    c+=vec3(.278,.236,.29)*bell(R-.892+.015*q.y,.021);
    c+=vec3(.117,.105,.183)*top*top;
    c+=vec3(.34,.27,.29)*spot(q,vec2(0,-.917),vec2(.171,.119));
    c-=vec3(.087,.086,.051)*bell(R-.902,.018)*top;
    c+=vec3(.367,.331,.41)*spot(q,vec2(0,.871),vec2(.111,.036));
    c-=vec3(.072,.053,.04)*bottom*bell(R-.97,.052);
  }else{
    c=mix(src,vec3(.126,.468,.698),.32);
    c+=vec3(.225,.158,.094)*softness;
    c+=vec3(.181,.104,.049)*bottom;
    c-=vec3(.146,.146,.147)*bell(R-.886,.022)*top;
    c+=vec3(.076,.077,.043)*bell(R-.883,.014);
    c+=vec3(.026,.015,.011)*bell(R-.31,.29);
    c-=vec3(.124,.12,.137)*bell(R-.892,.021)*top;
  }
  c=mix(c,vec3(.976,1.,1.),ramp(1.027,.949,cap)*(.112+.29*top));
  c=mix(c,vec3(.903,1.,1.),border*(.169+.36*top));
  if(green){
    c+=vec3(.2,.2,.245)*spot(q,vec2(0,-.912),vec2(.19,.056));
    c+=vec3(.054,.048,.013)*bell(R-.278,.362)*ramp(-.4,.31,q.y);
    c-=vec3(.068,.018,.07)*bell(q.y+.448,.358)*bell(R,.797);
    c+=vec3(.025,.012,.129)*bell(R-.84,.118)*(.896+.414*bottom-.72*top);
    c+=vec3(.098,.076,.071)*bell(R-.852,.072)*top;
    c+=vec3(.178,.114,.115)*bell(R-.935,.024)*top;
    c+=vec3(.081,.031,.041)*bell(R-.969,.046)*top;
    c+=vec3(.015,.004,.014)*bell(R-.929,.056);
    c+=vec3(.065,.06,.104)*bell(R-.99,.02);
    c+=vec3(.065,.023,.013)*bell(R-.924,.026)*(1.-abs(q.y));
    c-=vec3(.084,.084,.082)*bell(R-.911,.021)*bottom;
    c+=vec3(.032,.023,.069)*bell(R-.993,.016)*bottom;
    c-=vec3(.176,.093,.168)*bell(R-.899,.024)*top;
    c-=vec3(.061,.078,.044)*bell(R-.962,.034)*(1.-abs(q.y));
    c-=vec3(.031,.049,.032)*bell(R-.747,.237)*top;
    c-=vec3(.016,.009,.033)*bell(R-.573,.26)*bottom;
    c+=vec3(.116,.004,-.038)*bell(R-.951,.052)*top;
    c+=vec3(.069,.051,.016)*bell(R-.921,.024)*(1.-abs(q.y));
    c+=vec3(.038,.031,.028)*bell(R-.99,.02)*bottom;
    c-=vec3(.008,.048,.048)*bell(R-.902,.029)*top;
    c-=vec3(.009,.048,.037)*bell(R-.873,.019)*bottom;
    c-=vec3(.027,.009,.015)*bell(R-.802,.07)*(1.-abs(q.y));
    c+=vec3(.096,.073,.138)*spot(q,vec2(0,.888),vec2(.153,.046));
  }else{
    c+=vec3(.034,.027,.013)*bell(q.y-.284,.297);
    c-=vec3(.054,.037,.029)*bell(R,.871);
    c-=vec3(.135,.091,.055)*bottom*ramp(.89,.946,R);
    c+=vec3(.105,.051,.038)*bell(R-.897,.073)*(1.-abs(q.y));
    c+=vec3(.085,.087,.095)*bell(R-.979,.056)*top;
    c+=vec3(.031,.052,.063)*bell(R-.987,.021);
  }
  c+=(fract(52.982*fract(dot(floor(p),vec2(.06711,.00583))))-.5)*.021;
  return c;
}

void main(){
  vec2 p=gl_FragCoord.xy/res;
  p=vec2(p.x,1.-p.y)*design;
  vec3 back=paper(p,0.);
  if(kind==0){gl_FragColor=vec4(back,1.);return;}
  vec2 n;
  vec2 local=p-rect.xy-.5*rect.zw;
  float aa=.72*design.x/res.x;
  vec2 halfSize=.5*rect.zw;
  if(kind==1){
    float crown=2.52*ramp(333.,830.,p.x)*ramp(2180.,1630.,p.x)+.48*bell(local.x,549.)+.28*bell(local.x,1234.)-.54*bell(p.x-489.,124.);
    float base=2.28*bell(local.x,661.)-.21+.71*bell(local.x,194.)+.62*bell(p.x-602.,244.)+.66*bell(p.x-1930.,224.);
    halfSize.y+=mix(crown-.57,base,ramp(1599.,1680.,p.y));
    halfSize.y+=ramp(1600.,1545.,p.y)*(3.2*bell(p.x-663.,13.)+3.6*bell(p.x-1883.,15.));
  }
  float d=lens(local,halfSize,radius,n);
  float mask=ramp(-aa,aa,d);
  if(kind==1){
    vec2 q=p-vec2(0,1520);
    vec3 src=refractGlass(p,n,d,29.,19.,3.87);
    vec3 layer=transport(q,src,n,d);
    float shadow=exp(min(d,0.)/17.)*(.221+.57*ramp(105.,196.,q.y));
    vec3 color=mix(back,mix(back*vec3(.1,.18,.15),vec3(.0,.05,.09),.33),shadow);
    // The window lip and the player cast overlapping contact shadows.
    float leftShade=ramp(1700.,620.,q.x);
    vec3 lowerShadow=color*mix(vec3(.83,.96,.95),vec3(.53,.797,.62),leftShade);
    lowerShadow+=vec3(.011,.011,.041)*spot(q,vec2(1204,222),vec2(309,12));
    lowerShadow+=vec3(.0,.015,.002)*ramp(1340.,1710.,q.x);
    lowerShadow=mix(lowerShadow,vec3(.012,.105,.029),.55*bell(q.x-286.,290.));
    lowerShadow=mix(lowerShadow,vec3(.125,.266,.204),.585*ramp(226.,229.,q.y));
    color=mix(color,lowerShadow,ramp(186.,216.,q.y));
    float gap=ramp(1520.,1524.,p.y)*ramp(1546.,1524.,p.y);
    color*=1.-vec3(.301,.148,.061)*gap;
    color+=vec3(.003,.027,.044)*ramp(1350.,1876.,q.x)*bell(q.y-21.,13.);
    color+=vec3(.101,.18,.221)*spot(q,vec2(2226,25),vec2(55,10));
    color+=vec3(.15,.254,.259)*spot(q,vec2(551,28),vec2(62,6));
    color=mix(color,layer,mask);
    // Diffuse spill into the wallpaper on the far side of the crown.
    float spill=spot(q,vec2(1432,25),vec2(53,15))*ramp(30.,21.,q.y);
    color=mix(color,vec3(.31,.651,.96),.573*spill);
    color+=flare(q)*(.53+.47*mask);
    color+=vec3(.23,.051,.021)*spot(q,vec2(1434,26),vec2(57,4.5));
    color+=vec3(.031,.067,.126)*spot(q,vec2(919,23),vec2(51,5));
    color+=vec3(.081,.036,.028)*spot(q,vec2(1436,29),vec2(93,4.4));
    color+=vec3(.128,.119,.104)*spot(q,vec2(1446,19),vec2(44,8));
    color+=vec3(.123,.135,.17)*spot(q,vec2(1881,28),vec2(16,7));
    color+=vec3(.0,.006,.016)*ramp(211.,219.,q.y);
    color+=vec3(.005,.054,.092)*spot(q,vec2(1191,217),vec2(196,3.1));
    float grain=fract(52.982*fract(dot(floor(p),vec2(.06711,.00583))))-.5;
    color+=grain*.009*mask;
    color+=vec3(.073,.114,.151)*spot(q,vec2(1041,26),vec2(19,2.));
    color+=vec3(.166,.231,.315)*spot(q,vec2(2343,49),vec2(6,11));
    color+=vec3(.058,.116,.155)*spot(q,vec2(2349,59),vec2(6,24));
    color+=vec3(.008,.034,.045)*spot(q,vec2(1180,219),vec2(473,22));
    gl_FragColor=vec4(color,ramp(-24.6,-20.,d));return;
  }
  bool big=kind<=3;
  bool button=kind>=8;
  float depth=big?22.:button?18.:14.;
  float power=big?10.:button?12.:10.;
  float blur=big?(kind==2?mix(5.38,3.44,ramp(1216.,1399.,p.y)):.0):2.7;
  vec3 source=refractGlass(p,n,d,depth,power,blur);
  if(kind==2&&!checker){
    vec2 kern=vec2(1.,.72)*exp2(blur)*.52;
    vec3 smoothSample=.25*(paper(p+kern,blur)+paper(p-kern,blur)+paper(p+vec2(-kern.x,kern.y),blur)+paper(p+vec2(kern.x,-kern.y),blur));
    source=mix(source,smoothSample,.58*ramp(0.,19.,d));
    source=mix(source,paper(p,3.98),.66*ramp(1431.,1507.,p.y)*ramp(18.,3.,d));
  }
  if(checker) source=mix(source,vec3(.045,.258,.407),big?.32:.35);
  vec3 face;
  if(big)face=pane(p,source,n,d,kind==2);
  else if(button)face=buttonGlass(p,source,n,d,kind==9);
  else face=pill(p,source,n,d);
  float strength=big?.346:kind==9?.354:button?.159:.186;
  float shadow=strength*bell(min(0.,d-(button?10.:big?2.:6.)*n.y),big?15.:button?17.:14.)*sat(.6+.47*n.y);
  vec3 outside=vec3(.0,.15,.29)*.79;
  if(big&&n.y>.0){outside*=.18;shadow=sat(shadow*1.62);}
  if(button)shadow*=.56+.51*abs(n.y);
  if(kind==9){
    outside=mix(outside,vec3(.77,1.,.94),ramp(-.27,-.97,n.y));
    shadow+=.22*ramp(-.24,-.98,n.y)*bell(d,10.);
  }
  float alpha=mix(shadow,1.,mask);
  gl_FragColor=vec4(mix(outside,face,mask/max(alpha,.001)),alpha);
}
