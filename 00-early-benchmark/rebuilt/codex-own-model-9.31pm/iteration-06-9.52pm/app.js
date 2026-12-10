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
    wallpaper: 'assets/aero-bg-graded.png',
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

  async function showMode(version, background, preferredRenderer) {
    if (version !== revision) return;

    let url = new URL(backgrounds[background], document.baseURI).href;
    try {
      await loadBackground(url);
    } catch {
      if (background === 'checkerboard') {
        background = 'wallpaper';
        url = new URL(backgrounds.wallpaper, document.baseURI).href;
        await loadBackground(url).catch(() => {});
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
    root.dataset.captureReady = 'true';
  }

  function selectMode() {
    const version = ++revision;
    root.dataset.captureReady = 'false';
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
