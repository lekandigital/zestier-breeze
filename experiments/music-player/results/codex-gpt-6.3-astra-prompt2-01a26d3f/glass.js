// Positions and bevel widths use the design's 3840 by 2160 coordinate system.
function createGlass(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: false, antialias: false });
  renderer.debug.onShaderError = (gl, program, vs, fs) => {
    throw new Error(gl.getShaderInfoLog(fs) || gl.getShaderInfoLog(vs) || gl.getProgramInfoLog(program));
  };
  const scene = new THREE.Scene(),
    camera = new THREE.Camera();
  const uniforms = {
    viewport: { value: new THREE.Vector2() },
    wallSize: { value: new THREE.Vector2() },
    gridShift: { value: new THREE.Vector2() },
    paper: { value: null },
    frost: { value: null },
    rearFrost: { value: null },
    showLyrics: { value: true },
    clearGlass: { value: false },
  };
  const material = new THREE.ShaderMaterial({
    uniforms,
    depthTest: false,
    depthWrite: false,
    vertexShader: `void main(){gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader: `
    uniform vec2 viewport,wallSize,gridShift;
    uniform sampler2D paper,frost,rearFrost;
    bool rear=false;
    uniform bool showLyrics,clearGlass;
    vec2 p;
    float pixel;
    vec2 uv(vec2 pos){return (pos-vec2(1920.,1080.))/wallSize+.5;}
    vec3 wallpaper(vec2 pos){
      vec2 size=vec2(textureSize(paper,0));
      vec2 coord=uv(pos);
      if(clearGlass){
        // Wrap the moving grid by whole 32-texel periods at its edges.
        vec2 texel=coord*size-gridShift;
        texel+=step(texel,vec2(.5))*32.-step(size-.5,texel)*32.;
        coord=texel/size;
      }
      return textureLod(paper,coord,max(0.,log2(pixel*size.x/wallSize.x))).rgb*255.;
    }
    vec3 blurred(vec2 pos){
      if(rear&&!clearGlass){
        vec2 point=clamp(pos,vec2(2296.,453.),vec2(3266.,1746.));
        return textureLod(rearFrost,uv(point),0.).rgb*255.;
      }
      return textureLod(frost,uv(pos),0.).rgb*255.;
    }
    float hash(vec2 pos){
      vec3 h=fract(vec3(pos.xyx)*vec3(.1031,.103,.0973));
      h+=dot(h,h.yzx+33.33);
      return fract((h.x+h.y)*h.z);
    }
    float coverage(float d){return clamp(.5-d/pixel,0.,1.);}
    // Distance plus the outward normal, including continuously rounded corners.
    vec3 edge(vec2 delta,vec2 halfSize,float r,float power){
      vec2 q=abs(delta)-halfSize+r;
      vec2 sg=sign(delta);
      if(min(q.x,q.y)<=0.) return q.x>q.y ? vec3(q.x-r,sg.x,0.) : vec3(q.y-r,0.,sg.y);
      if(power==2.) return vec3(length(q)-r,normalize(q)*sg);
      vec2 a=pow(q/r,vec2(power-1.));
      float len=pow(dot(a,q/r),1./power);
      float derivative=length(a)*pow(len,1.-power);
      return vec3((len-1.)*r/derivative, normalize(a)*sg);
    }
    float shade(float d,float radius){
      float t=max(d,0.)/radius;
      return exp(-.98*t-.45*t*t);
    }
    // The curved lip samples further into the wallpaper as its normal tilts.
    vec3 refractGlass(vec3 edgeInfo,float bevel,vec3 base) {
      float t=clamp((-edgeInfo.x-4.)/bevel,0.,1.);
      float curve=(1.-t)*(1.-t);
      vec2 offset=edgeInfo.yz*(bevel*.82*curve);
      vec3 raw=wallpaper(p-offset);
      vec3 soft=blurred(p-offset);
      vec3 detail=raw-soft;
      // Clear diagnostic glass exposes the same displacement field without the
      // frosted finish scattering away the checkerboard's high frequencies.
      float lip=1.-smoothstep(.35,1.,t);
      if(clearGlass) return base + detail*(.24+.43*lip);
      return base+(soft-blurred(p))*.36+detail*.032*lip;
    }
    vec3 rim(vec3 color,vec3 hit,vec3 fill,vec3 line,vec3 glint){
      vec3 inside=mix(glint,fill,coverage(hit.x+7.8));
      return mix(color,mix(line,inside,coverage(hit.x+3.9)),coverage(hit.x));
    }
    // kind: 0 = shuffle/repeat, 1 = skip, 2 = play, 3 = microphone.
    vec3 transport(vec3 color,vec2 center,vec2 halfSize,float radius,int kind){
      vec2 q=p-center;
      if(any(greaterThan(abs(q),halfSize+160.)))return color;
      vec3 hit=edge(q,halfSize,radius,kind==1?2.36:2.);
      float d=hit.x;
      float t=q.y/halfSize.y;
      float s=q.x/halfSize.x;
      float drop=(.308+.14*hit.z)*shade(d,49.);
      if(kind==3){
        float overPanel=coverage(max(p.x-2397.,321.-p.y));
        drop=(.245+.05*hit.z)*mix(1.,.51,overPanel)*shade(d,43.);
      }
      float contact=(kind==3?.024:.14+.085*hit.z)*shade(d,10.);
      if(kind>0&&kind<3){
        vec3 below=kind==1?edge(p-center,vec2(479.7,62.4),46.8,2.):edge(p-center,vec2(312.,78.),53.2,2.36);
        if(below.x<0.) { drop=0.;contact=.10*shade(d,10.); }
        else { drop*=.79+.24*hit.z;contact*=.77; }
      }
      if(kind<3&&q.y>0.) color=mix(color,vec3(23.,16.,14.),.073*shade(d,74.)*hit.z);
      color*=1.-drop-contact;
      if(d>pixel)return color;
      // A vertical light ramp on each glass tier, with a gentle horizontal
      // color shift over the two wider tiers. Values are in display sRGB.
      vec3 mid,top,low;
      if(kind==0){
        if(s<0.){
          float u=(q.x+460.)/145.;
          mid=mix(vec3(32.,54.,68.),vec3(22.,48.,64.),u);
          top=mix(vec3(41.,65.,80.),vec3(25.,55.,75.),u);
          low=mix(vec3(47.,84.,108.),vec3(28.,70.,99.),u);
        }else{
          float u=(q.x-310.)/168.;
          mid=mix(vec3(16.,29.,37.),vec3(23.,32.,35.),u);
          top=mix(vec3(18.,33.,42.),vec3(26.,37.,40.),u);
          low=mix(vec3(24.,47.,58.),vec3(33.,51.,53.),u);
        }
      }else if(kind==1){
        if(s<0.){
          float u=(q.x+275.)/150.;
          mid=mix(vec3(15.,67.,96.),vec3(11.5,61.5,89.),u);
          top=mix(vec3(21.,79.5,111.),vec3(13.,71.,102.),u);
          low=mix(vec3(22.,105.,150.),vec3(18.,96.,138.),u);
        }else{
          float u=(q.x-145.)/150.;
          mid=mix(vec3(15.5,47.5,67.),vec3(22.5,47.5,64.),u);
          top=mix(vec3(14.5,54.,78.),vec3(20.5,53.,73.),u);
          low=mix(vec3(27.5,74.5,103.),vec3(41.,75.,98.),u);
        }
      }else if(kind==2){
        mid=vec3(9.5,49.6,73.);
        top=vec3(16.4,90.,131.7);
        low=vec3(22.5,98.,142.);
      }else{
        mid=vec3(33.,85.5,128.);
        top=vec3(65.,181.,258.);
        low=vec3(62.,155.,222.);
      }
      vec3 fill=mix(mid,t<0.?top:low,abs(t));
      if(kind==2)fill+=vec3(.7,-3.8,-5.)*s+vec3(.4,-2.,-5.)*s*abs(t)+vec3(.4,.8,1.4)*max(t,0.);
      if(kind==3)fill+=vec3(3.,5.5,8.)*s;
      else fill+=vec3(.3,.9,1.)-vec3(.3,1.2,1.9)*t;
      fill=refractGlass(hit,25.,fill);
      vec3 line=max(vec3(0.),2.*fill-255.);
      return rim(color,hit,fill,line,fill*(1.5-.5*t));
    }
    // Recessed wells share the outer panel's illumination, with a narrow
    // reflected edge, a soft inset shadow and slightly denser smoke.
    vec3 well(vec3 color,vec2 center,vec2 halfSize,float radius,float transmission){
      vec3 hit=edge(p-center,halfSize,radius,2.4);
      if(hit.x>pixel)return color;
      vec3 fill=refractGlass(hit,19.,(blurred(p)+.65)*transmission);
      float ao=shade(-hit.x-4.,15.);
      vec3 inside=fill*(1.-(.2-.09*hit.z)*ao);
      float f=(p.y-center.y)/halfSize.y;
      vec3 rimColor=fill*(1.79+.235*f);
      return mix(color,mix(rimColor,inside,coverage(hit.x+3.9)),coverage(hit.x));
    }
    vec3 panel(vec3 color,vec2 center,vec2 halfSize,float transmission,bool isLyrics){
      vec3 hit=edge(p-center,halfSize,91.5,2.45);
      color*=1.-(.34+.096*hit.z)*shade(hit.x,42.);
      if(hit.x>pixel)return color;
      vec3 fill=refractGlass(hit,36.,(blurred(p)+.65)*transmission);
      float f=(p.y-center.y)/halfSize.y;
      vec3 black=max(vec3(0.),fill*2.-255.);
      vec3 shell=rim(color,hit,fill,black,fill*(1.5-.5*f));
      if(!isLyrics) shell+=1.3*smoothstep(1560.,1830.,p.y)*coverage(hit.x+8.);
      if(isLyrics){
        return well(shell,vec2(2833.65,1102.85),vec2(409.5,625.95),p.x<2600.?31.:58.,.624);
      }
      vec3 result=well(shell,vec2(1560.45,1098.95),vec2(793.65,528.45),46.,.56);
      // The lyrics pane continues underneath the main panel.
      if(showLyrics){
        float overlap=smoothstep(2080.,2396.,p.x)*smoothstep(315.,573.,p.y)*(1.-smoothstep(1675.,1935.,p.y));
        result*=1.-.203*overlap;
      }
      return result;
    }
    void main(){
      pixel=max(3840./viewport.x,2160./viewport.y);
      p=(vec2(gl_FragCoord.x,viewport.y-gl_FragCoord.y)-viewport*.5)*pixel+vec2(1920.,1080.);
      vec3 color;
      // Subpixel resampling and a small grain match the photo's soft finish.
      if(clearGlass) color=wallpaper(p);
      else{
        vec2 q=p+.5-2.*abs(fract(p*(19./39.)+.484)-.5)-vec2(.07,0.);
        vec2 off=vec2(.81);
        color=(wallpaper(q+off)+wallpaper(q-off)+wallpaper(q+vec2(-off.x,off.y))+wallpaper(q+vec2(off.x,-off.y)))*.25;
      }
      if(showLyrics){
        rear=true;
        color=panel(color,vec2(2780.75,1100.85),vec2(493.35,655.2),.78,true);
        rear=false;
      }
      color=panel(color,vec2(1558.5,1104.9),vec2(838.5,783.9),.7,false);
      vec3 art=edge(p-vec2(911.25,512.25),vec2(331.5),91.5,2.45);
      float behind=coverage(720.-p.x)*coverage(321.-p.y);
      float artShadow=mix(.335*shade(art.x-5.*art.z,44.),(.135+.06*art.z)*shade(art.x-4.*art.z,13.),behind);
      color*=1.-artShadow;
      color=transport(color,vec2(2342.4,375.6),vec2(93.6),93.6,3);
      vec2 center=vec2(1558.5,1881.);
      color=transport(color,center,vec2(479.7,62.4),46.8,0);
      color=transport(color,center,vec2(312.,78.),53.2,1);
      color=transport(color,center,vec2(124.8),124.8,2);
      color+=(hash(gl_FragCoord.xy)-.5)*vec3(3.1,1.7,2.25);
      gl_FragColor=vec4(color/255.,1.);
    }`,
  });
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), material));

  // Blur a low-resolution copy once per wallpaper. The rear pane gathers
  // light only over its bounds, so the bright sky cannot leak into its top.
  const cache = new Map();
  function texture(source) {
    const t = new THREE.Texture(source);
    t.flipY = false;
    t.needsUpdate = true;
    return t;
  }
  const kernel = Array.from({ length: 61 }, (_, i) => Math.exp(-0.005 * (i - 30) ** 2));
  function blur(source, bounds = [0, 0, 1, 1]) {
    const { width: w, height: h, data: pixels } = source;
    const [x0, y0, x1, y1] = bounds.map((v, i) => Math.round(v * (i % 2 ? h : w)));
    const temp = new Float32Array(pixels.length);
    const out = new ImageData(w, h);
    for (let pass = 0; pass < 2; pass++) {
      const src = pass ? temp : pixels,
        dest = pass ? out.data : temp;
      for (let y = y0; y < y1; y++)
        for (let x = x0; x < x1; x++) {
          const i = (y * w + x) * 4;
          const lo = Math.max(-30, pass ? y0 - y : x0 - x);
          const hi = Math.min(31, pass ? y1 - y : x1 - x);
          let r = 0,
            g = 0,
            b = 0,
            sum = 0;
          for (let k = lo; k < hi; k++) {
            const j = i + k * (pass ? w : 1) * 4;
            const weight = kernel[k + 30];
            r += src[j] * weight;
            g += src[j + 1] * weight;
            b += src[j + 2] * weight;
            sum += weight;
          }
          dest[i] = r / sum;
          dest[i + 1] = g / sum;
          dest[i + 2] = b / sum;
          dest[i + 3] = 255;
        }
    }
    return texture(out);
  }
  // Direct file: origins cannot upload the image files to WebGL in Chromium.
  // Load a local copy of just the two source textures in that case.
  let localBundle;
  function fileAssets() {
    return (localBundle ??= new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'vendor/file-textures.js';
      script.onload = resolve;
      script.onerror = reject;
      document.head.appendChild(script);
    }));
  }
  async function load(checker) {
    if (location.protocol === 'file:') await fileAssets();
    const name = checker ? 'checkerboard' : 'background',
      image = new Image();
    image.src = window.fileTextures?.[name] || 'assets/' + name + '.png';
    await image.decode();
    const w = 480,
      h = Math.round((w * image.height) / image.width);
    const ctx = new OffscreenCanvas(w, h).getContext('2d');
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(image, 0, 0, w, h);
    const source = ctx.getImageData(0, 0, w, h);
    return { paper: texture(image), source, frost: blur(source), aspect: image.width / image.height };
  }
  let generation = 0;
  return {
    async render(checker, lyrics, shift) {
      const token = ++generation;
      if (!cache.has(checker)) cache.set(checker, load(checker));
      const item = await cache.get(checker);
      const { paper, frost, aspect } = item;
      if (generation !== token) return;
      const w = Math.round(innerWidth * devicePixelRatio),
        h = Math.round(innerHeight * devicePixelRatio);
      const scale = Math.max(3840 / w, 2160 / h);
      const wallWidth = Math.max(w, h * aspect) * scale;
      if (canvas.width !== w || canvas.height !== h) renderer.setSize(w, h, false);
      uniforms.gridShift.value.set(...shift);
      uniforms.viewport.value.set(w, h);
      uniforms.wallSize.value.set(wallWidth, wallWidth / aspect);
      uniforms.paper.value = paper;
      uniforms.frost.value = frost;
      if (lyrics && !checker && item.width !== wallWidth) {
        item.rear?.dispose();
        const bounds = [2287, 446, 3274, 1756].map(
          (v, i) => 0.5 + (i % 2 ? (v - 1080) * aspect : v - 1920) / wallWidth,
        );
        item.rear = blur(item.source, bounds);
        item.width = wallWidth;
      }
      uniforms.rearFrost.value = item.rear || frost;
      uniforms.showLyrics.value = lyrics;
      uniforms.clearGlass.value = checker;
      renderer.render(scene, camera);
    },
  };
}
