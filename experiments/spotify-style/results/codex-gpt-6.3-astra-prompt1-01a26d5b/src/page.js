const img=(name,alt="")=>'<img src="'+art(name+'.png')+'" alt="'+alt+'" draggable="false">';
const button=(id,label,content=icon(id),attr='')=>'<button id="'+id+'" aria-label="'+label+'" '+attr+'>'+content+'</button>';
// Geometric lettering for the logo, separate from the album and UI type.
const wordmark=svg(
 paint('M21 10.8C17 7.7 13.7 6.7 10.1 7C5.1 7.4 4.8 12 11.3 13.4L15.9 14.6C21.5 16 24 18.9 24 23.3C24 29.4 19.5 33 12.3 33C7.8 33 3.4 31.8 0 28.4L3.7 23.5C7.4 26.8 10.3 27.6 14.1 27.4C19.5 27 19.4 22.1 14.2 21L9.3 19.6C3.6 18.2 1.2 15.5 1.2 10.9C1.2 5.1 5.9 1.4 12.2 1.4C17 1.4 20.8 2.6 24 5.6Z')+
 '<path fill="currentColor" fill-rule="evenodd" d="M26 9H32V11.8Q35 8.5 39.5 8.5C54.3 8.5 54.3 33 39.5 33Q35 33 32 29.9V40H26ZM38.2 14.1C29.7 14.1 29.7 27.4 38.2 27.4C46.7 27.4 46.7 14.1 38.2 14.1Z M64.7 8.5A12.4 12.25 0 1 0 64.71 8.5ZM64.7 14.1A6.35 6.7 0 1 0 64.71 14.1Z"/>'+
 paint('M81 3H87V9H93V14H87V24.7Q87 28.5 93 26.4V31.6C88.2 34.3 81 33.2 81 26V14H78V9H81ZM96 9H102V32.5H96ZM107 9Q107 -1.5 119 1.7V7Q113 5 113 9H123L129 25L135 9H141L132 32.7C129 40.7 124.5 41.6 118.2 38.8L120 34Q124.3 36.1 125.8 32L118 14H113V32.5H107V14H104V9Z')+dot(99,3.3,3.55),
 '0 0 141 41').replace('<svg ','<svg class="wordmark" ');
document.body.insertAdjacentHTML("afterbegin",`
<svg width="0" height="0" aria-hidden="true" style="position:absolute;width:0;height:0;pointer-events:none"><defs>
<linearGradient id="transport-light" x1="0" y1="0" x2="0" y2="1"><stop stop-color="white"/><stop offset=".43" stop-color="#fbfdff"/><stop offset=".7" stop-color="#d4e9f2"/><stop offset="1" stop-color="#e4f6ff"/></linearGradient>
<filter id="soft" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.05" result="diffused"/><feComposite in="SourceGraphic" in2="diffused" operator="arithmetic" k2=".70" k3=".30"/></filter>
</defs></svg>
<canvas id="glass" aria-hidden="true"></canvas>
<div id="stage">
 <header>
  ${button('brand','Spotify Home',icon('spotify')+wordmark)}
  ${button('back','Go back')}${button('forward','Go forward')}
  <label id="query">${icon('search')}<input type="text" id="search" autocomplete="off" spellcheck="false" aria-label="Search" placeholder="What do you want to play?"></label>
  ${button('upgrade','Upgrade',icon('sparkles')+'Upgrade')}
  ${button('bell','Notifications')}
  ${button('profile','Profile',img('profile-photo')+'<span>oceanic</span>'+icon('down'))}
  <div id="windows">${button('minimize','Minimize')}${button('maximize','Maximize')}${button('close','Close')}</div>
 </header>
 <aside id="sidebar" aria-label="Sidebar">
  <nav>${button('home','Home',icon('home')+'Home','class="active"')}${button('searchNav','Search',icon('search')+'Search')}${button('library','Your Library',icon('library')+'Your Library')}</nav>
  <section id="playlistRegion" aria-label="Playlists">
    <h2>Playlists</h2>${button('create','Create playlist',icon('plus'))}${button('collapse','Collapse playlists',icon('chevron'))}
    <div id="lists" tabindex="0" aria-label="Playlists" role="region"></div>
    <div class="scroll" id="listScroll"><i></i></div>
  </section>
 </aside>
 <main id="main">
  <section id="albumView" aria-label="A Girl Like Me">
    ${button('cover','Album artwork',img('album-cover','A Girl Like Me'))}
    <div id="kind">Album</div><h1>A Girl Like Me</h1>
    ${button('artist','Rihanna',img('artist-photo')+'Rihanna')}
    <div id="metadata">2006 • 12 songs, 45 min 47 sec</div>
    ${button('albumPlay','Play album')}${button('albumSave','Add album',icon('plus'))}
    ${button('download','Download album')}${button('albumMore','Album options',icon('more'),'aria-haspopup="menu"')}
    <div id="columns" aria-hidden="true"><span>#</span><span>Title</span><span>Plays</span>${icon('clock')}</div>
    <div id="tracks" tabindex="0" role="region" aria-label="Album tracks"></div>
    <div class="scroll" id="trackScroll"><i></i></div>
  </section>
  <section id="other" hidden></section>
 </main>
 <footer aria-label="Playback">
  ${button('nowCover','Now playing',img('now-playing-cover'))}${button('nowSong','Current song','We Ride')}${button('nowArtist','Current artist','Rihanna')}
  ${button('save','Save track')}${button('add','Add to playlist',icon('circledPlus'))}
  ${button('shuffle','Shuffle')}${button('prev','Previous')}${button('play','Play')}${button('next','Next')}${button('repeat','Repeat')}
  ${button('device','Connect to a device')}${button('mute','Mute')}${button('full','Fullscreen')}
  <span id="elapsed">0:42</span><input id="seek" type="range" aria-label="Playback position"><span id="duration">3:56</span>
  <input id="volume" type="range" aria-label="Volume">
 </footer>
</div>
<div id="bgMenu" role="dialog" aria-label="Background" hidden>
 <strong>Background</strong>
 <button id="chooseBg">Choose image or video…</button><button id="resetBg">Restore wallpaper</button>
 <input type="file" id="bgFile" accept="image/*,video/*" hidden>
</div>
<div id="bgError" role="status" hidden></div>
`);
document.getElementById("cover").style.setProperty("--album", "url(" + art("album-cover.png") + ")");
