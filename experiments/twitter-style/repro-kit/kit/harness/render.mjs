#!/usr/bin/env node
// Render one run's page in the box's Chrome (headless, SwiftShader WebGL) and save the captures.
//
//   node render.mjs --src <run>/src --kit <kit dir> --out <iter dir> [--captures main,swap,twin,grid]
//
// What the page can reach (everything else is refused and logged):
//   /index.html          the run's own index.html
//   /assets/**           the run's own assets/ (arm B bakes)
//   /background.png      the KIT's plate for this capture (pristine, red/blue swap, +-1 twin, grid)
//   /vendor/three/**     the KIT's pristine three.js 0.184.0
// One fresh browser profile per capture, service workers blocked, no-store on every response.
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, a, i, all) => (a.startsWith('--') ? [...acc, [a.slice(2), all[i + 1] && !all[i + 1].startsWith('--') ? all[i + 1] : '1']] : acc), []),
);
const SRC = path.resolve(args.src);
const KIT = path.resolve(args.kit);
const OUT = path.resolve(args.out);
const CAPTURES = (args.captures || 'main,swap').split(',').filter(Boolean);
const CHROME = args.chrome || '/usr/bin/google-chrome-stable';
const TIMEOUT = Number(args.timeout || 120000);
const PLATES = { main: 'plates/pristine.png', swap: 'plates/swap.png', twin: 'plates/twin.png', grid: 'plates/grid.png' };
const VIEWPORT = { width: 1535, height: 1024 };
const LAUNCH_ARGS = [
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--force-color-profile=srgb',
  '--disable-gpu-watchdog', '--hide-scrollbars', '--mute-audio', '--no-first-run',
  '--no-default-browser-check', '--disable-background-networking', '--disable-component-update',
];
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream',
  '.ktx2': 'image/ktx2', '.exr': 'application/octet-stream', '.hdr': 'application/octet-stream', '.wasm': 'application/wasm',
};

fs.mkdirSync(OUT, { recursive: true });
const record = { started: new Date().toISOString(), chrome: CHROME, launchArgs: LAUNCH_ARGS, viewport: VIEWPORT, captures: {}, served: [], refused: [], console: [], pageErrors: [] };
let currentCapture = 'main';

function inside(root, rel) {
  const p = path.resolve(root, '.' + path.posix.normalize('/' + rel));
  return p === root || p.startsWith(root + path.sep) ? p : null;
}

// A served file must really live where it claims to: no symlinks out of the run (e.g. assets -> the kit's inputs/).
// Every check is anchored to the real paths of the run's src and of the kit.
const REAL_SRC = fs.realpathSync(SRC);
const REAL_KIT = fs.realpathSync(KIT);
function realUnder(file, prefix) {
  try {
    const real = fs.realpathSync(file);
    return (real === prefix || real.startsWith(prefix + path.sep)) && fs.statSync(real).isFile() ? real : null;
  } catch { return null; }
}

const server = http.createServer((req, res) => {
  let pathname;
  try { pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname); } catch { pathname = req.url; }
  let file = null;
  let prefix = null;
  if (pathname === '/' || pathname === '/index.html') { file = path.join(SRC, 'index.html'); prefix = path.join(REAL_SRC, 'index.html'); }
  else if (pathname === '/background.png') { file = path.join(KIT, PLATES[currentCapture]); prefix = path.join(REAL_KIT, PLATES[currentCapture]); }
  else if (pathname.startsWith('/vendor/three/')) { file = inside(path.join(KIT, 'vendor/three'), pathname.slice('/vendor/three/'.length)); prefix = path.join(REAL_KIT, 'vendor/three'); }
  else if (pathname.startsWith('/assets/')) { file = inside(path.join(SRC, 'assets'), pathname.slice('/assets/'.length)); prefix = path.join(REAL_SRC, 'assets'); }
  else if (pathname === '/favicon.ico') { res.writeHead(204, { 'Cache-Control': 'no-store' }); res.end(); return; }
  const real = file ? realUnder(file, prefix) : null;
  if (real) file = real;
  if (!real) {
    record.refused.push({ capture: currentCapture, path: pathname, reason: file ? 'missing or not a plain file inside its folder' : 'not served' });
    res.writeHead(404, { 'Cache-Control': 'no-store', 'Content-Type': 'text/plain' });
    res.end('not served by the scorer');
    return;
  }
  if (currentCapture === 'main') record.served.push(pathname);
  res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(file).pipe(res);
});

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const origin = `http://127.0.0.1:${server.address().port}`;

async function capture(name) {
  currentCapture = name;
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'aero-repro-chrome-'));
  const entry = { plate: PLATES[name], ready: false, readyMs: null, error: null, contextLost: null, identicalShots: null };
  let context;
  try {
    context = await chromium.launchPersistentContext(profile, {
      executablePath: CHROME, headless: true, args: LAUNCH_ARGS, viewport: VIEWPORT, deviceScaleFactor: 1,
      reducedMotion: 'reduce', serviceWorkers: 'block', colorScheme: 'light', timeout: 60000,
    });
    await context.route('**/*', (route) => {
      const url = route.request().url();
      if (url.startsWith(origin + '/') || url === origin) return route.continue();
      record.refused.push({ capture: name, path: url.slice(0, 300), reason: 'outside origin' });
      return route.abort('blockedbyclient');
    });
    const page = context.pages()[0] || (await context.newPage());
    page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') record.console.push({ capture: name, type: m.type(), text: m.text().slice(0, 400) }); });
    page.on('pageerror', (e) => record.pageErrors.push({ capture: name, text: String(e).slice(0, 400) }));
    await page.addInitScript(() => {
      window.__aeroContextLost = 0;
      const original = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, ...rest) {
        const ctx = original.call(this, type, ...rest);
        if (ctx && /webgl/i.test(String(type)) && !this.__aeroHooked) {
          this.__aeroHooked = true;
          this.addEventListener('webglcontextlost', () => { window.__aeroContextLost += 1; });
        }
        return ctx;
      };
    });
    const t0 = Date.now();
    try {
      await page.goto(`${origin}/index.html?still=1`, { waitUntil: 'load', timeout: TIMEOUT });
      await page.waitForFunction(() => document.documentElement.dataset.ready === '1', null, { timeout: Math.max(1000, TIMEOUT - (Date.now() - t0)), polling: 250 });
      entry.ready = true;
    } catch (e) {
      entry.error = String(e.message || e).split('\n')[0].slice(0, 300);
    }
    entry.readyMs = Date.now() - t0;
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))).catch(() => {});
    const a = path.join(OUT, `${name}.png`);
    const b = path.join(OUT, `${name}.b.png`);
    const shotA = await page.screenshot({ path: a, animations: 'disabled', timeout: 90000 }).catch((e) => { entry.error = (entry.error ? entry.error + ' | ' : '') + 'screenshot: ' + String(e.message || e).split('\n')[0]; return null; });
    await page.waitForTimeout(700);
    const shotB = await page.screenshot({ path: b, animations: 'disabled', timeout: 90000 }).catch(() => null);
    entry.identicalShots = !!(shotA && shotB && Buffer.compare(shotA, shotB) === 0);
    if (entry.identicalShots) fs.rmSync(b, { force: true });
    entry.contextLost = await page.evaluate(() => window.__aeroContextLost || 0).catch(() => null);
    if (name === 'main') {
      entry.webgl = await page.evaluate(() => {
        const c = document.createElement('canvas');
        const gl = c.getContext('webgl2');
        if (!gl) return { webgl2: false };
        const dbg = gl.getExtension('WEBGL_debug_renderer_info');
        const out = {
          webgl2: true,
          renderer: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
          maxTextureSize: gl.getParameter(gl.MAX_TEXTURE_SIZE),
          colorBufferFloat: !!gl.getExtension('EXT_color_buffer_float'),
          colorBufferHalfFloat: !!gl.getExtension('EXT_color_buffer_half_float'),
          floatLinear: !!gl.getExtension('OES_texture_float_linear'),
        };
        gl.getExtension('WEBGL_lose_context')?.loseContext();
        return out;
      }).catch(() => null);
    }
  } catch (e) {
    entry.error = (entry.error ? entry.error + ' | ' : '') + String(e.message || e).split('\n')[0].slice(0, 300);
  } finally {
    if (context) await context.close().catch(() => {});
    fs.rmSync(profile, { recursive: true, force: true });
  }
  record.captures[name] = entry;
}

try {
  for (const name of CAPTURES) {
    if (!PLATES[name]) throw new Error(`unknown capture ${name}`);
    await capture(name);
  }
} finally {
  server.close();
  record.finished = new Date().toISOString();
  record.indexBytes = fs.existsSync(path.join(SRC, 'index.html')) ? fs.statSync(path.join(SRC, 'index.html')).size : null;
  fs.writeFileSync(path.join(OUT, 'render.json'), JSON.stringify(record, null, 1));
}
const main = record.captures.main;
console.log(`render: ${CAPTURES.map((c) => `${c} ${record.captures[c]?.ready ? 'ready' : 'NOT READY'} ${((record.captures[c]?.readyMs ?? 0) / 1000).toFixed(1)}s`).join(', ')}${main?.webgl ? ` | ${main.webgl.renderer}` : ''}`);
