// Dump the page's geometry for the fitters: every glass element (rect, material, radius)
// and every content box drawn above the glass (icons, separators, dots, avatars' insides).
//
//   node tools/boxes.mjs [--page index.html] [--out tools/boxes.json]
//
// Rects are CSS px at 1535x1024, DPR 1, top-left origin.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './shoot.mjs';

const TOOLS_DIR = path.dirname(fileURLToPath(import.meta.url));
const SITE_DIR = path.resolve(TOOLS_DIR, '..');
process.env.PLAYWRIGHT_BROWSERS_PATH ??= '/Users/lekan/Dev/aero-glass-benchmark-2026-12-09/harness/browsers';
const { chromium } = await import('playwright-core');

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const page_ = opt('--page', 'index.html');
const out = opt('--out', 'tools/boxes.json');

const server = await startServer(SITE_DIR);
const origin = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ headless: true, channel: 'chromium' });
const page = await browser.newPage({ viewport: { width: 1535, height: 1024 }, deviceScaleFactor: 1 });
await page.route('**/*', (r) => (r.request().url().startsWith(origin) || r.request().url().startsWith('data:') ? r.continue() : r.abort()));
await page.goto(`${origin}/${page_}?glass=css`, { waitUntil: 'load' });
const data = await page.evaluate(() => {
  const rect = (el) => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; };
  const glass = [...document.querySelectorAll('[data-glass]')].map((el, i) => ({
    i, glass: el.dataset.glass, fit: el.dataset.fit || null, cls: el.className.baseVal ?? el.className, rect: rect(el),
    radius: getComputedStyle(el).borderTopLeftRadius, params: el.dataset.glassParams || null,
  }));
  const content = [...document.querySelectorAll('svg, .sep, .dot, .dots, input, .row::before')]
    .filter((el) => !el.closest('#search-results, #settings') && !el.closest('defs') && el.getBoundingClientRect().width > 0)
    .map((el) => ({ tag: el.tagName.toLowerCase(), cls: el.className.baseVal ?? el.className, rect: rect(el) }));
  // feed row separators are ::before pseudo-elements: report them from their rows
  const seps = [...document.querySelectorAll('.row + .row')].map((el) => {
    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el, '::before');
    return { tag: 'sep', cls: 'row-sep', rect: [r.left + parseFloat(cs.left), r.top + parseFloat(cs.top), r.width - parseFloat(cs.left) - parseFloat(cs.right), parseFloat(cs.height) || 1] };
  });
  return { glass, content: content.concat(seps) };
});
fs.writeFileSync(out, JSON.stringify(data, null, 1));
console.log(`${data.glass.length} glass, ${data.content.length} content -> ${out}`);
await browser.close();
server.close();
