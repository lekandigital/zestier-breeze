// node tools/boxes.mjs "css selector": prints the page-px bounding boxes of the matching elements (1535x1024, DPR 1)
import path from 'node:path';
import { fileURLToPath } from 'node:url';
process.env.PLAYWRIGHT_BROWSERS_PATH ??= '/Users/lekan/Dev/aero-glass-benchmark-2026-12-09/harness/browsers';
const { chromium } = await import('playwright-core');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const http = await import('node:http'); const fs = await import('node:fs');
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); fs.readFile(f.endsWith('/') ? f + 'index.html' : f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.js') ? 'text/javascript' : f.endsWith('.png') ? 'image/png' : 'application/octet-stream' }); r.end(d); }); });
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 1535, height: 1024 }, deviceScaleFactor: 1 });
await page.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
await page.waitForFunction(() => window.benchReady === true, null, { timeout: 60000 }).catch(() => {});
const out = await page.evaluate((sel) => [...document.querySelectorAll(sel)].map((e) => { const r = e.getBoundingClientRect(); return [e.closest("[aria-label]")?.getAttribute("aria-label") || "", +r.x.toFixed(2), +r.y.toFixed(2), +r.width.toFixed(2), +r.height.toFixed(2), e.querySelector("use")?.getAttribute("href") || "", e.style.left, e.style.top]; }), process.argv[2]);
for (const o of out) console.log(o.join('\t'));
await browser.close(); srv.close();
