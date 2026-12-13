function createRenderer(canvas, images) {
  const gl=canvas.getContext("webgl2",{alpha:false,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:true,powerPreference:"high-performance"});
  if (!gl) throw new Error("WebGL 2 is required for the glass renderer.");
  const wing=[2280,445.75,994.5,1310.5];
  let targets=[], passes, source, sourceTex, art, glyph, full, region, px, fp16, sourceWidth, sourceHeight;
  let blurDirty=true, viewDirty=true, lost=false, latest;
  function shader(type,code) {
    const obj=gl.createShader(type);
    gl.shaderSource(obj,code); gl.compileShader(obj);
    if(!gl.getShaderParameter(obj,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(obj));
    return obj;
  }
  function makePass(...names) {
    const prg=gl.createProgram();
    const vs=shader(gl.VERTEX_SHADER,shaderFiles.vertex);
    const fs=shader(gl.FRAGMENT_SHADER,['base',...names].map(n=>shaderFiles[n]).join('\n'));
    gl.attachShader(prg,vs); gl.attachShader(prg,fs); gl.linkProgram(prg);
    gl.deleteShader(vs); gl.deleteShader(fs);
    if (!gl.getProgramParameter(prg,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(prg));
    const loc={};
    for(let i=0;i<gl.getProgramParameter(prg,gl.ACTIVE_UNIFORMS);i++) {
      const {name}=gl.getActiveUniform(prg,i);
      loc[name]=gl.getUniformLocation(prg,name);
    }
    return function pass(output,uniforms,textures){
      gl.bindFramebuffer(gl.FRAMEBUFFER,output?.fb||null);
      gl.viewport(0,0,output?.w||canvas.width,output?.h||canvas.height);
      gl.useProgram(prg);
      for (const [key,val] of Object.entries(uniforms)) {
        if (!loc[key]) continue;
        if(typeof val==='number') gl.uniform1f(loc[key],val);
        else gl['uniform'+val.length+'fv'](loc[key],val);
      }
      let i=0;
      for (const [key,t] of Object.entries(textures)) {
        if(!loc[key])continue;
        gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);
        gl.uniform1i(loc[key],i++);
      }
      gl.drawArrays(gl.TRIANGLES,0,3);
    };
  }
  function texture(mirror=false) {
    const t=gl.createTexture(), target=gl.TEXTURE_2D;
    gl.bindTexture(target,t);
    for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(target,k,gl.LINEAR);
    for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T]) gl.texParameteri(target,k,mirror?gl.MIRRORED_REPEAT:gl.CLAMP_TO_EDGE);
    return t;
  }
  function upload(t,img) {
    gl.bindTexture(gl.TEXTURE_2D,t);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
  }
  function size(img) {
    return img instanceof HTMLVideoElement ? [img.videoWidth,img.videoHeight] :
      img instanceof HTMLImageElement ? [img.naturalWidth,img.naturalHeight] : [img.width,img.height];
  }
  function install(img) {
    const [w,h]=size(img), max=gl.getParameter(gl.MAX_TEXTURE_SIZE);
    if(!w || !h) throw Error('Media has no frame.');
    if(w>max || h>max) throw Error('The dimensions exceed the GPU texture limit.');
    if(lost) throw Error('GPU unavailable.');
    const t=texture();
    try {
      upload(t,img);
      const error=gl.getError();
      if(error!==gl.NO_ERROR)throw Error('Texture upload failed: '+error);
    } catch(e){gl.deleteTexture(t);throw e}
    if(sourceTex) gl.deleteTexture(sourceTex);
    sourceTex=t;source=img;sourceWidth=w;sourceHeight=h;
    blurDirty=true;
  }
  function target(w,h,mirror){
    const tex=texture(mirror),fb=gl.createFramebuffer(), t=gl.TEXTURE_2D;
    gl.texImage2D(t,0,fp16?gl.RGBA16F:gl.RGBA8,w,h,0,gl.RGBA,fp16?gl.HALF_FLOAT:gl.UNSIGNED_BYTE,null);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,t,tex,0);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error("Incomplete blur buffer");
    return {tex,fb,w,h};
  }
  function resize() {
    const dpr=window.devicePixelRatio||1,w=Math.round(innerWidth*dpr),h=Math.round(innerHeight*dpr);
    const scale=Math.min(innerWidth/3840,innerHeight/2160);
    if(!w||!h||lost)return;
    if(canvas.width!==w || canvas.height!==h || !targets.length){
      canvas.width=w;canvas.height=h;
      px=1/(dpr*scale);
      full=[innerWidth/scale,innerHeight/scale];
      region=[1920-full[0]*.5,1080-full[1]*.5,...full];
      for(const a of targets){gl.deleteTexture(a.tex);gl.deleteFramebuffer(a.fb)}
      targets=[];
      for(const rect of [wing,region]) {
        const [,,rw,rh]=rect;
        for(let k=0;k<2;k++)targets.push(target(Math.ceil(rw/8),Math.ceil(rh/8),rect===wing));
      }
      targets.push(target(w,h,false));
      blurDirty=true;viewDirty=true;
    }
  }
  function prepare() {
    gl.disable(gl.DITHER);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
    fp16=!!gl.getExtension('EXT_color_buffer_float')||!!gl.getExtension('EXT_color_buffer_half_float');
    passes={reduce:makePass('panels','reduce'),blur:makePass('blur'),surface:makePass('panels','surface'),screen:makePass('controls','screen')};
    art=texture();upload(art,images['album-cover']);
    glyph=texture();upload(glyph,images.glyphs);
    install(source||images.background);
    resize();
  }
  function filter(a,b,rect,sigma,rear,uniforms,inputs){
    const dx=rect[2]/a.w,dy=rect[3]/a.h;
    passes.reduce(a,{...uniforms,uFootprint:Math.max(dx,dy),uRegion:rect,uSampleSize:[dx,dy],uRear:rear},inputs);
    passes.blur(b,{uSigma:sigma/dx,uStep:[1/a.w,0]},{uInput:a.tex});
    passes.blur(a,{uSigma:sigma/dy,uStep:[0,1/a.h]},{uInput:b.tex});
  }
  function draw(state,dirty=false,refresh=false) {
    if(lost||!full)return;
    if(latest && latest.uControl[3]!==state.uControl[3])blurDirty=true;
    latest=state;
    if(refresh){
      const [w,h]=size(source);
      if(w&&h){
        if(w!==sourceWidth||h!==sourceHeight)install(source);
        else upload(sourceTex,source);
        blurDirty=true;
      }
    }
    if(!dirty&&!blurDirty&&!viewDirty)return;
    const s=Math.max(full[0]/sourceWidth,full[1]/sourceHeight);
    const u={...state,uExtent:full,uCover:[s*sourceWidth,s*sourceHeight],uWingRect:wing,uOriginal:+(source===images.background),uFootprint:px};
    const [a,b,c,d,surface]=targets;
    const tex={uSource:sourceTex,uWing:a.tex,uMain:c.tex,uAlbum:art,uGlyph:glyph};
    if(blurDirty){
      if(state.uControl[3])filter(a,b,wing,87,0,u,{...tex,uWing:sourceTex,uMain:sourceTex});
      filter(c,d,region,82,1,u,{...tex,uMain:sourceTex});
    }
    if(blurDirty||viewDirty)passes.surface(surface,u,tex);
    passes.screen(null,u,{...tex,uSurface:surface.tex});
    blurDirty=false;viewDirty=false;
  }
  canvas.onwebglcontextlost=e=>{e.preventDefault();lost=true};
  canvas.onwebglcontextrestored=()=>{
    lost=false;targets=[];sourceTex=null;prepare();
    if(latest)draw(latest,true);
  };
  prepare();
  return {install,draw,resize};
}
