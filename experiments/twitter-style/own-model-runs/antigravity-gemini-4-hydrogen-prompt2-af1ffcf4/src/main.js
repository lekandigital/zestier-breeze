import { ICONS } from './icons.js';
import { GlassStage } from './glassStage.js';

const params = new URLSearchParams(window.location.search);

const state = {
  bg: params.get('bg') === 'checkerboard' ? 'checkerboard' : 'aero',
  fallback: params.get('fallback') === 'css',
  view: params.get('view') === 'pill' ? 'pill' : 'full',
};

// Inject crisp SVG icons into DOM slots
for (const el of document.querySelectorAll('[data-icon]')) {
  const name = el.dataset.icon;
  if (ICONS[name]) el.innerHTML = ICONS[name];
}

const root = document.documentElement;
const glCanvas = document.getElementById('gl-canvas');
const pillStage = document.getElementById('pill-stage');
const searchInput = document.getElementById('search-input');
const isolatedSearchInput = document.getElementById('isolated-search-input');
const searchBadge = document.getElementById('search-badge');
const composerInput = document.getElementById('composer-input');
const feedCard = document.getElementById('feed-card');
const postBtn = document.getElementById('post-btn');
const settingsBtn = document.getElementById('settings-btn');
const settingsPopover = document.getElementById('settings-popover');
const bgSelect = document.getElementById('bg-select');
const rendererSelect = document.getElementById('renderer-select');
const viewSelect = document.getElementById('view-select');

let stage = null;

function bgUrlFor(bgMode) {
  return bgMode === 'checkerboard' ? './assets/checkerboard.png' : './assets/aero-bg.png';
}

function initWebGLIfNeeded() {
  if (state.fallback || stage) return;
  try {
    stage = new GlassStage(glCanvas, { checkerMode: state.bg === 'checkerboard' });
  } catch (err) {
    console.warn('WebGL initialization failed, switching to CSS fallback:', err);
    state.fallback = true;
  }
}

async function applyState() {
  root.classList.toggle('bg-checker', state.bg === 'checkerboard');
  root.classList.toggle('view-pill', state.view === 'pill');
  pillStage.hidden = state.view !== 'pill';

  initWebGLIfNeeded();
  root.classList.toggle('css-fallback', state.fallback);

  bgSelect.value = state.bg;
  rendererSelect.value = state.fallback ? 'css' : 'webgl';
  viewSelect.value = state.view;

  if (!state.fallback && stage) {
    await stage.loadWallpaper(bgUrlFor(state.bg), state.bg === 'checkerboard');
    stage.syncFromDOM(document);
    stage.render();
  }
}

// Sync Three.js glass quads on viewport resize
function handleViewportResize() {
  if (!state.fallback && stage) {
    stage.resize(window.innerWidth, window.innerHeight);
    stage.render();
  }
}
window.addEventListener('resize', handleViewportResize);
const ro = new ResizeObserver(handleViewportResize);
ro.observe(document.documentElement);

// Search interaction (works in full & isolated pill modes)
function handleSearchQuery(query) {
  const q = query.trim().toLowerCase();
  const rows = Array.from(feedCard.querySelectorAll('.feed-row'));
  if (!q) {
    searchBadge.hidden = true;
    for (const row of rows) {
      row.classList.remove('is-dimmed', 'is-match');
    }
    return;
  }
  let matches = 0;
  for (const row of rows) {
    const text = `${row.dataset.keywords || ''} ${row.textContent || ''}`.toLowerCase();
    const hit = text.includes(q);
    if (hit) matches++;
    row.classList.toggle('is-match', hit);
    row.classList.toggle('is-dimmed', !hit);
  }
  searchBadge.textContent = `${matches}`;
  searchBadge.hidden = false;
}

searchInput.addEventListener('input', (e) => handleSearchQuery(e.target.value));
document.getElementById('search-form').addEventListener('submit', (e) => {
  e.preventDefault();
  handleSearchQuery(searchInput.value);
});
document.getElementById('isolated-search-form').addEventListener('submit', (e) => {
  e.preventDefault();
});

// Composer post action
postBtn.addEventListener('click', () => {
  const val = composerInput.value.trim();
  if (!val) return;
  const row = document.createElement('article');
  row.className = 'feed-row';
  row.dataset.keywords = val.toLowerCase();
  row.innerHTML = `
    <div class="feed-avatar glass-panel" data-glass="pill-frost" data-radius="29" data-layer="3"></div>
    <div class="feed-body">
      <div class="feed-row-top">
        <span class="feed-text-slot"></span>
        <button type="button" class="dots-btn feed-dots" aria-label="More">${ICONS.dots}</button>
      </div>
      <div class="feed-actions">
        <button type="button" class="action-btn" aria-label="Reply">${ICONS.reply}</button>
        <button type="button" class="action-btn" aria-label="Repost">${ICONS.repost}</button>
        <button type="button" class="action-btn" aria-label="Like">${ICONS.heart}</button>
        <button type="button" class="action-btn" aria-label="Views">${ICONS.analytics}</button>
        <button type="button" class="action-btn" aria-label="Share">${ICONS.share}</button>
      </div>
    </div>
  `;
  row.querySelector('.feed-text-slot').textContent = val;
  feedCard.prepend(row);
  composerInput.value = '';
  if (!state.fallback && stage) {
    stage.syncFromDOM(document);
    stage.render();
  }
});

document.getElementById('compose-shortcut-btn').addEventListener('click', () => {
  composerInput.focus();
});

// Settings popover controls
function togglePopover(force) {
  const open = force !== undefined ? force : settingsPopover.hidden;
  settingsPopover.hidden = !open;
  settingsBtn.setAttribute('aria-expanded', String(open));
}

settingsBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  togglePopover();
});

document.addEventListener('click', (e) => {
  if (!settingsPopover.hidden && !settingsPopover.contains(e.target) && !settingsBtn.contains(e.target)) {
    togglePopover(false);
  }
});

bgSelect.addEventListener('change', () => {
  state.bg = bgSelect.value;
  setReady(applyState());
});
rendererSelect.addEventListener('change', () => {
  state.fallback = rendererSelect.value === 'css';
  setReady(applyState());
});
viewSelect.addEventListener('change', () => {
  state.view = viewSelect.value;
  setReady(applyState());
});

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
  const activeTag = document.activeElement?.tagName;
  const inField = activeTag === 'INPUT' || activeTag === 'TEXTAREA' || activeTag === 'SELECT';

  if (e.key === 'Escape') {
    togglePopover(false);
    if (inField) {
      if (document.activeElement === searchInput) {
        searchInput.value = '';
        handleSearchQuery('');
      }
      document.activeElement.blur();
    }
    return;
  }

  if ((e.key === '/' && !inField) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {
    e.preventDefault();
    const target = state.view === 'pill' ? isolatedSearchInput : searchInput;
    target.focus();
    return;
  }

  if (inField) return;

  if (e.key.toLowerCase() === 'b') {
    state.bg = state.bg === 'aero' ? 'checkerboard' : 'aero';
    setReady(applyState());
  } else if (e.key.toLowerCase() === 'g') {
    state.fallback = !state.fallback;
    setReady(applyState());
  } else if (e.key.toLowerCase() === 'p') {
    state.view = state.view === 'full' ? 'pill' : 'full';
    setReady(applyState());
  }
});

let readyPromise = Promise.resolve();

function setReady(p) {
  readyPromise = p;
  return p;
}

// Expose tiny read-only debug hook for automated test verification
window.__aeroDemo = {
  getState: () => ({ ...state, panels: stage ? stage.panelEntries.length : 0 }),
  renderNow: () => stage && stage.render(),
  waitReady: () => readyPromise,
};

setReady(applyState());
