// Records every file each output page loads from the local repo server, so the site copies only those.
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require('playwright');
const [manifestPath, base, outPath] = process.argv.slice(2);
const manifest = JSON.parse(fs.readFileSync(manifestPath));
const browser = await chromium.launch({ channel: process.env.CHROME ? undefined : 'chromium', executablePath: process.env.CHROME || undefined });
const out = {};
for (const m of manifest) {
  const page = await browser.newPage({ viewport: { width: 1535, height: 1024 } });
  const got = new Set(), missing = new Set();
  page.on('response', (r) => {
    const u = r.url();
    if (!u.startsWith(base)) return;
    const p = decodeURIComponent(new URL(u).pathname.slice(1));
    (r.status() < 400 ? got : missing).add(p);
  });
  await page.goto(base + m.path, { waitUntil: 'load' }).catch(() => {});
  await page.waitForTimeout(3500);
  // Also follow the page's own background toggles, which load extra assets (checkerboard, CSS mode).
  for (const q of ['?bg=checker', '?glass=css', '?mode=css', '?checker=1']) {
    await page.goto(base + m.path + q, { waitUntil: 'load' }).catch(() => {});
    await page.waitForTimeout(1200);
  }
  out[m.id] = { got: [...got].sort(), missing: [...missing].sort() };
  console.log(m.id.padEnd(16), got.size, 'files', missing.size ? 'missing: ' + [...missing].join(' ') : '');
  await page.close();
}
fs.writeFileSync(outPath, JSON.stringify(out, null, 1));
await browser.close();
