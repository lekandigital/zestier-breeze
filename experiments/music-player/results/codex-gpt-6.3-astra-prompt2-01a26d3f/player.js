const options = new URLSearchParams(location.search);
const body = document.body;
let checker = options.get('wallpaper') === 'checkerboard';
let fallback = options.get('glass') === 'css';
let lyrics = true;
const byID = (id) => document.getElementById(id);
function icon(id, name = id) {
  if (window.glyph) byID(id).querySelector('span').innerHTML = glyph(name);
}
for (const button of document.querySelectorAll('button span')) icon(button.parentElement.id);
let glass,
  generation = 0,
  lost = false;
const canvas = document.querySelector('canvas');
const shift = [0, 0];
function gridScale() {
  return Math.max(innerWidth / 1535, innerHeight / 1024);
}

async function draw() {
  const token = ++generation;
  if (!innerWidth || !innerHeight) return;
  document.documentElement.style.setProperty('--scale', Math.min(innerWidth / 3840, innerHeight / 2160));
  body.classList.toggle('checker', checker);
  body.style.backgroundPosition = checker
    ? shift.map((v) => 'calc(50% + ' + v * gridScale() + 'px)').join(' ')
    : '';
  if (!fallback && !lost) {
    try {
      glass ??= createGlass(canvas);
      await glass.render(checker, lyrics, shift);
    } catch (error) {
      console.warn('Switching to CSS glass', error);
      fallback = true;
    }
  }
  if (token !== generation) return;
  const useCSS = fallback || lost;
  body.classList.toggle('css', useCSS);
  canvas.hidden = useCSS;
  body.dataset.renderer = useCSS ? 'css' : 'webgl';
  body.dataset.wallpaper = checker ? 'checkerboard' : 'background';
}
canvas.addEventListener('webglcontextlost', (event) => {
  event.preventDefault();
  lost = true;
  draw();
});
canvas.addEventListener('webglcontextrestored', () => {
  lost = false;
  requestAnimationFrame(draw);
});
let requested = false;
function invalidate() {
  if (requested) return;
  requested = true;
  requestAnimationFrame(() => {
    requested = false;
    draw();
  });
}
window.addEventListener('resize', invalidate);
window.addEventListener('keydown', (event) => {
  if (event.ctrlKey || event.altKey || event.metaKey || event.repeat) return;
  if (event.code === 'KeyC') {
    checker = !checker;
    shift.fill(0);
    draw();
  }
  if (event.code === 'KeyG') {
    fallback = !fallback;
    draw();
  }
});

// Drag the diagnostic grid through the glass while the HTML stays still.
let drag = null;
body.addEventListener('pointerdown', (event) => {
  if (!checker || event.button !== 0 || event.target.closest('input, button')) return;
  drag = { id: event.pointerId, x: event.clientX, y: event.clientY, origin: shift.slice() };
  body.setPointerCapture(drag.id);
  body.classList.add('dragging');
});
body.addEventListener('pointermove', (event) => {
  if (!checker || drag?.id !== event.pointerId) return;
  shift[0] = (drag.origin[0] + (event.clientX - drag.x) / gridScale()) % 32;
  shift[1] = (drag.origin[1] + (event.clientY - drag.y) / gridScale()) % 32;
  invalidate();
});
body.addEventListener('lostpointercapture', () => {
  drag = null;
  body.classList.remove('dragging');
});
draw();

// The two upper rows are occluded by the cover. Keep only legible fragments.
const tracks = [
  { number: 9, title: '…ogs', seconds: 105 },
  { number: 10, title: 'forces', seconds: 64 },
  { number: 11, title: 'harvest sky', seconds: 233 },
  { number: 12, title: 'want to wanna come back', seconds: 166 },
  { number: 13, title: 'blade bird', seconds: 198 },
];
const format = (seconds) =>
  Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0');
const trackList = byID('tracks'),
  seek = byID('seek');
let current = 3,
  playing = true,
  repeat = false,
  shuffle = true;
let order = [1, 0, 2, 3, 4],
  seconds = 54,
  start = null;
let snapshot = true;
for (const [i, track] of tracks.entries()) {
  const row = document.createElement('button');
  row.className = 'track';
  row.style.top = i * 216 - 26.5 + 'px';
  row.innerHTML =
    '<b class="number">' +
    track.number +
    '</b><b class="name">' +
    track.title +
    '</b><i class="artist">Oklou</i><i class="length">' +
    format(track.seconds) +
    '</i>';
  if (i === 0) row.querySelector('.name').style.left = '419.3px';
  row.onclick = () => select(i, true);
  trackList.append(row);
}
function updateTime() {
  const duration = tracks[current].seconds;
  seek.max = duration;
  seek.value = Math.floor(seconds);
  byID('elapsed').textContent = format(seconds);
  byID('duration').textContent = format(duration);
  seek.setAttribute('aria-valuetext', format(seconds) + ' of ' + format(duration));
  // The drawn initial fill and displayed timestamp differ in the mockup.
  byID('rail').style.setProperty('--played', (snapshot ? 35.32 : (100 * seconds) / duration) + '%');
}
function updateTrack() {
  for (const [i, el] of [...trackList.children].entries()) el.setAttribute('aria-current', i === current);
  byID('title').textContent = tracks[current].title;
  byID('verse').hidden = current !== 3;
  byID('unavailable').hidden = current === 3;
  updateTime();
}
function play(value) {
  playing = value;
  snapshot = false;
  if (playing && seconds >= tracks[current].seconds) seconds = 0;
  start = playing ? performance.now() - seconds * 1000 : null;
  byID('pause').setAttribute('aria-label', playing ? 'Pause' : 'Play');
  icon('pause', playing ? 'pause' : 'play');
  updateTime();
}
function select(i, value = playing) {
  current = i;
  seconds = 0;
  play(value);
  updateTrack();
}
function skip(delta) {
  select(order[(order.indexOf(current) + delta + order.length) % order.length]);
}
function updateClock() {
  if (!playing || start === null) return;
  seconds = (performance.now() - start) / 1000;
  if (seconds >= tracks[current].seconds) {
    if (repeat) select(current);
    else if (current === order[order.length - 1]) {
      seconds = tracks[current].seconds;
      play(false);
    } else skip(1);
  } else updateTime();
}
setInterval(updateClock, 125);
byID('pause').onclick = () => play(!playing);
byID('previous').onclick = () => skip(-1);
byID('next').onclick = () => skip(1);
byID('repeat').onclick = () => {
  byID('repeat').setAttribute('aria-pressed', (repeat = !repeat));
  if (snapshot) play(true);
};
byID('shuffle').onclick = () => {
  byID('shuffle').setAttribute('aria-pressed', (shuffle = !shuffle));
  order = tracks.map((_, i) => i);
  if (shuffle) {
    order.splice(current, 1);
    for (let i = order.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    order.unshift(current);
  }
  if (snapshot) play(true);
};
seek.oninput = () => {
  seconds = Number(seek.value);
  snapshot = false;
  start = playing ? performance.now() - seconds * 1000 : null;
  updateTime();
};
byID('mic').onclick = () => {
  byID('mic').setAttribute('aria-pressed', (lyrics = !lyrics));
  byID('lyrics').hidden = !lyrics;
  draw();
};
document.addEventListener('keydown', (e) => {
  if (e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.code === 'Space' && e.target.tagName !== 'BUTTON') {
    e.preventDefault();
    if (!e.repeat) play(!playing);
  } else if (e.target !== seek && ['ArrowLeft', 'ArrowRight'].includes(e.code)) {
    e.preventDefault();
    seek.value = seconds + (e.code === 'ArrowLeft' ? -5 : 5);
    seek.oninput();
  }
});
updateTrack();
