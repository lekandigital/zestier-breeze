import * as THREE from './vendor/three.module.min.js';
import { installBackgrounds } from './backgrounds.js';
import { initUI } from './ui.js';

const W = 1535, H = 1024;
const root = document.querySelector('main');
const art = root.querySelector('#art');
const selection = {value:146.14351};
const centers = new THREE.Vector3(323.94,457.52,627.38);
let refresh;
const sheetCount={value:0},hasMenu={value:false};
const sheets=new Float32Array(32), radii=new Float32Array(8);
function setSheets(rects,menu){
  const count=rects.length;
  let changed=sheetCount.value!==count || hasMenu.value!==menu;
  sheetCount.value=count;
  hasMenu.value=menu;
  rects.forEach((box,i)=>{
    box.forEach((n,k)=>{
      const idx=4*i+k;
      const array=k===4?radii:sheets;
      const offset=k===4?i:idx;
      if(array[offset]!==Math.fround(n))changed=true;
      array[offset]=n;
    });
  });
  if(changed)refresh?.();
}

export function updateGlass({selectedY=selection.value,avatars}={}) {
  const [a,b,c]=avatars ?? centers.toArray();
  if(selectedY===selection.value && centers.x===a && centers.y===b && centers.z===c)return;
  selection.value=selectedY;
  centers.set(a,b,c);
  refresh?.();
}
const pass = new URLSearchParams(location.search).get('pass');
const shaders = 'common lighting bevel landscape meadow wall bend breeze extend glass panels rails corners pills small controls search sun polish accents live overlay'.split(' ');

async function read(file) {
  const r = await fetch(file);
  if (!r.ok) throw Error('Cannot load ' + file);
  return r.text();
}

// Only analytic parameters are stored here (light positions, beam widths,
// pigment, curvature, etc). Every record is a multiple of four floats.
function materialTable(data) {
  const values = [];
  let defines = '';
  for (const [name, records] of Object.entries(data)) {
    const start = values.length / 4;
    const stride = records[0].length / 4;
    if (!Number.isInteger(stride) || records.some(row => row.length !== 4 * stride))
      throw Error('Invalid optical parameters in ' + name);
    defines += '#define T_' + name + ' ' + start + '\n';
    values.push(start + 1 + stride * records.length, stride, records.length, 0);
    // Like constants in the original shaders, Gaussian widths can be
    // inverted once when packing the light table, before fragment shading.
    const gaussian=/(Light|Reflect)\d*$/.test(name);
    for(const row of records){
      if(gaussian){
        row[2]=1/Math.fround(row[2]);
        row[3]=1/Math.fround(row[3]);
      }
      values.push(...row);
    }
  }
  const h = Math.ceil(values.length / 1024);
  const data32 = new Float32Array(h * 1024);
  data32.set(values);
  const texture = new THREE.DataTexture(data32, 256, h, THREE.RGBAFormat, THREE.FloatType);
  texture.needsUpdate = true;
  return { defines, texture };
}

function sourceTexture(source) {
  const tex = source.localName === 'video' ? new THREE.VideoTexture(source) : new THREE.Texture(source);
  tex.colorSpace = THREE.NoColorSpace;  // the optical model operates in display RGB
  tex.generateMipmaps = false;
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

function buffer(w=1, h=1, type=THREE.HalfFloatType) {
  return new THREE.WebGLRenderTarget(w,h,{type,depthBuffer:false,stencilBuffer:false,
    format:THREE.RGBAFormat,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});
}

const kernel = `
  uniform vec2 dir;
  void main() {
    vec2 p=pixel();
    vec3 s=vec3(0.);float sum=0.;
    for(int i=-10;i<=10;i++){
      float v=float(i);float f=exp(-v*v/18.);
      s+=scene(p+dir*v)*f;sum+=f;
    }
    frag=vec4(s/sum,1.);
  }`;

// Downsample only the scattering layer. Refraction, geometry and specular
// highlights stay at the full device resolution.
const fastKernel = `
  uniform vec2 dir;
  void main(){
    vec2 p=pixel();
    vec3 c=.227027*scene(p);
    c+=.316216*(scene(p+1.384615*dir)+scene(p-1.384615*dir));
    c+=.070270*(scene(p+3.230769*dir)+scene(p-3.230769*dir));
    frag=vec4(c,1.);
  }`;

const output = `
  // Carry fine photographic grain through the glass. Sample the clean
  // wallpaper at its native pitch, limiting contributions from sharp edges.
  float emulsion(vec2 p){
    vec2 q=vec2(p.x,res.y-p.y)/res;
    vec2 e=vec2(1.,0.)/res,f=vec2(0.,1.)/res;
    vec3 low=.25*(texture(uSoft,q+e).rgb+texture(uSoft,q-e).rgb+
                  texture(uSoft,q+f).rgb+texture(uSoft,q-f).rgb);
    float fine=dot(texture(uSoft,q).rgb-low,vec3(85.));
    float weave=.095*sin(3.14159265*p.y);
    float shore=ramp(618.,730.,p.y)*ramp(949.,807.,p.y);
    float side=ramp(40.,24.,p.x)-ramp(1475.,1497.,p.x);
    weave+=shore*(.31*abs(side)*sin(3.14159265*p.y)+.39*side*sin(3.14159265*p.x));
    return .20*clamp(fine,-.95,.95)+weave;
  }
  // Resolve the shorter wavelengths softened by the two scattering passes.
  // Only the original landscape receives this localized detail treatment.
  vec3 resolveClouds(vec2 p,vec3 c){
    float weight=glow(p,vec2(237.,497.),vec2(87.,59.))+
      ramp(1484.,1500.,p.x)*ramp(431.,490.,p.y)*ramp(673.,612.,p.y);
    if(weight<.015)return c;
    vec2 v=vec2(2.4,1.55);
    vec3 low=.25*(scene(p-v)+scene(p+v)+scene(p-vec2(-v.y,v.x))+scene(p+vec2(-v.y,v.x)));
    return c+weight*.48*clamp(c-low,vec3(-.03),vec3(.03));
  }
  void main(){
    vec2 p=pixel();
    vec3 c=scene(p);
    float fine=grainAt(p),mist=vapor(p);
    float grain=.54*fine+.51*mist+emulsion(p);
    // The lowest two lenses are in front of the fine texture.
    float dew=min(length(p-vec2(142.,849.)),length(p-vec2(236.,863.)));
    grain=mix(grain,1.12*fine+.89*mist,ramp(30.,23.,dew));
    c=resolveClouds(p,c);
    frag=vec4(sheets(p,c)+vec3(grain/255.),1.);
  }`;

function createRenderer(S, table, paper) {
  const canvas=root.querySelector(':scope > canvas') || document.createElement('canvas');
  canvas.setAttribute('aria-hidden','true');
  const renderer = new THREE.WebGLRenderer({canvas,alpha:false,antialias:false,
    preserveDrawingBuffer:true,powerPreference:'high-performance'});
  const gl = renderer.getContext();
  const debug = gl.getExtension('WEBGL_debug_renderer_info');
  const gpu = gl.getParameter(debug ? debug.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
  if (!gl.getExtension('EXT_color_buffer_float')) throw Error('Floating point framebuffers required');
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  renderer.debug.onShaderError=(gl,program,v,f)=>{
    throw Error([gl.getProgramInfoLog(program),gl.getShaderInfoLog(v),gl.getShaderInfoLog(f)].join('\n'));
  };
  if(!canvas.parentNode)root.prepend(canvas);
  const camera = new THREE.OrthographicCamera(-1,1,1,-1,0,1);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2,2));
  quad.frustumCulled = false;
  const materials = new Map();
  const span = new THREE.Vector2(W,H);
  const size = new THREE.Vector2();
  const crop = new THREE.Vector2(1,1);
  const dir = new THREE.Vector2();
  const wallpaper = buffer(W,H);
  const horizontal = buffer(), blurred = buffer();
  let front=buffer(), back=buffer();
  let width=W, height=H, dpr=1, scale=1, src=paper, live=null;
  let dirty=true, platesCached=false;
  let sampleW=W, sampleH=H;

  function draw(target,key,body,soft=null) {
    let mat=materials.get(key);
    if (!mat) {
      const code=typeof body==='function' ? body() : body;
      mat=new THREE.RawShaderMaterial({
        glslVersion:THREE.GLSL3,
        vertexShader:'in vec3 position;void main(){gl_Position=vec4(position,1.);}',
        fragmentShader:table.defines+(key==='live/frame'||key==='mediaBlur'?'#define MEDIA\n':'')+S.common+'\n'+code,
        uniforms:{uSrc:{value:null},uSoft:{value:null},uSpan:{value:span},uSize:{value:size},
          uSheets:{value:sheets},uSheetRadii:{value:radii},uSheetCount:sheetCount,uHasMenu:hasMenu,
          uSelectedY:selection,uAvatars:{value:centers},
          uParams:{value:table.texture},uLayers:{value:4},uCoats:{value:13},dir:{value:dir},uCrop:{value:crop}},
        depthTest:false,depthWrite:false,blending:THREE.NoBlending,toneMapped:false
      });
      materials.set(key,mat);
    }
    size.set(target?.width ?? width,target?.height ?? height);
    mat.uniforms.uSrc.value=src;
    mat.uniforms.uSoft.value=soft;
    quad.material=mat;
    renderer.setRenderTarget(target);
    renderer.render(quad,camera);
  }
  function swap(){
    src=front.texture;
    const temp=front;front=back;back=temp;
  }
  function blur(amount,fast=false,media=false){
    const key=fast?'scattering':'gaussian', code=fast?fastKernel:kernel;
    const original=src;
    dir.set(amount,0);
    draw(horizontal,media?'mediaBlur':key,code);
    src=horizontal.texture;
    dir.set(0,amount);
    draw(blurred,key,code);
    src=original;
  }
  function stage(name,files,fn,custom=false){
    return {name,key:(custom?'live/':'original/')+name,
      code:()=> (custom?'#define LIVE\n':'')+(pass==='body-'+name?'#define FLAT\n':'')+
        files.split(' ').map(k=>S[k]).join('\n')+
        '\nvoid main(){vec2 p=pixel();vec3 c=clamp('+fn+',0.,1.);'+
        (custom&&name==='accents'?'c+=vec3((1.03*grainAt(p)+.89*vapor(p))/255.);':'')+
        'frag=vec4(c,1.);}'};
  }
  const bg=stage('wall','meadow wall','wall(p)');
  const field=stage('bend','bend','bentField(p)');
  const original=[
    [stage('frame','lighting bevel landscape glass','frame(p)'),.83],
    [stage('panels','lighting bevel landscape bend breeze panels rails','grazing(p,railLight(p,panels(p)))'),1],
    [stage('corners','corners','reflectedEdges(p)'),0],
    [stage('controls','lighting pills small controls','controls(p)'),.8],
    [stage('search','search','searchGlass(p,scene(p))'),0],
    [stage('accents','sun polish accents','accents(p,scene(p))'),0]
  ];
  const dynamic=[
    [stage('frame','live bevel glass','frame(p)',true),1.48],
    [stage('panels','live bevel panels','panels(p)',true),2.95],
    [stage('controls','live pills small controls search','liveControls(p)',true),1.65],
    [stage('accents','live accents overlay','sheets(p,accents(p,liveSquare(p,scene(p))))',true),0]
  ];

  // Preserve the original sample centers and rounding for this entire pass.
  function gradeWallpaper(){
    span.set(W,H);
    horizontal.setSize(W,H);
    blurred.setSize(W,H);
    src=paper;
    blur(.56);
    // Reuse the temporary buffer after the two scattering passes.
    draw(horizontal,bg.key,bg.code,blurred.texture);
    src=horizontal.texture;
    draw(wallpaper,field.key,field.code);
    dirty=true;
  }
  gradeWallpaper();

  function fit(){
    const w=root.clientWidth||1, h=root.clientHeight||1;
    scale=Math.min(w/W,h/H);
    dpr=window.devicePixelRatio||1;
    const limit=renderer.capabilities.maxTextureSize;
    const ratio=Math.min(dpr,limit/w,limit/h);
    width=Math.max(1,Math.round(w*ratio));
    height=Math.max(1,Math.round(h*ratio));
    if(gl.drawingBufferWidth!==width||gl.drawingBufferHeight!==height){
      renderer.setSize(width,height,false);
    }
    span.set(w/scale,h/scale);
    // Supersample fine bevels when fitting below design resolution.
    // Retain a physical-pixel display buffer (including for small screens).
    const aa=Math.min(2,limit/width,limit/height,Math.max(1,1/(scale*ratio)));
    sampleW=Math.round(aa*width);
    sampleH=Math.round(aa*height);
    front.setSize(sampleW,sampleH);
    back.setSize(sampleW,sampleH);
    art.style.transform=`translate(${(w-W*scale)/2}px,${(h-H*scale)/2}px) scale(${scale})`;
    platesCached=false;
    dirty=false;
  }

  // On the original wallpaper, scrolling and selecting only alter the
  // controls. Keep the completed panels and their scattering layer intact
  // in back and blurred. The horizontal scratch buffer doubles as a target
  // here, so reuse doesn't cost another full-sized framebuffer.
  function paintControls(){
    const [[control,amount],[search],[accent]]=original.slice(3);
    src=back.texture;
    if(!platesCached)blur(amount);
    platesCached=true;
    draw(front,control.key,control.code,blurred.texture);
    src=front.texture;
    draw(horizontal,search.key,search.code);
    src=horizontal.texture;
    draw(front,accent.key,accent.code);
    src=front.texture;
  }

  function paint(source, imageWidth, imageHeight){
    if(dirty)fit();
    if(live && (live.image!==source || live.sourceWidth!==imageWidth || live.sourceHeight!==imageHeight)){
      for(const m of materials.values()){
        if(m.uniforms.uSrc.value===live)m.uniforms.uSrc.value=null;
      }
      live.dispose();
      live=null;
    }
    if(source){
      platesCached=false;
      if(!live){
        live=sourceTexture(source);
        live.sourceWidth=imageWidth;
        live.sourceHeight=imageHeight;
      }else live.needsUpdate=true;
      const aspect=(width/height)/(imageWidth/imageHeight);
      crop.set(Math.min(1,aspect),Math.min(1,1/aspect));
      src=live;
    }else if(!platesCached){
      src=wallpaper.texture;
      if(sampleW!==W||sampleH!==H||span.x!==W||span.y!==H){
        draw(front,'extend',S.extend);
        swap();
      }
    }
    const scatterScale=source ? Math.min(.5,1/(scale*dpr)) : 1;
    const bw=Math.max(1,Math.ceil(sampleW*scatterScale)),bh=Math.max(1,Math.ceil(sampleH*scatterScale));
    horizontal.setSize(bw,bh);
    blurred.setSize(bw,bh);
    if(!source && !pass){
      if(!platesCached){
        for(const [step,amount] of original.slice(0,3)){
          if(amount)blur(amount);
          draw(front,step.key,step.code,amount?blurred.texture:null);
          swap();
        }
      }
      paintControls();
    }else if(pass!=='wall'&&pass!=='body-wall'){
      for(const [step,amount] of (source?dynamic:original)){
        if(amount)blur(amount,!!source,step.key==='live/frame');
        // On live frames composite the spheres, nested square and grain
        // straight to the display, avoiding another full-size resolve.
        if(step.key==='live/accents'){
          draw(null,step.key,step.code);
          break;
        }
        draw(front,step.key,step.code,amount?blurred.texture:null);
        swap();
        if(pass===step.name||pass==='body-'+step.name)break;
      }
    }
    if(!source || (pass && pass!=='accents'))draw(null,'output',()=>S.overlay+output,source?null:paper);
    if(window.ready){
      Object.assign(window.ready,{dpr,width,height});
      window.ready.frames++;
    }
  }
  return {paint,gpu,gl,resize:()=>{dirty=true;},restore:gradeWallpaper};
}

function fail(error){
  window.failure=error.stack||String(error);
  console.error(window.failure);
}
async function start(){
  // An embedding page can supply media as soon as the module executes,
  // even while the renderer is still loading its local resources.
  let view, waiting=false;
  const background=installBackgrounds((source,width,height)=>{
    if(view)view.paint(source,width,height);
    else waiting=true;
  },fail);
  const wall=new Image();
  wall.src='assets/aero-bg.png';
  refresh=background.refresh;
  const [S,table]=await Promise.all([
    Promise.all(shaders.map(async k=>[k,await read(k+'.glsl')])).then(Object.fromEntries),
    Promise.all(['materials.json','highlights.json','frost.json'].map(file=>read(file).then(JSON.parse)))
      .then(parts=>materialTable(Object.assign({},...parts))),
    wall.decode()
  ]);
  view=createRenderer(S,table,sourceTexture(wall));
  view.paint(null);
  if(waiting)refresh();
  const resize=()=>{view.resize();refresh();};
  let previousWidth=root.clientWidth, previousHeight=root.clientHeight;
  new ResizeObserver(()=>{
    if(previousWidth===root.clientWidth && previousHeight===root.clientHeight)return;
    previousWidth=root.clientWidth;
    previousHeight=root.clientHeight;
    resize();
  }).observe(root);
  function density(){
    matchMedia('(resolution: '+devicePixelRatio+'dppx)').addEventListener('change',()=>{
      density();resize();
    },{once:true});
  }
  density();
  view.gl.canvas.addEventListener('webglcontextlost',e=>e.preventDefault());
  view.gl.canvas.addEventListener('webglcontextrestored',()=>{view.restore();resize();});
  if(!pass)await initUI({updateGlass,background,setSheets});
  else art.hidden=true;
  await document.fonts.ready;
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  window.ready={gpu:view.gpu,dpr:devicePixelRatio,width:view.gl.drawingBufferWidth,
    height:view.gl.drawingBufferHeight,pass:pass||'complete',glError:view.gl.getError(),frames:1};
}
start().catch(fail);
