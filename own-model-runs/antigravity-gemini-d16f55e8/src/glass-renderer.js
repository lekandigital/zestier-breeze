import * as THREE from '../vendor/three/three.module.js';
import {
  QUAD_VERTEX_SHADER,
  BLUR_FRAGMENT_SHADER,
  GLASS_FRAGMENT_SHADER,
  MAX_GLASS_PANELS,
} from './glass-shaders.js';

/**
 * Style presets per panel ID matching reference glass tiers:
 *   kind 0 = clear structural glass (nav-rail, main-frame)
 *   kind 1 = search pill / circular gear button
 *   kind 2 = glossy Aero active blue pill (nav-active, nav-post)
 *   kind 3 = soft ice-blue glossy submit pill
 *   kind 4 = milkier frosted content panels (composer, feed, right-panel, right-nested)
 *   kind 5 = clear-tinted glass cards & avatar rings
 */
export const PANEL_PRESETS = {
  'main-frame': {
    radius: 26,
    bevel: 13,
    frost: 0.08,
    kind: 0,
    tint: [0.18, 0.56, 0.94, 0.05],
    optics: [5.5, 0.88, 0.44, 0.11],
  },
  'nav-rail': {
    radius: 24,
    bevel: 13,
    frost: 0.22,
    kind: 0,
    tint: [0.64, 0.87, 0.99, 0.08],
    optics: [5.5, 0.90, 0.48, 0.12],
  },
  'profile-card': {
    radius: 22,
    bevel: 10,
    frost: 0.36,
    kind: 5,
    tint: [0.80, 0.92, 0.96, 0.34],
    optics: [4.5, 0.88, 0.44, 0.10],
  },
  'right-footer': {
    radius: 22,
    bevel: 10,
    frost: 0.34,
    kind: 5,
    tint: [0.78, 0.91, 0.96, 0.30],
    optics: [4.5, 0.84, 0.40, 0.10],
  },
  composer: {
    radius: 20,
    bevel: 11,
    frost: 0.90,
    kind: 4,
    tint: [0.915, 0.96, 0.995, 0.87],
    optics: [4.0, 0.90, 0.44, 0.04],
  },
  feed: {
    radius: 20,
    bevel: 11,
    frost: 0.86,
    kind: 4,
    tint: [0.905, 0.958, 0.994, 0.85],
    optics: [4.0, 0.90, 0.44, 0.04],
  },
  'right-panel': {
    radius: 22,
    bevel: 11,
    frost: 0.78,
    kind: 4,
    tint: [0.85, 0.935, 0.99, 0.73],
    optics: [4.2, 0.90, 0.44, 0.04],
  },
  'right-nested': {
    radius: 18,
    bevel: 9,
    frost: 0.72,
    kind: 6,
    tint: [0.74, 0.89, 0.985, 0.34],
    optics: [3.6, 0.86, 0.38, 0.0],
  },
  'right-nested-thumb': {
    radius: 14,
    bevel: 8,
    frost: 0.80,
    kind: 6,
    tint: [0.88, 0.945, 0.995, 0.38],
    optics: [2.4, 0.84, 0.32, 0.0],
  },
  'nav-active': {
    radius: 24.5,
    bevel: 9,
    frost: 0.14,
    kind: 2,
    tint: [0.02, 0.42, 0.91, 0.91],
    optics: [4.8, 0.90, 0.48, 0.11],
  },
  'nav-post': {
    radius: 30,
    bevel: 10,
    frost: 0.14,
    kind: 2,
    tint: [0.04, 0.56, 0.95, 0.91],
    optics: [5.2, 0.92, 0.48, 0.13],
  },
  'search-pill': {
    radius: 21,
    bevel: 10.5,
    frost: 0.02,
    kind: 1,
    tint: [0.16, 0.56, 0.90, 0.15],
    optics: [8.4, 0.92, 0.52, 0.09],
  },
  'gear-btn': {
    radius: 22,
    bevel: 10.0,
    frost: 0.03,
    kind: 1,
    tint: [0.16, 0.57, 0.91, 0.16],
    optics: [6.8, 0.90, 0.48, 0.09],
  },
  'audience-pill': {
    radius: 20.5,
    bevel: 8,
    frost: 0.84,
    kind: 6,
    tint: [0.91, 0.96, 0.995, 0.42],
    optics: [3.0, 0.86, 0.36, 0.01],
  },
  'compose-submit': {
    radius: 21,
    bevel: 8,
    frost: 0.40,
    kind: 3,
    tint: [0.62, 0.79, 0.985, 0.88],
    optics: [3.6, 0.88, 0.38, 0.015],
  },
  'right-more': {
    radius: 18,
    bevel: 7,
    frost: 0.78,
    kind: 6,
    tint: [0.90, 0.955, 0.994, 0.35],
    optics: [2.6, 0.84, 0.34, 0.005],
  },
  'avatar-glass': {
    radius: 999,
    bevel: 7,
    frost: 0.78,
    kind: 6,
    tint: [0.89, 0.95, 0.995, 0.32],
    optics: [2.4, 0.84, 0.30, 0.0],
  },
  'avatar-profile': {
    radius: 999,
    bevel: 7,
    frost: 0.32,
    kind: 6,
    tint: [0.84, 0.94, 0.97, 0.28],
    optics: [2.8, 0.84, 0.32, 0.0],
  },
};

function createEmptyUniformArray(count) {
  return Array.from({ length: count }, () => new THREE.Vector4(0, 0, 0, 0));
}

function loadImage(src, domId) {
  const existing = domId ? document.getElementById(domId) : null;
  if (existing && existing.complete && existing.naturalWidth > 0) {
    return Promise.resolve(existing);
  }
  return new Promise((resolve, reject) => {
    if (existing) {
      existing.addEventListener('load', () => resolve(existing), { once: true });
      existing.addEventListener('error', () => reject(new Error(`Failed to load texture image: ${src}`)), { once: true });
      return;
    }
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`Failed to load texture image: ${src}`));
    img.src = src;
  });
}

export class AeroGlassRenderer {
  constructor(canvas, options = {}) {
    this.canvas = canvas;
    this.isolatedPill = Boolean(options.isolatedPill);
    this.backgroundMode = options.backgroundMode || 'wallpaper';
    this.renderer = null;
    this.scene = null;
    this.camera = null;
    this.glassMaterial = null;
    this.blurScene = null;
    this.blurQuad = null;
    this.blurMaterial = null;
    this.textures = {};
    this.rtMidA = null;
    this.rtMidB = null;
    this.rtHeavyA = null;
    this.rtHeavyB = null;
    this.needsRender = false;
    this.rafId = null;
    this.disposed = false;
  }

  async init() {
    if (!this.canvas) return false;

    let renderer;
    try {
      const testCtx =
        this.canvas.getContext('webgl2', { antialias: false, alpha: false }) ||
        this.canvas.getContext('webgl', { antialias: false, alpha: false });
      if (!testCtx) return false;

      renderer = new THREE.WebGLRenderer({
        canvas: this.canvas,
        context: testCtx,
        antialias: false,
        alpha: false,
        powerPreference: 'high-performance',
      });
    } catch {
      return false;
    }

    this.renderer = renderer;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.NoToneMapping;

    const quadGeo = new THREE.PlaneGeometry(2, 2);
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

    // Precompute blur render targets in texture space
    const rtOpts = {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat,
      depthBuffer: false,
      stencilBuffer: false,
    };
    this.rtMidA = new THREE.WebGLRenderTarget(768, 512, rtOpts);
    this.rtMidB = new THREE.WebGLRenderTarget(768, 512, rtOpts);
    this.rtHeavyA = new THREE.WebGLRenderTarget(384, 256, rtOpts);
    this.rtHeavyB = new THREE.WebGLRenderTarget(384, 256, rtOpts);

    this.blurMaterial = new THREE.ShaderMaterial({
      vertexShader: QUAD_VERTEX_SHADER,
      fragmentShader: BLUR_FRAGMENT_SHADER,
      uniforms: {
        tInput: { value: null },
        uTexelSize: { value: new THREE.Vector2(1 / 768, 1 / 512) },
        uDirection: { value: new THREE.Vector2(1, 0) },
        uRadius: { value: 1.5 },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.blurScene = new THREE.Scene();
    this.blurQuad = new THREE.Mesh(quadGeo, this.blurMaterial);
    this.blurScene.add(this.blurQuad);

    this.glassMaterial = new THREE.ShaderMaterial({
      vertexShader: QUAD_VERTEX_SHADER,
      fragmentShader: GLASS_FRAGMENT_SHADER,
      uniforms: {
        uBgTex: { value: null },
        uBlurMidTex: { value: this.rtMidB.texture },
        uBlurHeavyTex: { value: this.rtHeavyB.texture },
        uResolution: { value: new THREE.Vector2(window.innerWidth, window.innerHeight) },
        uTexSize: { value: new THREE.Vector2(1535, 1024) },
        uDpr: { value: 1 },
        uIsCheckerboard: { value: 0 },
        uShowAccents: { value: this.isolatedPill ? 0 : 1 },
        uPanelCount: { value: 0 },
        uPanelRect: { value: createEmptyUniformArray(MAX_GLASS_PANELS) },
        uPanelParam: { value: createEmptyUniformArray(MAX_GLASS_PANELS) },
        uPanelTint: { value: createEmptyUniformArray(MAX_GLASS_PANELS) },
        uPanelOptics: { value: createEmptyUniformArray(MAX_GLASS_PANELS) },
      },
      depthTest: false,
      depthWrite: false,
    });

    this.scene = new THREE.Scene();
    this.scene.add(new THREE.Mesh(quadGeo, this.glassMaterial));

    await Promise.all([
      this._loadTexture('wallpaper', './assets/aero-bg.png', 'aero-tex-wallpaper'),
      this._loadTexture('checkerboard', './assets/checkerboard.png', 'aero-tex-checkerboard'),
    ]);

    this.resize();
    this.setBackground(this.backgroundMode);
    this.syncPanels();
    this.renderNow();
    return true;
  }

  async _loadTexture(key, url, domId) {
    const img = await loadImage(url, domId);
    const tex = new THREE.Texture(img);
    tex.colorSpace = THREE.NoColorSpace;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.wrapS = THREE.ClampToEdgeWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.generateMipmaps = false;
    tex.needsUpdate = true;
    this.textures[key] = { texture: tex, width: img.naturalWidth, height: img.naturalHeight };
  }

  _buildBlurredTargets(sourceEntry) {
    if (!this.renderer || !sourceEntry) return;
    const { texture } = sourceEntry;

    // Pass 1: Mid blur (768x512)
    this.blurMaterial.uniforms.uTexelSize.value.set(1 / 768, 1 / 512);
    this.blurMaterial.uniforms.uRadius.value = 1.6;
    this.blurMaterial.uniforms.tInput.value = texture;
    this.blurMaterial.uniforms.uDirection.value.set(1, 0);
    this.renderer.setRenderTarget(this.rtMidA);
    this.renderer.render(this.blurScene, this.camera);

    this.blurMaterial.uniforms.tInput.value = this.rtMidA.texture;
    this.blurMaterial.uniforms.uDirection.value.set(0, 1);
    this.renderer.setRenderTarget(this.rtMidB);
    this.renderer.render(this.blurScene, this.camera);

    // Pass 2: Heavy frosting blur (384x256, two iterations)
    this.blurMaterial.uniforms.uTexelSize.value.set(1 / 384, 1 / 256);
    this.blurMaterial.uniforms.uRadius.value = 2.4;
    this.blurMaterial.uniforms.tInput.value = this.rtMidB.texture;
    this.blurMaterial.uniforms.uDirection.value.set(1, 0);
    this.renderer.setRenderTarget(this.rtHeavyA);
    this.renderer.render(this.blurScene, this.camera);

    this.blurMaterial.uniforms.tInput.value = this.rtHeavyA.texture;
    this.blurMaterial.uniforms.uDirection.value.set(0, 1);
    this.renderer.setRenderTarget(this.rtHeavyB);
    this.renderer.render(this.blurScene, this.camera);

    this.blurMaterial.uniforms.uRadius.value = 1.8;
    this.blurMaterial.uniforms.tInput.value = this.rtHeavyB.texture;
    this.blurMaterial.uniforms.uDirection.value.set(1, 0);
    this.renderer.setRenderTarget(this.rtHeavyA);
    this.renderer.render(this.blurScene, this.camera);

    this.blurMaterial.uniforms.tInput.value = this.rtHeavyA.texture;
    this.blurMaterial.uniforms.uDirection.value.set(0, 1);
    this.renderer.setRenderTarget(this.rtHeavyB);
    this.renderer.render(this.blurScene, this.camera);

    this.renderer.setRenderTarget(null);
  }

  setBackground(mode) {
    this.backgroundMode = mode === 'checkerboard' ? 'checkerboard' : 'wallpaper';
    if (!this.glassMaterial) return;
    const entry = this.textures[this.backgroundMode] || this.textures.wallpaper;
    if (!entry) return;
    this.glassMaterial.uniforms.uBgTex.value = entry.texture;
    this.glassMaterial.uniforms.uTexSize.value.set(entry.width, entry.height);
    this.glassMaterial.uniforms.uIsCheckerboard.value =
      this.backgroundMode === 'checkerboard' ? 1.0 : 0.0;
    this._buildBlurredTargets(entry);
    this.requestRender();
  }

  resize() {
    if (!this.renderer || !this.glassMaterial) return;
    const width = Math.max(1, window.innerWidth);
    const height = Math.max(1, window.innerHeight);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(width, height, false);
    this.glassMaterial.uniforms.uResolution.value.set(width, height);
    this.glassMaterial.uniforms.uDpr.value = dpr;
    this.syncPanels();
  }

  syncPanels() {
    if (!this.glassMaterial) return;

    const elements = Array.from(document.querySelectorAll('[data-glass-panel]'));
    // Sort strictly by explicit z-order tier so nested glass renders back-to-front
    elements.sort((a, b) => Number(a.dataset.glassOrder || 10) - Number(b.dataset.glassOrder || 10));

    const rects = this.glassMaterial.uniforms.uPanelRect.value;
    const params = this.glassMaterial.uniforms.uPanelParam.value;
    const tints = this.glassMaterial.uniforms.uPanelTint.value;
    const optics = this.glassMaterial.uniforms.uPanelOptics.value;

    let count = 0;
    for (const el of elements) {
      if (count >= MAX_GLASS_PANELS) break;
      const presetKey = el.dataset.glassPanel;
      if (this.isolatedPill && presetKey !== 'search-pill') continue;

      const style = getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden') continue;

      const box = el.getBoundingClientRect();
      if (box.width < 1 || box.height < 1) continue;

      const preset = PANEL_PRESETS[presetKey] || PANEL_PRESETS['right-nested-thumb'];
      const computedRadius = parseFloat(style.borderTopLeftRadius);
      const radius = Number.isFinite(computedRadius) && computedRadius > 0
        ? Math.min(computedRadius, Math.min(box.width, box.height) * 0.5)
        : preset.radius;

      rects[count].set(box.left, box.top, box.width, box.height);
      params[count].set(radius, preset.bevel, preset.frost, preset.kind);
      tints[count].set(...preset.tint);
      optics[count].set(...preset.optics);
      count++;
    }

    this.glassMaterial.uniforms.uPanelCount.value = count;
    this.requestRender();
  }

  requestRender() {
    if (this.disposed || !this.renderer) return;
    if (this.rafId !== null) return;
    this.needsRender = true;
    this.rafId = requestAnimationFrame(() => {
      this.rafId = null;
      this.renderNow();
    });
  }

  renderNow() {
    if (this.disposed || !this.renderer || !this.scene || !this.camera) return;
    this.needsRender = false;
    this.renderer.setRenderTarget(null);
    this.renderer.render(this.scene, this.camera);
  }

  dispose() {
    this.disposed = true;
    if (this.rafId !== null) cancelAnimationFrame(this.rafId);
    this.rtMidA?.dispose();
    this.rtMidB?.dispose();
    this.rtHeavyA?.dispose();
    this.rtHeavyB?.dispose();
    this.blurMaterial?.dispose();
    this.glassMaterial?.dispose();
    Object.values(this.textures).forEach((entry) => entry.texture.dispose());
    this.renderer?.dispose();
    this.renderer = null;
  }
}
