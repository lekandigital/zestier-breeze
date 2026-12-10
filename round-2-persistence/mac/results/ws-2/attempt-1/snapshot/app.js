import { AeroGlassRenderer } from './glass-renderer.js';

const STAGE_W = 1535;
const STAGE_H = 1024;

const params = new URLSearchParams(window.location.search);
let currentBg = params.get('bg') === 'checker' ? 'checker' : 'wallpaper';
let forceCss = params.get('glass') === 'css';

const stage = document.getElementById('stage');
const bgImage = document.getElementById('bg-image');
const glassCanvas = document.getElementById('glass-canvas');
const settingsBtn = document.getElementById('settings-btn');
const settingsPopover = document.getElementById('settings-popover');
const toggleBgBtn = document.getElementById('toggle-bg-btn');
const toggleGlassBtn = document.getElementById('toggle-glass-btn');

let renderer = null;
let usingCssFallback = false;

function updateStageScale() {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const scale = Math.min(vw / STAGE_W, vh / STAGE_H);
  if (Math.abs(vw - STAGE_W) < 2 && Math.abs(vh - STAGE_H) < 2) {
    stage.style.transform = 'none';
    stage.dataset.scale = '1';
  } else {
    stage.style.transform = `scale(${scale})`;
    stage.dataset.scale = String(scale);
  }
}

function collectGlassElements() {
  const stageRect = stage.getBoundingClientRect();
  const scale = stageRect.width / STAGE_W || 1;
  const nodes = stage.querySelectorAll('[data-glass]');
  const list = [];

  for (const el of nodes) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const br = parseFloat(cs.borderTopLeftRadius) || 0;
    const x = (r.left - stageRect.left) / scale;
    const y = (r.top - stageRect.top) / scale;
    const w = r.width / scale;
    const h = r.height / scale;
    const preset = el.dataset.glass;
    const layer = el.dataset.layer !== undefined
      ? Number(el.dataset.layer)
      : (preset === 'shell' || preset === 'shell-sidebar' || preset === 'shell-bottom' ? 0 : 1);

    list.push({
      id: el.id || preset,
      preset,
      layer,
      x,
      y,
      w,
      h,
      r: br,
    });
  }
  return list;
}

function applyBg(bgKey) {
  currentBg = bgKey === 'checker' ? 'checker' : 'wallpaper';
  bgImage.src = currentBg === 'checker' ? 'assets/checkerboard.png' : 'assets/wallpaper.png';
  toggleBgBtn.textContent = currentBg === 'checker' ? 'Wallpaper' : 'Checkerboard';
  if (renderer && !usingCssFallback) {
    renderer.setBackground(currentBg);
    renderer.render();
  }
}

function applyGlassMode(useCss) {
  usingCssFallback = useCss || !renderer;
  document.body.classList.toggle('glass-css', usingCssFallback);
  toggleGlassBtn.textContent = usingCssFallback ? 'WebGL Refraction' : 'CSS Fallback';
  toggleGlassBtn.disabled = !renderer;
  if (!usingCssFallback && renderer) {
    renderer.setElements(collectGlassElements());
    renderer.setBackground(currentBg);
    renderer.render();
  }
}

function detectWebGL() {
  try {
    const testCanvas = document.createElement('canvas');
    const gl = testCanvas.getContext('webgl2') || testCanvas.getContext('webgl') || testCanvas.getContext('experimental-webgl');
    return Boolean(gl);
  } catch {
    return false;
  }
}

async function init() {
  updateStageScale();
  applyBg(currentBg);

  if (!forceCss && detectWebGL()) {
    try {
      renderer = new AeroGlassRenderer(glassCanvas);
      await renderer.loadTextures();
      applyGlassMode(false);
    } catch (err) {
      console.warn('WebGL AeroGlassRenderer failed, falling back to CSS glass:', err);
      renderer = null;
      applyGlassMode(true);
    }
  } else {
    applyGlassMode(true);
  }

  // Ensure CSS fallback background image is also decoded cleanly
  if (bgImage.decode) {
    try { await bgImage.decode(); } catch {}
  }

  if (renderer && !usingCssFallback) {
    renderer.setElements(collectGlassElements());
    renderer.render();
  }

  // Mark first complete frame drawn
  requestAnimationFrame(() => {
    window.benchReady = true;
  });
}

window.addEventListener('resize', () => {
  updateStageScale();
  if (renderer && !usingCssFallback) {
    renderer.setElements(collectGlassElements());
    renderer.render();
  }
});

settingsBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  settingsPopover.classList.toggle('hidden');
});

document.addEventListener('click', (e) => {
  if (!settingsPopover.contains(e.target) && e.target !== settingsBtn) {
    settingsPopover.classList.add('hidden');
  }
});

toggleBgBtn.addEventListener('click', () => {
  applyBg(currentBg === 'checker' ? 'wallpaper' : 'checker');
});

toggleGlassBtn.addEventListener('click', () => {
  if (renderer) applyGlassMode(!usingCssFallback);
});

window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
  if (e.key === 'b' || e.key === 'B') applyBg(currentBg === 'checker' ? 'wallpaper' : 'checker');
  if ((e.key === 'g' || e.key === 'G') && renderer) applyGlassMode(!usingCssFallback);
});

init();
