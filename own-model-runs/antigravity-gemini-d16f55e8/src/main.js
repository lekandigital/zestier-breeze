import { AeroGlassRenderer } from './glass-renderer.js';
import { hydrateIcons, initUI } from './layout-ui.js';

async function bootstrap() {
  hydrateIcons();

  const params = new URLSearchParams(window.location.search);
  const initialBg = params.get('background') === 'checkerboard' ? 'checkerboard' : 'wallpaper';
  const requestedRenderer = params.get('renderer') === 'css' ? 'css' : 'webgl';
  const isolatedPill = params.get('isolated') === 'pill';

  const root = document.documentElement;
  root.dataset.background = initialBg;
  if (isolatedPill) {
    root.dataset.isolated = 'pill';
  } else {
    delete root.dataset.isolated;
  }

  const state = {
    background: initialBg,
    renderer: requestedRenderer,
    webglAvailable: false,
  };

  const canvas = document.getElementById('aero-glass-canvas');
  let glass = null;

  async function enableWebGL() {
    if (glass) {
      glass.setBackground(state.background);
      glass.resize();
      return true;
    }
    const instance = new AeroGlassRenderer(canvas, {
      backgroundMode: state.background,
      isolatedPill,
    });
    try {
      const ok = await instance.init();
      if (!ok) {
        instance.dispose();
        return false;
      }
      glass = instance;
      state.webglAvailable = true;
      return true;
    } catch {
      instance.dispose();
      return false;
    }
  }

  // Probe WebGL availability even if CSS fallback was requested, so settings menu knows
  if (requestedRenderer === 'webgl') {
    const ok = await enableWebGL();
    if (!ok) {
      state.renderer = 'css';
      state.webglAvailable = false;
    }
  } else {
    try {
      const probe = document.createElement('canvas');
      state.webglAvailable = Boolean(
        probe.getContext('webgl2') || probe.getContext('webgl')
      );
    } catch {
      state.webglAvailable = false;
    }
  }

  root.dataset.renderer = state.renderer;

  const updateQueryParam = (key, value, defaultVal) => {
    const url = new URL(window.location.href);
    if (value === defaultVal) {
      url.searchParams.delete(key);
    } else {
      url.searchParams.set(key, value);
    }
    window.history.replaceState(null, '', url.href);
  };

  const ui = initUI({
    getState: () => state,
    onSetBackground: (mode) => {
      state.background = mode === 'checkerboard' ? 'checkerboard' : 'wallpaper';
      root.dataset.background = state.background;
      updateQueryParam('background', state.background, 'wallpaper');
      glass?.setBackground(state.background);
    },
    onSetRenderer: async (mode) => {
      if (mode === 'css') {
        state.renderer = 'css';
        root.dataset.renderer = 'css';
        updateQueryParam('renderer', 'css', 'webgl');
      } else {
        const ok = await enableWebGL();
        state.renderer = ok ? 'webgl' : 'css';
        root.dataset.renderer = state.renderer;
        updateQueryParam('renderer', state.renderer, 'webgl');
      }
      ui.syncMenuChips();
    },
    onLayoutChange: () => {
      if (state.renderer === 'webgl') glass?.syncPanels();
    },
  });

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(() => {
      if (state.renderer === 'webgl') glass?.resize();
    });
    ro.observe(document.documentElement);
    const shell = document.querySelector('.aero-shell');
    if (shell) ro.observe(shell);
  }

  window.addEventListener('resize', () => {
    if (state.renderer === 'webgl') glass?.resize();
  });

  // Expose minimal hook for diagnostics/resizing verification
  window.__aeroGlassSync = () => {
    if (state.renderer === 'webgl') glass?.syncPanels();
  };
}

bootstrap();
