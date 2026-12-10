import { AeroGlassEngine } from './glass-gl.js';

const params = new URLSearchParams(window.location.search);

const state = {
  bg: params.get('bg') === 'checker' ? 'checker' : 'wallpaper',
  requestedGlass: params.get('glass') === 'css' ? 'css' : 'webgl',
  activeGlass: 'css',
  webglSupported: false,
};

const body = document.body;
const canvas = document.getElementById('aero-gl-canvas');
const settingsBtn = document.getElementById('settings-btn');
const settingsPopover = document.getElementById('settings-popover');
const rendererStatus = document.getElementById('renderer-status');
const searchInput = document.getElementById('search-input');
const composerInput = document.getElementById('composer-input');
const composerPostBtn = document.getElementById('composer-post-btn');
const railPostBtn = document.querySelector('.rail-post-btn');

let engine = null;
let syncRaf = 0;

function detectWebGL() {
  try {
    const test = document.createElement('canvas');
    const gl = test.getContext('webgl2') || test.getContext('webgl');
    return Boolean(gl);
  } catch {
    return false;
  }
}

function getGlassElements() {
  return Array.from(document.querySelectorAll('[data-glass]')).filter((el) => {
    const style = el.dataset.glass;
    return style && style !== 'nav-hover';
  });
}

function applyBackground(mode) {
  state.bg = mode === 'checker' ? 'checker' : 'wallpaper';
  body.classList.toggle('bg-checker', state.bg === 'checker');
  body.classList.toggle('bg-wallpaper', state.bg !== 'checker');

  document.querySelectorAll('[data-bg-choice]').forEach((btn) => {
    btn.classList.toggle('is-selected', btn.dataset.bgChoice === state.bg);
  });

  if (engine && state.activeGlass === 'webgl') {
    engine.setBackground(state.bg);
  }
}

async function applyGlassMode(mode) {
  const wantWebGL = mode === 'webgl' && state.webglSupported;
  state.activeGlass = wantWebGL ? 'webgl' : 'css';

  body.classList.toggle('glass-webgl', state.activeGlass === 'webgl');
  body.classList.toggle('glass-css', state.activeGlass === 'css');

  document.querySelectorAll('[data-glass-choice]').forEach((btn) => {
    const isSel = btn.dataset.glassChoice === state.activeGlass;
    btn.classList.toggle('is-selected', isSel);
    if (btn.dataset.glassChoice === 'webgl' && !state.webglSupported) {
      btn.disabled = true;
      btn.style.opacity = '0.45';
    }
  });

  if (rendererStatus) {
    if (state.activeGlass === 'webgl') {
      rendererStatus.textContent = 'Active: Three.js WebGL Refraction';
    } else if (!state.webglSupported) {
      rendererStatus.textContent = 'Active: CSS Fallback (WebGL unavailable)';
    } else {
      rendererStatus.textContent = 'Active: CSS Fallback (?glass=css)';
    }
  }

  if (state.activeGlass === 'webgl') {
    if (!engine) {
      engine = new AeroGlassEngine(canvas);
      await engine.loadBackgrounds();
    }
    engine.resize(window.innerWidth, window.innerHeight);
    engine.syncElements(getGlassElements());
    engine.setBackground(state.bg);
  }
}

function scheduleSyncAndRender() {
  if (!engine || state.activeGlass !== 'webgl') return;
  if (syncRaf) cancelAnimationFrame(syncRaf);
  syncRaf = requestAnimationFrame(() => {
    syncRaf = 0;
    engine.resize(window.innerWidth, window.innerHeight);
    engine.syncElements(getGlassElements());
    engine.render();
  });
}

function wireInteractions() {
  // Settings popover toggle
  if (settingsBtn && settingsPopover) {
    settingsBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const isOpen = !settingsPopover.hidden;
      settingsPopover.hidden = isOpen;
      settingsBtn.setAttribute('aria-expanded', String(!isOpen));
    });

    document.addEventListener('click', (e) => {
      if (!settingsPopover.hidden && !settingsPopover.contains(e.target) && e.target !== settingsBtn) {
        settingsPopover.hidden = true;
        settingsBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // Background switcher buttons
  document.querySelectorAll('[data-bg-choice]').forEach((btn) => {
    btn.addEventListener('click', () => {
      applyBackground(btn.dataset.bgChoice);
    });
  });

  // Glass renderer switcher buttons
  document.querySelectorAll('[data-glass-choice]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      await applyGlassMode(btn.dataset.glassChoice);
    });
  });

  // Keyboard shortcuts (outside inputs) for quick background / renderer swapping
  document.addEventListener('keydown', async (e) => {
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') {
      if (e.key === 'Escape') document.activeElement.blur();
      return;
    }
    if (e.key === 'b' || e.key === 'B' || e.key === 'c' || e.key === 'C') {
      applyBackground(state.bg === 'wallpaper' ? 'checker' : 'wallpaper');
    } else if (e.key === 'g' || e.key === 'G') {
      await applyGlassMode(state.activeGlass === 'webgl' ? 'css' : 'webgl');
    } else if (e.key === '/') {
      e.preventDefault();
      searchInput?.focus();
    }
  });

  // Left navigation selection moves the active blue Aero gel pill
  const navPills = document.querySelectorAll('.nav-pill');
  navPills.forEach((pill) => {
    pill.addEventListener('click', () => {
      navPills.forEach((other) => {
        other.classList.remove('is-active');
        other.removeAttribute('aria-current');
        other.dataset.glass = 'nav-hover';
      });
      pill.classList.add('is-active');
      pill.setAttribute('aria-current', 'page');
      pill.dataset.glass = 'blue-gel-home';
      scheduleSyncAndRender();
    });
  });

  // Composer post submission
  function publishPost() {
    const text = composerInput?.value.trim();
    if (!text) {
      composerInput?.focus();
      return;
    }
    const copies = document.querySelectorAll('.feed-copy');
    for (let i = copies.length - 1; i > 0; i--) {
      copies[i].textContent = copies[i - 1].textContent;
    }
    if (copies[0]) copies[0].textContent = text;
    composerInput.value = '';
    filterFeed();
  }

  composerPostBtn?.addEventListener('click', publishPost);
  railPostBtn?.addEventListener('click', () => composerInput?.focus());

  composerInput?.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      publishPost();
    }
  });

  // Search filtering over any user-posted feed content
  function filterFeed() {
    const q = (searchInput?.value || '').trim().toLowerCase();
    document.querySelectorAll('.feed-item').forEach((item) => {
      if (!q) {
        item.classList.remove('is-dimmed');
        return;
      }
      const txt = (item.querySelector('.feed-copy')?.textContent || '').toLowerCase();
      item.classList.toggle('is-dimmed', !txt || !txt.includes(q));
    });
  }

  searchInput?.addEventListener('input', filterFeed);

  // Feed action button toggles (like / repost)
  document.querySelectorAll('.action-btn[data-action="like"], .action-btn[data-action="repost"]').forEach((btn) => {
    btn.addEventListener('click', () => {
      btn.classList.toggle('is-active');
    });
  });

  window.addEventListener('resize', scheduleSyncAndRender);
}

async function init() {
  state.webglSupported = detectWebGL();
  wireInteractions();
  applyBackground(state.bg);

  try {
    await applyGlassMode(state.requestedGlass);
  } catch (err) {
    console.warn('WebGL glass initialization fell back to CSS:', err);
    state.webglSupported = false;
    await applyGlassMode('css');
  }

  // Wait two animation frames so DOM layout + WebGL/CSS paint settle cleanly
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  window.benchReady = true;
}

init();
