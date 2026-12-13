(() => {
 const canvas=document.querySelector('#glass'),stage=document.querySelector('#stage');
 const renderer=new THREE.WebGLRenderer({canvas,alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:true});
 const gl=renderer.getContext();
 renderer.debug.onShaderError=(gl,program,vs,fs)=>{
  const err=gl.getProgramInfoLog(program)+gl.getShaderInfoLog(vs)+gl.getShaderInfoLog(fs);
  console.error('Shader failed',err);
  throw new Error(err)
 };
 const uniform=(value)=>({value}), V=()=>uniform(new THREE.Vector2());
 const u={imageTex:uniform(null),view:V(),frame:V(),fit:V(),px:uniform(1),scale:uniform(1),navTop:uniform(180),rowTop:uniform(934),shown:uniform(true),album:uniform(true),expanded:uniform(true),adaptive:uniform(false)};
 const material=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,depthTest:false,depthWrite:false,uniforms:u,vertexShader:'precision highp float;in vec3 position;void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:fragmentSrc});
 const camera=new THREE.OrthographicCamera(-1,1,1,-1,0,2),mesh=new THREE.Mesh(new THREE.PlaneGeometry(2,2),material);
 mesh.frustumCulled=false;
 let stream=null,raf=0,ratio=1,scale=1,rev=0,dirty=true;
 function sizeOf(el){return el instanceof HTMLVideoElement?[el.videoWidth,el.videoHeight]:el instanceof HTMLImageElement?[el.naturalWidth,el.naturalHeight]:[el.width,el.height]}
 function setFit(w,h){
   const dim=u.view.value;
   const zoom=Math.max(dim.x/w,dim.y/h)*u.px.value;
   u.fit.value.set(w*zoom,h*zoom);u.frame.value.set(w,h)
 }
 function resize(){
   const w=Math.max(innerWidth,1),h=Math.max(innerHeight,1);
   ratio=window.devicePixelRatio||1;
   scale=Math.min(w/2368,h/1750)*(stage.classList.contains('maximized')?.9:1);
   stage.style.transform='translate('+((w-2368*scale)/2)+'px,'+((h-1750*scale)/2)+'px) scale('+scale+')';
   const W=Math.max(1,Math.round(w*ratio)),H=Math.max(1,Math.round(h*ratio));
   renderer.setSize(W,H,false);
   u.view.value.set(W,H);u.px.value=1/(scale*ratio);u.scale.value=scale*ratio;
   if(stream)setFit(stream.w,stream.h);
   sync();
 }
 function sync(){
   u.shown.value=!stage.matches('.minimized,.closed');
   u.album.value=!document.querySelector('#albumView').hidden;
   u.expanded.value=!document.querySelector('#playlistRegion').classList.contains('collapsed');
   u.navTop.value=154+(document.querySelector('nav button.active')?.offsetTop??-900);
   const row=document.querySelector('.track.current');
   u.rowTop.value=row?934+row.getBoundingClientRect().top/scale-document.querySelector('#tracks').getBoundingClientRect().top/scale:-700;
   dirty=true;schedule();
 }
 function schedule(){if(!raf&&stream)raf=requestAnimationFrame(draw)}
 function makeTexture(el){
   const tex=el instanceof HTMLVideoElement?new THREE.VideoTexture(el):new THREE.Texture(el);
   tex.flipY=false;tex.minFilter=THREE.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;
   return tex;
 }
 function draw(){
   raf=0;
   if(!stream||gl.isContextLost())return;
   const {el,texture}=stream;
   if(devicePixelRatio!==ratio)resize();
   const canvasFeed=el instanceof HTMLCanvasElement;
   const movie=el instanceof HTMLVideoElement;
   if(canvasFeed||(movie&&el.readyState>=2&&(!el.requestVideoFrameCallback||stream.pending))){
     const [w,h]=sizeOf(el);
     if(w>0&&h>0){
       if(stream.w!==w||stream.h!==h){
         setFit(w,h);
         stream.w=w;stream.h=h;
         texture.dispose();stream.texture=u.imageTex.value=makeTexture(el);
       }
       stream.texture.needsUpdate=true;stream.pending=false;dirty=true;
     }
   }
   if(dirty){
     renderer.render(mesh,camera);
     dirty=false;
   }
   if(canvasFeed||movie&&!el.requestVideoFrameCallback)schedule()
 }
 function dispose(old){
   if(!old)return;
   old.texture.dispose();
   if(old.onSeek)old.el.removeEventListener('seeked',old.onSeek);
   if(old.el.cancelVideoFrameCallback&&old.cb!==undefined)old.el.cancelVideoFrameCallback(old.cb);
   if(old.cleanup)old.cleanup()
 }
 function videoFrame(s){
   if(!s.el.requestVideoFrameCallback)return;
   s.cb=s.el.requestVideoFrameCallback(()=>{if(s!==stream)return;s.pending=true;schedule();videoFrame(s)})
 }
 function waitForVideo(el,signal){
   if(el.readyState>=2&&el.videoWidth)return Promise.resolve();
   if(el.error)return Promise.reject(new Error("Video unavailable"));
   return new Promise((resolve,reject)=>{
    el.addEventListener('loadeddata',resolve,{once:true,signal});
    el.addEventListener('error',()=>reject(new Error('Video unavailable')),{once:true,signal});
    signal.addEventListener('abort',()=>reject(new Error('Replaced')),{once:true});
   })
 }
 let pending;
 window.useSource=async(el,cleanup)=>{
   const token=++rev;
   let tex;
   pending?.abort();pending=new AbortController();
   try{
    if(el instanceof HTMLImageElement){if(!el.complete||!el.naturalWidth)await el.decode()}
    else if(el instanceof HTMLVideoElement)await waitForVideo(el,pending.signal);
    else if(!(el instanceof HTMLCanvasElement))throw new TypeError('Supply an image, a canvas or a video');
    const [w,h]=sizeOf(el);
    if(w<1||h<1)throw new Error('Empty source');
    if(token!==rev){cleanup?.();return false}
    const probe=document.createElement('canvas');probe.width=probe.height=1;
    const ctx=probe.getContext('2d');ctx.drawImage(el,0,0,1,1);ctx.getImageData(0,0,1,1);
    if(el instanceof HTMLImageElement&&(el.width!==w||el.height!==h)){
      const copy=document.createElement("canvas");copy.width=w;copy.height=h;
      copy.getContext("2d").drawImage(el,0,0,w,h);tex=makeTexture(copy)
    }else tex=makeTexture(el);
    renderer.initTexture(tex);
    if(gl.getError()!==gl.NO_ERROR)throw new Error('Unable to upload background');
    const old=stream;
    stream={el,texture:tex,cleanup,w,h};
    u.adaptive.value=!(el instanceof HTMLImageElement&&el.src===wallpaper);document.body.classList.toggle("adaptive",u.adaptive.value);u.imageTex.value=tex;setFit(w,h);
    if(el instanceof HTMLVideoElement){
     const media=stream;
     media.onSeek=()=>{if(media===stream){media.pending=true;schedule()}};
     el.addEventListener('seeked',media.onSeek);videoFrame(media);
    }
    dirty=true;
    if(raf)cancelAnimationFrame(raf);
    draw();
    if(gl.getError()!==gl.NO_ERROR){
      dispose(stream);tex=null;cleanup=null;stream=old;
      if(old){u.imageTex.value=old.texture;setFit(old.w,old.h);sync()}
      throw new Error('WebGL drawing error');
    }
    dispose(old);
    return true;
   }catch(e){
     tex?.dispose();cleanup?.();
     if(token!==rev)return false;
     throw e
   }
 };
 window.setAeroBackground=el=>window.useSource(el);
 window.syncGlass=sync;
 canvas.addEventListener('webglcontextrestored',()=>{if(stream)stream.texture.needsUpdate=true;sync()});
 addEventListener('resize',resize);
 new ResizeObserver(resize).observe(document.documentElement);
 // A display switch can change DPR without triggering resize or a media-query event.
 function watchDpr(){
   if(ratio!==devicePixelRatio)resize();
   requestAnimationFrame(watchDpr);
 }
 watchDpr();
 resize();
})();
