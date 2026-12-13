(() => {
  window.tracks = [
    {title: 'We Ride', duration: 236, plays: '21,734,620'},
    {title: 'Dem Haters', duration: 257, plays: '12,664,330'},
    {title: 'Final Goodbye', duration: 196, plays: '11,725,384'},
    {title: 'Break It Off', duration: 214, plays: '11,254,330'},
    {title: 'Crazy Little Thing Called Love', duration: 216, plays: '9,345,124'}
  ];
  const formatTime = t => Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
  const svg = (paths, size=48) => `<svg width="${size}" height="${size}" viewBox="0 0 48 48" aria-hidden="true" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">${paths}</svg>`;
  const dots = size => svg('<g fill="currentColor" stroke="none"><circle cx="8.5" cy="24" r="3.8"/><circle cx="24" cy="24" r="3.8"/><circle cx="39.5" cy="24" r="3.8"/></g>', size);
  const plus = svg('<path d="M8 24h32M24 7.5v33"/>');
  const clock = svg('<circle cx="24" cy="24" r="19"/><path d="M24 14v10l8 3"/>',36);
  const check = svg('<path d="M9.5 24.5L19 34l20-21" stroke-width="6.3" stroke-linecap="square"/>',22);
  const row = ({title,duration,plays},index) => `
    <div class="track-row${index===0?' active liked':''}" data-track="${index}" role="listitem">
      <button class="track-play" aria-label="Play ${title} by Rihanna">
        <span class="track-number"><span>${index+1}</span><span class="track-bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span></span>
        <span class="track-name">${title}</span>
        <span class="track-artist">Rihanna</span>
        <span class="track-plays">${plays}</span>
        <span class="track-time">${formatTime(duration)}</span>
      </button>
      <button class="track-save" aria-pressed="${index===0}" aria-label="Save ${title}"><span>${check}</span></button>
      <button class="track-menu" aria-label="More options for ${title}">${dots(40)}</button>
    </div>`;
  document.getElementById('album').innerHTML = `
    <div class="album-jewel">
      <img alt="Rihanna, A Girl Like Me" src="assets/images/album-cover.png" width="399" height="406">
    </div>
    <div class="album-type">Album</div>
    <h1 class="album-title">A Girl Like Me</h1>
    <div class="album-by"><img src="assets/images/artist-photo.png" alt="" width="61" height="61">Rihanna</div>
    <div class="album-about">2006 • 12 songs, 45 min 47 sec</div>
    <div class="album-actions">
      <button id="album-play" aria-label="Play album">${svg('<g fill="currentColor" stroke="none"><path class="album-play-icon" d="M8 3.5Q8 .5 11 2L45 21.9Q48.4 24 45 26L11 46Q8 47.5 8 44Z"/><path class="album-pause-icon" d="M8 5h11v38H8zM29 5h11v38H29z"/></g>')}</button>
      <button id="album-add" aria-label="Save album" aria-pressed="false">${plus}</button>
      <button id="album-download" aria-label="Download album" aria-pressed="false">${svg('<path d="M24 6.5v34M9 26l15 15 15-15"/>')}</button>
      <button id="album-more" aria-label="More album options">${dots(48)}</button>
    </div>
    <section class="album-table" aria-label="Songs on A Girl Like Me">
      <div class="album-columns" aria-hidden="true"><span>#</span><span>Title</span><span>Plays</span>${clock}</div>
      <div class="album-tracks" role="list">${tracks.map(row).join('')}</div>
    </section>
    <div class="album-rail" aria-hidden="true"></div>`;
})();
