// Deterministic frame capture of every output with a moving background, for the GIFs and the site previews.
// node capture.mjs <base url> <outputs.json> <out dir> <bg,bg,...> <workers> [ids]
// Writes <out>/<bg>/<id>/NNN.jpg (frames 0,2,4,...,142 of the 24 fps, 6 s loop = 12 fps) and <out>/original/<id>.jpg.
// Pages open at 1535 x 1024, or at their design's own size and pixel ratio when DESIGNS points at designs.json.
// Renders with SwiftShader (CPU) unless GPU_ARGS gives Chrome GPU flags, e.g. for the box's AMD card through Vulkan:
//   GPU_ARGS='--disable-gpu-sandbox --use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface'
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require('playwright');
const [base, outputsPath, outDir, bgList, workersArg = '4', only] = process.argv.slice(2);
const bgs = bgList.split(',');
let outputs = JSON.parse(fs.readFileSync(outputsPath)); outputs = outputs.outputs || outputs;
if (only) outputs = outputs.filter((o) => only.split(',').includes(o.id));
const jobs = [];
for (const o of outputs) for (const bg of bgs) jobs.push({ o, bg });
const STEP = 2, FRAMES = 144;
const designs = process.env.DESIGNS ? Object.fromEntries(JSON.parse(fs.readFileSync(process.env.DESIGNS)).map((d) => [d.id, d])) : {};
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

async function worker(n) {
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: [...(process.env.GPU_ARGS ? process.env.GPU_ARGS.split(' ') : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  while (jobs.length) {
    const { o, bg } = jobs.shift();
    const dir = `${outDir}/${bg}/${o.id}`;
    if (fs.existsSync(`${dir}/${String(FRAMES - STEP).padStart(3, '0')}.jpg`)) continue;
    fs.mkdirSync(dir, { recursive: true });
    const d = designs[o.design] || { w: 1535, h: 1024, dpr: 1 };
    const page = await browser.newPage({ viewport: { width: d.w, height: d.h }, deviceScaleFactor: d.dpr || 1 });
    const t0 = Date.now();
    try {
      await page.goto(`${base}o/${o.id}/?capture=1`, { waitUntil: 'load', timeout: 60000 }).catch(() => {});
      await page.waitForTimeout(3000);
      const origPath = `${outDir}/original/${o.id}.jpg`;
      if (!fs.existsSync(origPath)) {
        fs.mkdirSync(`${outDir}/original`, { recursive: true });
        await page.screenshot({ path: origPath, type: 'jpeg', quality: 92 });
      }
      const st = await page.evaluate((bg) => window.__motion.set(bg), bg);
      if (st && st.error) throw new Error(st.error);
      for (let i = 0; i < FRAMES; i += STEP) {
        await page.evaluate((i) => window.__motion.seek(i), i);
        await page.screenshot({ path: `${dir}/${String(i).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 92 });
      }
      fs.writeFileSync(`${dir}/status.json`, JSON.stringify(st));
      log(`w${n}`, o.id, bg, st.nudge, `${((Date.now() - t0) / 1000).toFixed(0)} s`);
    } catch (e) {
      log(`w${n}`, o.id, bg, 'FAILED', e.message.slice(0, 120));
    }
    await page.close();
  }
  await browser.close();
}
await Promise.all(Array.from({ length: Number(workersArg) }, (_, i) => worker(i)));
log('done');
