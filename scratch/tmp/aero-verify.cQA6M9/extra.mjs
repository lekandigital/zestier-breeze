import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(resolve('../tools/package.json'));
const { chromium } = require('playwright');
const { PNG } = require('pngjs');
const directory = new URL('./', import.meta.url);
const base = 'http://127.0.0.1:8175/';
const browser = await chromium.launch({
  channel: 'chromium',
  args: ['--force-color-profile=srgb', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
const desktop = { width: 1535, height: 1024 };
const mobile = { width: 390, height: 844 };
const output = {};
const errors = [];
const test = async (name, action) => {
  try {
    output[name] = await action();
    console.log('PASS', name, JSON.stringify(output[name]));
  } catch (error) {
    output[name] = { failure: error.message };
    errors.push(name);
    console.log('FAIL', name, error.message);
  }
};
function differentPixels(left, right) {
  const a = PNG.sync.read(left);
  const b = PNG.sync.read(right);
  let difference = 0;
  for (let i = 0; i < a.data.length; i += 4) {
    if (Math.max(...[0, 1, 2].map(channel => Math.abs(a.data[i + channel] - b.data[i + channel]))) > 8) {
      difference++;
    }
  }
  return difference;
}
async function mode(page, background, renderer) {
  await page.waitForFunction(([expectedBackground, expectedRenderer]) => {
    const root = document.documentElement;
    return root.dataset.background === expectedBackground && root.dataset.renderer === expectedRenderer;
  }, [background, renderer], { timeout: 12000 });
  const screen = await page.evaluate(() => ({
    width: innerWidth,
    height: innerHeight,
    scrollWidth: document.documentElement.scrollWidth,
    webglCanvases: [...document.querySelectorAll('canvas')].filter(canvas => {
      const style = getComputedStyle(canvas);
      return canvas.clientWidth && canvas.clientHeight && style.visibility === 'visible' && Number(style.opacity) > 0;
    }).map(canvas => [canvas.width, canvas.height]),
  }));
  assert.equal(screen.scrollWidth, screen.width);
  assert.equal(screen.webglCanvases.length, renderer === 'webgl' ? 1 : 0);
  return screen;
}
const getInput = page => page.locator('form[role="search"] input:not([type="hidden"])');
async function pageAt(path = '', options = {}) {
  const context = await browser.newContext({ viewport: desktop, deviceScaleFactor: 1, reducedMotion: 'reduce', ...options });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') pageErrors.push(message.text());
  });
  page.collectedErrors = pageErrors;
  await page.goto(new URL(path, base).href);
  return page;
}
try {
  await test('combined CSS checkerboard', async () => {
    const page = await pageAt('?background=checkerboard&renderer=css');
    try {
      const screen = await mode(page, 'checkerboard', 'css');
      await page.screenshot({ path: new URL('combined.png', directory).pathname });
      const form = page.getByRole('search');
      assert.equal(await form.count(), 1);
      assert.equal(await getInput(page).isVisible(), true);
      assert.deepEqual(page.collectedErrors, []);
      return screen;
    } finally {
      await page.context().close();
    }
  });
  await test('keyboard focus and local search feedback', async () => {
    const page = await pageAt();
    try {
      await mode(page, 'wallpaper', 'webgl');
      const form = page.getByRole('search');
      const input = getInput(page);
      const bounds = await form.boundingBox();
      const clip = {
        x: Math.max(0, bounds.x - 10),
        y: Math.max(0, bounds.y - 10),
        width: Math.min(desktop.width - bounds.x, bounds.width + 20),
        height: Math.min(desktop.height - bounds.y, bounds.height + 20),
      };
      const initial = await page.screenshot({ clip });
      await page.keyboard.press('Tab');
      assert.equal(await input.evaluate(el => el === document.activeElement), true);
      const focused = await page.screenshot({ clip });
      const changedPixels = differentPixels(initial, focused);
      assert.ok(changedPixels > 50, 'Expected the focus state to change visible pixels in the form');
      await page.keyboard.type('aero refraction');
      await page.keyboard.press('Enter');
      const status = page.locator('#search-status');
      await status.waitFor({ state: 'visible' });
      assert.match(await status.textContent(), /aero refraction/i);
      assert.equal(page.url(), base);
      assert.deepEqual(page.collectedErrors, []);
      return { changedPixels, feedback: await status.textContent() };
    } finally {
      await page.context().close();
    }
  });
  await test('live options and resize', async () => {
    const page = await pageAt();
    try {
      await mode(page, 'wallpaper', 'webgl');
      const details = page.locator('#demo-options');
      await details.locator('summary').click();
      const background = page.locator('#demo-background');
      const renderer = page.locator('#demo-renderer');
      await background.selectOption('checkerboard');
      await mode(page, 'checkerboard', 'webgl');
      assert.equal(new URL(page.url()).searchParams.get('background'), 'checkerboard');
      await renderer.selectOption('css');
      await mode(page, 'checkerboard', 'css');
      await renderer.selectOption({ index: 0 });
      await mode(page, 'checkerboard', 'webgl');
      await details.locator('summary').click();
      await page.setViewportSize(mobile);
      await page.waitForFunction(() => {
        const canvas = document.querySelector('canvas');
        return Math.abs(canvas.width / canvas.height - innerWidth / innerHeight) < 0.005;
      });
      const screen = await mode(page, 'checkerboard', 'webgl');
      const input = getInput(page);
      const bounds = await input.boundingBox();
      assert.ok(bounds?.width > 160 && bounds.x >= 0 && bounds.x + bounds.width <= mobile.width);
      assert.ok(bounds?.height >= 24 && bounds.y >= 0 && bounds.y + bounds.height <= mobile.height);
      await input.fill('checkerboard');
      await input.press('Enter');
      await page.screenshot({ path: new URL('mobile.png', directory).pathname });
      assert.deepEqual(page.collectedErrors, []);
      return { bounds, ...screen };
    } finally {
      await page.context().close();
    }
  });
  await test('local standalone file modes', async () => {
    const file = pathToFileURL(resolve('index.html')).href;
    const checks = [];
    for (const [query, background] of [
      ['', 'wallpaper'],
      ['?background=checkerboard', 'checkerboard'],
      ['?renderer=css', 'wallpaper'],
      ['?background=checkerboard&renderer=css', 'checkerboard'],
    ]) {
      const page = await pageAt(file + query);
      try {
        await mode(page, background, 'css');
        assert.equal(await getInput(page).isVisible(), true);
        assert.deepEqual(page.collectedErrors, []);
        checks.push({ query: query || '(default)', background, renderer: 'css' });
      } finally {
        await page.context().close();
      }
    }
    return checks;
  });
} finally {
  await browser.close();
  await writeFile(new URL('extra.json', directory), JSON.stringify(output, null, 2) + '\n');
}
if (errors.length) process.exitCode = 1;
