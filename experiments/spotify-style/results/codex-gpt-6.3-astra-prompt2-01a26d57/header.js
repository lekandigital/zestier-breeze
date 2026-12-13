(() => {
  const svg = (w,h,body,stroke=4) =>
    `<svg aria-hidden="true" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" stroke="currentColor" stroke-width="${stroke}" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
  const arrow = svg(36,36,'<path d="M17 6 5 18l12 12M6 18h24"/>');
  const magnify = svg(48,48,'<circle cx="21.1" cy="21" r="17.2"/><path d="M33.5 33.5 43.5 44"/>',5.3);
  const home = svg(48,48,'<path fill="currentColor" stroke="none" d="M2.5 17Q2.5 14 5 12.5L22 1.8Q24.5.3 27 2l17 11q2 1.4 2 4V45q0 2.7-2.5 2.7H32.3Q30 47.7 30 45V33.5q0-2.4-2-2.4h-7.6q-2 0-2 2.4V45q0 2.7-2.4 2.7H5q-2.5 0-2.5-2.7Z"/>');
  const library = svg(48,48,`<defs><linearGradient id="book" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#ebffff"/><stop offset=".5" stop-color="#a5d8f6"/><stop offset="1" stop-color="#ebffff"/></linearGradient></defs>
    <path d="M5.5 5.5V43M18.2 5.5V43" stroke-width="5.5"/><path fill="url(#book)" stroke-width="1.6" d="M29 5.4q0-2.7 2.6-1.5l12 7.1q2.4 1.3 2.4 4v28q0 2-2 2H31q-2 0-2-2Z"/>`);
  const pin = svg(26,26,'<path fill="#39dd37" stroke="none" d="m15.8 1 8.8 8.9-6.3 4.8L16 22.9l-5.1-5.2L1 25l7.2-9.7-6-5.4 8.6-2.2Z"/>');
  const sparkles = svg(39,40,`<path fill="#f2e787" stroke="none" d="M9 1 11 6.1 16 8 11 9.8 9 15l-1.7-5L2 8l5.3-2ZM31 4l1.9 5.7 6.1 2.1-6.1 2.1L31 20l-2-6.1-6-2.1 6-2.1Z"/><path fill="#f7e56b" stroke="none" d="M19 11c2.7 10.4 3 10.9 13.4 13.8C22.1 27.6 21.5 28 19 38.6 16.2 28.2 15.6 27.4 5.7 24.8 15.6 22 16.2 21.3 19 11Z"/>`);
  const bell = svg(38,40,'<path d="M5 29.5 10 21v-6q0-9 9.5-9T29 15v6l5 8.5ZM16 30v1.7a3.6 3.6 0 0 0 7.2 0V30"/>',3.7);
  const wordmark = svg(69,70,'<path d="M14.8 24.5Q38 18.7 55.7 27.5" stroke-width="6.3"/><path d="M16.3 35.6Q34.2 30.4 51.8 39.3" stroke-width="5"/><path d="M17.5 45.8Q34.1 41.3 48.5 48.7" stroke-width="4.5"/>');
  // Use the native cover positions. Slight variations in the row heights are intentional.
  const rows = [
    ['Liked Songs', 'liked-songs', '1,338 songs', 49, 567, 596, 644.5],
    ['Discover Weekly', 'discover-weekly', 'Spotify', 49, 701, 731, 780],
    ['Chill Vibes', 'chill-vibes', 'oceanic', 50, 837, 867, 915],
    ['Workout', 'workout', 'oceanic', 49, 974, 1002, 1052],
    ['2000s Hits', '2000s-hits', 'Spotify', 49, 1108, 1138.5, 1186.5],
    ['Focus Flow', 'focus-flow', 'Spotify', 49, 1241, 1271.5, 1319.5],
    ['Summer Drive', 'summer-drive', 'oceanic', 49, 1377, 1405, 1455]
  ];
  document.getElementById('chrome').innerHTML = `
    <header id="toolbar">
      <button id="brand">${wordmark}Spotify</button>
      <button class="pill" id="back" aria-label="Back">${arrow}</button>
      <button class="pill" id="forward" aria-label="Forward">${arrow}</button>
      <label class="pill" id="search-box">${magnify}<input id="search" type="search" aria-label="Search for music" placeholder="What do you want to play?" autocomplete="off" spellcheck="false"></label>
      <button class="pill" id="upgrade">${sparkles}Upgrade</button>
      <button class="pill" id="bell" aria-label="Notifications">${bell}</button>
      <button class="pill" id="profile"><img src="assets/images/profile-photo.png" alt="">oceanic${svg(31,21,'<path d="M4 6 15.5 16.5 27 6"/>')}</button>
      <div id="window-actions">
        <button id="minimize" aria-label="Minimize">${svg(32,24,'<rect x="3" y="11.3" height="8.8" width="26.5" fill="white"/>',1.4)}</button>
        <button id="maximize" aria-label="Maximize">${svg(32,24,'<path fill-rule="evenodd" fill="white" d="M2 -4h28v25H2Zm7 9v9h14V5Z"/>',1.4)}</button>
        <button id="close-window" aria-label="Close">${svg(30,24,'<path fill="white" d="M0-4h8l7 8 7-8h8L19 8.5l9 11.3h-8.3L15 14l-5 5.8H2L11 8.5Z"/>',1.5)}</button>
      </div>
    </header>
    <aside id="sidebar" aria-label="Sidebar">
      <nav>
        <button id="home-link">${home}Home</button>
        <button id="search-link">${magnify}Search</button>
        <button id="library-link">${library}Your Library</button>
      </nav>
      <section id="playlists" aria-label="Playlists">
        <h2>Playlists</h2>
        <button id="playlist-add" aria-label="Create playlist">${svg(30,30,'<path d="M4.5 15h21M15 4.5v21"/>',3.6)}</button>
        <button id="playlist-expand" aria-label="Show all playlists">${svg(30,30,'<path d="m9 4.5 10.7 10.6L9 25.6"/>',3.3)}</button>
        ${rows.map(([name, slug, sub, x, y, title, detail], i) => `
          <button data-playlist="${i}" style="top:${y-469-7}px">
            <img style="left:${x-43}px" src="assets/images/playlist-${slug}.png" alt="">
            <strong style="top:${title-y-11}px">${name}</strong>
            <span style="top:${detail-y-11}px">${i ? '' : pin}Playlist<i aria-hidden="true"></i>${sub}</span>
          </button>`).join('')}
        <div class="playlist-scroll" aria-hidden="true"></div>
      </section>
    </aside>`;
})();
