(() => {
 const $=s=>document.getElementById(s),menu=$('bgMenu'),file=$('bgFile');
 let prev,alertTimeout;
 const original=new Image();original.src=wallpaper;
 let initializing=true;
 async function start(){
   if(!initializing)return;
   try{
    await Promise.all([window.setAeroBackground(original),...Array.from(document.images,im=>im.decode()),document.fonts.ready,document.fonts.load("750 123px Inter"),document.fonts.load("550 28px Albert"),document.fonts.load("675 29px Figtree"),document.fonts.load('700 125px "Aero Title"')]);
    document.body.classList.add('ready');initializing=false;window.syncGlass();
   }catch(e){
    if(!$('glass').getContext('webgl2').isContextLost())throw e;
   }
 }
 $('glass').addEventListener('webglcontextrestored',()=>{if(initializing)start().catch(showError)});
 function hide(){
  if(menu.hidden)return;
  menu.hidden=true;
  if(prev&&prev.isConnected)prev.focus({preventScroll:true})
 }
 function showError(err){
  $('bgError').textContent='Could not load that background. Try a different image or video.';
  $('bgError').hidden=false;clearTimeout(alertTimeout);alertTimeout=setTimeout(()=>$('bgError').hidden=true,3800);
 }
 async function fromFile(f){
  if(!f)return;
  hide();
  const url=URL.createObjectURL(f);
  let el,isMovie=f.type.startsWith('video/')||/\.(mp4|mov|mkv|webm|ogv|avi|m4v)$/i.test(f.name);
  if(isMovie){
    el=document.createElement('video');el.muted=true;el.playsInline=true;el.loop=true;el.autoplay=true;
  }else el=new Image();
  el.src=url;
  if(isMovie)el.play().catch(()=>{});
  try{ await window.useSource(el,()=>{if(isMovie){el.pause();el.removeAttribute('src');el.load()}URL.revokeObjectURL(url)}) }
  catch(e){showError(e)}
 }
 $('chooseBg').onclick=()=>file.click();
 $('resetBg').onclick=()=>{hide();window.setAeroBackground(original).catch(showError)};
 file.onchange=()=>{fromFile(file.files[0]);file.value=''};
 document.addEventListener('pointerdown',e=>{if(!menu.contains(e.target))hide()},true);
 document.addEventListener('keydown',e=>{
   if(!menu.hidden&&e.key==='Escape'){hide();e.preventDefault();e.stopImmediatePropagation();return}
   if(e.defaultPrevented||e.repeat||e.isComposing||e.altKey||e.ctrlKey||e.metaKey||e.target.isContentEditable||e.target.closest('input:not([type=range]),textarea,select,[contenteditable=true]'))return;
   if(e.key.toLowerCase()==='b'){
     e.preventDefault();
     if(!menu.hidden)hide();
     else{prev=document.activeElement;menu.hidden=false;$('chooseBg').focus({preventScroll:true})}
   }
 },true);
 document.addEventListener('focusin',e=>{if(!menu.hidden&&!menu.contains(e.target)){menu.hidden=true}});
 addEventListener('dragover',e=>{e.preventDefault();if(e.dataTransfer)e.dataTransfer.dropEffect='copy'});
 addEventListener('drop',e=>{e.preventDefault();fromFile(e.dataTransfer.files[0])});
 start().catch(e=>{console.error(e);showError(e)});
})();
