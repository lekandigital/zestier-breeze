(async function start(){
  const $=id=>document.getElementById(id);
  const stage=$('stage'),menu=$('background-menu'),seek=$('seek'),picker=$('file');
  const images={};
  await Promise.all(Object.entries(imageData).map(async([key,data])=>{
    const img=new Image();img.src=data;images[key]=img;await img.decode();
  }));
  const renderer=createRenderer($('optics'),images);
  const tracks=window.TRACKS;
  const state={index:11,time:54,duration:166,playing:false,lyrics:true,repeat:false,shuffle:true,initial:true};
  const past=[],future=[];
  let bag=[],anchor=0,baseTime=54,drag=null,hover=0,down=0,railHover=false,dirty=true,changed=true;
  const textUI=window.createText($('content'),{select,seek:seekTime});
  function resize(){
    const s=Math.min(innerWidth/3840,innerHeight/2160);
    stage.style.transform='translate('+((innerWidth-3840*s)/2)+'px,'+((innerHeight-2160*s)/2)+'px) scale('+s+')';
    renderer.resize();dirty=true;
  }
  window.addEventListener('resize',resize);
  function watchDensity(){
    matchMedia('(resolution: '+devicePixelRatio+'dppx)').addEventListener('change',()=>{resize();watchDensity()},{once:true});
  }
  resize();watchDensity();
  function resetBag(){
    bag=tracks.map((_,i)=>i).filter(i=>i!==state.index);
    for(let i=bag.length-1;i>0;i--){
      const j=Math.floor(Math.random()*(i+1));[bag[i],bag[j]]=[bag[j],bag[i]];
    }
  }
  resetBag();
  function setAnchor(t,now=performance.now()){
    anchor=now;state.time=baseTime=t;
    changed=dirty=true;
  }
  function switchTo(i,t=0,now=performance.now()){
    state.index=i;state.duration=tracks[i].duration;state.initial=false;state.playing=true;
    setAnchor(t,now);
  }
  function select(i){
    if(state.index!==i)past.push(state.index);
    future.length=0;
    switchTo(i);resetBag();
  }
  function navigate(dir,over=0,now=performance.now()){
    let i;
    if(dir<0 && state.shuffle){
      // Walk backward into the far end of the shuffled deck if playback
      // started here. Going forward retraces those tracks in order.
      future.push(state.index);
      if(past.length)i=past.pop();
      else{
        if(!bag.length)resetBag();
        i=bag.shift();
      }
    }else{
      if(state.shuffle){
        past.push(state.index);
        if(future.length)i=future.pop();
        else{if(!bag.length)resetBag();i=bag.pop()}
      } else {
        i=(state.index+dir+tracks.length)%tracks.length;
      }
    }
    switchTo(i,over,now);
  }
  function clock(now){
    if(!state.playing||drag!==null)return;
    state.time=baseTime+Math.max(0,now-anchor)*.001;
    while(state.time>=state.duration){
      if(state.repeat)setAnchor(state.time%state.duration,now);
      else navigate(1,state.time-state.duration,now);
    }
    dirty=changed=true;
  }
  function toggle(){
    const now=performance.now();
    clock(now);state.initial=false;state.playing=!state.playing;
    setAnchor(state.time,now);
  }
  function seekTime(t){
    state.initial=false;
    setAnchor(Math.max(0,Math.min(state.duration,t)));
  }
  const pivot=54/166,measured=.35311;
  function mapFraction(f,a,b){
    return f<=a?f*b/a:b+(f-a)*(1-b)/(1-a);
  }
  function fraction(){
    const f=state.time/state.duration;
    return state.index===11?mapFraction(f,pivot,measured):f;
  }
  function seekAt(e){
    const rect=seek.getBoundingClientRect();
    const f=Math.max(0,Math.min(1,(e.clientX-rect.left)/rect.width));
    seekTime(state.duration*(state.index===11?mapFraction(f,measured,pivot):f));
  }
  seek.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return;
    seek.setPointerCapture(e.pointerId);drag=e.pointerId;seekAt(e);seek.focus({preventScroll:true});
  };
  seek.onpointermove=e=>{if(drag===e.pointerId)seekAt(e)};
  seek.onlostpointercapture=seek.onpointercancel=seek.onpointerup=e=>{
    if(drag!==e.pointerId)return;
    if(e.type==='pointerup')seekAt(e);
    drag=null;setAnchor(state.time);
  };
  seek.onpointerenter=()=>{railHover=true;dirty=true};
  seek.onpointerleave=()=>{railHover=false;dirty=true};
  seek.onkeydown=e=>{
    const step=e.shiftKey?10:5,t=state.time;
    const keys={Home:0,End:state.duration,ArrowRight:t+step,ArrowUp:t+step,ArrowLeft:t-step,ArrowDown:t-step,PageUp:t+15,PageDown:t-15};
    if(Object.hasOwn(keys,e.key)){e.preventDefault();seekTime(keys[e.key])}
  };
  const actions=[
    ()=>{state.shuffle=!state.shuffle;past.length=0;future.length=0;resetBag()},
    ()=>navigate(-1),toggle,()=>navigate(1),
    ()=>state.repeat=!state.repeat,
    ()=>state.lyrics=!state.lyrics
  ];
  const buttons=Array.from(document.querySelectorAll('#transport button'));
  buttons.forEach((b,i)=>{
    b.onclick=()=>{actions[i]();changed=dirty=true};
    b.onpointerenter=e=>{if(e.pointerType!=='touch')hover=i+1;dirty=true};
    b.onpointerleave=()=>{hover=0;dirty=true};
    b.onpointerdown=e=>{if(e.button===0){down=i+1;dirty=true}};
    b.onkeydown=e=>{if(['Enter',' '].includes(e.key)){down=i+1;dirty=true}};
  });
  for(const kind of ['pointerup','pointercancel','blur','keyup'])window.addEventListener(kind,()=>{if(down){down=0;dirty=true}});
  window.addEventListener('pointermove',()=>document.body.classList.add('moved'),{once:true});
  function timeLabel(t){return Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')}
  function attr(node,k,v){if(node.getAttribute(k)!==String(v))node.setAttribute(k,String(v))}
  function renderText(){
    textUI.update(state);
    attr($('play'),'aria-label',state.playing?'Pause':'Play');
    for(const [id,flag] of [['shuffle',state.shuffle],['repeat',state.repeat],['mic',state.lyrics]])attr($(id),'aria-pressed',flag);
    attr(seek,'aria-valuenow',state.time.toFixed(2));
    attr(seek,'aria-valuemax',state.duration);
    attr(seek,'aria-valuetext',timeLabel(state.time)+' of '+timeLabel(state.duration));
    changed=false;
  }
  // Only object URLs and playback elements allocated by this page are disposed.
  let active=images.background,release=()=>{},sequence=0,videoFrame=false,frameTicket,activeName='original',noticeTimer;
  let stalled=false,pending=false;
  function stalledMedia() {
    if(stalled||active===images.background)return;
    stalled=true;videoFrame=false;
    notice('The background stopped updating.');
    if(!pending)replace(images.background,'original').catch(()=>{});
  }
  function notice(msg){
    const n=$('notice');n.textContent=msg;n.hidden=false;
    clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>n.hidden=true,3000);
  }
  function waitMedia(el){
    if(el instanceof HTMLImageElement)return el.decode();
    if(el instanceof HTMLCanvasElement)return Promise.resolve();
    if(!(el instanceof HTMLVideoElement))throw new TypeError('Expected an image, canvas, or video element.');
    if(el.readyState>=2)return Promise.resolve();
    if(el.error)throw Error('Video could not load.');
    return new Promise((resolve,reject)=>{
      const finish=()=>{
        clearTimeout(timer);
        el.removeEventListener('loadeddata',finish);
        el.removeEventListener('error',finish);
        if(el.readyState>=2)resolve();else reject(Error('No video frame.'));
      };
      const timer=setTimeout(finish,15000);
      el.addEventListener('loadeddata',finish);el.addEventListener('error',finish);
    });
  }
  function watchVideo(){
    if(!stalled && active instanceof HTMLVideoElement && active.requestVideoFrameCallback){
      frameTicket=active.requestVideoFrameCallback(()=>{videoFrame=true;watchVideo()});
    }
  }
  async function replace(el,name='',dispose=()=>{}){
    const request=++sequence;
    pending=true;
    try{
      await Promise.all([waitMedia(el),name==='file'&&el instanceof HTMLVideoElement?el.play():undefined]);
      if(request!==sequence){dispose();return}
      renderer.install(el);
    } catch(e){
      dispose();
      if(request!==sequence)return;
      pending=false;
      if(stalled&&el!==images.background)replace(images.background,'original').catch(()=>{});
      throw e;
    }
    if(active instanceof HTMLVideoElement){
      active.cancelVideoFrameCallback?.(frameTicket);
      active.removeEventListener('error',stalledMedia);
    }
    if(el!==active){release();release=dispose}
    active=el;activeName=name;videoFrame=false;stalled=false;pending=false;
    if(active instanceof HTMLVideoElement)active.addEventListener('error',stalledMedia);
    watchVideo();
    dirty=true;draw(false);
  }
  window.setAeroBackground=el=>replace(el);
  async function loadFile(file){
    if(!file)return;
    const url=URL.createObjectURL(file);
    const video=file.type.startsWith('video/')||/\.(mp4|webm|m4v|mov|ogv)$/i.test(file.name);
    const el=video?document.createElement('video'):new Image();
    const cleanup=()=>{
      if(video){el.pause();el.removeAttribute('src');el.load()}
      URL.revokeObjectURL(url);
    };
    if(video){el.muted=true;el.loop=true;el.playsInline=true}
    el.src=url;
    try{
      await replace(el,'file',cleanup);
    }catch{notice('Unable to open that file. Try another image or video.')}
  }
  window.addEventListener('dragover',e=>{e.preventDefault();e.dataTransfer.dropEffect='copy'});
  window.addEventListener('drop',e=>{e.preventDefault();if(menu.open)menu.close();loadFile(e.dataTransfer.files[0])});
  picker.onchange=()=>{loadFile(picker.files[0]);picker.value=''};
  $('choose').onclick=()=>{menu.close();picker.click()};
  function preset(name){
    if(name==='original')return images.background;
    const c=document.createElement('canvas');c.width=1600;c.height=900;
    const ctx=c.getContext('2d');
    if(name==='color'){
      const g=ctx.createLinearGradient(0,0,1600,900);
      ['#ff2b3b','#ffde23','#07feed','#4b01e4'].forEach((s,i)=>g.addColorStop(i/3,s));ctx.fillStyle=g;
    }else ctx.fillStyle=name;
    ctx.fillRect(0,0,1600,900);
    const img=new Image();img.src=c.toDataURL();return img;
  }
  const choices=Array.from(menu.querySelectorAll('button'));
  menu.querySelector('.original').style.backgroundImage='url("'+images.background.src+'")';
  for(const b of choices.slice(0,-1))b.onclick=()=>{
    menu.close();replace(preset(b.dataset.bg),b.dataset.bg).catch(()=>notice('Background unavailable.'));
  };
  let restoreFocus;
  function openMenu(){
    restoreFocus=document.activeElement;
    for(const b of choices.slice(0,-1))b.setAttribute('aria-pressed',b.dataset.bg===activeName);
    menu.showModal();
    (choices.find(b=>b.dataset.bg===activeName)||choices[0]).focus();
  }
  menu.onclose=()=>{if(restoreFocus?.isConnected)restoreFocus.focus({preventScroll:true})};
  menu.onclick=e=>{
    const r=menu.getBoundingClientRect();
    if(e.target===menu&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))menu.close();
  };
  window.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey)return;
    if(e.key.toLowerCase()==='b'&&!e.repeat){e.preventDefault();if(menu.open)menu.close();else openMenu();return}
    if(menu.open){
      const i=choices.indexOf(document.activeElement),n=choices.length;
      const next={ArrowDown:(i+1)%n,ArrowRight:(i+1)%n,ArrowUp:(i+n-1)%n,ArrowLeft:(i+n-1)%n,Home:0,End:n-1};
      if(Object.hasOwn(next,e.key)){e.preventDefault();choices[next[e.key]].focus()}
      return;
    }
    if((e.target===document.body||buttons.includes(e.target))&&['ArrowLeft','ArrowRight'].includes(e.key)){
      e.preventDefault();seekTime(state.time+(e.key==='ArrowLeft'?-5:5));return;
    }
    if(e.code==='Space'&&!e.repeat&&(e.target===document.body||e.target===seek)){e.preventDefault();toggle()}
  });
  function draw(refresh){
    if(changed)renderText();
    renderer.draw({
      uControl:[+(state.initial||state.playing),+state.shuffle,+state.repeat,+state.lyrics],
      uRail:[fraction(),+(railHover||drag!==null)],uHover:[hover,down]
    },dirty,refresh);
    dirty=false;
  }
  function frame(now){
    clock(now);
    const refresh=!stalled&&(active instanceof HTMLCanvasElement || (active instanceof HTMLVideoElement && active.readyState>=2 && (videoFrame||!active.requestVideoFrameCallback)));
    videoFrame=false;
    try{if(dirty||refresh)draw(refresh)}
    catch(e){if(!refresh)throw e;stalledMedia()}
    requestAnimationFrame(frame);
  }
  draw(false);await document.fonts.ready;
  stage.style.visibility='visible';
  document.documentElement.dataset.ready='true';
  requestAnimationFrame(frame);
})().catch(e=>{
  console.error(e);
  const note=document.getElementById('notice');note.textContent=e.message;note.hidden=false;
});
