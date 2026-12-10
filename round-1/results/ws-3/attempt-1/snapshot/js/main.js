// Boot: choose the glass renderer, wire the switches, report readiness.
//
//   ?bg=checker   show the supplied checkerboard instead of the wallpaper
//   ?glass=css    force the CSS fallback
//   B key         swap wallpaper <-> checkerboard
//   G key         swap WebGL glass <-> CSS glass
//
// WebGL is used when a WebGL2 context can be created; otherwise, or if
// anything in the WebGL path fails, the page stays on the CSS fallback.

const root = document.documentElement;
const stage = document.getElementById('stage');
const canvas = document.getElementById('glass-canvas');

const BACKGROUNDS = { wallpaper: 'assets/wallpaper.png', checker: 'assets/checkerboard.png' };
const DESIGN_W = 1535;
const DESIGN_H = 1024;

let glass = null;          // the WebGL renderer once it is running
let webglBroken = false;   // stop retrying after a failure

const nextFrame = () => new Promise((r) => requestAnimationFrame(() => r()));

function fitStage() {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const s = Math.min(vw / DESIGN_W, vh / DESIGN_H);
  if (vw === DESIGN_W && vh === DESIGN_H) {
    stage.style.transform = '';
    return;
  }
  const tx = (vw - DESIGN_W * s) / 2;
  const ty = (vh - DESIGN_H * s) / 2;
  stage.style.transform = `translate(${tx}px, ${ty}px) scale(${s})`;
}

function webgl2Available() {
  try {
    const probe = document.createElement('canvas');
    const gl = probe.getContext('webgl2', { failIfMajorPerformanceCaveat: false });
    if (!gl) return false;
    const ok = !gl.isContextLost();
    const lose = gl.getExtension('WEBGL_lose_context');
    if (lose) lose.loseContext();
    return ok;
  } catch {
    return false;
  }
}

function preload(url) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = img.onerror = () => resolve();
    img.src = url;
  });
}

async function startWebGL() {
  const { createGlass } = await import('./glass-webgl.js');
  const g = await createGlass({ canvas, stage, bgUrl: BACKGROUNDS[root.dataset.bg] });
  root.dataset.glass = 'webgl';
  g.renderNow();
  return g;
}

async function useGlass(mode) {
  if (mode === 'webgl' && !webglBroken && webgl2Available()) {
    try {
      if (glass) {
        root.dataset.glass = 'webgl';
        glass.requestRender();
      } else {
        glass = await startWebGL();
      }
      return 'webgl';
    } catch (err) {
      webglBroken = true;
      if (glass) { glass.dispose(); glass = null; }
      console.info('[aero] WebGL glass unavailable, using the CSS fallback:', err && err.message);
    }
  }
  root.dataset.glass = 'css';
  return 'css';
}

function setBackground(key) {
  root.dataset.bg = key;
  const url = new URL(location.href);
  if (key === 'checker') url.searchParams.set('bg', 'checker');
  else url.searchParams.delete('bg');
  history.replaceState(null, '', url);
  if (glass) glass.setBackground(BACKGROUNDS[key]);
}

function setGlassParam(mode) {
  const url = new URL(location.href);
  if (mode === 'css') url.searchParams.set('glass', 'css');
  else url.searchParams.delete('glass');
  history.replaceState(null, '', url);
}

window.addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const t = e.target;
  if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
  const k = e.key.toLowerCase();
  if (k === 'b') {
    setBackground(root.dataset.bg === 'checker' ? 'wallpaper' : 'checker');
  } else if (k === 'g') {
    const want = root.dataset.glass === 'webgl' ? 'css' : 'webgl';
    useGlass(want).then((mode) => setGlassParam(mode));
  }
});

window.addEventListener('resize', fitStage);

// If the GPU drops the WebGL context mid-session, fall back to CSS glass.
canvas.addEventListener('webglcontextlost', () => {
  webglBroken = true;
  if (glass) { glass.dispose(); glass = null; }
  root.dataset.glass = 'css';
  console.info('[aero] WebGL context lost, using the CSS fallback');
});

async function boot() {
  fitStage();
  const wanted = root.dataset.glass === 'css' ? 'css' : 'webgl';
  const mode = await useGlass(wanted);
  if (mode === 'css') await preload(BACKGROUNDS[root.dataset.bg]);
  await nextFrame();
  await nextFrame();
  window.benchReady = true;
}

boot();
