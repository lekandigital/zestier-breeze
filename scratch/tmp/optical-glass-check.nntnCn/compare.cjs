const { chromium } = require('/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark/tools/node_modules/playwright');
const { PNG } = require('/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark/tools/node_modules/pngjs');
const fs = require('node:fs');
const dir = '/tmp/optical-glass-check.nntnCn';
(async () => {
  const browser = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 840 } });
    for (const [name, url] of [
      ['startup', 'file:///Users/lekan/Downloads/frutiger_aero_optical_glass_search_pill_webgl2_dom.html'],
      ...process.argv.slice(2).map(name => [name, `file://${dir}/${name}.html`])
    ]) {
      await page.goto(url);
      const clip = { x: 358, y: 309, width: 564, height: 87 };
      await page.screenshot({ path: `${dir}/${name}-crop.png`, clip });
      console.log(name, `${dir}/${name}-crop.png`);
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
