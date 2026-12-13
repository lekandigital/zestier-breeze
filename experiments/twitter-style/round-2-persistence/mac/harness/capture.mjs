#!/usr/bin/env node
// Capture harness for the Aero glass benchmark.
//
//   node harness/capture.mjs <siteDir> <outDir>
//
// Serves <siteDir> on 127.0.0.1 and renders index.html in the pinned Chromium
// (Playwright 1.65.2 build 1255 = Chromium 159.0.8154.6, new headless, GPU
// WebGL via ANGLE Metal) at DPR 1. Writes one PNG per scenario plus
// metrics.json. Pill crops and comparison sheets come from crops.py.
//
// Scenarios (WebGL browser unless noted):
//   full               1535x1024, wallpaper
//   checker            ?bg=checker
//   param-css          ?glass=css (forced CSS fallback through the URL switch)
//   param-css-checker  ?glass=css&bg=checker
//   nowebgl            Chromium launched with WebGL off (real fallback path)
//   nowebgl-checker    same, ?bg=checker
//   keyboard-*         Tab from page start to the search field, type, Enter
//   resize-*           live resize 1535x1024 -> 1180x820 -> 1920x1080 -> back
//   fresh-1280x800     fresh load at 1280x800
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HARNESS = path.dirname(fileURLToPath(import.meta.url));
process.env.PLAYWRIGHT_BROWSERS_PATH ??= path.join(HARNESS, 'browsers');
const { chromium } = await import('playwright-core');

const W = 1535, H = 1024;
const NO_WEBGL_ARGS = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'];
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.gif': 'image/gif', '.wasm': 'application/wasm',
  '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.glsl': 'text/plain; charset=utf-8',
  '.vert': 'text/plain; charset=utf-8', '.frag': 'text/plain; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.ktx2': 'image/ktx2', '.hdr': 'application/octet-stream', '.bin': 'application/octet-stream',
};

function startServer(root) {
  const server = http.createServer((req, res) => {
    try {
      const u = new URL(req.url, 'http://x');
      const rel = path.normalize(decodeURIComponent(u.pathname)).replace(/^([/\\])+/, '');
      let file = path.join(root, rel);
      if (file !== root && !file.startsWith(root + path.sep)) { res.writeHead(403).end(); return; }
      if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
      if (!fs.existsSync(file)) { res.writeHead(404).end('not found'); return; }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(file).pipe(res);
    } catch (e) { res.writeHead(500).end(String(e)); }
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

// Runs before any page script: records which canvas contexts the page asks for.
function instrument() {
  window.__bench = { contexts: [] };
  const wrap = (proto, kind) => {
    if (!proto || !proto.getContext) return;
    const orig = proto.getContext;
    proto.getContext = function (type, ...rest) {
      const ctx = orig.call(this, type, ...rest);
      try { window.__bench.contexts.push({ kind, type, ok: !!ctx }); } catch {}
      return ctx;
    };
  };
  wrap(window.HTMLCanvasElement && HTMLCanvasElement.prototype, 'canvas');
  wrap(window.OffscreenCanvas && OffscreenCanvas.prototype, 'offscreen');
}

function pageInfo() {
  const pill = document.querySelector('[data-bench="search-pill"]');
  const r = pill ? pill.getBoundingClientRect() : null;
  const field = pill ? pill.querySelector('input, textarea, [contenteditable=""], [contenteditable="true"]') : null;
  const ctxs = (window.__bench && window.__bench.contexts) || [];
  return {
    title: document.title,
    pill: r ? { x: r.x, y: r.y, w: r.width, h: r.height } : null,
    pillField: field ? { tag: field.tagName.toLowerCase(), type: field.getAttribute('type'), label: field.getAttribute('aria-label') || field.getAttribute('placeholder') || null } : null,
    webglContexts: ctxs.filter((c) => /webgl/.test(c.type)).map((c) => `${c.kind}:${c.type}:${c.ok ? 'ok' : 'null'}`),
    canvases: document.querySelectorAll('canvas').length,
    inputs: document.querySelectorAll('input, textarea, button, [role="button"], a[href]').length,
    scroll: { w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight },
    benchReady: window.benchReady === true,
  };
}

async function settle(page, ms) {
  if (ms) await page.waitForTimeout(ms);
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
}

async function open(browser, origin, { query = '', width = W, height = H } = {}) {
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const log = { console: [], pageErrors: [], blocked: [], failed: [] };
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) log.console.push(`${m.type()}: ${m.text()}`.slice(0, 500)); });
  page.on('pageerror', (e) => log.pageErrors.push(String(e).slice(0, 500)));
  page.on('requestfailed', (r) => { if (r.url().startsWith(origin)) log.failed.push(`${r.url()} ${r.failure()?.errorText}`); });
  await page.route('**/*', (route) => {
    const u = route.request().url();
    if (u.startsWith(origin) || u.startsWith('data:') || u.startsWith('blob:')) return route.continue();
    log.blocked.push(u);
    return route.abort();
  });
  await page.addInitScript(instrument);
  const t0 = Date.now();
  let loadError = null;
  try { await page.goto(`${origin}/index.html${query ? `?${query}` : ''}`, { waitUntil: 'load', timeout: 30000 }); }
  catch (e) { loadError = String(e).slice(0, 300); }
  let ready = false;
  if (!loadError) {
    await page.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
    try { await page.waitForFunction(() => window.benchReady === true, null, { timeout: 8000 }); ready = true; }
    catch { await page.waitForTimeout(2000); }
    await settle(page, 300);
  }
  return { context, page, log, ready, ms: Date.now() - t0, loadError };
}

async function main() {
  const [siteArg, outArg] = process.argv.slice(2);
  if (!siteArg || !outArg) { console.error('usage: node harness/capture.mjs <siteDir> <outDir>'); process.exit(2); }
  const siteDir = path.resolve(siteArg), outDir = path.resolve(outArg);
  fs.mkdirSync(outDir, { recursive: true });
  const server = await startServer(siteDir);
  const origin = `http://127.0.0.1:${server.address().port}`;
  const gl = await chromium.launch({ headless: true, channel: 'chromium' });
  const nogl = await chromium.launch({ headless: true, channel: 'chromium', args: NO_WEBGL_ARGS });
  const metrics = { siteDir, capturedAt: new Date().toISOString(), chromium: gl.version(), playwright: '1.65.2', scenarios: {} };

  // GPU string, for the record.
  {
    const p = await gl.newPage();
    metrics.gpu = await p.evaluate(() => {
      const c = document.createElement('canvas').getContext('webgl2');
      const e = c && c.getExtension('WEBGL_debug_renderer_info');
      return c ? (e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : c.getParameter(c.RENDERER)) : 'no webgl';
    });
    await p.close();
  }

  const record = async (name, browser, opts, run) => {
    const t = Date.now();
    const s = await open(browser, origin, opts);
    const entry = { query: opts.query || '', viewport: `${opts.width || W}x${opts.height || H}`, webgl: browser === gl, ready: s.ready, loadMs: s.ms, loadError: s.loadError };
    try {
      if (run) Object.assign(entry, await run(s.page, entry));
      else await s.page.screenshot({ path: path.join(outDir, `${name}.png`) });
      entry.info = await s.page.evaluate(pageInfo).catch((e) => ({ error: String(e) }));
    } catch (e) { entry.error = String(e).slice(0, 500); }
    Object.assign(entry, s.log, { totalMs: Date.now() - t });
    metrics.scenarios[name] = entry;
    await s.context.close();
    process.stdout.write(`${name}: ${entry.error ? 'ERROR ' + entry.error : 'ok'} (${entry.totalMs} ms, ready=${s.ready})\n`);
  };

  await record('full', gl, {});
  await record('checker', gl, { query: 'bg=checker' });
  await record('param-css', gl, { query: 'glass=css' });
  await record('param-css-checker', gl, { query: 'glass=css&bg=checker' });
  await record('nowebgl', nogl, {});
  await record('nowebgl-checker', nogl, { query: 'bg=checker' });
  await record('fresh-1280x800', gl, { width: 1280, height: 800 });

  await record('keyboard', gl, {}, async (page) => {
    const out = { tabsToSearch: null, focusPath: [] };
    const where = () => page.evaluate(() => {
      const a = document.activeElement;
      if (!a || a === document.body) return { inPill: false, desc: 'body' };
      const pill = document.querySelector('[data-bench="search-pill"]');
      const isField = a.matches('input, textarea, [contenteditable=""], [contenteditable="true"]');
      const desc = `${a.tagName.toLowerCase()}${a.id ? '#' + a.id : ''}${a.getAttribute('aria-label') ? `[${a.getAttribute('aria-label')}]` : ''}`;
      return { inPill: !!(pill && pill.contains(a) && isField), desc };
    });
    for (let i = 1; i <= 40; i++) {
      await page.keyboard.press('Tab');
      const w = await where();
      out.focusPath.push(w.desc);
      if (w.inPill) { out.tabsToSearch = i; break; }
    }
    await settle(page, 250);
    await page.screenshot({ path: path.join(outDir, 'keyboard-focus.png') });
    if (out.tabsToSearch == null) {
      // Not reachable by Tab: try a click on the pill so the typing check still runs.
      const box = await page.evaluate(() => { const p = document.querySelector('[data-bench="search-pill"]'); if (!p) return null; const r = p.getBoundingClientRect(); return { x: r.x + r.width * 0.6, y: r.y + r.height / 2 }; });
      if (box) await page.mouse.click(box.x, box.y);
      out.fallbackClick = !!box;
    }
    await page.keyboard.type('aero glass', { delay: 15 });
    await settle(page, 250);
    out.typedValue = await page.evaluate(() => { const a = document.activeElement; return a && 'value' in a ? a.value : (a ? a.textContent : null); });
    await page.screenshot({ path: path.join(outDir, 'keyboard-typed.png') });
    const urlBefore = page.url();
    await page.keyboard.press('Enter');
    await settle(page, 700);
    out.urlAfterEnter = page.url() === urlBefore ? 'unchanged' : page.url();
    out.activeAfterEnter = (await where()).desc;
    await page.screenshot({ path: path.join(outDir, 'keyboard-enter.png') });
    return out;
  });

  await record('resize', gl, {}, async (page) => {
    const steps = [[1180, 820], [1920, 1080], [W, H]];
    const out = { steps: [] };
    for (const [w, h] of steps) {
      await page.setViewportSize({ width: w, height: h });
      await settle(page, 1200);
      const name = w === W && h === H ? 'resize-back' : `resize-${w}x${h}`;
      await page.screenshot({ path: path.join(outDir, `${name}.png`) });
      out.steps.push({ name, info: await page.evaluate(pageInfo) });
    }
    return out;
  });

  await gl.close();
  await nogl.close();
  server.close();
  fs.writeFileSync(path.join(outDir, 'metrics.json'), JSON.stringify(metrics, null, 2) + '\n');
  console.log(`metrics -> ${path.join(outDir, 'metrics.json')}`);
}

main().catch((e) => { console.error(e); process.exit(1); });
