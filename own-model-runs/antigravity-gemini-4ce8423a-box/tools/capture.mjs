import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { mkdir, realpath, stat, writeFile } from 'node:fs/promises';
import { dirname, extname, isAbsolute, join, relative, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { chromium } from 'playwright';
import { PNG } from 'pngjs';

const viewport = { width: 1535, height: 1024 };
const pillSize = { width: 1024, height: 162 };
const referencePill = { x: 1034.5, y: 34.4, width: 372.5, height: 59.1 };
const deviceScaleFactor = 1;
const launchArgs = ['--force-color-profile=srgb', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const screenshotOptions = { animations: 'disabled', timeout: 20000 };
const variants = {
  wallpaper: {},
  checkerboard: { background: 'checkerboard' },
  'css-fallback': { renderer: 'css' },
};
const contentTypes = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.avif': 'image/avif',
  '.svg': 'image/svg+xml',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
};

const help = `Usage
  node capture.mjs [--pill-selector SELECTOR] DEMO_DIRECTORY_OR_URL OUTPUT_DIRECTORY
  node capture.mjs --image [--path '/?background=checkerboard'] DEMO_DIRECTORY_OR_URL OUTPUT.png

The first form saves wallpaper, checkerboard and forced CSS screenshots, plus a
1024 × 162 pill crop from each full frame and capture.json with diagnostic checks.
The second form saves one 1535 × 1024 preview with the same browser settings.
Supply an HTTP(S) URL, or a directory with index.html to start a temporary local
server. All pill crops use the matching area in the full reference frame. The
metadata includes the demo's form bounds, found by form[role=search] by default.
Off-origin requests are blocked so each demo uses its own standalone files.

Setup
  npm ci
  npm run install-browser
`;

async function serveDirectory(directory) {
  const root = await realpath(directory);
  const server = createServer(async (request, response) => {
    try {
      const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
      let path = await realpath(resolve(root, `.${pathname}`));
      if ((await stat(path)).isDirectory()) path = await realpath(join(path, 'index.html'));
      const fromRoot = relative(root, path);
      if (fromRoot === '..' || fromRoot.startsWith('../') || isAbsolute(fromRoot)) {
        response.writeHead(403).end();
        return;
      }
      response.writeHead(200, {
        'Content-Type': contentTypes[extname(path).toLowerCase()] ?? 'application/octet-stream',
        'Cache-Control': 'no-store',
        'X-Content-Type-Options': 'nosniff',
      });
      createReadStream(path).on('error', () => response.destroy()).pipe(response);
    } catch {
      response.writeHead(404).end();
    }
  });
  await new Promise((resolveListen, rejectListen) => {
    server.once('error', rejectListen);
    server.listen(0, '127.0.0.1', resolveListen);
  });
  return { server, url: new URL(`http://127.0.0.1:${server.address().port}/`) };
}

function enlargePill(image, crop) {
  const output = new PNG({ ...pillSize });
  for (let y = 0; y < output.height; y++) {
    const sourceY = Math.max(0, crop.y + (y + 0.5) * crop.height / output.height - 0.5);
    const top = Math.floor(sourceY);
    const bottom = Math.min(top + 1, image.height - 1);
    const verticalWeight = sourceY - top;
    for (let x = 0; x < output.width; x++) {
      const sourceX = Math.max(0, crop.x + (x + 0.5) * crop.width / output.width - 0.5);
      const left = Math.floor(sourceX);
      const right = Math.min(left + 1, image.width - 1);
      const horizontalWeight = sourceX - left;
      const destination = 4 * (y * output.width + x);
      for (let channel = 0; channel < 4; channel++) {
        const topLeft = image.data[4 * (top * image.width + left) + channel];
        const topRight = image.data[4 * (top * image.width + right) + channel];
        const bottomLeft = image.data[4 * (bottom * image.width + left) + channel];
        const bottomRight = image.data[4 * (bottom * image.width + right) + channel];
        const above = topLeft + (topRight - topLeft) * horizontalWeight;
        const below = bottomLeft + (bottomRight - bottomLeft) * horizontalWeight;
        output.data[destination + channel] = Math.round(above + (below - above) * verticalWeight);
      }
    }
  }
  return PNG.sync.write(output);
}

function difference(reference, image) {
  let changed = 0;
  for (let i = 0; i < image.data.length; i += 4) {
    const red = Math.abs(reference.data[i] - image.data[i]);
    const green = Math.abs(reference.data[i + 1] - image.data[i + 1]);
    const blue = Math.abs(reference.data[i + 2] - image.data[i + 2]);
    if (Math.max(red, green, blue) > 2) changed++;
  }
  return changed / (image.width * image.height);
}

async function settlePage(page) {
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise(resolveFrames => requestAnimationFrame(() => requestAnimationFrame(resolveFrames)));
  });
}

async function openPage(browser, url, { disableWebGL = false } = {}) {
  const context = await browser.newContext({
    viewport, deviceScaleFactor, colorScheme: 'light', reducedMotion: 'reduce', serviceWorkers: 'block',
  });
  const blockedRequests = [];
  await context.route('**/*', route => {
    const requestUrl = new URL(route.request().url());
    if (requestUrl.origin === url.origin || ['data:', 'blob:'].includes(requestUrl.protocol)) return route.continue();
    blockedRequests.push(`${requestUrl.origin}${requestUrl.pathname}`);
    return route.abort('blockedbyclient');
  });
  if (disableWebGL) {
    await context.addInitScript(() => {
      const original = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, ...options) {
        return /webgl/i.test(type) ? null : original.call(this, type, ...options);
      };
    });
  }

  try {
    const page = await context.newPage();
    page.setDefaultTimeout(4000);
    const errors = [];
    const failedResponses = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => {
      if (message.type() === 'error') errors.push(message.text());
    });
    page.on('response', response => {
      if (response.status() >= 400) failedResponses.push({ url: new URL(response.url()).pathname, status: response.status() });
    });
    const response = await page.goto(url.href, { waitUntil: 'load', timeout: 15000 });
    if (!response?.ok()) throw new Error(`Demo load returned HTTP ${response?.status() ?? 'unknown'}`);
    if (await page.locator('html[data-capture-ready]').count()) {
      await page.locator('html[data-capture-ready="true"]').waitFor({ state: 'attached', timeout: 20000 });
    }
    let networkSettled = true;
    try {
      await page.waitForLoadState('networkidle', { timeout: 4000 });
    } catch {
      networkSettled = false;
    }
    await settlePage(page);
    return { context, page, errors, failedResponses, blockedRequests, networkSettled };
  } catch (error) {
    await context.close();
    throw error;
  }
}

function searchInput(page) {
  return page.locator('form[role="search"] input:not([type="hidden"]), input[type="search"]').first();
}

async function keyboardCheck(page) {
  const input = searchInput(page);
  if (!(await input.count())) return { htmlInputFound: false };
  const focused = () => input.evaluate(element => element === document.activeElement);
  for (let tab = 0; tab < 30 && !(await focused()); tab++) await page.keyboard.press('Tab');
  const tabReached = await focused();
  if (!tabReached) return { htmlInputFound: true, tabReached };

  await page.evaluate(() => {
    window.benchmarkSearchSubmitted = false;
    document.addEventListener('submit', event => {
      if (event.target.contains(document.activeElement)) window.benchmarkSearchSubmitted = true;
    }, { capture: true });
  });
  const originalUrl = page.url();
  const originalText = await page.locator('body').innerText();
  const query = 'aero';
  await page.keyboard.type(query);
  const typed = await input.inputValue();
  await page.keyboard.press('Enter');
  await settlePage(page);
  return {
    htmlInputFound: true,
    tabReached,
    acceptsTyping: typed === query,
    formSubmitObserved: await page.evaluate(() => window.benchmarkSearchSubmitted === true),
    urlChanged: page.url() !== originalUrl,
    pageTextChanged: (await page.locator('body').innerText()) !== originalText,
  };
}

async function resizeCheck(page) {
  const checks = [];
  for (const size of [{ width: 800, height: 900 }, { width: 390, height: 844 }]) {
    await page.setViewportSize(size);
    await settlePage(page);
    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    const input = searchInput(page);
    const bounds = await input.count() ? await input.boundingBox() : null;
    const inputInViewport = bounds !== null && bounds.width > 0 && bounds.height > 0 &&
      bounds.x >= 0 && bounds.y >= 0 && bounds.x + bounds.width <= size.width + 1 && bounds.y + bounds.height <= size.height;
    checks.push({ viewport: size, horizontalOverflow: scrollWidth > size.width, inputInViewport, inputBounds: bounds });
  }
  return checks;
}

async function pageState(page) {
  return page.evaluate(() => ({
    viewport: { width: window.innerWidth, height: window.innerHeight },
    deviceScaleFactor: window.devicePixelRatio,
    renderer: document.documentElement.dataset.renderer ?? document.body.dataset.renderer ?? null,
    background: document.documentElement.dataset.background ?? document.body.dataset.background ?? null,
    visibleCanvases: Array.from(document.querySelectorAll('canvas')).filter(canvas => {
      const { width, height } = canvas.getBoundingClientRect();
      const style = getComputedStyle(canvas);
      return width > 0 && height > 0 && style.visibility === 'visible' && Number(style.opacity) > 0;
    }).length,
  }));
}

async function capture(browser, url, destination, selector) {
  await mkdir(destination, { recursive: true });
  const metadata = {
    browser: `Chromium ${browser.version()}`, viewport, deviceScaleFactor, launchArgs,
    pillSize, crop: referencePill, cropSource: 'matching area in the reference frame', variants: {},
  };
  let baseline;
  for (const [name, parameters] of Object.entries(variants)) {
    const variantUrl = new URL(url);
    variantUrl.searchParams.delete('background');
    variantUrl.searchParams.delete('renderer');
    for (const [key, value] of Object.entries(parameters)) variantUrl.searchParams.set(key, value);
    let session;
    try {
      session = await openPage(browser, variantUrl);
      const { page, errors, failedResponses, blockedRequests, networkSettled } = session;
      const pill = page.locator(selector).first();
      const pillBounds = await pill.count() ? await pill.boundingBox() : null;
      const state = await pageState(page);
      const fullFile = `${name}.png`;
      const pillFile = `${name}-pill.png`;
      const fullFrame = await page.screenshot({ path: join(destination, fullFile), ...screenshotOptions });
      const image = PNG.sync.read(fullFrame);
      await writeFile(join(destination, pillFile), enlargePill(image, referencePill));
      const entry = {
        ...state, parameters, fullFile, pillFile, pillBounds,
        networkSettled, errors, failedResponses, blockedRequests,
      };
      if (baseline) entry.changedPixelFraction = difference(baseline, image);
      else if (name === 'wallpaper') baseline = image;
      metadata.variants[name] = entry;
      if (name === 'wallpaper' || name === 'css-fallback') {
        try {
          entry.keyboard = await keyboardCheck(page);
        } catch (error) {
          entry.keyboard = { error: error.message };
        }
      }
      if (name === 'wallpaper') {
        try {
          await page.goto(variantUrl.href);
          entry.resize = await resizeCheck(page);
        } catch (error) {
          entry.resize = { error: error.message };
        }
      }
    } catch (error) {
      metadata.variants[name] ??= {};
      metadata.variants[name].error = error.message;
    } finally {
      await session?.context.close();
    }
  }
  let withoutWebGL;
  try {
    const fallbackUrl = new URL(url);
    fallbackUrl.searchParams.delete('background');
    fallbackUrl.searchParams.delete('renderer');
    withoutWebGL = await openPage(browser, fallbackUrl, { disableWebGL: true });
    const { page, errors } = withoutWebGL;
    metadata.withoutWebGL = { ...await pageState(page), searchInputVisible: await searchInput(page).isVisible(), errors };
  } catch (error) {
    metadata.withoutWebGL = { error: error.message };
  } finally {
    await withoutWebGL?.context.close();
  }
  await writeFile(join(destination, 'capture.json'), `${JSON.stringify(metadata, null, 2)}\n`);
  console.log(`${metadata.browser} at ${viewport.width} × ${viewport.height}, DPR ${deviceScaleFactor}`);
  console.log(join(destination, 'capture.json'));
  if (Object.values(metadata.variants).some(entry => entry.error)) process.exitCode = 1;
}

async function main() {
  const { values, positionals } = parseArgs({
    options: {
      help: { type: 'boolean', short: 'h' }, image: { type: 'boolean' },
      path: { type: 'string' }, 'pill-selector': { type: 'string' },
    },
    allowPositionals: true,
  });
  if (values.help) {
    console.log(help);
    return;
  }
  if (positionals.length !== 2) throw new Error(help);
  const [source, output] = positionals;
  const destination = resolve(output);
  let server;
  const browser = await chromium.launch({ channel: 'chromium', args: launchArgs, ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  try {
    let url;
    if (/^https?:\/\//i.test(source)) {
      url = new URL(source);
    } else {
      ({ server, url } = await serveDirectory(source));
    }
    if (values.path) {
      const target = new URL(values.path, url);
      if (target.origin !== url.origin) throw new Error('--path must point to the same origin as the demo');
      url = target;
    }
    if (values.image) {
      const { context, page } = await openPage(browser, url);
      await mkdir(dirname(destination), { recursive: true });
      await page.screenshot({ path: destination, ...screenshotOptions });
      await context.close();
      console.log(destination);
    } else {
      await capture(browser, url, destination, values['pill-selector'] ?? 'form[role="search"], form:has(input[type="search"])');
    }
  } finally {
    await browser.close();
    server?.close();
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
