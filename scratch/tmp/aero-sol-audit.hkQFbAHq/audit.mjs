import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { dirname, extname, relative, resolve } from 'node:path';
import { createRequire } from 'node:module';

const demo = resolve(process.argv[2]);
const require = createRequire(resolve(dirname(demo), 'tools/package.json'));
const { chromium } = require('playwright');
const { PNG } = require('pngjs');
const dimensions = { width: 1535, height: 1024 };
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png' };
const server = createServer(async (request, response) => {
  let path = resolve(demo, `.${new URL(request.url, 'http://127.0.0.1').pathname}`);
  if (relative(demo, path).startsWith('..')) return response.writeHead(403).end();
  try {
    if ((await stat(path)).isDirectory()) path = resolve(path, 'index.html');
    await stat(path);
    response.setHeader('Content-Type', types[extname(path)] ?? 'application/octet-stream');
    createReadStream(path).pipe(response);
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise((listen, reject) => {
  server.on('error', reject);
  server.listen(0, '127.0.0.1', listen);
});
try {
  const browser = await chromium.launch({ channel: 'chromium', args: ['--force-color-profile=srgb', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  try {
    const output = {};
    const address = `http://127.0.0.1:${server.address().port}`;
    for (const [mode, search] of Object.entries({ default: '', checkerboard: '?background=checkerboard', combo: '?background=checkerboard&renderer=css' })) {
      const context = await browser.newContext({ viewport: dimensions, colorScheme: 'light', reducedMotion: 'reduce', serviceWorkers: 'block' });
      await context.route('**/*', route => new URL(route.request().url()).origin === address ? route.continue() : route.abort());
      await context.addInitScript(() => {
        window.auditGL = { contexts: [], textureSourcesUploaded: [], textureSamplingShaderCount: 0, drawCalls: 0 };
        const original = HTMLCanvasElement.prototype.getContext;
        const seen = new WeakSet();
        HTMLCanvasElement.prototype.getContext = function getContext(type, ...options) {
          const context = original.call(this, type, ...options);
          if (!/^webgl/i.test(type) || !context || seen.has(context)) return context;
          seen.add(context);
          window.auditGL.contexts.push(type);
          for (const method of ['texImage2D', 'texSubImage2D', 'shaderSource', 'drawArrays', 'drawElements']) {
            const invoke = context[method];
            context[method] = function instrumented(...args) {
              if (method === 'shaderSource' && /\btexture(?:2D)?\s*\(/.test(args[1]) && /sampler2D/.test(args[1])) window.auditGL.textureSamplingShaderCount++;
              if (method === 'drawArrays' || method === 'drawElements') window.auditGL.drawCalls++;
              if (/^tex/.test(method)) {
                const img = args.find(a => a instanceof HTMLImageElement);
                if (img) window.auditGL.textureSourcesUploaded.push(new URL(img.currentSrc || img.src).pathname);
              }
              return invoke.apply(this, args);
            };
          }
          return context;
        };
      });
      try {
        const page = await context.newPage();
        const errors = [];
        page.on('pageerror', err => errors.push(err.message));
        page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
        await page.goto(address + '/' + search, { waitUntil: 'networkidle' });
        await page.locator('html[data-renderer][data-background]').waitFor();
        const form = page.locator('form[role="search"]').first();
        const input = form.locator('input:not([type="hidden"])').first();
        const bounds = await form.boundingBox();
        const clip = {
          x: Math.max(0, Math.floor(bounds.x) - 8), y: Math.max(0, Math.floor(bounds.y) - 8),
          width: Math.ceil(bounds.width) + 16, height: Math.ceil(bounds.height) + 16,
        };
        const screenshot = async () => PNG.sync.read(await page.screenshot({ clip, animations: 'disabled', caret: 'hide' }));
        const before = await screenshot();
        for (let i = 0; i < 30 && !await input.evaluate(el => el === document.activeElement); i++) await page.keyboard.press('Tab');
        const after = await screenshot();
        let changedFocusPixels = 0;
        for (let i = 0; i < before.data.length; i += 4) {
          if ([0, 1, 2].some(channel => Math.abs(before.data[i + channel] - after.data[i + channel]) > 8)) changedFocusPixels++;
        }
        const state = await input.evaluate(input => ({
          background: document.documentElement.dataset.background, renderer: document.documentElement.dataset.renderer,
          activeInput: input === document.activeElement, focusVisible: input.matches(':focus-visible'),
          canvases: document.querySelectorAll('canvas').length,
          visibleCanvases: [...document.querySelectorAll('canvas')].filter(canvas => canvas.checkVisibility({ opacityProperty: true, visibilityProperty: true })).length,
          ...window.auditGL,
        }));
        output[mode] = { ...state, changedFocusPixels, errors };
      } finally {
        await context.close();
      }
    }
    console.log(JSON.stringify(output, null, 2));
    if (!(output.default.renderer === 'webgl' && output.default.visibleCanvases === 1 && output.default.drawCalls > 0 && output.default.textureSamplingShaderCount > 0 && output.default.textureSourcesUploaded.includes('/assets/aero-bg.png') && output.checkerboard.textureSourcesUploaded.includes('/assets/checkerboard.png') && output.combo.renderer === 'css' && output.combo.background === 'checkerboard' && output.combo.visibleCanvases === 0 && Object.values(output).every(mode => mode.activeInput && mode.focusVisible && mode.changedFocusPixels > 0 && mode.errors.length === 0))) process.exitCode = 1;
  } finally {
    await browser.close();
  }
} finally {
  server.close();
}
