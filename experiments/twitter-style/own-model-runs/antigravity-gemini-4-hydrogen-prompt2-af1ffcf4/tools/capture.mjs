import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire('/home/o/.nvm/versions/node/v22.23.1/lib/node_modules/playwright/package.json');
const { chromium } = require('playwright');

const ROOT = path.resolve(import.meta.dirname, '..');
const OUT = path.join(ROOT, 'screenshots');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.json': 'application/json',
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || '/').split('?')[0];
      const rel = urlPath === '/' ? 'index.html' : urlPath.replace(/^\/+/, '');
      const fullPath = path.resolve(ROOT, rel);
      // Never serve refs/ or parent dirs to keep references out of the browser page
      if (!fullPath.startsWith(ROOT + path.sep) || rel.startsWith('refs/')) {
        res.writeHead(403);
        res.end('Forbidden');
        return;
      }
      fs.readFile(fullPath, (err, data) => {
        if (err) {
          res.writeHead(404);
          res.end('Not found');
          return;
        }
        const ext = path.extname(fullPath);
        res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
        res.end(data);
      });
    });
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

async function captureMode(browser, baseUrl, query, filename, waitExtra = 250) {
  const page = await browser.newPage({ viewport: { width: 1535, height: 1024 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`console.error: ${m.text()}`);
  });
  await page.goto(`${baseUrl}/${query}`, { waitUntil: 'networkidle' });
  await page.evaluate(async () => {
    if (window.__aeroDemo?.waitReady) await window.__aeroDemo.waitReady();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    if (window.__aeroDemo) window.__aeroDemo.renderNow();
  });
  await page.waitForTimeout(waitExtra);
  await page.screenshot({ path: path.join(OUT, filename) });
  const rectCheck = await page.evaluate(() => {
    const pill = document.getElementById('search-form');
    const r = pill ? pill.getBoundingClientRect() : null;
    return {
      demo: window.__aeroDemo ? window.__aeroDemo.getState() : null,
      pillRect: r ? { x: r.left, y: r.top, w: r.width, h: r.height } : null,
    };
  });
  await page.close();
  return { errors, rectCheck };
}

async function runInteractiveChecks(browser, baseUrl) {
  const page = await browser.newPage({ viewport: { width: 1535, height: 1024 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`console.error: ${m.text()}`);
  });
  await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(200);

  // 1. Keyboard '/' focuses search input
  await page.keyboard.press('/');
  const focusedId = await page.evaluate(() => document.activeElement?.id);
  // 2. Typing filters feed items
  await page.keyboard.type('aero');
  const matchCount = await page.evaluate(() => document.querySelectorAll('.feed-row.is-match').length);
  const badgeText = await page.locator('#search-badge').textContent();
  await page.keyboard.press('Escape');
  const afterEscVal = await page.locator('#search-input').inputValue();

  // 3. Resize alignment check
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.waitForTimeout(180);
  const canvas1280 = await page.evaluate(() => {
    const c = document.getElementById('gl-canvas');
    const p = document.getElementById('search-form').getBoundingClientRect();
    return { cw: c.width, ch: c.height, pillX: p.left, pillW: p.width };
  });

  // 4. Settings popover, composer post & 'b' / 'g' shortcuts
  await page.setViewportSize({ width: 1535, height: 1024 });
  await page.locator('#composer-input').fill('Crystal refraction check');
  await page.locator('#post-btn').click();
  await page.waitForTimeout(100);
  const feedRowsAfterPost = await page.locator('#feed-card .feed-row').count();

  await page.locator('#settings-btn').click();
  const popoverVisible = await page.locator('#settings-popover').isVisible();
  await page.keyboard.press('Escape');
  const popoverClosed = !(await page.locator('#settings-popover').isVisible());

  await page.keyboard.press('b');
  await page.waitForTimeout(150);
  const afterB = await page.evaluate(() => window.__aeroDemo.getState().bg);
  await page.keyboard.press('g');
  await page.waitForTimeout(150);
  const afterG = await page.evaluate(() => ({
    fallback: window.__aeroDemo.getState().fallback,
    hasClass: document.documentElement.classList.contains('css-fallback'),
  }));

  await page.close();
  return {
    errors,
    focusedId,
    matchCount,
    badgeText,
    afterEscVal,
    canvas1280,
    feedRowsAfterPost,
    popoverVisible,
    popoverClosed,
    afterB,
    afterG,
  };
}

const { server, port } = await startServer();
const baseUrl = `http://127.0.0.1:${port}`;
const browser = await chromium.launch({
  headless: true,
  args: ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan', '--enable-webgl', '--ignore-gpu-blocklist'],
});

try {
  const mode = process.argv[2] || 'all';
  const results = {};
  if (mode === 'pill' || mode === 'all') {
    results.full = await captureMode(browser, baseUrl, '', 'full.png');
    results.pill = await captureMode(browser, baseUrl, '?view=pill', 'pill_isolated.png');
  }
  if (mode === 'all') {
    results.checker = await captureMode(browser, baseUrl, '?bg=checkerboard', 'full_checker.png');
    results.css = await captureMode(browser, baseUrl, '?fallback=css', 'full_css.png');
    results.cssChecker = await captureMode(browser, baseUrl, '?fallback=css&bg=checkerboard', 'full_css_checker.png');
    results.interactive = await runInteractiveChecks(browser, baseUrl);
  }
  console.log(JSON.stringify(results, null, 2));
} finally {
  await browser.close();
  server.close();
}
