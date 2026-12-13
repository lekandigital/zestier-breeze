// The album is a local demo. The clock and all library edits live in this tab.
(() => {
  const el = id => document.getElementById(id);
  const stage = el('stage'), seek = el('seek'), volume = el('volume');
  const rows = [...document.querySelectorAll('[data-track]')];
  const album = 'A Girl Like Me', artist = 'Rihanna';
  const cover = 'assets/images/now-playing-cover.png';
  const title = el('now-title'), search = el('search'), results = el('results'), options = el('options');
  const liked = new Set([0]), queue = [], history = [0];
  const playlists = [...document.querySelectorAll('[data-playlist]')].map((b,i) => ({
    name:b.querySelector('strong').textContent, img:b.querySelector('img').getAttribute('src'),
    songs:i===0?liked:new Set(), button:b
  }));
  let index=0, seconds=42, playing=true, running=false, previousTick=0;
  let lastVolume=74, cursor=0, messageTimer, releaseFocus;
  const pressed = id => el(id).getAttribute('aria-pressed')==='true';
  const press = (id,on) => el(id).setAttribute('aria-pressed',String(on));
  const time = x => Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0');
  const fill = input => input.style.setProperty('--fill',100*input.value/input.max+'%');
  const on = (id,fn) => el(id).addEventListener('click',fn);

  function notify(text){
    clearTimeout(messageTimer);
    el('notice').textContent=text;
    el('notice').hidden=false;
    messageTimer=setTimeout(()=>el('notice').hidden=true,2100);
  }
  function updatePosition(){
    seek.value=seconds;
    seek.style.removeProperty('--initial-offset');
    fill(seek);
    el('elapsed').textContent=time(seconds);
    seek.setAttribute('aria-valuetext',time(seconds)+' of '+time(+seek.max));
  }
  function run(play){
    playing=play;
    running=play;
    previousTick=performance.now();
    stage.classList.toggle('live',playing);
    el('play').classList.toggle('paused',!play);
    el('play').setAttribute('aria-label',play?'Pause':'Play');
    rows.forEach((row,i)=>{
      const label=(play&&i===index?'Pause ':'Play ')+tracks[i].title+' by '+artist;
      row.querySelector('.track-play').setAttribute('aria-label',label);
    });
    el('album-play').classList.toggle('playing',playing);
    el('album-play').setAttribute('aria-label',play?'Pause album':'Play album');
  }
  function syncLibrary(){
    press('like',liked.has(index));
    press('add',playlists.slice(1).some(list=>list.songs.has(index)));
    rows.forEach((row,i)=>{
      row.classList.toggle('active',i===index);
      row.classList.toggle('liked',liked.has(i));
      row.querySelector('.track-save').setAttribute('aria-pressed',liked.has(i));
    });
  }
  function select(i,remember=true){
    if(remember&&index!==i){
      history.splice(++cursor);
      history.push(i);
    }
    index=i;
    const track=tracks[index];
    title.textContent=title.title=track.title;
    title.classList.toggle('long',track.title.length>9);
    el('duration').textContent=time(track.duration);
    document.title=track.title+' • '+artist+' | Spotify Aero';
    seek.max=track.duration;
    seconds=0;
    updatePosition();
    syncLibrary();
    run(true);
  }
  function navigate(offset){
    const to=cursor+offset;
    if(to<0||to>=history.length){notify(offset<0?'No earlier tracks':'No later tracks');return}
    cursor=to;
    select(history[cursor],false);
  }
  function advance(step=1,automatic=false){
    if(automatic&&pressed('repeat'))return select(index);
    if(step===1&&queue.length)return select(queue.shift());
    if(pressed('shuffle')){
      if(step===-1&&cursor>0)return navigate(-1);
      step=1+Math.floor(Math.random()*(tracks.length-1));
    }
    select((index+step+tracks.length)%tracks.length);
  }
  // Keep the supplied opening pose until the listener uses a transport control.
  setInterval(()=>{
    if(!running)return;
    const now=performance.now();
    seconds+=(now-previousTick)/1000;
    previousTick=now;
    if(seconds>=+seek.max)advance(1,true);
    else updatePosition();
  },200);
  on('play',()=>run(!playing));
  on('album-play',()=>run(!running));
  on('prev',()=>advance(-1));
  on('next',()=>advance());
  on('back',()=>navigate(-1));
  on('forward',()=>navigate(1));
  seek.addEventListener('input',()=>{
    seconds=+seek.value;
    updatePosition();
    run(playing);
  });
  function gain(value){
    if(value>0)lastVolume=value;
    volume.value=value;
    fill(volume);
    press('mute',!value);
    volume.setAttribute('aria-valuetext',value+'%');
  }
  volume.oninput=()=>gain(+volume.value);
  on('mute',()=>gain(+volume.value?0:lastVolume));
  for(const id of ['shuffle','repeat','album-add']){
    on(id,()=>{
      press(id,!pressed(id));
      const label={shuffle:['Shuffle off','Shuffle on'],repeat:['Repeat off','Repeating this song'],'album-add':['Album removed from library','Album saved to library']};
      notify(label[id][+pressed(id)]);
    });
  }
  function toggleSong(i,list=playlists[0]){
    if(list.songs.has(i))list.songs.delete(i);
    else list.songs.add(i);
    syncLibrary();
    notify((list.songs.has(i)?'Added to ':'Removed from ')+list.name);
  }
  on('like',()=>toggleSong(index));
  on('add',()=>addTo(el('add'),index));
  rows.forEach((row,i)=>{
    row.querySelector('.track-play').onclick=()=>i===index?run(!running):select(i);
    row.querySelector('.track-save').onclick=()=>toggleSong(i);
    row.querySelector('.track-menu').onclick=e=>menu(e.currentTarget,tracks[i].title,[
      ['Play now',()=>select(i)], ['Play next',()=>{queue.push(i);notify('Added to queue')}],
      [liked.has(i)?'Remove from Liked Songs':'Save to Liked Songs',()=>toggleSong(i)],
      ['Add to playlist',()=>addTo(row.querySelector('.track-menu'),i)]
    ]);
  });

  // Menus are anchored in the same coordinate system as the glass so they also scale.
  function closeMenu(focus=false){
    options.hidden=true;
    if(focus&&releaseFocus){
      releaseFocus.focus({preventScroll:true});
      if(releaseFocus===search)hideSearch();
    }
  }
  function menu(anchor,heading,actions,copy=''){
    hideSearch();
    options.replaceChildren();
    const h=document.createElement('h2');
    h.id='panel-name';
    h.textContent=heading;
    options.append(h);
    if(copy){
      const p=document.createElement('p');p.textContent=copy;options.append(p);
    }
    for(const [label,fn] of actions){
      const button=document.createElement('button');
      button.textContent=label;
      button.onclick=()=>{closeMenu(true);fn()};
      options.append(button);
    }
    releaseFocus=anchor;
    options.hidden=false;
    positionMenu(anchor);
    options.querySelector('button')?.focus({preventScroll:true});
  }
  function positionMenu(anchor){
    const box=stage.getBoundingClientRect(), b=anchor.getBoundingClientRect(), zoom=box.width/2368;
    const x=(b.left-box.left)/zoom, y=(b.bottom-box.top)/zoom+14;
    options.style.left=Math.min(x,2336-options.offsetWidth)+'px';
    options.style.top=Math.max(34,y+options.offsetHeight>1720?(b.top-box.top)/zoom-options.offsetHeight-14:y)+'px';
  }
  function addTo(anchor,i){
    menu(anchor,'Add to playlist',playlists.map(list=>[
      (list.songs.has(i)?'✓  ':'')+list.name,()=>toggleSong(i,list)
    ]));
  }
  function showList(list){
    const anchor=list.button||el('library-link');
    const actions=Array.from(list.songs,i=>[tracks[i].title,()=>select(i)]);
    const song=index;
    if(!list.songs.has(song))actions.push(['Add “'+tracks[song].title+'”',()=>toggleSong(song,list)]);
    menu(anchor,list.name,actions,list.songs.size?'':'No songs added in this session.');
  }
  playlists.forEach(list=>list.button.onclick=()=>showList(list));
  function library(){
    const actions=playlists.map(list=>[list.name,()=>showList(list)]);
    if(pressed('album-add'))actions.unshift([album,()=>select(0)]);
    menu(el('library-link'),'Your Library',actions);
  }
  on('library-link',library);
  on('playlist-expand',library);
  on('playlist-add',()=>{
    const anchor=el('playlist-add');
    menu(anchor,'Create playlist',[]);
    const form=document.createElement('form');
    form.innerHTML='<input required maxlength="36" autocomplete="off" aria-label="Playlist name" placeholder="Playlist name"><button>Create</button>';
    const input=form.querySelector('input');
    form.onsubmit=e=>{
      e.preventDefault();
      if(!input.value.trim())return;
      playlists.push({name:input.value.trim(),img:cover,songs:new Set()});
      closeMenu();library();
    };
    options.append(form);
    positionMenu(anchor);
    input.focus();
  });
  on('album-more',()=>menu(el('album-more'),album,[
    ['Play album',()=>select(0)],['Queue album',()=>{queue.push(...tracks.map((_,i)=>i));notify('Album added to queue')}],
    [pressed('album-add')?'Remove from library':'Save album',()=>el('album-add').click()]
  ]));
  on('album-download',()=>{
    const list=tracks.map(t=>t.title+' — '+artist+'  '+time(t.duration)).join('\n');
    const link=document.createElement('a');
    link.href='data:text/plain;charset=utf-8,'+encodeURIComponent(album+' • '+artist+'\n\n'+list);
    link.download=album+' - track list.txt';link.click();notify('Downloaded demo track list');
  });
  el('album-download').setAttribute('aria-label','Download demo track list');
  on('device',()=>menu(el('device'),'Listening on',[['✓  This browser',()=>{}]],'Local playback simulation'));
  on('profile',()=>menu(el('profile'),'oceanic',[
    ['Your Library',library],
    [stage.classList.contains('grid')?'Show wallpaper':'Show checkerboard',()=>shortcut('g')],
    [stage.classList.contains('css-glass')?'Use WebGL':'Use CSS glass',()=>shortcut('c')]
  ]));
  on('bell',()=>menu(el('bell'),'Notifications',[['Dismiss',()=>{}]],'You’re all caught up.'));
  on('upgrade',()=>notify('Offline demo · Spotify Premium is unavailable'));
  async function toggleScreen(){
    try{
      if(document.fullscreenElement)await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    }catch{notify('Full screen is unavailable in this browser')}
  }
  document.addEventListener('fullscreenchange',()=>press('fullscreen',!!document.fullscreenElement));
  on('fullscreen',toggleScreen);
  on('maximize',toggleScreen);
  on('minimize',()=>{if(document.fullscreenElement)toggleScreen();else notify('Use your browser to minimize this window')});
  on('close-window',()=>{run(false);notify('Playback stopped · Close the tab to exit')});

  // Local, keyboard-accessible search. Text from a custom playlist is always a text node.
  let matches=[], active=0;
  search.setAttribute('role','combobox');
  search.setAttribute('aria-autocomplete','list');
  search.setAttribute('aria-controls','results');
  search.setAttribute('aria-expanded','false');
  function hideSearch(){
    results.hidden=true;
    search.setAttribute('aria-expanded','false');
    search.removeAttribute('aria-activedescendant');
  }
  function highlight(i){
    if(!matches.length)return;
    active=(i+matches.length)%matches.length;
    [...results.children].forEach((e,k)=>e.setAttribute('aria-selected',k===active));
    search.setAttribute('aria-activedescendant','result-'+active);
    results.children[active].scrollIntoView({block:'nearest'});
  }
  function choose(i){
    if(!matches[i])return;
    hideSearch();
    search.value='';
    search.blur();
    matches[i].pick();
  }
  function showSearch(){
    closeMenu();
    const query=search.value.trim().toLowerCase();
    const entries=[
      ...tracks.map(({title},i)=>({name:title,detail:'Song • '+artist,img:cover,pick:()=>select(i)})),
      {name:artist,detail:'Artist',img:'assets/images/artist-photo.png',pick:()=>menu(el('search'),artist,[[album,()=>select(0)],...tracks.map((t,i)=>[t.title,()=>select(i)])])},
      {name:album,detail:'Album • '+artist,img:cover,pick:()=>select(0)},
      ...playlists.map(list=>({name:list.name,detail:'Playlist',img:list.img,pick:()=>showList(list)}))
    ];
    matches=entries.filter(item=>item.name.toLowerCase().includes(query));
    if(!query)matches=matches.slice(0,7);
    results.replaceChildren();
    matches.forEach(({name,img,detail},i)=>{
      const b=document.createElement('button');
      b.id='result-'+i;b.setAttribute('role','option');b.tabIndex=-1;
      const image=new Image();image.src=img;image.alt='';
      const line=document.createElement('span');line.textContent=name;
      const meta=document.createElement('small');meta.textContent=detail;line.append(meta);
      b.append(image,line);b.onpointerdown=e=>e.preventDefault();b.onclick=()=>choose(i);
      results.append(b);
    });
    if(!matches.length){
      const empty=document.createElement('p');empty.textContent='No matches in your library';results.append(empty);
    }
    results.hidden=false;
    search.setAttribute('aria-expanded','true');
    search.removeAttribute('aria-activedescendant');
    highlight(0);
  }
  search.onfocus=search.oninput=showSearch;
  search.onclick=()=>{if(results.hidden)showSearch()};
  search.onblur=hideSearch;
  search.onkeydown=e=>{
    if(e.key==='Escape'){e.preventDefault();hideSearch();search.blur()}
    if(e.key==='Enter'&&!results.hidden){e.preventDefault();choose(active)}
    if(['ArrowUp','ArrowDown'].includes(e.key)){
      e.preventDefault();
      if(results.hidden)showSearch();
      else highlight(active+(e.key==='ArrowUp'?-1:1));
    }
  };
  on('search-link',()=>{search.focus();search.select()});
  for(const id of ['home-link','brand'])on(id,()=>{closeMenu();hideSearch();search.value='';});
  function shortcut(key){window.dispatchEvent(new CustomEvent('glass-mode',{detail:key}))}
  document.addEventListener('pointerdown',e=>{
    if(!options.contains(e.target))closeMenu();
    if(!results.contains(e.target)&&!e.target.closest('#search-box'))hideSearch();
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&!options.hidden)closeMenu(true);
    if(e.target.matches('input,textarea')||e.ctrlKey||e.altKey||e.metaKey)return;
    if(e.key==='/'&&!e.repeat){e.preventDefault();search.focus()}
    if(e.code==='Space'&&!e.target.closest('button')){e.preventDefault();if(!e.repeat)el('play').click()}
  });
})();
