import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require('playwright');
const [outputsPath, base, outDir, bg = 'bubbles', only] = process.argv.slice(2);
let outputs = JSON.parse(fs.readFileSync(outputsPath)); outputs = outputs.outputs || outputs;
fs.mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch({ channel: process.env.CHROME ? undefined : 'chromium', executablePath: process.env.CHROME || undefined, args: ['--autoplay-policy=no-user-gesture-required'] });
const results = {};
for (const o of outputs) {
  if (only && !only.split(',').includes(o.id)) continue;
  const page = await browser.newPage({ viewport: { width: 1535, height: 1024 } });
  await page.goto(`${base}o/${o.id}/?bg=${bg}`, { waitUntil: 'load' }).catch(() => {});
  await page.waitForTimeout(4000);
  fs.writeFileSync(`${outDir}/${o.id}-f0.png`, await page.screenshot());
  await page.waitForTimeout(400);
  fs.writeFileSync(`${outDir}/${o.id}-f72.png`, await page.screenshot());
  fs.copyFileSync(`${outDir}/${o.id}-f0.png`, `${outDir}/${o.id}-orig.png`);
  const st = await page.evaluate(() => ({ ...window.__motion.status, t: window.__motion.source && window.__motion.source.el ? window.__motion.source.el.currentTime : null }));
  results[o.id] = st;
  await page.close();
}
fs.writeFileSync(`${outDir}/results.json`, JSON.stringify(results, null, 1));
await browser.close();
