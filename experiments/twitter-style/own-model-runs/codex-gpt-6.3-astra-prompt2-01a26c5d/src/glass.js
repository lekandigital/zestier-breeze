import * as T from '../vendor/three-0.180.0/build/three.module.js';
import main from './glass.glsl';
import panels from './panels.glsl';
import {glowCapacity, glowUniforms} from './lighting.js';
// Layer order is fixed by the shape registry in app.js. A single program
// shades all surfaces, so the curved contour and the lighting stay in sync.
const surfaces = ['copy', 'shell', 'search', 'rail', 'profile', 'composer', 'feed', 'aside', 'base', 'active', 'post', 'badge', 'gear', 'userpic', 'avatar', 'world', 'send', 'promo', 'tile', 'down'];
const defines = Object.fromEntries(surfaces.map((name,i)=>['SURFACE_'+name.toUpperCase(),i]));
defines.GLOW_CAPACITY=glowCapacity;
const fragmentShader=main.replace('// PANELS',panels);

const W=1535, H=1024;
const vertexShader=`
  uniform vec4 box;
  varying vec2 point;
  void main() {
    point = box.xy + box.zw*(position.xy+.5);
    gl_Position=vec4(point*vec2(2./1535.,-2./1024.)+vec2(-1.,1.),0.,1.);
  }
`;
export function glass(canvas){
  const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,preserveDrawingBuffer:true});
  if(!gl) throw Error('WebGL 2 unavailable');
  const renderer=new T.WebGLRenderer({canvas,context:gl});
  renderer.autoClear=false;
  let error='';
  renderer.debug.onShaderError=(g,p,v,f)=>{error=g.getShaderInfoLog(v)+g.getShaderInfoLog(f)+g.getProgramInfoLog(p)};
  // Alternate the render targets so each new layer refracts the glass below it.
  // The last pass goes directly to the one on-screen canvas.
  const targets=[0,1].map(()=>new T.WebGLRenderTarget(W,H,{
    depthBuffer:false,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter
  }));
  const textures=new Map();
  const camera=new T.Camera();
  const plane=new T.PlaneGeometry(1,1);
  const programs=new Map();
  function sceneFor(list) {
    const key=list.map(r=>r[0]).join(',');
    if(programs.has(key)) return programs.get(key);
    const scene=new T.Scene();
    for (const [i,[name,x,y,w,h,r]] of [['copy',0,0,W,H,0],...list].entries()){
      const margin=i===0?0:22;
      const mat=new T.ShaderMaterial({defines,vertexShader,fragmentShader,depthTest:false,depthWrite:false,side:T.DoubleSide,
        uniforms: {
          ...glowUniforms(name),
          box:{value:new T.Vector4(x-margin,y-margin,w+2*margin,h+2*margin)},
          rect:{value:new T.Vector4(x,y,w,h)},radius:{value:r},
          kind:{value:surfaces.indexOf(name)}, field:{value:null},
          checker:{value:false}, level:{value:0}, ratio:{value:1}
        }
      });
      const mesh=new T.Mesh(plane,mat);
      mesh.frustumCulled=false;
      mesh.renderOrder=i;
      scene.add(mesh);
    }
    programs.set(key,scene);
    return scene;
  }
  function draw(img,shapes,state,ratio) {
    if (!textures.has(img)) {
      const pic=new T.Texture(img);
      pic.needsUpdate=true;
      textures.set(img,pic);
    }
    const w=Math.max(1,Math.round(W*ratio)),h=Math.max(1,Math.round(H*ratio));
    if(canvas.width!==w || canvas.height!==h) renderer.setSize(w,h,false);
    for (const target of targets) target.setSize(w,h);
    let source=textures.get(img);
    const count=Math.max(...shapes.map(s=>s[6]));
    for(let layer=1;layer<=count;layer++){
      const scene=sceneFor(shapes.filter(s=>s[6]===layer));
      for(const mesh of scene.children){
        const u=mesh.material.uniforms;
        u.field.value=source;
        u.level.value=layer;
        u.ratio.value=ratio;
        u.checker.value=state.check;
      }
      const out=layer===count?null:targets[layer%2];
      renderer.setRenderTarget(out);
      renderer.render(scene,camera);
      if(error) throw Error(error);
      if(out) source=out.texture;
    }
  }
  return {draw};
}
