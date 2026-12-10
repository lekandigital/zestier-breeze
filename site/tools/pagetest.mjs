import { createRequire } from 'node:module';
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require('playwright');
const [base, out] = process.argv.slice(2);
const browser = await chromium.launch({ channel: 'chromium' });
for (const scheme of ['light', 'dark']) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, colorScheme: scheme });
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 120)); });
  await page.goto(base, { waitUntil: 'load' });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${scheme}-top.png` });
  if (scheme === 'light') {
    await page.click('.card[data-id="r1-claude-2"]');
    await page.waitForTimeout(500);
    await page.selectOption('#vcmp', 'r2-gpt-2');
    await page.waitForTimeout(6000);
    await page.screenshot({ path: `${out}-viewer.png` });
    const st = await page.$$eval('.pane .status', (els) => els.map((e) => e.textContent));
    console.log('viewer status', st, 'hash', await page.evaluate(() => location.hash));
    await page.keyboard.press('Escape');
    await page.click('#blindtog');
    await page.waitForTimeout(800);
    await page.screenshot({ path: `${out}-blind.png` });
  }
  console.log(scheme, 'errors:', errs.filter((e) => !/previews\/|404|Failed to load resource/.test(e)).slice(0, 5));
  await page.close();
}
await browser.close();
