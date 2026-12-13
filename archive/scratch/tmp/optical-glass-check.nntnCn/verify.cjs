const { chromium } = require('/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark/tools/node_modules/playwright');
const { PNG } = require('/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark/tools/node_modules/pngjs');
const assert = require('node:assert/strict');
const mode = process.argv[2] || 'default';
const dir = '/tmp/optical-glass-check.nntnCn';
const url = 'file:///Users/lekan/Downloads/frutiger_aero_optical_glass_search_pill_webgl2_dom.html';

const color = (image, x, y) => Array.from(image.data.subarray((y * image.width + x) * 4, (y * image.width + x) * 4 + 3));
const distance = (a, b) => Math.max(...a.map((v, i) => Math.abs(v - b[i])));
const changedPixels = (a, b, rect) => {
  let count = 0;
  for (let y = rect.y; y < rect.y + rect.h; y++) {
    for (let x = rect.x; x < rect.x + rect.w; x++) {
      if (distance(color(a, x, y), color(b, x, y)) > 6) count++;
    }
  }
  return count;
};

(async () => {
  const browser = await chromium.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    args: mode === 'software' ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : []
  });
  try {
    const width = 1280;
    const height = 840;
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: mode === 'software' ? 2 : 1 });
    const errors = [];
    const network = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
    page.on('request', request => { if (/^https?:/.test(request.url())) network.push(request.url()); });
    await page.context().setOffline(true);
    await page.goto(url);
    const frame = async (tag) => {
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      return PNG.sync.read(await page.screenshot({ path: `${dir}/${mode}-${tag}.png`, scale: 'css', timeout: 10000 }));
    };

    const wallpaper = await frame('default');
    const canvas = await page.locator('#gl-canvas').evaluate(el => {
      const gl = el.getContext('webgl2');
      const renderer = gl.getExtension('WEBGL_debug_renderer_info');
      return {
        width: el.width, height: el.height, error: gl.getError(), dpr: devicePixelRatio,
        renderer: renderer ? gl.getParameter(renderer.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)
      };
    });
    assert.equal(canvas.width, width * canvas.dpr);
    assert.equal(canvas.height, height * canvas.dpr);
    assert.equal(canvas.error, 0);
    const top = color(wallpaper, 40, 30);
    const bottom = color(wallpaper, 40, 800);
    assert.ok(top[2] > top[1] + 30, `blue sky ${top}`);
    assert.ok(bottom[1] > bottom[2] + 30, `green hill ${bottom}`);

    const pill = page.locator('#search-pill');
    const pillBounds = await pill.boundingBox();
    const pillRect = { x: Math.ceil(pillBounds.x), y: Math.ceil(pillBounds.y), w: Math.floor(pillBounds.width), h: Math.floor(pillBounds.height) };
    const search = page.locator('#search-input');
    await search.click();
    await page.keyboard.type('green sky');
    assert.equal(await search.inputValue(), 'green sky');
    assert.equal(await page.locator('#btn-grid.active').count(), 0);
    await search.fill('');
    await search.blur();

    await page.keyboard.press('g');
    assert.equal(await page.locator('#btn-grid.active').count(), 1);
    const grid = await frame('grid');
    assert.ok(distance(color(grid, 30, 30), color(grid, 50, 30)) > 80);
    assert.ok(distance(color(grid, 30, 30), color(wallpaper, 30, 30)) > 30);

    await page.locator('#btn-normals').click();
    const normals = await frame('normals');
    assert.ok(changedPixels(normals, grid, pillRect) > 2000, 'normals change rendered pill');
    await page.locator('#btn-normals').click();
    await page.locator('#btn-pure').click();
    const pure = await frame('pure');
    const opticsDelta = changedPixels(pure, grid, pillRect);
    assert.ok(opticsDelta > 500, 'pure refraction removes lighting');
    await page.locator('#btn-pure').click();
    await page.locator('#btn-css').click();
    assert.ok(await pill.evaluate(el => el.classList.contains('css-fallback')));
    const css = await frame('css');
    assert.ok(changedPixels(css, grid, pillRect) > 500, 'CSS fallback is visually different');
    await page.locator('#btn-css').click();

    const ssaa = page.locator('#chk-ssaa');
    await ssaa.uncheck();
    const singleSample = await frame('single-sample');
    assert.ok(changedPixels(singleSample, grid, pillRect) > 50, 'SSAA changes rendered bevel edges');
    await ssaa.check();

    const slider = page.locator('#sl-thickness');
    await slider.fill('75');
    assert.equal(await page.locator('#val-thickness').textContent(), '75.0');
    const thick = await frame('thick');
    assert.ok(changedPixels(thick, grid, pillRect) > 100, 'thickness changes refraction');
    await page.locator('#btn-reset').click();
    assert.equal(await slider.inputValue(), '26');
    assert.equal(await page.locator('#btn-grid.active').count(), 0);

    await page.locator('#btn-hide-hud').click();
    assert.equal(await page.locator('#hud.hidden').count(), 1);
    await page.locator('#hud-show-btn').click();
    assert.equal(await page.locator('#hud.hidden').count(), 0);

    await page.mouse.move(pillBounds.x + 20, pillBounds.y + 30);
    await page.mouse.down();
    await page.mouse.move(pillBounds.x - 40, pillBounds.y + 75, { steps: 4 });
    await page.mouse.up();
    assert.ok(Math.abs((await pill.boundingBox()).x - (pillBounds.x - 60)) < 2);
    assert.ok(Math.abs((await pill.boundingBox()).y - (pillBounds.y + 45)) < 2);
    const moved = await frame('moved');
    assert.ok(changedPixels(moved, wallpaper, pillRect) > 500, 'optical shape follows DOM drag');
    await page.locator('#btn-center').click();
    assert.ok(Math.abs((await pill.boundingBox()).x - pillBounds.x) < 2);

    await page.mouse.move(180, 110);
    await page.mouse.down();
    await page.mouse.move(250, 210, { steps: 4 });
    await page.mouse.up();
    const panned = await frame('panned');
    assert.ok(distance(color(panned, 135, 450), color(wallpaper, 135, 450)) > 10, 'canvas dragging pans wallpaper');

    const red = new PNG({ width: 32, height: 20 });
    for (let i = 0; i < red.data.length; i += 4) red.data.set([221, 21, 31, 255], i);
    const redFile = { name: 'test-red.png', mimeType: 'image/png', buffer: PNG.sync.write(red) };
    const chooserPromise = page.waitForEvent('filechooser');
    await page.locator('#btn-upload').click();
    await (await chooserPromise).setFiles(redFile);
    await page.getByText('Loaded wallpaper: test-red.png', { exact: true }).waitFor({ state: 'visible' });
    const uploaded = await frame('uploaded');
    assert.ok(distance(color(uploaded, 150, 110), [221, 21, 31]) <= 2, 'uploaded wallpaper reaches GL texture');

    const green = new PNG({ width: 32, height: 20 });
    for (let i = 0; i < green.data.length; i += 4) green.data.set([23, 174, 45, 255], i);
    await page.locator('#btn-grid').click();
    await page.evaluate(bytes => {
      const dataTransfer = new DataTransfer();
      dataTransfer.items.add(new File([Uint8Array.from(bytes)], 'test-green.png', { type: 'image/png' }));
      window.dispatchEvent(new DragEvent('drop', { dataTransfer, cancelable: true }));
    }, [...PNG.sync.write(green)]);
    await page.getByText('Loaded wallpaper: test-green.png', { exact: true }).waitFor({ state: 'visible' });
    assert.equal(await page.locator('#btn-grid.active').count(), 0);
    const dropped = await frame('dropped');
    assert.ok(distance(color(dropped, 150, 110), [23, 174, 45]) <= 2, 'dropped wallpaper reaches GL texture');

    await page.setViewportSize({ width: 1024, height: 700 });
    await frame('resized');
    assert.equal(await page.locator('#gl-canvas').evaluate(el => el.width), 1024 * canvas.dpr);
    assert.equal(await page.locator('#gl-canvas').evaluate(el => el.height), 700 * canvas.dpr);
    assert.deepEqual(errors, []);
    assert.deepEqual(network, []);
    console.log(JSON.stringify({ mode, ...canvas, sky: top, hill: bottom, opticsDelta, controls: 'passed', errors, network }));
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
