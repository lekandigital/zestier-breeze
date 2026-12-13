// Entry point. CSS glass is the default state; WebGL upgrades it when a WebGL2 context
// can be made here (three.js is only imported after that check, so a missing WebGL logs
// nothing). window.benchReady is set once the first complete frame is on screen.
import { initUI } from './search.js';

const html = document.documentElement;
const canvas = document.getElementById('glass-canvas');

let ready = false;
function markReady() {
  if (ready) return;
  ready = true;
  requestAnimationFrame(() => requestAnimationFrame(() => { window.benchReady = true; }));
}

async function cssMode() {
  html.classList.remove('webgl-glass');
  html.classList.add('css-glass');
  const url = html.classList.contains('bg-checker') ? 'assets/checkerboard.png' : 'assets/wallpaper.png';
  try { const img = new Image(); img.src = url; await img.decode(); } catch { /* still show the page */ }
  if (document.fonts) { try { await document.fonts.ready; } catch { /* ignore */ } }
  markReady();
}

async function start() {
  initUI();
  if (!canvas || html.classList.contains('glass-css')) return cssMode();
  let gl = null;
  try {
    gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, premultipliedAlpha: true, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
  } catch { gl = null; }
  if (!gl) return cssMode();
  try {
    const { createGlassRenderer } = await import('./glass-renderer.js');
    const glass = await createGlassRenderer({ canvas, gl, html, onFail: () => cssMode() });
    window.aeroGlass = glass;
    if (html.classList.contains('css-glass')) return;
    requestAnimationFrame(() => {
      glass.renderNow();
      html.classList.add('webgl-glass');
      markReady();
    });
  } catch {
    cssMode();
  }
}

start();
