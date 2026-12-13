import {WebGLRenderer, ShaderMaterial, Vector2, Vector4, TextureLoader, OrthographicCamera, Scene, PlaneGeometry, Mesh, LinearMipmapLinearFilter} from 'three';
import wallpaper from './assets/background.jpeg';
import grid from './assets/checkerboard.png';
import fragmentShader from './glass.glsl';

const stage=document.getElementById('stage'), canvas=document.getElementById('optics');
const params=new URLSearchParams(location.search);
let useCSS=params.get('glass')==='css', checker=params.get('wallpaper')==='checkerboard';
const size=new Vector2(2368,1750), resolution=new Vector2(), uvScale=new Vector2(1,1);
const camera=new OrthographicCamera(0,size.x,size.y,0,0.1,10);
camera.position.z=1;
const scene=new Scene(), quad=new PlaneGeometry(1,1);
const source={value:null}, isGrid={value:false};
let renderer, lost=false, textures, failed=false, initializing;

function panel(id,x,y,w,h,r,margin=35){
  const mat=new ShaderMaterial({
    uniforms:{res:{value:resolution},rect:{value:new Vector4(x,y,w,h)},radius:{value:r},kind:{value:id},bg:source,checker:isGrid,uvScale:{value:uvScale}},
    vertexShader:'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader, depthTest:false, depthWrite:false, transparent:true
  });
  const plane=new Mesh(quad,mat);
  plane.scale.set(w+2*margin,h+2*margin,1);
  plane.position.set(x+w/2,size.y-y-h/2,0);
  plane.renderOrder=scene.children.length;
  scene.add(plane);
}
panel(0,0,0,2368,1750,0,0);
// Scene layers are back-to-front, in the same native coordinates as the DOM.
panel(2,25,154,496,1368,45);
panel(3,551.5,154,1790.5,1368,45);
panel(4,545,51,70.5,71,35);
panel(5,613,51,70,71,35);
panel(7,710.5,47.5,784.5,78,39);
panel(6,1522,47.5,214,78,39);
panel(6,1764,47.5,78.5,78,39);
panel(4,1883,47.5,329,78,39);
panel(9,601.5,669.5,143.5,144.5,71.75,56);
for(const x of [791,928.5,1066])panel(8,x,697.5,92,93.5,46);
// The transport shell needs space outside the silhouette for the flares.
panel(1,19,1546.5,2330,188,42,140);

function fit(){
  const s=Math.min(innerWidth/size.x,innerHeight/size.y);
  stage.style.setProperty('--zoom',s);
  const w=Math.max(1,Math.round(size.x*s*devicePixelRatio)), h=Math.max(1,Math.round(size.y*s*devicePixelRatio));
  resolution.set(w,h);
  if(renderer&&!lost&&!failed){renderer.setSize(w,h,false);draw()}
}
function draw(){
  stage.classList.toggle('grid',checker);
  const fallback=useCSS||failed||lost||!renderer||!textures;
  stage.classList.toggle('css-glass',fallback);
  if(fallback) return;
  source.value=textures[Number(checker)];
  isGrid.value=checker;
  const ratio=source.value.image.width/source.value.image.height/(size.x/size.y);
  uvScale.set(Math.min(1,1/ratio),Math.min(1,ratio));
  renderer.render(scene,camera);
}
async function init(){
  if(renderer||failed||useCSS) return;
  try{
    // Let the first compositor transaction finish before creating a GPU context.
    await frame();
    await frame();
    renderer=new WebGLRenderer({canvas,alpha:false,antialias:false,powerPreference:'high-performance'});
    renderer.debug.onShaderError=(gl,p,v,f)=>{
      if(gl.isContextLost())return;
      failed=true; stage.classList.add('css-glass');
      console.error(gl.getShaderInfoLog(f),gl.getShaderInfoLog(v),gl.getProgramInfoLog(p));
    };
    canvas.addEventListener('webglcontextlost',ev=>{ev.preventDefault();lost=true;draw()});
    canvas.addEventListener('webglcontextrestored',()=>{lost=false;failed=false;fit()});
    const loader=new TextureLoader();
    textures=await Promise.all([wallpaper,grid].map(url=>loader.loadAsync(url)));
    // Sample in display space. The shader also specifies its tint and sparkle colors in sRGB.
    for(const t of textures)t.minFilter=LinearMipmapLinearFilter;
    fit();
  }catch(error){failed=true;console.warn('Glass fallback enabled',error.message);draw()}
}
function setMode(){
  stage.classList.toggle('grid',checker);
  if(!renderer&&!useCSS)return initializing??=init();
  draw();
}
window.addEventListener('resize',fit);
function toggleMode(key){
  if(key==='g')checker=!checker;
  else if(key==='c')useCSS=!useCSS;
  else return;
  setMode();
}
window.addEventListener('glass-mode',e=>toggleMode(e.detail));
window.addEventListener('keydown',e=>{
  if(e.target.matches?.('input:not([type=range]),textarea')||e.ctrlKey||e.metaKey||e.altKey||e.repeat)return;
  toggleMode(e.key.toLowerCase());
});
const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
fit();
Promise.all([setMode(),document.fonts.ready,...Array.from(document.images,i=>i.decode().catch(()=>{}))])
.then(async()=>{
  await frame();
  await frame();
  window.demoReady=true;
});
