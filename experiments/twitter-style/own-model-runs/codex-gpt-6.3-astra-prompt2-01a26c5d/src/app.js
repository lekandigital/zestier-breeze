import sky from '../assets/aero-bg.png';
import board from '../assets/checkerboard.png';
import {glass} from './glass.js';
import {makeSparkles} from './sparkles.js';
import {addReflections} from './reflections.js';
import {makeControls} from './controls.js';
const $=id=>document.getElementById(id);
const params=new URLSearchParams(location.search);
const state={check:params.get('wallpaper')==='checkerboard',css:params.get('renderer')==='css',solo:params.get("view")==="pill"};
const shapes=[
  // name, x, y, w, h, corner radius, optical layer in design coordinates
  ['shell',382.32,24.4,1103.7,977.7,32,1],
  ['rail',27.4,26.6,335.15,806.2,35.5,1],
  ['profile',31.25,885.86,331,102.5,26,1],
  ['search',1046,42,349,42,21,2],
  ['gear',1412.25,41.3,46.1,43.4,21.7,2],
  ['composer',397.4,96.5,696.95,162,22,2],
  ['feed',397.15,271,697.3,730.2,21.3,2],
  ['aside',1109,102.15,357.25,731.45,22,2],
  ['base',1109.05,847.2,356.95,131.15,20,2],
  ['active',54.2,122.2,284,48,24,2],
  ['badge',295.5,243.7,27.75,27,13.5,2],
  ['post',54.5,740.33,274.9,59.8,29.9,2],
  ['userpic',56.1,905.35,61.8,61.7,30.85,2],
  ['avatar',421.25,293.3,61.05,61.05,30.525,3],
  ['avatar',421.25,427,61.05,61.05,30.525,3],
  ['avatar',421.25,596.8,61.05,61.05,30.525,3],
  ['world',835.27,193.75,134.5,41.5,20.75,3],
  ['send',983.7,193.75,87.5,41.5,20.75,3],
  ['promo',1130.7,177.25,312.5,132,21.4,3],
  ['down',1402.55,775.38,37.05,35.85,17.92,3],
  ['tile',1141.1,190.35,105.2,107.7,13.6,4]
];
for (const [name,x,y,w,h,r] of shapes) {
  const el=document.createElement('div');
  el.className='glass '+name;
  el.style.cssText='position:absolute;left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+h+'px;border-radius:'+r+'px;';
  $('fallback').append(el);
}
makeControls($('controls'));
makeSparkles($('sparkles'));
addReflections($('sparkles').firstElementChild);
let engine, failed=false, pending=0;
const ends=[...$('bleed').children];
const gearAnchor=document.createComment('settings');
$('settings').before(gearAnchor);
function fit(){
  const homeScale=Math.min(innerWidth/1535,innerHeight/1024);
  const scale=state.solo ? Math.min(1024/372.63,innerWidth/383,innerHeight/114) : homeScale;
  const x=Math.round(innerWidth/2-(state.solo?1220.755:767.5)*scale);
  const y=Math.round(innerHeight/2-(state.solo?63.945:512)*scale);
  const stage=$('artboard');
  stage.style.left=x+'px';
  stage.style.top=y+'px';
  stage.style.transform='scale('+scale+')';
  document.body.classList.toggle('isolated',state.solo);
  document.body.classList.toggle('grid',state.check);
  if(state.solo && gear.parentElement!==document.body) document.body.append(gear);
  if(!state.solo && gear.parentElement===document.body) gearAnchor.after(gear);
  const vertical=innerWidth/innerHeight<1535/1024;
  $('bleed').classList.toggle('vertical',vertical);
  const extension=Math.max(0,vertical?innerHeight/scale-1024:innerWidth/scale-1535)/2+3;
  $('bleed').style.setProperty('--extra',extension+'px');
  $('bleed').style.setProperty('--stretch',Math.max(1,extension/(vertical?132:535)));
  document.body.style.backgroundSize=state.check?(1535*scale)+'px '+(1024*scale)+'px':'100% 100%';
  document.body.style.backgroundPosition=state.check?x+'px '+y+'px':'0 0';
  return scale;
}
const images=[sky,board].map(src=>{const img=new Image();img.src=src;return img});
function paint(){
  pending=0;
  const scale=fit();
  const img=images[Number(state.check)];
  if (img!==paint.current) {
    paint.current=img;
    const url='url("'+img.src+'")';
    $('sky').style.backgroundImage=url;
    document.body.style.backgroundImage=state.check?url:'';
    for (const end of ends) end.style.backgroundImage=url;
  }
  if (!$('options').hidden) placeMenu();
  document.body.dataset.mode='css';
  if (!state.css && !failed && img.complete) {
    try {
      engine ||= glass($('lens'));
      engine.draw(img,state.solo?shapes.filter(s=>s[0]==="shell" || s[0]==="search"):shapes,state,Math.min(state.solo?1:2,scale*devicePixelRatio));
      document.body.dataset.mode='webgl';
    } catch(e){console.warn('Glass renderer unavailable',e);failed=true}
  }
  $('css').checked=state.css||failed;
  $('css').disabled=failed;
  document.body.dataset.ready='true';
}
function update(){if (!pending) pending=requestAnimationFrame(paint)}
window.addEventListener('resize',update);
$('lens').addEventListener('webglcontextlost',e=>{e.preventDefault();failed=true;update()});
$('lens').addEventListener('webglcontextrestored',()=>{failed=false;update()});
Promise.all(images.map(img=>img.decode())).then(update);

// Interaction is local. The reference contains no actual feed or external links.
const form=$('searchform'), query=$('query'), menu=$('options'), gear=$('settings');
const focusSearch=()=>{closeMenu();query.focus({preventScroll:true});query.select()};
form.addEventListener('submit',event=>{
  event.preventDefault();
  query.focus();
  const value=query.value.trim();
  $('status').textContent=value?'Search submitted for '+value:'Enter a search term';
  if(value)form.animate([{boxShadow:'0 0 1px white'},{boxShadow:'0 0 18px 3px #b8eeff'},{boxShadow:'0 0 12px #b3eeff9e'}],{duration:440});
});
document.querySelector('[data-action=search]').addEventListener('click',focusSearch);
document.querySelector('[data-action=home]').addEventListener('click',()=>{query.value=''; $('status').textContent='Home'});
form.addEventListener('click',e=>{if(e.target===form)query.focus()});
gear.setAttribute('aria-controls','options');
gear.setAttribute('aria-label','Glass settings');
gear.setAttribute('aria-expanded','false');
function placeMenu(){
  const rect=gear.getBoundingClientRect();
  const right=rect;
  menu.style.right=Math.max(6,innerWidth-right.right)+'px';
  menu.style.top=Math.max(5,Math.min(innerHeight-menu.offsetHeight-6,right.bottom+9))+'px';
}
function closeMenu(){
  menu.hidden=true;
  gear.setAttribute('aria-expanded','false');
}
function toggleMenu(){
  if(!menu.hidden){closeMenu();return}
  menu.hidden=false;
  gear.setAttribute('aria-expanded','true');
  placeMenu();
  $('grid').focus();
}
gear.addEventListener('click',toggleMenu);
document.addEventListener('pointerdown',e=>{if(!gear.contains(e.target)&&!menu.contains(e.target))closeMenu()});
menu.addEventListener('focusout',e=>{if(e.relatedTarget && !menu.contains(e.relatedTarget)&&e.relatedTarget!==gear)closeMenu()});
const switches=[['grid','check','wallpaper','checkerboard'],['css','css','renderer','css'],['solo','solo','view','pill']];
for(const [id,key,param,value] of switches) {
  const input=$(id);
  input.checked=state[key];
  input.addEventListener('change',()=>{
    state[key]=input.checked;
    if(state[key])params.set(param,value);else params.delete(param);
    const url=new URL(location.href);url.search=params;
    try{history.replaceState(null,'',url)}catch{}
    document.body.dataset.ready='false';
    update();
  });
}
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing)return;
  if(e.key==='Escape'){
    if(!menu.hidden){closeMenu();gear.focus()}
    else if(document.activeElement===query){
      e.preventDefault();
      if(!query.value) query.blur();
      else {query.value=''; $('status').textContent='Search cleared'}
    }
  } else if(document.activeElement!==query){
    if(e.key==='/'){e.preventDefault();focusSearch()}
    if(e.key===','){e.preventDefault();toggleMenu()}
    if(e.key==='b') $('grid').click();
    if(e.key==='c') $('css').click();
    if(e.key==='p') $('solo').click();
  }
});
