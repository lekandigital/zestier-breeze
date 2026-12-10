// Entry point: fits the 1535 x 1024 stage to the window, picks the backdrop,
// starts the WebGL glass (or falls back to CSS glass) and wires the settings menu.
const html = document.documentElement;
const stage = document.getElementById('stage');
const canvas = document.getElementById('glass-canvas');
const BACKDROPS = { wallpaper: 'assets/wallpaper.png', checker: 'assets/checkerboard.png' };
const STAGE_W = 1535, STAGE_H = 1024;

let glass = null;   // WebGL renderer API once running

function fitStage() {
  const w = window.innerWidth, h = window.innerHeight;
  const s = Math.min(w / STAGE_W, h / STAGE_H);
  const x = (w - STAGE_W * s) / 2, y = (h - STAGE_H * s) / 2;
  stage.style.transform = (Math.abs(s - 1) < 1e-6 && Math.abs(x) < 0.5 && Math.abs(y) < 0.5)
    ? 'none' : `translate(${x}px, ${y}px) scale(${s})`;
}

function webglAvailable() {
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl2');
    return !!gl;
  } catch { return false; }
}

async function startWebGL() {
  html.dataset.glass = 'webgl';
  try {
    const { createGlass } = await import('./glass-webgl.js');
    glass = await createGlass({ canvas, stage, bgUrl: BACKDROPS[html.dataset.bg] });
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); useCss(); });
    return true;
  } catch (err) {
    console.warn('WebGL glass unavailable, using the CSS fallback.', err);
    glass = null;
    html.dataset.glass = 'css';
    return false;
  }
}

function useCss() { html.dataset.glass = 'css'; }

function frames(n = 2) {
  return new Promise((r) => { const step = () => (n-- <= 0 ? r() : requestAnimationFrame(step)); requestAnimationFrame(step); });
}

async function imageReady(url) {
  const img = new Image();
  img.src = url;
  try { await img.decode(); } catch { /* the backdrop is decorative */ }
}

// ---------------------------------------------------------------- settings menu
function setupPrefs() {
  const btn = document.getElementById('settings');
  const pop = document.getElementById('prefs');
  const sync = () => {
    pop.querySelectorAll('input[name=bg]').forEach((i) => { i.checked = i.value === html.dataset.bg; });
    pop.querySelectorAll('input[name=glass]').forEach((i) => { i.checked = i.value === html.dataset.glass; i.disabled = i.value === 'webgl' && !webglAvailable(); });
  };
  const place = () => {
    const r = btn.getBoundingClientRect();
    pop.style.top = `${r.bottom + 10}px`;
    pop.style.right = `${Math.max(8, window.innerWidth - r.right)}px`;
  };
  const close = () => { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); };
  btn.addEventListener('click', (e) => {
    e.stopPropagation();
    if (pop.hidden) { sync(); place(); pop.hidden = false; btn.setAttribute('aria-expanded', 'true'); } else close();
  });
  document.addEventListener('click', (e) => { if (!pop.hidden && !pop.contains(e.target)) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
  pop.addEventListener('change', async (e) => {
    const { name, value } = e.target;
    const url = new URL(location.href);
    if (name === 'bg') {
      html.dataset.bg = value;
      if (value === 'checker') url.searchParams.set('bg', 'checker'); else url.searchParams.delete('bg');
      if (glass) await glass.setBackground(BACKDROPS[value]);
    } else if (name === 'glass') {
      if (value === 'css') { useCss(); url.searchParams.set('glass', 'css'); }
      else {
        url.searchParams.delete('glass');
        if (glass) { html.dataset.glass = 'webgl'; glass.invalidate(); } else await startWebGL();
      }
    }
    history.replaceState(null, '', url);
    sync();
  });
}

// hover / focus light-up on glass controls (WebGL only; CSS has :hover rules)
function setupHover() {
  const targets = stage.querySelectorAll('a[data-glass], button[data-glass], form[data-glass]');
  targets.forEach((el) => {
    el.addEventListener('pointerenter', () => glass && glass.setHover(el, 1));
    el.addEventListener('pointerleave', () => glass && !el.contains(document.activeElement) && glass.setHover(el, 0));
    el.addEventListener('focusin', () => glass && glass.setHover(el, 1));
    el.addEventListener('focusout', () => glass && glass.setHover(el, 0));
  });
}

async function main() {
  // debug: ?icons=0 hides the icons (used to line them up against the mockup)
  if (new URLSearchParams(location.search).get('icons') === '0') html.classList.add('no-icons');
  fitStage();
  window.addEventListener('resize', fitStage);
  setupPrefs();
  setupHover();
  const wantCss = html.dataset.force === 'css';
  let ok = false;
  if (!wantCss && webglAvailable()) ok = await startWebGL();
  if (!ok) {
    useCss();
    await imageReady(BACKDROPS[html.dataset.bg]);
  }
  await frames(2);
  window.benchReady = true;
}

main();
