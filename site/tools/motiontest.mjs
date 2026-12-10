// For each output (and optionally each nudge): original, then a moving background at frames 0 and 72.
// Prints the shim's status and how much the frame and the central glass area change between the two frames.
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require('playwright');
const [outputsPath, base, outDir, bg = 'earth', only, nudge] = process.argv.slice(2);
let outputs = JSON.parse(fs.readFileSync(outputsPath)); outputs = outputs.outputs || outputs;
fs.mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch({ channel: process.env.CHROME ? undefined : 'chromium', executablePath: process.env.CHROME || undefined });
const results = fs.existsSync(`${outDir}/results.json`) ? JSON.parse(fs.readFileSync(`${outDir}/results.json`)) : {};
const diff = (a, b, box) => {
  // a, b: raw RGBA of 1535x1024; box: [x0,y0,x1,y1]
  let n = 0, ch = 0;
  for (let y = box[1]; y < box[3]; y += 2) for (let x = box[0]; x < box[2]; x += 2) {
    const i = (y * 1535 + x) * 4; n++;
    if (Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])) > 8) ch++;
  }
  return Math.round(1000 * ch / n) / 10;
};
async function grab(page) { return { png: await page.screenshot(), d: null }; }
for (const o of outputs) {
  if (only && only !== 'all' && !only.split(',').includes(o.id)) continue;
  const page = await browser.newPage({ viewport: { width: 1535, height: 1024 } });
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  const q = nudge ? `&nudge=${encodeURIComponent(nudge)}` : '';
  await page.goto(`${base}o/${o.id}/?capture=1${q}`, { waitUntil: 'load' }).catch(() => {});
  await page.waitForTimeout(2500);
  const tag = nudge ? `-${nudge.replace(/[^a-z]/g, '')}` : '';
  const g0 = await grab(page);
  fs.writeFileSync(`${outDir}/${o.id}${tag}-orig.png`, g0.png);
  let st;
  try {
    st = await page.evaluate((bg) => window.__motion.set(bg), bg);
    await page.evaluate(() => window.__motion.seek(0));
    const g1 = await grab(page);
    st = await page.evaluate(() => window.__motion.seek(72));
    const g2 = await grab(page);
    fs.writeFileSync(`${outDir}/${o.id}${tag}-f0.png`, g1.png);
    fs.writeFileSync(`${outDir}/${o.id}${tag}-f72.png`, g2.png);
  } catch (e) { st = { error: e.message }; }
  results[o.id + tag] = { ...st, pageErrors: errs.slice(0, 3) };
  console.log((o.id + tag).padEnd(22), 'nudge', String(st.nudge).padEnd(10), 'gl', st.glTextures, 'css', st.cssTargets, st.error || '', errs.length ? 'ERR ' + errs[0].slice(0, 60) : '');
  await page.close();
}
fs.writeFileSync(`${outDir}/results.json`, JSON.stringify(results, null, 1));
await browser.close();
