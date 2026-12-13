(() => {
  const root = document.documentElement;
  const canvas = document.getElementById('glass-canvas');
  const surfaces = Array.from(document.querySelectorAll('[data-glass]'));
  const form = document.getElementById('search-form');
  const input = document.getElementById('search-input');
  const status = document.getElementById('search-status');
  const options = document.getElementById('demo-options');
  const backgroundControl = document.getElementById('demo-background');
  const rendererControl = document.getElementById('demo-renderer');

  const backgrounds = {
    wallpaper: 'assets/aero-bg.png',
    checkerboard: 'assets/checkerboard.png',
  };

  const params = new URLSearchParams(window.location.search);
  backgroundControl.value = params.get('background') === 'checkerboard' ? 'checkerboard' : 'wallpaper';
  rendererControl.value = params.get('renderer') === 'css' ? 'css' : 'auto';

  let renderGlass;
  let textureUrl;
  let contextLost = false;
  let frame = 0;
  let revision = 0;
  let pending = Promise.resolve();

  function drawGlass() {
    frame = 0;
    if (root.dataset.renderer !== 'webgl' || !renderGlass) return;

    try {
      renderGlass(surfaces);
    } catch {
      root.dataset.renderer = 'css';
    }
  }

  function requestDraw() {
    if (!frame && root.dataset.renderer === 'webgl') {
      frame = window.requestAnimationFrame(drawGlass);
    }
  }

  function loadBackground(url) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = resolve;
      image.onerror = reject;
      image.src = url;
    });
  }

  let preparedWallpaper;

  async function gradeWallpaper(url) {
    const image = await loadBackground(url);
    const source = document.createElement('canvas');
    source.width = image.naturalWidth;
    source.height = image.naturalHeight;
    const context = source.getContext('2d', { willReadFrequently: true });
    context.drawImage(image, 0, 0);
    const { width, height } = source;
    const pixels = context.getImageData(0, 0, width, height);
    const { data } = pixels;
    const bell = (value) => Math.exp(-value * value);
    const left = Float32Array.from({ length: width }, (_, x) => bell(x / (width * .31)));
    const right = Float32Array.from({ length: width }, (_, x) => bell((1 - x / width) / .3));

    for (let y = 0; y < height; y++) {
      const v = y / height;
      const zenithShade = bell(v / .19);
      const sideLight = bell((v - .37) / .23);
      const grassLight = bell((v - 1.02) / .075);
      for (let x = 0; x < width; x++) {
        const i = (y * width + x) * 4;
        const warm = sideLight * left[x];
        const cool = sideLight * right[x];
        const shade = zenithShade * (left[x] * .65 + right[x] * .25 + .25);
        data[i] += 14 * warm - 11 * cool + 7 * grassLight;
        data[i + 1] += 8 * warm - 4 * cool - 10 * shade + 6 * grassLight;
        data[i + 2] += 2 * warm - 3 * cool - 24 * shade;
      }
    }
    context.putImageData(pixels, 0, 0);
    const graded = await new Promise((resolve) => source.toBlob(resolve));
    return graded ? URL.createObjectURL(graded) : url;
  }

  async function showMode(version, background, preferredRenderer) {
    if (version !== revision) return;

    let url = new URL(backgrounds[background], document.baseURI).href;
    try {
      if (background === 'wallpaper') {
        preparedWallpaper ??= gradeWallpaper(url).catch(() => url);
        url = await preparedWallpaper;
      }
      await loadBackground(url);
    } catch {
      if (background === 'checkerboard') {
        background = 'wallpaper';
        url = new URL(backgrounds.wallpaper, document.baseURI).href;
        preparedWallpaper ??= gradeWallpaper(url).catch(() => url);
        url = await preparedWallpaper;
      }
    }
    if (version !== revision) return;

    let renderer = 'css';
    if (preferredRenderer === 'auto' && !contextLost && window.createGlassRenderer) {
      try {
        if (!renderGlass) {
          renderGlass = await window.createGlassRenderer(canvas, url);
        } else if (url !== textureUrl) {
          await renderGlass.setBackground(url);
        }
        textureUrl = url;

        if (!contextLost && version === revision) {
          renderGlass(surfaces);
          renderer = 'webgl';
        }
      } catch {
        renderGlass?.dispose?.();
        renderGlass = undefined;
      }
    }

    if (version !== revision) return;

    backgroundControl.value = background;
    root.style.setProperty('--wallpaper', `url("${url}")`);
    root.dataset.background = background;
    root.dataset.renderer = renderer;
  }

  function selectMode() {
    const version = ++revision;
    const background = backgroundControl.value;
    const renderer = rendererControl.value;
    pending = pending.then(() => showMode(version, background, renderer));
  }

  function updateSettings() {
    const url = new URL(window.location.href);
    if (backgroundControl.value === 'checkerboard') {
      url.searchParams.set('background', 'checkerboard');
    } else {
      url.searchParams.delete('background');
    }
    if (rendererControl.value === 'css') {
      url.searchParams.set('renderer', 'css');
    } else {
      url.searchParams.delete('renderer');
    }

    try {
      window.history.replaceState(window.history.state, '', url);
    } catch {
      // Some browsers disallow history changes for locally opened files.
    }
    selectMode();
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const query = input.value.trim();
    status.textContent = query ? `Search submitted for “${query}”.` : 'Enter a search term.';
    form.classList.add('has-feedback');
    if (!query) input.focus();
  });

  input.addEventListener('input', () => {
    status.textContent = '';
    form.classList.remove('has-feedback');
  });

  backgroundControl.addEventListener('change', updateSettings);
  rendererControl.addEventListener('change', updateSettings);

  document.addEventListener('pointerdown', (event) => {
    if (options.open && !options.contains(event.target)) options.open = false;
  });

  options.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && options.open) {
      options.open = false;
      options.querySelector('summary').focus();
    }
  });

  canvas.addEventListener('webglcontextlost', (event) => {
    event.preventDefault();
    contextLost = true;
    if (root.dataset.renderer === 'webgl') root.dataset.renderer = 'css';
  });

  canvas.addEventListener('webglcontextrestored', () => {
    contextLost = false;
    renderGlass = undefined;
    selectMode();
  });

  window.addEventListener('resize', requestDraw);
  window.addEventListener('scroll', requestDraw, { passive: true });
  if (window.ResizeObserver) {
    const observer = new ResizeObserver(requestDraw);
    surfaces.forEach((surface) => observer.observe(surface));
  }

  selectMode();
})();
