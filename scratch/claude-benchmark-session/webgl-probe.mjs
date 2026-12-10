process.env.PLAYWRIGHT_BROWSERS_PATH = '/Users/lekan/Dev/aero-glass-benchmark-2026-12-09/harness/browsers';
const { chromium } = await import('/Users/lekan/Dev/aero-glass-benchmark-2026-12-09/harness/node_modules/playwright-core/index.mjs');
const probe = () => {
  const c = document.createElement('canvas');
  const gl = c.getContext('webgl2') || c.getContext('webgl');
  if (!gl) return { webgl: false };
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  return { webgl: true, version: gl.getParameter(gl.VERSION), renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER) };
};
for (const [name, opts] of [
  ['headless-shell (default)', { headless: true }],
  ['chromium new-headless', { headless: true, channel: 'chromium' }],
  ['chromium new-headless, webgl disabled', { headless: true, channel: 'chromium', args: ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'] }],
]) {
  const t0 = Date.now();
  const b = await chromium.launch(opts);
  const p = await b.newPage({ viewport: { width: 1535, height: 1024 }, deviceScaleFactor: 1 });
  await p.setContent('<p>x</p>');
  console.log(name, b.version(), JSON.stringify(await p.evaluate(probe)), (Date.now() - t0) + 'ms');
  await b.close();
}
