#!/usr/bin/env node
// Benchmark browser tool. Serves this folder on 127.0.0.1, opens index.html in
// the benchmark's pinned Chromium (159.0.8154.6, GPU WebGL) at 1535x1024, DPR 1,
// and saves a screenshot. Every entrant gets this same tool.
//
//   node tools/shoot.mjs [--query "bg=checker"] [--out shots/name.png]
//                        [--width 1535] [--height 1024] [--no-webgl]
//                        [--wait 0] [--pill] [--page index.html]
//
// --query     URL query string without "?", e.g. "bg=checker" or "glass=css"
// --out       PNG path (default shots/shot-<time>.png)
// --no-webgl  start Chromium with WebGL turned off (tests the CSS fallback)
// --wait      extra milliseconds to wait before the screenshot
// --pill      also save <out>-pill.png: the element with
//             data-bench="search-pill", framed like reference/reference-pill.png
//             and enlarged to 1024x162
// --page      page to open instead of index.html
//
// It waits for `window.benchReady === true` (up to 8 s), else 2 s after load.
// Requests to anything other than this local server are blocked and listed.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const TOOLS_DIR = path.dirname(fileURLToPath(import.meta.url));
const SITE_DIR = path.resolve(TOOLS_DIR, '..');
process.env.PLAYWRIGHT_BROWSERS_PATH ??= process.platform === 'linux'
  ? '/home/o/aero-glass-benchmark-persist-2026-12-09/harness/browsers'
  : '/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/harness/browsers';
const { chromium } = await import('playwright-core');

// Where the search pill sits inside reference/reference-pill.png (1024x162):
// its outer rim spans x 33..988 and y 22..134.
const RIM = { left: 33, right: 988, top: 22, bottom: 134 };

function parseArgs(argv) {
  const o = { query: '', out: '', width: 1535, height: 1024, webgl: true, wait: 0, pill: false, page: 'index.html' };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const next = () => argv[++i];
    if (a === '--query') o.query = next().replace(/^\?/, '');
    else if (a === '--out') o.out = next();
    else if (a === '--width') o.width = Number(next());
    else if (a === '--height') o.height = Number(next());
    else if (a === '--no-webgl') o.webgl = false;
    else if (a === '--wait') o.wait = Number(next());
    else if (a === '--pill') o.pill = true;
    else if (a === '--page') o.page = next();
    else if (a === '-h' || a === '--help') { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\nimport ')[0]); process.exit(0); }
    else { console.error(`unknown option ${a}`); process.exit(2); }
  }
  if (!o.out) o.out = path.join('shots', `shot-${new Date().toISOString().replace(/[:.]/g, '-')}.png`);
  return o;
}

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.gif': 'image/gif', '.wasm': 'application/wasm',
  '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.glsl': 'text/plain; charset=utf-8',
  '.vert': 'text/plain; charset=utf-8', '.frag': 'text/plain; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.ktx2': 'image/ktx2', '.hdr': 'application/octet-stream', '.bin': 'application/octet-stream',
};

export function startServer(root) {
  const server = http.createServer((req, res) => {
    try {
      const u = new URL(req.url, 'http://x');
      let p = path.normalize(decodeURIComponent(u.pathname)).replace(/^([/\\])+/, '');
      let file = path.join(root, p);
      if (file !== root && !file.startsWith(root + path.sep)) { res.writeHead(403).end(); return; }
      if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
      if (!fs.existsSync(file)) { res.writeHead(404).end('not found'); return; }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(file).pipe(res);
    } catch (e) { res.writeHead(500).end(String(e)); }
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

async function main() {
  const o = parseArgs(process.argv.slice(2));
  const server = await startServer(SITE_DIR);
  const origin = `http://127.0.0.1:${server.address().port}`;
  const args = o.webgl ? [] : ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'];
  // On the Linux box WebGL runs in software (SwiftShader), so the box's GPUs are never touched.
  if (process.platform === 'linux') args.push('--use-angle=swiftshader', '--enable-unsafe-swiftshader');
  const browser = await chromium.launch({ headless: true, channel: 'chromium', args });
  const page = await browser.newPage({ viewport: { width: o.width, height: o.height }, deviceScaleFactor: 1 });
  const log = { console: [], pageErrors: [], blocked: [], failed: [] };
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) log.console.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => log.pageErrors.push(String(e)));
  page.on('requestfailed', (r) => { if (!r.url().startsWith(origin)) return; log.failed.push(`${r.url()} ${r.failure()?.errorText}`); });
  await page.route('**/*', (route) => {
    const u = route.request().url();
    if (u.startsWith(origin) || u.startsWith('data:') || u.startsWith('blob:')) return route.continue();
    log.blocked.push(u);
    return route.abort();
  });
  const url = `${origin}/${o.page}${o.query ? `?${o.query}` : ''}`;
  const t0 = Date.now();
  await page.goto(url, { waitUntil: 'load', timeout: 30000 });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  let ready = false;
  try { await page.waitForFunction(() => window.benchReady === true, null, { timeout: 8000 }); ready = true; }
  catch { await page.waitForTimeout(2000); }
  if (o.wait > 0) await page.waitForTimeout(o.wait);
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  fs.mkdirSync(path.dirname(path.resolve(o.out)), { recursive: true });
  await page.screenshot({ path: o.out, animations: 'allow' });
  const summary = { url, viewport: `${o.width}x${o.height}@1x`, webgl: o.webgl, chromium: browser.version(), benchReady: ready, ms: Date.now() - t0, out: o.out };

  if (o.pill) {
    const box = await page.evaluate(() => {
      const el = document.querySelector('[data-bench="search-pill"]');
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.x, y: r.y, w: r.width, h: r.height };
    });
    if (!box) summary.pill = 'no element with data-bench="search-pill"';
    else {
      const k = box.w / (RIM.right - RIM.left);
      const crop = { x: box.x - RIM.left * k, y: box.y + box.h / 2 - ((RIM.top + RIM.bottom) / 2) * k, w: 1024 * k, h: 162 * k };
      const png = fs.readFileSync(o.out).toString('base64');
      const pillOut = o.out.replace(/\.png$/i, '') + '-pill.png';
      const view = await browser.newPage({ viewport: { width: 1024, height: 162 }, deviceScaleFactor: 1 });
      await view.setContent('<body style="margin:0"><canvas width="1024" height="162"></canvas></body>');
      await view.evaluate(async ({ png, crop }) => {
        const img = new Image();
        img.src = `data:image/png;base64,${png}`;
        await img.decode();
        const ctx = document.querySelector('canvas').getContext('2d');
        ctx.imageSmoothingQuality = 'high';
        ctx.drawImage(img, crop.x, crop.y, crop.w, crop.h, 0, 0, 1024, 162);
      }, { png, crop });
      await view.locator('canvas').screenshot({ path: pillOut });
      summary.pill = { element: box, crop, out: pillOut };
    }
  }
  await browser.close();
  server.close();
  console.log(JSON.stringify({ ...summary, ...log }, null, 2));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((e) => { console.error(e); process.exit(1); });
}
