const root = document.documentElement;
const params = new URLSearchParams(location.search);
const scene = document.querySelector('.scene');
const search = document.querySelector('.search');
const field = search.elements.q;
const result = search.querySelector('output');

let background = params.get('background') === 'checkerboard' ? 'checkerboard' : 'wallpaper';
let forceCSS = params.get('renderer') === 'css';
let glass;
let pendingGlass;
let renderRequest = 0;
root.dataset.background = background;

async function updateGlass() {
  const request = ++renderRequest;
  if (forceCSS) {
    root.dataset.renderer = 'css';
    return;
  }
  try {
    pendingGlass ??= import('./glass.js').then(module => module.createGlass(scene));
    glass = await pendingGlass;
    if (request !== renderRequest) return;
    await glass.paint(background);
    if (request === renderRequest) root.dataset.renderer = 'webgl';
  } catch (error) {
    if (request === renderRequest) root.dataset.renderer = 'css';
    console.warn('Using CSS glass.', error.message);
  }
}

search.addEventListener('submit', event => {
  event.preventDefault();
  const query = field.value.trim();
  const matches = query ? nav.filter(([, label]) => label.toLowerCase().includes(query.toLowerCase())) : [];
  if (matches.length) result.textContent = `Found in this demo: ${matches.map(([, label]) => label).join(', ')}.`;
  else result.textContent = query ? `No demo results for “${query}”.` : 'Enter a search term.';
  result.hidden = false;
});
field.addEventListener('input', () => { result.hidden = true; });
search.addEventListener('keydown', event => {
  if (event.key === 'Escape') result.hidden = true;
});
const canvas = scene.querySelector('canvas');
canvas.addEventListener('webglcontextlost', event => {
  event.preventDefault();
  ++renderRequest;
  root.dataset.renderer = 'css';
});
canvas.addEventListener('webglcontextrestored', updateGlass);

const icon = id => `<svg aria-hidden="true"><use href="#${id}"/></svg>`;
const button = (id, label) => `<button type="button" aria-label="${label}">${icon(id)}</button>`;

const nav = [
  ['home', 'Home'], ['search', 'Search'], ['bell', 'Notifications'], ['mail', 'Messages'],
  ['orbit', 'Explore'], ['bookmark', 'Bookmarks'], ['list', 'Lists'], ['people', 'Communities'],
  ['x', 'Premium'], ['user', 'Profile'], ['more', 'More'],
];
const navLinks = scene.querySelector('.nav-links');
navLinks.innerHTML = nav.map(([id, label]) => button(`i-${id}`, label)).join('');
navLinks.firstElementChild.setAttribute('aria-current', 'page');
navLinks.addEventListener('click', event => {
  const target = event.target.closest('button');
  if (!target) return;
  if (target.getAttribute('aria-label') === 'Search') {
    field.focus();
    return;
  }
  navLinks.querySelector('[aria-current]')?.removeAttribute('aria-current');
  target.setAttribute('aria-current', 'page');
});

const composeActions = [
  ['image', 'Add image'], ['square', 'Add GIF'], ['poll', 'Add poll'],
  ['smile', 'Add emoji'], ['calendar', 'Schedule'], ['pin', 'Add location'],
];
scene.querySelector('.compose-actions').innerHTML = composeActions.map(([id, label]) => button(`i-${id}`, label)).join('');
const postActions = [
  ['reply', 'Reply'], ['repeat', 'Repost'], ['heart', 'Like'], ['bars', 'Views'], ['share', 'Share'],
];
scene.querySelector('.timeline').innerHTML = Array.from({ length: 4 }, (_, index) => `
  <article class="post-row" aria-label="Post ${index + 1}">
    <span class="post-avatar" aria-hidden="true"></span>
    <button class="row-more" type="button" aria-label="More options for post ${index + 1}">${icon('dots')}</button>
    <div class="post-actions">${postActions.map(([id, label]) => button(`i-${id}`, label)).join('')}</div>
  </article>`).join('');
scene.querySelector('.side-rows').innerHTML = Array.from({ length: 4 }, (_, index) => button('dots', `More options for item ${index + 1}`)).join('');

scene.querySelectorAll('.post-actions button[aria-label="Like"], .post-actions button[aria-label="Repost"]').forEach(control => {
  control.setAttribute('aria-pressed', 'false');
  control.addEventListener('click', () => control.setAttribute('aria-pressed', String(control.getAttribute('aria-pressed') !== 'true')));
});
const textarea = scene.querySelector('textarea');
scene.querySelector('.compose-shortcut').addEventListener('click', () => textarea.focus());
scene.querySelector('.post-button').addEventListener('click', () => {
  textarea.value = '';
  textarea.focus();
});

const settingsButton = scene.querySelector('.settings-button');
const settings = scene.querySelector('.settings');
const checkerboard = settings.querySelector('[name="checkerboard"]');
const fallback = settings.querySelector('[name="fallback"]');
checkerboard.checked = background === 'checkerboard';
fallback.checked = forceCSS;

function showSettings(show) {
  settings.hidden = !show;
  settingsButton.setAttribute('aria-expanded', String(show));
}
settingsButton.addEventListener('click', () => showSettings(settings.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !settings.hidden) {
    showSettings(false);
    settingsButton.focus();
  }
});
settings.addEventListener('change', () => {
  background = checkerboard.checked ? 'checkerboard' : 'wallpaper';
  forceCSS = fallback.checked;
  root.dataset.background = background;
  const url = new URL(location.href);
  if (checkerboard.checked) url.searchParams.set('background', 'checkerboard');
  else url.searchParams.delete('background');
  if (fallback.checked) url.searchParams.set('renderer', 'css');
  else url.searchParams.delete('renderer');
  history.replaceState(null, '', url);
  updateGlass();
});

updateGlass();
