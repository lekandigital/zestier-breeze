// Reflected clouds in the clear and frosted glass. A soft, perturbed
// envelope splits the sunlight into banks of cirrus and smaller tufts.
vec3 skyInNav(vec2 p,vec3 c) {
 float mist=vapor(p*.88);
 vec2 q=p+vec2(4.*fog(p/13.5),2.6*mist);
 float plume=reflection(q,vec2(222.,389.),vec2(26.,5.7),.53)*.224
          +reflection(q,vec2(248.,401.),vec2(26.,3.5),.429)*.144
          +reflection(q,vec2(298.,424.),vec2(26.,3.56),.52)*.119
          +reflection(q,vec2(95.,393.),vec2(61.,4.7),.441)*.066;
 float flock=glow(q,vec2(94.,449.),vec2(17.,12.))*.23
         +glow(q,vec2(107.,465.),vec2(13.,18.))*.082
         +glow(q,vec2(130.,477.),vec2(24.,12.))*.14
         +glow(q,vec2(172.,498.),vec2(13.,9.))*.114
         +glow(q,vec2(199.,479.),vec2(12.,14.))*.126
         +glow(q,vec2(65.,628.),vec2(14.,29.))*.21
         +glow(q,vec2(43.,346.),vec2(17.,12.))*.098
         +glow(q,vec2(334.,550.),vec2(14.,14.))*.288
         +glow(q,vec2(302.,569.),vec2(9.,8.))*.202;
 vec3 glowColor=vec3(.998,.966,.994);
 c=mix(c,glowColor,(plume+flock)*(.85+.46*mist));
 c-=vec3(.095,.031,.011)*glow(p,vec2(267.,522.),vec2(21.,10.));
 c+=vec3(.015,.009,.006)*mist*glow(p,vec2(197.,435.),vec2(148.,206.));
 c-=vec3(.026,.013,.004)*glow(p,vec2(83.,578.),vec2(45.,30.));
 // Separate the near puff from its soft rear layer. The lower
 // surface of the nearby cloud is in shade.
 c-=vec3(.082,.047,.019)*glow(q,vec2(187.,467.),vec2(23.,10.));
 c=shine(c,.48*glow(q,vec2(247.,471.),vec2(6.1,8.4)));
 c=shine(c,.23*reflection(q,vec2(225.,472.),vec2(8.3,4.8),-.4));
 c=shine(c,.148*reflection(q,vec2(194.,491.),vec2(19.,11.),.54));
 c=shine(c,.18*glow(q,vec2(266.,522.),vec2(6.,5.)));
 c-=vec3(.08,.035,.014)*reflection(q,vec2(289.,533.),vec2(7.,21.),1.1);
 c-=vec3(.088,.041,.011)*reflection(q,vec2(238.,505.),vec2(14.,4.9),.49);
 c-=vec3(.023,.014,.004)*reflection(p,vec2(257.,400.),vec2(33.,11.7),.5);
 c=shine(c,.142*reflection(q,vec2(197.,379.),vec2(16.,4.),.51));
 c=shine(c,.099*reflection(q,vec2(217.,393.),vec2(14.,3.),.51));
 c=lights(c,p,T_cLight);
 c=shine(c,.111*glow(q,vec2(314.,307.),vec2(7.,10.))+.043*reflection(q,vec2(324.,341.),vec2(19.,5.),-.71));
 return c;
}
vec3 feedSky(vec2 p,vec3 c) {
 float mist=vapor(p*.86);
 vec2 q=p+vec2(6.*fog(p/16.),4.7*mist);
 float w=reflection(q,vec2(981.,315.),vec2(22.,7.),-1.18)*.20
        +reflection(q,vec2(1005.,424.),vec2(22.,12.),-.39)*.51
        +reflection(q,vec2(1051.,486.),vec2(34.,13.),-.74)*.39
        +reflection(q,vec2(1074.,369.),vec2(19.,12.),-.91)*.31
        +reflection(q,vec2(881.,665.),vec2(40.,11.),-.26)*.29
        +reflection(q,vec2(931.,637.),vec2(28.,14.),.08)*.32
        +reflection(q,vec2(980.,608.),vec2(27.,13.),-.08)*.31
        +reflection(q,vec2(1054.,663.),vec2(36.,15.),-.45)*.37
        +reflection(q,vec2(1038.,739.),vec2(32.,13.),-.52)*.22
        +reflection(q,vec2(461.,750.),vec2(35.,13.),.54)*.38
        +reflection(q,vec2(504.,700.),vec2(31.,10.),.55)*.12;
 c=mix(c,vec3(.99,.982,.992),w*clamp(.69+.39*mist,.3,1.24));
 // Cloud bands seen through the frost soften differently on each side.
 float vaporLight=.34*reflection(q,vec2(982.,607.),vec2(24.,7.7),-.067)
                 +.31*reflection(q,vec2(933.,638.),vec2(26.,9.3),.28)
                 +.17*reflection(q,vec2(1052.,678.),vec2(31.,7.),-.37)
                 +.20*reflection(q,vec2(896.,669.),vec2(28.,7.),-.21)
                 +.21*reflection(q,vec2(1014.,504.),vec2(20.,8.),-.60)
                 +.13*reflection(q,vec2(1042.,418.),vec2(16.,8.7),-.22)
                 +.28*reflection(q,vec2(994.,430.),vec2(14.,5.),-.99);
 c=mix(c,vec3(.97,.975,.987),vaporLight*(.87+.2*mist));
 c-=vec3(.024,.012,.004)*reflection(q,vec2(967.,618.),vec2(18.,6.),.314);
 c-=vec3(.021,.012,.005)*reflection(q,vec2(977.,425.),vec2(12.,11.),-.4);
 c-=vec3(.018,.011,.006)*reflection(q,vec2(1011.,469.),vec2(27.,20.),-.36);
 c-=vec3(.017,.009,.004)*reflection(q,vec2(936.,556.),vec2(68.,31.),.16);
 c=shine(c,glow(p,vec2(1033.5,313.),vec2(3.1,2.8))*.60+glow(p,vec2(1020.,318.),vec2(1.25))*.46);
 return c;
}
vec3 wingSky(vec2 p,vec3 c){
 float mist=vapor(p*.89);
 vec2 q=p+vec2(7.*fog(p/14.),3.7*mist);
 float w=reflection(q,vec2(1358.,388.),vec2(26.,11.),-.73)*.16
        +reflection(q,vec2(1360.,460.),vec2(37.,21.),.46)*.09
        +reflection(q,vec2(1209.,526.),vec2(17.,21.),.12)*.08
        +reflection(q,vec2(1417.,532.),vec2(30.,15.),-.65)*.31
        +reflection(q,vec2(1438.,567.),vec2(30.,12.),-.78)*.22
        +reflection(q,vec2(1413.,626.),vec2(33.,14.),-.56)*.16
        +reflection(q,vec2(1321.,710.),vec2(28.,14.),-.61)*.17;
 c=shine(c,w*(.59+.34*mist));
 float slope=754.-(p.x-1351.)*.31-.00065*sq(p.x-1351.);
 c+=vec3(.024,.016,.014)*gauss(p.y-slope,3.8)*gauss(p.x-1342.,64.);
 c+=vec3(.012,.011,.012)*vapor(p)*glow(p,vec2(1382.,772.),vec2(48.,30.));
 c=shine(c,.30*reflection(q,vec2(1391.,512.),vec2(9.,10.),.54)+.18*reflection(q,vec2(1416.,549.),vec2(22.,6.3),-.48));
 c=lights(c,p,T_cLight2);
 return c;
}
// Defocused foreground. The blade width and curvature vary along the stalk.
float frond(vec2 p,vec2 foot,vec2 tip,float bow,float breadth){
 float s=(p.y-foot.y)/(tip.y-foot.y);
 float u=clamp(s,0.,1.);
 float x=mix(foot.x,tip.x,u)+bow*u*(1.-u);
 float r=max(2.06,breadth*(1.-u*.59));
 return gauss((p.x-x),r)*ramp(-.12,.1,s)*ramp(1.1,.84,s);
}
float fronds(vec2 p,float s,int row){
 int end=last(row);
 for(int i=row+1;i<end;i+=2){
   vec4 a=param(i),b=param(i+1);
   s+=b.z*frond(p,a.xy,a.zw,b.x,b.y);
 }
 return s;
}
vec3 feedMeadow(vec2 p,vec3 c){
 float t=ramp(814.,985.,p.y);
 float depth=0.;
 float gleam=0.;
 // Individual defocused stems near the foot of the frost.
 if(p.x<757.){
   gleam=fronds(p,gleam,T_Stems);
   depth+=frond(p,vec2(448.,1001.),vec2(470.,907.),27.,10.)+.58*frond(p,vec2(536.,998.),vec2(575.,952.),-17.,7.);
 }else{
   gleam=fronds(p,gleam,T_Stems2);
 }
 vec2 local=vec2(752.,943.)+(p-vec2(768.,966.))*.48;
 vec3 field=scene(local)-soft(local);
 c+=.38*t*field;
 float reeds=fog(vec2((p.x-.387*p.y)/4.1,p.y/16.))+
             fog(vec2((p.x+.31*p.y)/3.53,p.y/12.));
 c+=vec3(.021,.014,.008)*t*reeds;
 // A second depth plane of tall grass, defocused through the frost.
 float scattering=0.;
 for(int k=0;k<4;++k){
    float x=p.x+33.*float(k);
    float cell=floor(x/127.);
    vec2 seed=vec2(cell,14.+float(k));
    float bend=noise2(seed)*94.;
    float root=127.*cell+57.5+noise2(seed+1.)*39.;
    vec2 foot=vec2(root,984.+noise2(seed+2.)*76.);
    vec2 tip=vec2(root+bend,863.+noise2(seed+3.)*97.);
    scattering+=frond(vec2(x,p.y),foot,tip,noise2(seed+5.)*60.,4.4);
 }
 c+=vec3(.026,.016,-.007)*min(1.,scattering)*ramp(858.,941.,p.y);
 c-=t*vec3(.009,.005,.002);
 c+=vec3(.041,.019,-.013)*min(1.46,gleam)*(.43+.57*t)-vec3(.052,.026,.006)*depth;
 c-=vec3(.03,.021,.014)*glow(p,vec2(461.,983.),vec2(55.,39.));
 c=shine(c,.39*reflection(p,vec2(549.,982.),vec2(5.8,2.83),-.5)+.24*glow(p,vec2(578.,937.),vec2(2.8,4.7)));
 c=shine(c,.43*glow(p,vec2(568.,972.),vec2(2.8,2.3))+.27*glow(p,vec2(846.,949.),vec2(3.8,2.9)));
 return c;
}
vec3 wingMeadow(vec2 p,vec3 c) {
 float blades=frond(p,vec2(1334.,985.),vec2(1264.,870.),-23.,5.)
      +frond(p,vec2(1351.,945.),vec2(1306.,870.),30.,3.)
      +frond(p,vec2(1267.,905.),vec2(1336.,841.),-7.,2.8)
      +frond(p,vec2(1151.,961.),vec2(1211.,875.),3.,4.)
      +frond(p,vec2(1452.,946.),vec2(1340.,832.),2.,5.);
 blades+=frond(p,vec2(1301.,888.),vec2(1347.,843.),1.,3.4)
         +frond(p,vec2(1267.,913.),vec2(1244.,863.),-6.,3.7)
         +frond(p,vec2(1360.,966.),vec2(1341.,868.),18.,3.9)
         +frond(p,vec2(1372.,927.),vec2(1294.,847.),7.,3.3)
         +frond(p,vec2(1190.,956.),vec2(1244.,867.),-3.,2.7);
 c+=vec3(.036,.024,-.013)*min(1.12,blades);
 c=lights(c,p,T_cLight3);
 c+=.009*vapor(p*1.23);
 c+=.008*fog(vec2((p.x-.56*p.y)/3.,p.y/15.));
 c+=.28*(scene(p*.56+vec2(519.,393.))-soft(p*.56+vec2(519.,393.)));
 return c;
}
