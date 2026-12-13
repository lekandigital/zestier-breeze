import { installIcons } from './icons.js';

installIcons();

const root = document.documentElement;
const canvas = document.querySelector('#glass-canvas');
const checkerOption = document.querySelector('#checker-option');
const cssOption = document.querySelector('#css-option');
const images = new Map();
let renderer;
let renderVersion = 0;
let framePending = false;
let contextLost = false;

function getBackground(checker) {
  const path = checker ? 'assets/checkerboard.png' : 'assets/wallpaper.png';
  if (!images.has(path)) {
    const image = new Image();
    image.src = path;
    images.set(path, image.decode().then(() => image));
  }
  return images.get(path);
}

async function applyDisplay() {
  const version = ++renderVersion;
  const query = new URLSearchParams(location.search);
  const checker = query.get('bg') === 'checker';
  const forceCSS = query.get('glass') === 'css';
  checkerOption.checked = checker;
  cssOption.checked = forceCSS;
  root.dataset.background = checker ? 'checker' : 'wallpaper';
  root.classList.remove('is-webgl');
  renderer?.dispose();
  renderer = undefined;

  try {
    const image = await getBackground(checker);
    if (version !== renderVersion) return;
    if (forceCSS || contextLost) return;
    const { createGlass } = await import('./glass.js');
    if (version !== renderVersion || contextLost) return;
    const next = await createGlass(canvas, document.querySelectorAll('[data-glass]'), image);
    if (version !== renderVersion || contextLost) {
      next.dispose();
      return;
    }
    renderer = next;
    renderer.draw();
    root.classList.add('is-webgl');
  } catch {
    renderer?.dispose();
    renderer = undefined;
  } finally {
    if (version === renderVersion) {
      requestAnimationFrame(() => { window.benchReady = true; });
    }
  }
}

function requestDraw() {
  if (framePending) return;
  framePending = true;
  requestAnimationFrame(() => {
    framePending = false;
    renderer?.draw();
  });
}

function updateDisplayQuery() {
  const url = new URL(location.href);
  if (checkerOption.checked) url.searchParams.set('bg', 'checker');
  else url.searchParams.delete('bg');
  if (cssOption.checked) url.searchParams.set('glass', 'css');
  else url.searchParams.delete('glass');
  history.replaceState(null, '', url);
  applyDisplay();
}

checkerOption.addEventListener('change', updateDisplayQuery);
cssOption.addEventListener('change', updateDisplayQuery);
addEventListener('popstate', applyDisplay);
addEventListener('resize', requestDraw);
addEventListener('scroll', requestDraw, { passive: true });
canvas.addEventListener('webglcontextlost', event => {
  event.preventDefault();
  contextLost = true;
  applyDisplay();
});
canvas.addEventListener('webglcontextrestored', () => {
  contextLost = false;
  applyDisplay();
});

const feed = document.querySelector('.feed');
const postTemplate = document.querySelector('#post-template');
const discoverItems = document.querySelector('.discover-items');
const highlightTemplate = document.querySelector('#highlight-template');

for (let index = 0; index < 4; index++) {
  feed.append(postTemplate.content.cloneNode(true));
  discoverItems.append(highlightTemplate.content.cloneNode(true));
}

const settingsButton = document.querySelector('#settings-button');
const settings = document.querySelector('#settings');
const searchForm = document.querySelector('.search');
const search = document.querySelector('#search');
const searchResult = document.querySelector('.search-result');
const draft = document.querySelector('#draft');
const audience = document.querySelector('#audience');
const publish = document.querySelector('.publish');
const notice = document.querySelector('#notice');
const navigation = document.querySelector('.navigation');
let noticeTimeout;

function setSettings(open) {
  settings.hidden = !open;
  settingsButton.setAttribute('aria-expanded', String(open));
  if (open) checkerOption.focus();
}

function showNotice(message) {
  clearTimeout(noticeTimeout);
  notice.textContent = message;
  notice.hidden = false;
  noticeTimeout = setTimeout(() => { notice.hidden = true; }, 2700);
}

settingsButton.addEventListener('click', () => setSettings(settings.hidden));
document.addEventListener('pointerdown', event => {
  if (!settings.hidden && !settings.contains(event.target) && !settingsButton.contains(event.target)) {
    setSettings(false);
  }
  if (!searchForm.contains(event.target) && !searchResult.contains(event.target)) {
    searchResult.hidden = true;
  }
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  if (!settings.hidden) {
    setSettings(false);
    settingsButton.focus();
  }
  searchResult.hidden = true;
  notice.hidden = true;
});

searchForm.addEventListener('submit', event => {
  event.preventDefault();
  const query = search.value.trim();
  if (!query) {
    search.focus();
    return;
  }
  const candidates = Array.from(document.querySelectorAll('.nav-item, .post-copy:not([hidden])'));
  const matches = candidates
    .map(element => element.getAttribute('aria-label') ?? element.textContent)
    .filter(text => text.toLowerCase().includes(query.toLowerCase()));
  searchResult.textContent = matches.length ? matches.join(' · ') : `No matches for “${query}”.`;
  searchResult.hidden = false;
});
search.addEventListener('input', () => { searchResult.hidden = true; });

navigation.addEventListener('click', event => {
  const item = event.target.closest('[data-section]');
  if (!item) return;
  const section = item.dataset.section;
  if (section === 'Search') {
    search.focus();
    return;
  }
  if (section === 'More') {
    setSettings(true);
    return;
  }
  const current = navigation.querySelector('[aria-current]');
  const selected = item.classList.contains('brand') ? navigation.querySelector('.nav-item') : item;
  if (current !== selected) {
    current.removeAttribute('aria-current');
    selected.setAttribute('aria-current', 'page');
    selected.prepend(navigation.querySelector('.nav-selection'));
    requestDraw();
  }
  if (section !== 'Home') showNotice(section === 'About' ? 'Aero Glass interface demo' : section);
});

document.querySelector('.new-post').addEventListener('click', () => draft.focus());
document.querySelector('.profile-menu').addEventListener('click', () => showNotice('Demo profile'));
document.querySelector('.composer-tools').addEventListener('click', event => {
  const tool = event.target.closest('[data-tool]');
  if (!tool) return;
  if (tool.dataset.tool === 'Emoji') {
    draft.setRangeText('✦', draft.selectionStart, draft.selectionEnd, 'end');
    draft.dispatchEvent(new Event('input'));
    draft.focus();
  } else {
    showNotice(`${tool.dataset.tool} control preview`);
  }
});

function updatePublishButton() {
  publish.disabled = !draft.value.trim();
  publish.textContent = publish.disabled ? '' : 'Post';
}

draft.addEventListener('input', updatePublishButton);
audience.addEventListener('change', () => { audience.toggleAttribute('data-user-selected', audience.selectedIndex !== 0); });
document.querySelector('.composer').addEventListener('submit', event => {
  event.preventDefault();
  const text = draft.value.trim();
  if (!text) return;
  const post = feed.querySelector('.post:last-child');
  const copy = post.querySelector('.post-copy');
  copy.textContent = text;
  copy.hidden = false;
  for (const button of post.querySelectorAll('[aria-pressed]')) {
    button.setAttribute('aria-pressed', 'false');
  }
  feed.prepend(post);
  draft.value = '';
  updatePublishButton();
  showNotice('Post added to this preview');
});

feed.addEventListener('click', event => {
  const button = event.target.closest('button');
  if (!button) return;
  const action = button.getAttribute('aria-label');
  if (button.hasAttribute('aria-pressed')) {
    button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'));
  } else if (action === 'Reply') {
    draft.focus();
  } else {
    showNotice(action);
  }
});
discoverItems.addEventListener('click', event => {
  if (event.target.closest('button')) showNotice('Highlight options');
});
document.querySelector('.expand').addEventListener('click', event => {
  const button = event.currentTarget;
  const expanded = button.getAttribute('aria-pressed') !== 'true';
  button.setAttribute('aria-pressed', String(expanded));
  if (expanded) showNotice('Highlights shown in this preview');
});

applyDisplay();
