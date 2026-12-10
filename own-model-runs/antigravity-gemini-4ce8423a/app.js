const root = document.documentElement;
const params = new URLSearchParams(location.search);
const scene = document.querySelector('.scene');
const search = document.querySelector('.search');
const field = search.elements.q;
const result = search.querySelector('output');

let background = params.get('background') === 'checkerboard' ? 'checkerboard' : 'wallpaper';
let forceCSS = params.get('renderer') === 'css';
let engine;
let pendingEngine;
let renderTicket = 0;

root.dataset.background = background;

const NAV_ITEMS = [
  { id: 'i-home', label: 'Home', top: 99 },
  { id: 'i-search', label: 'Search', top: 157 },
  { id: 'i-bell', label: 'Notifications', top: 213 },
  { id: 'i-mail', label: 'Messages', top: 269 },
  { id: 'i-grok', label: 'Explore', top: 324.5 },
  { id: 'i-bookmark', label: 'Bookmarks', top: 382 },
  { id: 'i-list', label: 'Lists', top: 437.5 },
  { id: 'i-people', label: 'Communities', top: 492.5 },
  { id: 'i-x', label: 'Premium', top: 548 },
  { id: 'i-user', label: 'Profile', top: 602.5 },
  { id: 'i-more', label: 'More', top: 657.5 },
];

const navLinks = scene.querySelector('.nav-links');
const activePill = scene.querySelector('.nav-active-pill');
navLinks.innerHTML = NAV_ITEMS.map(
  (item, idx) =>
    `<button type="button" data-idx="${idx}" aria-label="${item.label}" style="top: calc(${item.top} * var(--u))">
       <svg aria-hidden="true"><use href="#${item.id}"/></svg>
     </button>`
).join('');
navLinks.firstElementChild.setAttribute('aria-current', 'page');

navLinks.addEventListener('click', (event) => {
  const btn = event.target.closest('button');
  if (!btn) return;
  if (btn.getAttribute('aria-label') === 'Search') {
    field.focus();
    return;
  }
  navLinks.querySelector('[aria-current]')?.removeAttribute('aria-current');
  btn.setAttribute('aria-current', 'page');
  const idx = Number(btn.dataset.idx);
  const top = NAV_ITEMS[idx].top - 6;
  activePill.style.top = `calc(${top} * var(--u))`;
  schedulePaint();
});

const COMPOSE_TOOLS = [
  { id: 'c-image', label: 'Add image' },
  { id: 'c-gif', label: 'Add GIF' },
  { id: 'c-poll', label: 'Add poll' },
  { id: 'c-smile', label: 'Add emoji' },
  { id: 'c-cal', label: 'Schedule post' },
  { id: 'c-pin', label: 'Add location' },
];
scene.querySelector('.compose-actions').innerHTML = COMPOSE_TOOLS.map(
  (t) =>
    `<button type="button" aria-label="${t.label}">
       <svg aria-hidden="true"><use href="#${t.id}"/></svg>
       ${t.badge ? `<span class="gif-badge" aria-hidden="true">${t.badge}</span>` : ''}
     </button>`
).join('');

// Feed rows sized to exact measured divider, avatar, and action positions in reference.png:
// Feed top = 271. Dividers at 408, 577, 790. Feed height = 729.
const FEED_ROWS = [
  { top: 0, height: 137, avTop: 21, avSize: 60, moreTop: 23.5, actBot: 16.5 },
  { top: 137, height: 169, avTop: 17, avSize: 60, moreTop: 19.5, actBot: 14.8 },
  { top: 306, height: 213, avTop: 18, avSize: 60, moreTop: 20.5, actBot: 14.2 },
  { top: 519, height: 210, moreTop: 18, compact: true },
];
const POST_ACTIONS = [
  { id: 'f-reply', label: 'Reply' },
  { id: 'f-repost', label: 'Repost', toggle: true },
  { id: 'f-heart', label: 'Like', toggle: true },
  { id: 'f-bars', label: 'Views' },
  { id: 'f-share', label: 'Share' },
];
scene.querySelector('.feed').innerHTML = FEED_ROWS.map(
  (row, idx) => `
  <article class="post-row" aria-label="Post ${idx + 1}" style="top: calc(${row.top} * var(--u)); height: calc(${row.height} * var(--u)); --av-top: ${row.avTop ?? 21}; --av-size: ${row.avSize ?? 62}; --more-top: ${row.moreTop}; --act-bot: ${row.actBot ?? 15.5}">
    ${row.compact ? '' : `<span class="post-avatar" data-glass="avatarRing" aria-hidden="true"></span>`}
    <button class="row-more" type="button" aria-label="More options for post ${idx + 1}">
      <svg aria-hidden="true"><use href="#dots"/></svg>
    </button>
    ${
      row.compact
        ? ''
        : `<div class="post-actions">${POST_ACTIONS.map(
            (a) =>
              `<button type="button" aria-label="${a.label}" ${a.toggle ? 'aria-pressed="false"' : ''}>
                 <svg aria-hidden="true"><use href="#${a.id}"/></svg>
               </button>`
          ).join('')}</div>`
    }
  </article>`
).join('');

// Sidebar rows sized to exact measured divider & dot positions in reference.png:
const SIDE_ROWS = [
  { top: 0, height: 100 },
  { top: 100, height: 107.5 },
  { top: 207.5, height: 105.5 },
  { top: 313, height: 129 },
];
scene.querySelector('.side-rows').innerHTML = SIDE_ROWS.map(
  (row, idx) => `
  <div class="side-row" style="top: calc(${row.top} * var(--u)); height: calc(${row.height} * var(--u))">
    <button type="button" aria-label="More options for explore item ${idx + 1}">
      <svg aria-hidden="true"><use href="#dots"/></svg>
    </button>
  </div>`
).join('');

scene.querySelectorAll('.post-actions button[aria-pressed]').forEach((btn) => {
  btn.addEventListener('click', () => {
    btn.setAttribute('aria-pressed', String(btn.getAttribute('aria-pressed') !== 'true'));
  });
});

const textarea = scene.querySelector('textarea');
scene.querySelector('.compose-pill').addEventListener('click', () => textarea.focus());
scene.querySelector('.post-pill').addEventListener('click', () => {
  textarea.value = '';
  textarea.focus();
});

search.addEventListener('submit', (event) => {
  event.preventDefault();
  const query = field.value.trim();
  const matches = query
    ? NAV_ITEMS.filter((item) => item.label.toLowerCase().includes(query.toLowerCase()))
    : [];
  if (matches.length) {
    result.textContent = `Found in navigation: ${matches.map((m) => m.label).join(', ')}.`;
  } else {
    result.textContent = query ? `No matching navigation items for “${query}”.` : 'Type to search navigation.';
  }
  result.hidden = false;
});
field.addEventListener('input', () => {
  result.hidden = true;
});
search.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') result.hidden = true;
});

const gearBtn = scene.querySelector('.gear-btn');
const settings = scene.querySelector('.settings');
const checkerboardInput = settings.querySelector('[name="checkerboard"]');
const fallbackInput = settings.querySelector('[name="fallback"]');
checkerboardInput.checked = background === 'checkerboard';
fallbackInput.checked = forceCSS;

function toggleSettings(show) {
  settings.hidden = !show;
  gearBtn.setAttribute('aria-expanded', String(show));
}

gearBtn.addEventListener('click', () => toggleSettings(settings.hidden));
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && !settings.hidden) {
    toggleSettings(false);
    gearBtn.focus();
  }
});

settings.addEventListener('change', () => {
  background = checkerboardInput.checked ? 'checkerboard' : 'wallpaper';
  forceCSS = fallbackInput.checked;
  root.dataset.background = background;

  const url = new URL(location.href);
  if (checkerboardInput.checked) url.searchParams.set('background', 'checkerboard');
  else url.searchParams.delete('background');
  if (fallbackInput.checked) url.searchParams.set('renderer', 'css');
  else url.searchParams.delete('renderer');
  history.replaceState(null, '', url);
  updateGlass();
});

const canvas = scene.querySelector('canvas.glass-canvas');
canvas.addEventListener('webglcontextlost', (event) => {
  event.preventDefault();
  ++renderTicket;
  root.dataset.renderer = 'css';
});
canvas.addEventListener('webglcontextrestored', updateGlass);

let resizeTimer;
window.addEventListener('resize', () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(schedulePaint, 60);
});

function schedulePaint() {
  if (forceCSS || !engine) return;
  engine.paint(background).catch(() => {
    root.dataset.renderer = 'css';
  });
}

async function updateGlass() {
  const ticket = ++renderTicket;
  if (forceCSS) {
    root.dataset.renderer = 'css';
    return;
  }
  try {
    pendingEngine ??= import('./glass-engine.js').then((m) => m.createGlassEngine(scene));
    engine = await pendingEngine;
    if (ticket !== renderTicket) return;
    await engine.paint(background);
    if (ticket === renderTicket) {
      root.dataset.renderer = 'webgl';
    }
  } catch (err) {
    if (ticket === renderTicket) {
      root.dataset.renderer = 'css';
    }
    console.warn('Switched to CSS fallback:', err.message);
  }
}

updateGlass();
