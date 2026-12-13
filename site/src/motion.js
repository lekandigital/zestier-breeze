/* motion.js: moving backgrounds for the Aero glass comparison site.
 *
 * Injected as the first script of every output page. It does nothing until a background is chosen,
 * either with ?bg=<name from bg/list.js> on the page URL or with a postMessage from the comparison page.
 *
 *  - WebGL pages: the page's wallpaper texture is overwritten with the current video frame
 *    (same size, same unpack settings, mipmaps regenerated), then the page is nudged to redraw:
 *    by replaying the last animation-frame callback that drew, a synthetic resize, synthetic
 *    ResizeObserver entries, or a configured click, whichever makes the page draw.
 *  - Pages with their own background function (data-hook="<global function>") are handed the video or frame instead.
 *    Going back to the original calls it with null, or clicks data-hook-reset="<selector>" where the page has its own button for that.
 *  - Pages that blur the wallpaper once, in their own code (data-frost="<width>x<height>:<blur in px>"), also get a
 *    blurred frame in every texture made from pixels of that size.
 *  - CSS pages: background layers, <img> and SVG <image> that show the wallpaper get the frame instead.
 *
 * The pages' own code is not changed. A page that draws nothing on any nudge keeps its still wallpaper,
 * and the comparison page says so.
 */
(() => {
  if (window.__motion) return;
  const script = document.currentScript;
  const ROOT = new URL('./', script ? script.src : location.href);
  const conf = { nudge: (script && script.dataset.nudge) || 'auto' };
  const params = new URLSearchParams(location.search);
  if (params.get('nudge')) conf.nudge = params.get('nudge');

  // A page that has its own function for changing the background. Its textures and images are then left alone.
  const hookName = script && script.dataset.hook, hook = () => (hookName && typeof window[hookName] === 'function' ? window[hookName] : null);
  let hooked = null;
  const giveHook = (x) => { try { Promise.resolve(hook()(x)).catch(() => {}); } catch (e) {} };
  const resetHook = () => { const b = script.dataset.hookReset && document.querySelector(script.dataset.hookReset); if (b) b.click(); else giveHook(null); };

  const frost = ((m) => m && { w: +m[1], h: +m[2], px: +m[3] })(/^(\d+)x(\d+):([\d.]+)$/.exec((script && script.dataset.frost) || ''));

  const WALL_RE = /(aero[-_]?bg|wallpaper|background|bg-layer)[^/"')]*\.(png|jpe?g|webp|avif)/i;
  const NOT_RE = /checker/i;
  // A page that carries its wallpaper inside its own file (data-embedded on the script tag) has no file name to go by:
  // there, a large colourful data: image is the wallpaper.
  const embedded = !!(script && 'embedded' in script.dataset), dataWalls = new Set();
  const isWallUrl = (u) => !!u && (dataWalls.has(u) || (!u.startsWith('blob:') && !u.startsWith('data:') && WALL_RE.test(u) && !NOT_RE.test(u)));

  const oRAF = window.requestAnimationFrame.bind(window);
  const frames = (n = 1) => new Promise((res) => { const step = () => (--n <= 0 ? res() : oRAF(step)); oRAF(step); });

  const M = (window.__motion = {
    draws: 0, tex: [], css: [], ros: [], lastDrawCb: null,
    nudge: null, active: false, kind: 'original', source: null, status: {},
  });

  // ---------------------------------------------------------------- draw counting and rAF tracking
  const GL = [window.WebGLRenderingContext, window.WebGL2RenderingContext].filter(Boolean);
  for (const C of GL) {
    for (const fn of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
      const o = C.prototype[fn];
      if (o) C.prototype[fn] = function (...a) { M.draws++; return o.apply(this, a); };
    }
  }
  window.requestAnimationFrame = function (cb) {
    return oRAF(function (t) {
      const d0 = M.draws;
      const r = cb(t);
      if (M.draws > d0) M.lastDrawCb = cb;
      return r;
    });
  };

  const RO = window.ResizeObserver;
  if (RO) {
    window.ResizeObserver = class extends RO {
      constructor(cb) { super(cb); this.__cb = cb; this.__t = new Set(); M.ros.push(this); }
      observe(t, o) { this.__t.add(t); return super.observe(t, o); }
      unobserve(t) { this.__t.delete(t); return super.unobserve(t); }
      disconnect() { this.__t.clear(); return super.disconnect(); }
    };
  }

  // ImageBitmaps made from images keep the image's URL, so they can be told apart from checkerboards.
  if (window.createImageBitmap) {
    const oCIB = window.createImageBitmap;
    window.createImageBitmap = function (src, ...rest) {
      return oCIB.call(this, src, ...rest).then((bmp) => {
        try { if (src instanceof HTMLImageElement) bmp.__from = src.currentSrc || src.src; } catch (e) {}
        return bmp;
      });
    };
  }

  // ---------------------------------------------------------------- which uploads are the wallpaper
  const probe = document.createElement('canvas');
  probe.width = probe.height = 16;
  probe.__motionOwn = true;
  function colourful(src) {
    // Wallpapers are saturated (sky, grass); checkerboards and UI layers are grey or mostly transparent.
    try {
      const c = probe.getContext('2d', { willReadFrequently: true });
      c.clearRect(0, 0, 16, 16);
      c.drawImage(src, 0, 0, 16, 16);
      const d = c.getImageData(0, 0, 16, 16).data;
      let sat = 0, alpha = 0;
      for (let i = 0; i < d.length; i += 4) {
        sat += Math.max(d[i], d[i + 1], d[i + 2]) - Math.min(d[i], d[i + 1], d[i + 2]);
        alpha += d[i + 3];
      }
      return sat / 256 > 40 && alpha / 256 > 240;
    } catch (e) { return false; }
  }
  function learnEmbedded(img) {
    const u = img.currentSrc || img.src;
    if (embedded && u.startsWith('data:image') && !dataWalls.has(u) && img.naturalWidth * img.naturalHeight >= 1.0e6 && colourful(img)) dataWalls.add(u);
  }
  // The same for CSS: decode each large data: background once.
  async function learnEmbeddedCss() {
    if (!embedded) return;
    const seen = new Set();
    for (const el of document.querySelectorAll('*')) {
      const m = getComputedStyle(el).backgroundImage.match(/^url\("(data:image[^"]{100000,})"\)$/);
      if (m) seen.add(m[1]);
    }
    for (const u of seen) { const i = new Image(); i.src = u; try { await i.decode(); learnEmbedded(i); } catch (e) {} }
  }
  function wallSource(src) {
    if (!src || typeof src !== 'object' || src.__motionOwn) return null;
    if (src instanceof ImageData) return frost && src.width === frost.w && src.height === frost.h ? { w: src.width, h: src.height, frost: true } : null;
    if (window.HTMLImageElement && src instanceof HTMLImageElement) {
      learnEmbedded(src);
      return isWallUrl(src.currentSrc || src.src) ? { w: src.naturalWidth, h: src.naturalHeight } : null;
    }
    const big = (w, h) => w * h >= 1.0e6;
    if (window.ImageBitmap && src instanceof ImageBitmap) {
      if (src.__from) return isWallUrl(src.__from) ? { w: src.width, h: src.height } : null;
      return big(src.width, src.height) && colourful(src) ? { w: src.width, h: src.height } : null;
    }
    if ((window.HTMLCanvasElement && src instanceof HTMLCanvasElement) || (window.OffscreenCanvas && src instanceof OffscreenCanvas)) {
      if (src.__motionDrawn) return { w: src.width, h: src.height, drawn: true };
      return big(src.width, src.height) && colourful(src) ? { w: src.width, h: src.height } : null;
    }
    return null;
  }

  const MIP = new Set([0x2700, 0x2701, 0x2702, 0x2703]); // NEAREST/LINEAR_MIPMAP_NEAREST/LINEAR
  const orig = new Map();
  for (const C of GL) {
    const oTI = C.prototype.texImage2D, oTS = C.prototype.texSubImage2D;
    orig.set(C, { oTI, oTS });
    const record = (gl, a, sub) => {
      try {
        const src = a[a.length - 1];
        const target = a[0], level = a[1];
        if (level !== 0 || target !== gl.TEXTURE_2D) return;
        const ws = wallSource(src);
        if (!ws) return;
        let x = 0, y = 0, format, type;
        if (sub) { x = a[2]; y = a[3]; format = a.length === 7 ? a[4] : a[6]; type = a.length === 7 ? a[5] : a[7]; }
        else { format = a.length === 6 ? a[3] : a[6]; type = a.length === 6 ? a[4] : a[7]; }
        if (a.length === 9) { ws.w = sub ? a[4] : a[3]; ws.h = sub ? a[5] : a[4]; }
        const tex = gl.getParameter(gl.TEXTURE_BINDING_2D);
        if (!tex) return;
        const r = {
          gl, tex, x, y, format, type, w: ws.w, h: ws.h, src, frost: !!ws.frost, gl2: !!(window.WebGL2RenderingContext && gl instanceof WebGL2RenderingContext),
          flipY: gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL), premul: gl.getParameter(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL),
          csc: gl.getParameter(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL), oTS,
        };
        const i = M.tex.findIndex((t) => t.tex === tex);
        if (i >= 0) M.tex[i] = r; else M.tex.push(r);
      } catch (e) {}
    };
    // While a moving background is on, the page's own uploads of the wallpaper get the current frame instead.
    const swap = (a) => {
      if (hookName || !M.active || M.pushing || a.length < 6) return a;
      const ws = wallSource(a[a.length - 1]);
      if (!ws || ws.drawn) return a;
      const f = ws.frost ? frostFrame() : frameFor(ws.w, ws.h);
      if (!f) return a;
      const b = a.slice(); b[b.length - 1] = f; return b;
    };
    C.prototype.texImage2D = function (...a) { const r = oTI.apply(this, swap(a)); if (!M.pushing) record(this, a, false); return r; };
    C.prototype.texSubImage2D = function (...a) { const r = oTS.apply(this, swap(a)); if (!M.pushing) record(this, a, true); return r; };
  }

  function pushTexture(r, frame) {
    const gl = r.gl;
    if (gl.isContextLost()) return false;
    M.pushing = true;
    try {
      const prev = gl.getParameter(gl.TEXTURE_BINDING_2D);
      const pFlip = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL), pPre = gl.getParameter(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL), pCsc = gl.getParameter(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL);
      const pbo = r.gl2 ? gl.getParameter(gl.PIXEL_UNPACK_BUFFER_BINDING) : null;
      if (pbo) gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null);
      gl.bindTexture(gl.TEXTURE_2D, r.tex);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, r.flipY);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, r.premul);
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, r.csc);
      r.oTS.call(gl, gl.TEXTURE_2D, 0, r.x, r.y, r.format, r.type, frame);
      if (MIP.has(gl.getTexParameter(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER))) gl.generateMipmap(gl.TEXTURE_2D);
      gl.bindTexture(gl.TEXTURE_2D, prev);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, pFlip);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pPre);
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, pCsc);
      if (pbo) gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, pbo);
      return true;
    } catch (e) {
      M.status.glError = String(e && e.message || e);
      return false;
    } finally { M.pushing = false; }
  }

  // ---------------------------------------------------------------- frames, sized per destination
  const canvases = new Map();
  function frameCanvas(w, h) {
    const k = w + 'x' + h;
    let c = canvases.get(k);
    if (!c) { c = document.createElement('canvas'); c.width = w; c.height = h; c.__motionOwn = true; canvases.set(k, c); }
    return c;
  }
  // The current frame at a given size, drawn once per source frame.
  function frameFor(w, h) {
    const s = M.source;
    const d = s && s.drawable();
    if (!d || !w || !h) return null;
    const c = frameCanvas(w, h);
    if (c.__stamp !== M.frameStamp) {
      const [sw, sh] = s.size();
      drawCover(c, d, sw, sh);
      c.__stamp = M.frameStamp;
    }
    return c;
  }
  // The same frame, blurred, for pages that bake their own frosted copy of the wallpaper.
  let frostCanvas = null;
  function frostFrame() {
    const f = frameFor(frost.w, frost.h);
    if (!f) return null;
    if (!frostCanvas) { frostCanvas = document.createElement('canvas'); frostCanvas.width = frost.w; frostCanvas.height = frost.h; frostCanvas.__motionOwn = true; }
    if (frostCanvas.__stamp !== M.frameStamp) {
      const c = frostCanvas.getContext('2d');
      c.filter = 'none'; c.drawImage(f, 0, 0); c.filter = `blur(${frost.px}px)`; c.drawImage(f, 0, 0);
      frostCanvas.__stamp = M.frameStamp;
    }
    return frostCanvas;
  }
  // Pages that paint the wallpaper image into their own 2D canvas paint the frame instead.
  for (const C of [window.CanvasRenderingContext2D, window.OffscreenCanvasRenderingContext2D].filter(Boolean)) {
    const oDI = C.prototype.drawImage;
    C.prototype.drawImage = function (src, ...rest) {
      if (!hookName && M.active && this.canvas && !this.canvas.__motionOwn && src && typeof src === 'object') {
        let url = null, w = 0, h = 0;
        if (window.HTMLImageElement && src instanceof HTMLImageElement) { url = src.currentSrc || src.src; w = src.naturalWidth; h = src.naturalHeight; }
        else if (window.ImageBitmap && src instanceof ImageBitmap && src.__from) { url = src.__from; w = src.width; h = src.height; }
        if (url && isWallUrl(url)) {
          const f = frameFor(w, h);
          if (f) { this.canvas.__motionDrawn = true; return oDI.call(this, f, ...rest); }
        }
      }
      return oDI.call(this, src, ...rest);
    };
  }
  function drawCover(c, src, sw, sh) {
    const ctx = c.getContext('2d');
    const s = Math.max(c.width / sw, c.height / sh);
    const dw = sw * s, dh = sh * s;
    ctx.drawImage(src, (c.width - dw) / 2, (c.height - dh) / 2, dw, dh);
    return c;
  }

  // ---------------------------------------------------------------- sources: video, GIF (ImageDecoder or <img>), original
  function videoSource(urls) {
    const v = document.createElement('video');
    Object.assign(v, { muted: true, loop: true, playsInline: true, autoplay: !M.capture, preload: 'auto' });
    v.crossOrigin = 'anonymous';
    v.setAttribute('playsinline', '');
    for (const u of urls) {
      const s = document.createElement('source');
      s.src = u;
      if (/\.webm/.test(u)) s.type = 'video/webm';
      if (/\.mp4/.test(u)) s.type = 'video/mp4';
      v.appendChild(s);
    }
    const ready = new Promise((res, rej) => { v.addEventListener('loadeddata', res, { once: true }); v.addEventListener('error', rej, { once: true }); setTimeout(() => rej(new Error('video did not load')), 20000); });
    if (!M.capture) v.play().catch(() => {});
    return {
      kind: 'video', el: v, ready,
      size: () => [v.videoWidth, v.videoHeight],
      stamp: () => v.currentTime,
      drawable: () => (v.readyState >= 2 ? v : null),
      seek: (t) => new Promise((res) => { v.pause(); const done = () => res(); v.addEventListener('seeked', done, { once: true }); v.currentTime = t; }),
      stop: () => { v.pause(); v.removeAttribute('src'); v.textContent = ''; v.load(); },
    };
  }
  async function gifSource(blobOrUrl) {
    const blob = typeof blobOrUrl === 'string' ? await (await fetch(blobOrUrl, { mode: 'cors' })).blob() : blobOrUrl;
    if (window.ImageDecoder) {
      try {
        const dec = new ImageDecoder({ data: blob.stream(), type: blob.type || 'image/gif' });
        await dec.tracks.ready;
        await dec.completed;
        const n = Math.min(dec.tracks.selectedTrack.frameCount, 600);
        const fr = [];
        let total = 0;
        for (let i = 0; i < n; i++) {
          const { image } = await dec.decode({ frameIndex: i });
          const dur = Math.max(20, (image.duration || 100000) / 1000);
          const bmp = await createImageBitmap(image);
          image.close();
          fr.push({ bmp, at: total, dur });
          total += dur;
        }
        dec.close();
        let paused = M.capture, pausedAt = 0;
        const t0 = performance.now();
        const now = () => (paused ? pausedAt : (performance.now() - t0) % total);
        const at = (t) => { let lo = 0; for (let i = 0; i < fr.length; i++) if (fr[i].at <= t) lo = i; return lo; };
        return {
          kind: 'gif', ready: Promise.resolve(),
          size: () => [fr[0].bmp.width, fr[0].bmp.height],
          stamp: () => at(now()),
          drawable: () => fr[at(now())].bmp,
          seek: async (t) => { paused = true; pausedAt = (t * 1000) % total; },
          stop: () => fr.forEach((f) => f.bmp.close()),
        };
      } catch (e) { /* fall through to <img> */ }
    }
    const url = typeof blobOrUrl === 'string' ? blobOrUrl : URL.createObjectURL(blob);
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.src = url;
    // Browsers only animate GIFs that are in the document, so it sits off-screen at full size.
    img.style.cssText = 'position:fixed;left:-99999px;top:0;opacity:0.01;pointer-events:none';
    document.documentElement.appendChild(img);
    await img.decode();
    let tick = 0;
    return {
      kind: 'gif', ready: Promise.resolve(),
      size: () => [img.naturalWidth, img.naturalHeight],
      stamp: () => tick++,
      drawable: () => img,
      seek: async () => {},
      stop: () => img.remove(),
    };
  }

  // ---------------------------------------------------------------- CSS wallpapers
  let styleEl = null;
  let cssUrl = null, cssBusy = false, cssStamp = null;
  function splitLayers(v) {
    const out = []; let depth = 0, cur = '';
    for (const ch of v) {
      if (ch === '(') depth++;
      if (ch === ')') depth--;
      if (ch === ',' && depth === 0) { out.push(cur.trim()); cur = ''; } else cur += ch;
    }
    if (cur.trim()) out.push(cur.trim());
    return out;
  }
  function scanCss() {
    const rules = [];
    let n = 0;
    const mark = (el, pseudo, bi) => {
      const layers = splitLayers(bi);
      let hit = false;
      const repl = layers.map((l) => {
        const m = l.match(/^url\((["']?)(.*)\1\)$/);
        if (m && isWallUrl(m[2])) { hit = true; return 'var(--motion-frame)'; }
        return l;
      });
      if (!hit) return;
      const id = 'm' + (n++);
      el.setAttribute('data-motion-' + (pseudo ? pseudo.replace(/:/g, '') : 'bg'), id);
      const sel = `[data-motion-${pseudo ? pseudo.replace(/:/g, '') : 'bg'}="${id}"]${pseudo || ''}`;
      rules.push(`${sel}{background-image:${repl.join(', ')} !important}`);
      M.css.push({ el, pseudo, kind: 'bg' });
    };
    M.css = [];
    for (const el of document.querySelectorAll('*')) {
      if (el === styleEl || el.namespaceURI === 'http://www.w3.org/2000/svg' && el.tagName !== 'svg') {
        if (el.tagName === 'image' || el.tagName === 'feImage') {
          const h = el.getAttribute('href') || el.getAttribute('xlink:href');
          if (isWallUrl(h ? new URL(h, document.baseURI).href : '')) { el.__motionHref = h; M.css.push({ el, kind: 'href' }); }
        }
        continue;
      }
      const cs = getComputedStyle(el);
      if (cs.backgroundImage && cs.backgroundImage.includes('url(')) mark(el, null, cs.backgroundImage);
      for (const p of ['::before', '::after']) {
        const ps = getComputedStyle(el, p);
        if (ps.content !== 'none' && ps.backgroundImage && ps.backgroundImage.includes('url(')) mark(el, p, ps.backgroundImage);
      }
      if (el.tagName === 'IMG' && isWallUrl(el.currentSrc || el.src) && el.getBoundingClientRect().width > 0) {
        el.setAttribute('data-motion-img', '1');
        rules.push('img[data-motion-img]{content:var(--motion-frame) !important}');
        M.css.push({ el, kind: 'img' });
      }
    }
    if (!styleEl) { styleEl = document.createElement('style'); styleEl.setAttribute('data-motion', ''); }
    styleEl.textContent = rules.join('\n');
    (document.head || document.documentElement).appendChild(styleEl);
  }
  function clearCss() {
    if (styleEl) styleEl.textContent = '';
    for (const c of M.css) {
      if (c.kind === 'href') c.el.setAttribute('href', c.el.__motionHref);
      for (const a of ['data-motion-bg', 'data-motion-before', 'data-motion-after', 'data-motion-img']) c.el.removeAttribute(a);
    }
    document.documentElement.style.removeProperty('--motion-frame');
    if (cssUrl) { URL.revokeObjectURL(cssUrl); cssUrl = null; }
    M.css = [];
  }
  async function pushCss() {
    if (!M.css.length || cssBusy) return;
    cssBusy = true;
    try {
      const c = frameFor(1536, 1024);
      if (!c) return;
      const blob = await new Promise((res) => c.toBlob(res, 'image/jpeg', 0.88));
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.src = url;
      await img.decode();
      if (!M.active) { URL.revokeObjectURL(url); return; }
      document.documentElement.style.setProperty('--motion-frame', `url("${url}")`);
      for (const x of M.css) if (x.kind === 'href') x.el.setAttribute('href', url);
      const old = cssUrl;
      cssUrl = url;
      if (old) setTimeout(() => URL.revokeObjectURL(old), 500);
    } catch (e) { M.status.cssError = String(e && e.message || e); }
    finally { cssBusy = false; }
  }

  // ---------------------------------------------------------------- nudges
  const nudges = {
    raf: () => { if (M.lastDrawCb) M.lastDrawCb(performance.now()); },
    resize: () => window.dispatchEvent(new Event('resize')),
    ro: () => fireRO(0),
    // For pages that cache their blurred background until the canvas size changes:
    // report a size one pixel smaller, then the real size, in the same task.
    jiggle: () => { fireRO(1); fireRO(0); },
  };
  function fireRO(less) {
    const dpr = window.devicePixelRatio || 1;
    for (const ro of M.ros) {
      const entries = [...ro.__t].map((t) => {
        const r = t.getBoundingClientRect();
        const w = Math.max(1, r.width - less), h = Math.max(1, r.height - less);
        const size = [{ inlineSize: w, blockSize: h }];
        return {
          target: t, contentRect: DOMRectReadOnly.fromRect({ x: 0, y: 0, width: w, height: h }),
          borderBoxSize: size, contentBoxSize: size,
          devicePixelContentBoxSize: [{ inlineSize: Math.round(w * dpr), blockSize: Math.round(h * dpr) }],
        };
      });
      if (entries.length) try { ro.__cb(entries, ro); } catch (e) {}
    }
  }
  // click:<selector>; {name} in the selector is replaced by <html data-name>, e.g. the page's current background.
  function clickNudge(sel) {
    return () => {
      const el = document.querySelector(sel.replace(/\{(\w+)\}/g, (_, k) => document.documentElement.dataset[k] || ''));
      if (!el) return;
      // Stop the synthetic click at <body> so page-level "click outside closes the panel" handlers never see it.
      const stop = (e) => { if (e.__motion) e.stopPropagation(); };
      document.body.addEventListener('click', stop, { once: true });
      const ev = new MouseEvent('click', { bubbles: true, cancelable: true });
      ev.__motion = true;
      el.dispatchEvent(ev);
      document.body.removeEventListener('click', stop);
    };
  }
  async function calibrate() {
    if (conf.nudge.startsWith('click:')) return { name: conf.nudge, fn: clickNudge(conf.nudge.slice(6)) };
    const order = conf.nudge === 'auto' ? ['raf', 'resize', 'ro'] : [conf.nudge];
    for (const name of order) {
      const fn = nudges[name];
      if (!fn) continue;
      const d0 = M.draws;
      try { fn(); } catch (e) {}
      await frames(3);
      if (M.draws === d0) await new Promise((r) => setTimeout(r, 250));
      if (M.draws > d0) return { name, fn };
    }
    return { name: 'none', fn: () => {} };
  }

  // ---------------------------------------------------------------- the loop
  let lastStamp = null, gen = 0, asked = 0;
  function pushAll(force) {
    const s = M.source;
    if (!s) return false;
    const d = s.drawable();
    if (!d) return false;
    const stamp = s.stamp();
    if (!force && stamp === lastStamp) return false;
    // Pace: a page that redraws late (debounced resize) gets the next frame only after it has drawn.
    if (!force && M.nudgedAt && M.draws === M.drawsAtNudge && performance.now() - M.nudgedAt < 300) return false;
    lastStamp = stamp;
    M.frameStamp = (M.frameStamp || 0) + 1;
    if (hookName) {
      const isVideo = d instanceof HTMLVideoElement;
      // The page follows a playing video by itself, so it gets each video once. Frames of a GIF are handed over one by one.
      if (hook() && (force || !isVideo || hooked !== d)) { M.drawsAtNudge = M.draws; hooked = d; giveHook(isVideo ? d : frameFor(...s.size())); }
      return true;
    }
    let any = false;
    for (const r of M.tex) any = pushTexture(r, r.frost ? frostFrame() : frameFor(r.w, r.h)) || any;
    const cssDone = pushCss();
    if (any && M.nudge) {
      M.drawsAtNudge = M.draws;
      M.nudgedAt = performance.now();
      try { M.nudge.fn(); } catch (e) {}
    }
    return cssDone;
  }
  function loop(g) {
    if (!M.active || g !== gen) return; // each new background starts its own loop
    if (!M.capture) pushAll(false);
    oRAF(() => loop(g));
  }

  function report() {
    M.status = Object.assign(M.status || {}, {
      kind: M.kind, glTextures: M.tex.length, cssTargets: M.css.length, nudge: hookName ? 'hook' : M.nudge ? M.nudge.name : null,
      moving: M.kind === 'original' ? null : !!hook() || (M.tex.length > 0 && M.nudge && M.nudge.name !== 'none') || M.css.length > 0,
    });
    try { if (window.parent !== window) window.parent.postMessage({ aeroMotionStatus: M.status }, '*'); } catch (e) {}
    return M.status;
  }

  async function restoreOriginal() {
    M.active = false;
    gen++;
    M.nudgedAt = 0;
    if (hookName) { hooked = null; if (hook()) resetHook(); }
    if (M.source) { try { M.source.stop(); } catch (e) {} M.source = null; }
    clearCss();
    if (!hookName) for (const r of M.tex) pushTexture(r, r.src);
    if (M.nudge) try { M.nudge.fn(); } catch (e) {}
    M.kind = 'original';
    lastStamp = null;
    return report();
  }

  async function setBackground(spec) {
    // spec: a name from bg/list.js | 'original' | { blob, type } | { url, type }
    const mine = ++asked; // quick changes: only the last one asked for counts
    await loaded;
    if (mine !== asked) return M.status;
    if (!spec || spec === 'original') return restoreOriginal();
    const prev = M.source;
    let src;
    try {
      if (typeof spec === 'string' && /^[a-z-]+$/.test(spec)) {  // a name from bg/list.js
        const b = new URL('bg/' + spec, ROOT).href;
        src = videoSource([b + '.mp4', b + '.webm']);
      } else if (spec.blob) {
        src = /gif/.test(spec.blob.type) ? await gifSource(spec.blob) : videoSource([URL.createObjectURL(spec.blob)]);
      } else if (spec.url) {
        src = /\.gif(\?|$)/i.test(spec.url) || /gif/.test(spec.type || '') ? await gifSource(spec.url) : videoSource([spec.url]);
      } else return report();
      await src.ready;
    } catch (e) {
      if (mine !== asked) return M.status;
      M.status.error = 'Could not load that background: ' + (e && e.message || e);
      return report();
    }
    if (mine !== asked) { try { src.stop(); } catch (e) {} return M.status; }
    if (prev) try { prev.stop(); } catch (e) {}
    M.source = src;
    M.kind = typeof spec === 'string' ? spec : 'custom';
    M.status.error = null;
    if (!hookName && (!M.css.length || !M.active)) { await learnEmbeddedCss(); scanCss(); }
    M.active = true;
    lastStamp = null;
    M.nudgedAt = 0;
    await pushAll(true);
    if (!hookName && !M.nudge && M.tex.length) M.nudge = await calibrate();
    if (mine !== asked) return M.status;
    loop(++gen);
    return report();
  }

  // For deterministic captures: show frame i of a 24 fps loop and wait until the page has drawn it.
  async function seek(i, fps = 24) {
    if (!M.source) return report();
    await M.source.seek((i + 0.5) / fps);
    await pushAll(true);
    await frames(3);
    const t0 = performance.now();
    while (M.nudge && M.draws === M.drawsAtNudge && performance.now() - t0 < 400) await frames(1);
    await frames(2);
    return report();
  }

  const loaded = new Promise((res) => {
    const go = () => setTimeout(res, 600);
    if (document.readyState === 'complete') go(); else window.addEventListener('load', go, { once: true });
  });

  Object.assign(M, { set: setBackground, seek, report, restore: restoreOriginal });

  window.addEventListener('message', (e) => {
    const d = e.data && e.data.aeroMotion;
    if (!d) return;
    if (d === 'status') { report(); return; }
    setBackground(d.bg || d);
  });

  M.capture = params.get('capture') === '1';
  const bg = params.get('bg');
  if (bg && bg !== 'original') loaded.then(() => setBackground(bg));
  else loaded.then(report);
})();
