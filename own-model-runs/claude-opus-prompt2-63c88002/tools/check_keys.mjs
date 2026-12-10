// Keyboard checks the harness does not cover: '/' focuses the search field from anywhere (but not while
// typing in a field), Esc closes the results and then clears the field, Esc closes the settings popover and
// returns focus to the gear. Prints one line per check and exits 1 if any fails.
//   node tools/check_keys.mjs [--query theme=dark]
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './shoot.mjs';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= '/Users/lekan/Dev/aero-glass-benchmark-2026-12-09/harness/browsers';
const { chromium } = await import('playwright-core');
const SITE_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const qi = process.argv.indexOf('--query');
const query = qi > 0 ? process.argv[qi + 1].replace(/^\?/, '') : '';

const server = await startServer(SITE_DIR);
const origin = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ headless: true, channel: 'chromium' });
const page = await browser.newPage({ viewport: { width: 1535, height: 1024 }, deviceScaleFactor: 1 });
const log = [];
page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) log.push(`${m.type()}: ${m.text()}`); });
page.on('pageerror', (e) => log.push(String(e)));
const url = `${origin}/index.html${query ? `?${query}` : ''}`;
await page.goto(url, { waitUntil: 'load' });
await page.waitForFunction(() => window.benchReady === true, null, { timeout: 15000 });

const results = [];
const check = (name, ok, detail = '') => results.push({ name, ok: !!ok, detail });
const active = () => page.evaluate(() => {
  const a = document.activeElement;
  return a ? (a.matches('[data-bench="search-pill"] input') ? 'search' : a.matches('.gear') ? 'gear' : a.tagName.toLowerCase() + (a.className ? '.' + String(a.className).split(' ')[0] : '')) : 'none';
});
const hidden = (sel) => page.evaluate((s) => { const e = document.querySelector(s); return !e || e.hidden || getComputedStyle(e).display === 'none'; }, sel);
const value = () => page.evaluate(() => document.querySelector('[data-bench="search-pill"] input').value);

// '/' from the page body
await page.evaluate(() => document.activeElement && document.activeElement.blur());
await page.keyboard.press('/');
check("'/' focuses the search field", (await active()) === 'search', await active());
check("'/' is not typed into the field", (await value()) === '', JSON.stringify(await value()));

// type + Enter: results, URL unchanged, focus kept
await page.keyboard.type('aero glass');
await page.keyboard.press('Enter');
await page.waitForTimeout(150);
check('Enter opens the results popover', !(await hidden('#search-results')));
check('URL unchanged after Enter', page.url() === url, page.url());
check('focus stays in the field after Enter', (await active()) === 'search', await active());

// '/' while typing is just a character
await page.keyboard.type('/');
check("'/' while typing is typed", (await value()) === 'aero glass/', JSON.stringify(await value()));

// Esc: closes the results first, then clears the field
await page.keyboard.press('Escape');
check('Esc closes the results', await hidden('#search-results'));
check('first Esc keeps the text', (await value()) === 'aero glass/', JSON.stringify(await value()));
await page.keyboard.press('Escape');
check('second Esc clears the field', (await value()) === '', JSON.stringify(await value()));

// settings: open with the gear, Esc closes it and returns focus to the gear
await page.click('.gear');
await page.waitForTimeout(100);
check('gear opens the settings popover', !(await hidden('#settings')));
check('focus moves into the settings', (await active()) !== 'gear' && (await active()) !== 'search', await active());
await page.keyboard.press('Escape');
check('Esc closes the settings', await hidden('#settings'));
check('focus returns to the gear', (await active()) === 'gear', await active());

// '/' after that still works (focus on a button)
await page.keyboard.press('/');
check("'/' from the gear focuses the field", (await active()) === 'search', await active());

check('no console messages or page errors', log.length === 0, log.join(' | '));

await browser.close();
server.close();
let bad = 0;
for (const r of results) { console.log(`${r.ok ? 'ok  ' : 'FAIL'} ${r.name}${r.detail && !r.ok ? `  (${r.detail})` : ''}`); if (!r.ok) bad++; }
console.log(bad ? `${bad} failed` : `all ${results.length} passed`);
process.exit(bad ? 1 : 0);
