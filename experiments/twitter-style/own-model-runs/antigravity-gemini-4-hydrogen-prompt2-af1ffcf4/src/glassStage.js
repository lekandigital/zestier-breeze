import * as THREE from '../vendor/three/three.module.js';
import {
  blurVertexShader,
  blurFragmentShader,
  copyBackgroundVertexShader,
  copyBackgroundFragmentShader,
} from './shaders/blur.glsl.js';
import {
  glassPanelVertexShader,
  glassPanelFragmentShader,
} from './shaders/glassPanel.glsl.js';

THREE.ColorManagement.enabled = false;

export const MATERIAL_PRESETS = {
  // Clear glass search pill (40% priority target matching e7-glass-pill-search-bar.png)
  'search-pill': {
    layer: 2,
    padPx: 4,
    bevelWidth: 10.0,
    refractPx: 6.4,
    dispersion: 0.45,
    frost: 0.02,
    milkTop: 0.0,
    milkBot: 0.01,
    milkColor: [0.85, 0.94, 1.0],
    centerTint: [0.06, 0.56, 0.90],
    centerTintAmt: 0.07,
    outerRimStr: 0.98,
    innerRimStr: 0.36,
    innerRimPos: 3.5,
    rimAsym: 0.65,
    shoulderGlow: 0.36,
    shadowStr: 0.14,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 0.0,
  },
  // Circular settings glass button next to search pill
  'icon-circle': {
    layer: 2,
    padPx: 4,
    bevelWidth: 9.5,
    refractPx: 6.5,
    dispersion: 0.65,
    frost: 0.08,
    milkTop: 0.04,
    milkBot: 0.08,
    milkColor: [0.86, 0.94, 1.0],
    centerTint: [0.10, 0.52, 0.90],
    centerTintAmt: 0.12,
    outerRimStr: 0.90,
    innerRimStr: 0.32,
    innerRimPos: 2.9,
    rimAsym: 0.85,
    shoulderGlow: 0.32,
    shadowStr: 0.22,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
  },
  // Main outer shell frame (clearer Aero glass container)
  'outer-shell': {
    layer: 1,
    padPx: 6,
    bevelWidth: 15.0,
    refractPx: 10.5,
    dispersion: 0.80,
    frost: 0.01,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [0.88, 0.95, 1.0],
    centerTint: [0.04, 0.54, 0.88],
    centerTintAmt: 0.12,
    outerRimStr: 0.92,
    innerRimStr: 0.28,
    innerRimPos: 3.6,
    rimAsym: 0.72,
    shoulderGlow: 0.03,
    shadowStr: 0.22,
    isBlueGel: 0.0,
    sunFlare: 1.0,
    sunFlareX: 0.492,
    topCrown: 0.0,
    gelCyan: 0.0,
  },
  // Left navigation sidebar (clearer glass with bright white-sky top crown)
  'nav-clear': {
    layer: 1,
    padPx: 6,
    bevelWidth: 15.0,
    refractPx: 11.0,
    dispersion: 0.85,
    frost: 0.04,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [0.90, 0.96, 1.0],
    centerTint: [0.02, 0.48, 0.88],
    centerTintAmt: 0.07,
    outerRimStr: 0.92,
    innerRimStr: 0.32,
    innerRimPos: 3.8,
    rimAsym: 0.75,
    shoulderGlow: 0.18,
    shadowStr: 0.24,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.78,
    gelCyan: 0.0,
    isDroplet: 0.0,
  },
  // Bottom-left account & bottom-right card (clearer-to-medium frosted glass over grass)
  'card-clear': {
    layer: 2,
    padPx: 5,
    bevelWidth: 13.0,
    refractPx: 9.0,
    dispersion: 0.70,
    frost: 0.32,
    milkTop: 0.22,
    milkBot: 0.12,
    milkColor: [0.88, 0.96, 1.0],
    centerTint: [0.22, 0.62, 0.88],
    centerTintAmt: 0.06,
    outerRimStr: 0.88,
    innerRimStr: 0.30,
    innerRimPos: 3.4,
    rimAsym: 0.78,
    shoulderGlow: 0.24,
    shadowStr: 0.22,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
  },
  // Milky frosted glass for composer & timeline feed & right sidebar
  'content-milky': {
    layer: 2,
    padPx: 5,
    bevelWidth: 14.0,
    refractPx: 8.5,
    dispersion: 0.50,
    frost: 1.0,
    milkTop: 0.90,
    milkBot: 0.88,
    milkColor: [0.89, 0.95, 1.0],
    centerTint: [0.84, 0.92, 1.0],
    centerTintAmt: 0.18,
    outerRimStr: 0.88,
    innerRimStr: 0.24,
    innerRimPos: 3.4,
    rimAsym: 0.68,
    shoulderGlow: 0.16,
    shadowStr: 0.16,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 0.0,
  },
  // Inner spotlight glass card inside right panel (clearer cyan glass contrast)
  'inner-frost': {
    layer: 3,
    padPx: 4,
    bevelWidth: 11.0,
    refractPx: 7.0,
    dispersion: 0.45,
    frost: 0.30,
    milkTop: 0.14,
    milkBot: 0.08,
    milkColor: [0.84, 0.93, 0.99],
    centerTint: [0.34, 0.72, 0.94],
    centerTintAmt: 0.22,
    outerRimStr: 0.82,
    innerRimStr: 0.22,
    innerRimPos: 3.0,
    rimAsym: 0.75,
    shoulderGlow: 0.28,
    shadowStr: 0.14,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 0.0,
  },
  // Right spotlight inner avatar square (subtle clearer recessed frost)
  'spotlight-avatar': {
    layer: 3,
    padPx: 4,
    bevelWidth: 9.0,
    refractPx: 5.5,
    dispersion: 0.35,
    frost: 0.20,
    milkTop: 0.12,
    milkBot: 0.08,
    milkColor: [0.86, 0.94, 1.0],
    centerTint: [0.58, 0.80, 0.96],
    centerTintAmt: 0.16,
    outerRimStr: 0.76,
    innerRimStr: 0.18,
    innerRimPos: 2.6,
    rimAsym: 0.75,
    shoulderGlow: 0.16,
    shadowStr: 0.10,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 0.0,
  },
  // Feed frosted avatar circles (soft translucent blue-silver frost, not opaque white)
  'avatar-frost': {
    layer: 3,
    padPx: 4,
    bevelWidth: 9.0,
    refractPx: 5.5,
    dispersion: 0.35,
    frost: 0.45,
    milkTop: 0.26,
    milkBot: 0.18,
    milkColor: [0.82, 0.92, 0.99],
    centerTint: [0.58, 0.79, 0.96],
    centerTintAmt: 0.32,
    outerRimStr: 0.80,
    innerRimStr: 0.22,
    innerRimPos: 2.8,
    rimAsym: 0.75,
    shoulderGlow: 0.20,
    shadowStr: 0.12,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
  },
  // Bottom-left account clear glass avatar ring over green grass
  'avatar-clear': {
    layer: 3,
    padPx: 4,
    bevelWidth: 9.0,
    refractPx: 6.0,
    dispersion: 0.40,
    frost: 0.14,
    milkTop: 0.10,
    milkBot: 0.06,
    milkColor: [0.86, 0.95, 1.0],
    centerTint: [0.30, 0.65, 0.75],
    centerTintAmt: 0.08,
    outerRimStr: 0.84,
    innerRimStr: 0.24,
    innerRimPos: 2.8,
    rimAsym: 0.75,
    shoulderGlow: 0.22,
    shadowStr: 0.14,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
  },
  // Small frosted pill (globe dropdown / chevron button)
  'pill-frost': {
    layer: 3,
    padPx: 4,
    bevelWidth: 9.0,
    refractPx: 5.5,
    dispersion: 0.35,
    frost: 0.65,
    milkTop: 0.72,
    milkBot: 0.56,
    milkColor: [0.91, 0.96, 1.0],
    centerTint: [0.76, 0.89, 0.99],
    centerTintAmt: 0.18,
    outerRimStr: 0.84,
    innerRimStr: 0.24,
    innerRimPos: 2.8,
    rimAsym: 0.75,
    shoulderGlow: 0.22,
    shadowStr: 0.15,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
  },
  // Glossy Aero royal-blue gel button (Home active pill)
  'blue-gel': {
    layer: 3,
    padPx: 4,
    bevelWidth: 10.0,
    refractPx: 5.0,
    dispersion: 0.3,
    frost: 0.15,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [0.85, 0.94, 1.0],
    centerTint: [0.05, 0.42, 0.94],
    centerTintAmt: 0.15,
    outerRimStr: 0.90,
    innerRimStr: 0.28,
    innerRimPos: 3.0,
    rimAsym: 0.70,
    shoulderGlow: 0.22,
    shadowStr: 0.24,
    isBlueGel: 1.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
  },
  // Glossy Aero cyan-blue gel button (Compose feather pill)
  'blue-gel-cyan': {
    layer: 3,
    padPx: 4,
    bevelWidth: 10.0,
    refractPx: 5.0,
    dispersion: 0.3,
    frost: 0.15,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [0.85, 0.94, 1.0],
    centerTint: [0.05, 0.55, 0.94],
    centerTintAmt: 0.15,
    outerRimStr: 0.90,
    innerRimStr: 0.28,
    innerRimPos: 3.0,
    rimAsym: 0.70,
    shoulderGlow: 0.22,
    shadowStr: 0.24,
    isBlueGel: 1.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 1.0,
  },
  // Soft pale-blue Aero Post button in composer
  'soft-blue-pill': {
    layer: 3,
    padPx: 4,
    bevelWidth: 9.0,
    refractPx: 5.0,
    dispersion: 0.3,
    frost: 0.35,
    milkTop: 0.08,
    milkBot: 0.04,
    milkColor: [0.68, 0.84, 0.99],
    centerTint: [0.42, 0.66, 0.98],
    centerTintAmt: 0.68,
    outerRimStr: 0.84,
    innerRimStr: 0.22,
    innerRimPos: 2.8,
    rimAsym: 0.75,
    shoulderGlow: 0.22,
    shadowStr: 0.16,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 0.0,
  },
  // Refractive Frutiger Aero glass water droplet accent
  'droplet': {
    layer: 3,
    padPx: 3,
    bevelWidth: 6.0,
    refractPx: 6.0,
    dispersion: 0.0,
    frost: 0.0,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [1.0, 1.0, 1.0],
    centerTint: [1.0, 1.0, 1.0],
    centerTintAmt: 0.0,
    outerRimStr: 0.0,
    innerRimStr: 0.0,
    innerRimPos: 2.0,
    rimAsym: 0.0,
    shoulderGlow: 0.0,
    shadowStr: 0.0,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 1.0,
  },
};

export class GlassStage {
  constructor(canvas, opts = {}) {
    this.canvas = canvas;
    this.width = window.innerWidth;
    this.height = window.innerHeight;
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.checkerMode = !!opts.checkerMode;

    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true,
    });
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setSize(this.width, this.height, false);

    this.camera = new THREE.OrthographicCamera(0, this.width, this.height, 0, -100, 100);
    this.quadCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

    this.bgTexture = null;
    this.bgSize = new THREE.Vector2(1535, 1024);

    // Render targets
    this._createRenderTargets();

    // Fullscreen helper scene for background & blurs
    const fsGeo = new THREE.PlaneGeometry(2, 2);
    this.bgScene = new THREE.Scene();
    this.bgMat = new THREE.ShaderMaterial({
      vertexShader: copyBackgroundVertexShader,
      fragmentShader: copyBackgroundFragmentShader,
      uniforms: {
        tBg: { value: null },
        uViewportSize: { value: new THREE.Vector2(this.width, this.height) },
        uBgSize: { value: this.bgSize },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.bgScene.add(new THREE.Mesh(fsGeo, this.bgMat));

    this.blurScene = new THREE.Scene();
    this.blurMat = new THREE.ShaderMaterial({
      vertexShader: blurVertexShader,
      fragmentShader: blurFragmentShader,
      uniforms: {
        tInput: { value: null },
        uTexelSize: { value: new THREE.Vector2(1 / this.width, 1 / this.height) },
        uDirection: { value: new THREE.Vector2(1, 0) },
        uRadius: { value: 1.5 },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.blurScene.add(new THREE.Mesh(fsGeo, this.blurMat));

    this.blitScene = new THREE.Scene();
    this.blitMat = new THREE.ShaderMaterial({
      vertexShader: copyBackgroundVertexShader,
      fragmentShader: /* glsl */ `
        precision highp float;
        uniform sampler2D tMap;
        varying vec2 vUv;
        void main() {
          gl_FragColor = texture2D(tMap, vUv);
        }
      `,
      uniforms: { tMap: { value: null } },
      depthTest: false,
      depthWrite: false,
    });
    this.blitScene.add(new THREE.Mesh(fsGeo, this.blitMat));

    // Layer scenes 1, 2, 3
    this.layerScenes = {
      1: new THREE.Scene(),
      2: new THREE.Scene(),
      3: new THREE.Scene(),
      // Refractive Frutiger Aero glass water droplet accent
  'droplet': {
    layer: 3,
    padPx: 3,
    bevelWidth: 6.0,
    refractPx: 6.0,
    dispersion: 0.0,
    frost: 0.0,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [1.0, 1.0, 1.0],
    centerTint: [1.0, 1.0, 1.0],
    centerTintAmt: 0.0,
    outerRimStr: 0.0,
    innerRimStr: 0.0,
    innerRimPos: 2.0,
    rimAsym: 0.0,
    shoulderGlow: 0.0,
    shadowStr: 0.0,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 1.0,
  },
};
    this.panelGeo = new THREE.PlaneGeometry(1, 1);
    this.panelEntries = [];

    this.loader = new THREE.TextureLoader();
    this._needsRender = true;
    this._rafId = 0;
  }

  _rtParams() {
    return {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat,
      type: THREE.UnsignedByteType,
      depthBuffer: false,
      stencilBuffer: false,
      // Refractive Frutiger Aero glass water droplet accent
  'droplet': {
    layer: 3,
    padPx: 3,
    bevelWidth: 6.0,
    refractPx: 6.0,
    dispersion: 0.0,
    frost: 0.0,
    milkTop: 0.0,
    milkBot: 0.0,
    milkColor: [1.0, 1.0, 1.0],
    centerTint: [1.0, 1.0, 1.0],
    centerTintAmt: 0.0,
    outerRimStr: 0.0,
    innerRimStr: 0.0,
    innerRimPos: 2.0,
    rimAsym: 0.0,
    shoulderGlow: 0.0,
    shadowStr: 0.0,
    isBlueGel: 0.0,
    sunFlare: 0.0,
    sunFlareX: 0.5,
    topCrown: 0.0,
    gelCyan: 0.0,
    isDroplet: 1.0,
  },
};
  }

  _createRenderTargets() {
    const pw = Math.max(1, Math.round(this.width * this.dpr));
    const ph = Math.max(1, Math.round(this.height * this.dpr));
    const bw = Math.max(1, Math.round(pw * 0.5));
    const bh = Math.max(1, Math.round(ph * 0.5));
    const opts = this._rtParams();

    this.rtBg = new THREE.WebGLRenderTarget(pw, ph, opts);
    this.rtL1 = new THREE.WebGLRenderTarget(pw, ph, opts);
    this.rtL2 = new THREE.WebGLRenderTarget(pw, ph, opts);

    this.rtBlurTmp = new THREE.WebGLRenderTarget(bw, bh, opts);
    this.rtBlurLow = new THREE.WebGLRenderTarget(bw, bh, opts);
    this.rtBlurHigh = new THREE.WebGLRenderTarget(bw, bh, opts);
  }

  _disposeRenderTargets() {
    for (const rt of [this.rtBg, this.rtL1, this.rtL2, this.rtBlurTmp, this.rtBlurLow, this.rtBlurHigh]) {
      if (rt) rt.dispose();
    }
  }

  loadWallpaper(url, isChecker = false) {
    this.checkerMode = isChecker;
    for (const entry of this.panelEntries) {
      entry.mat.uniforms.uCheckerMode.value = isChecker ? 1.0 : 0.0;
    }
    return new Promise((resolve, reject) => {
      this.loader.load(
        url,
        (tex) => {
          tex.minFilter = THREE.LinearFilter;
          tex.magFilter = THREE.LinearFilter;
          tex.generateMipmaps = false;
          tex.colorSpace = THREE.NoColorSpace;
          if (this.bgTexture) this.bgTexture.dispose();
          this.bgTexture = tex;
          if (tex.image) {
            this.bgSize.set(tex.image.width || 1535, tex.image.height || 1024);
          }
          this.bgMat.uniforms.tBg.value = tex;
          this.requestRender();
          resolve();
        },
        undefined,
        reject
      );
    });
  }

  syncFromDOM(root = document) {
    const elements = Array.from(root.querySelectorAll('[data-glass]'));
    // Clear existing meshes
    for (const entry of this.panelEntries) {
      this.layerScenes[entry.layer].remove(entry.mesh);
      entry.mat.dispose();
    }
    this.panelEntries = [];

    for (const el of elements) {
      const style = window.getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden') continue;
      const rect = el.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) continue;

      const presetKey = el.dataset.glass;
      const preset = MATERIAL_PRESETS[presetKey] || MATERIAL_PRESETS['search-pill'];
      const cssRadius = parseFloat(style.borderTopLeftRadius);
      const radiusAttr = el.dataset.radius !== undefined ? parseFloat(el.dataset.radius) : null;
      const radius = Number.isFinite(cssRadius) && cssRadius > 0
        ? Math.min(cssRadius, Math.min(rect.width, rect.height) * 0.5)
        : (radiusAttr !== null ? radiusAttr : Math.min(rect.width, rect.height) * 0.5);
      const layer = el.dataset.layer ? parseInt(el.dataset.layer, 10) : preset.layer;

      const pad = preset.padPx;
      const qw = rect.width + pad * 2;
      const qh = rect.height + pad * 2;
      const qx = rect.left - pad;
      const qy = rect.top - pad;

      const mat = new THREE.ShaderMaterial({
        vertexShader: glassPanelVertexShader,
        fragmentShader: glassPanelFragmentShader,
        transparent: true,
        depthTest: false,
        depthWrite: false,
        uniforms: {
          tSharp: { value: null },
          tBlurLow: { value: this.rtBlurLow.texture },
          tBlurHigh: { value: this.rtBlurHigh.texture },
          uViewportSize: { value: new THREE.Vector2(this.width, this.height) },
          uPanelSize: { value: new THREE.Vector2(qw, qh) },
          uPanelRect: { value: new THREE.Vector4(qx, qy, qw, qh) },
          uRadius: { value: radius },
          uPadPx: { value: pad },
          uBevelWidth: { value: parseFloat(el.dataset.bevel || preset.bevelWidth) },
          uRefractPx: { value: parseFloat(el.dataset.refract || preset.refractPx) },
          uDispersion: { value: preset.dispersion },
          uFrost: { value: preset.frost },
          uMilkTop: { value: preset.milkTop },
          uMilkBot: { value: preset.milkBot },
          uMilkColor: { value: new THREE.Vector3(...preset.milkColor) },
          uCenterTint: { value: new THREE.Vector3(...preset.centerTint) },
          uCenterTintAmt: { value: preset.centerTintAmt },
          uOuterRimStr: { value: preset.outerRimStr },
          uInnerRimStr: { value: preset.innerRimStr },
          uInnerRimPos: { value: preset.innerRimPos },
          uRimAsym: { value: preset.rimAsym },
          uShoulderGlow: { value: preset.shoulderGlow },
          uShadowStr: { value: preset.shadowStr },
          uIsBlueGel: { value: preset.isBlueGel },
          uSunFlare: { value: el.dataset.sunflare ? parseFloat(el.dataset.sunflare) : preset.sunFlare },
          uSunFlareX: { value: preset.sunFlareX },
          uTopCrown: { value: preset.topCrown || 0.0 },
          uGelCyan: { value: preset.gelCyan || 0.0 },
          uIsDroplet: { value: preset.isDroplet || 0.0 },
          uCheckerMode: { value: this.checkerMode ? 1.0 : 0.0 },
        },
      });

      const mesh = new THREE.Mesh(this.panelGeo, mat);
      mesh.scale.set(qw, qh, 1);
      // Orthographic camera: x in [0, width], y in [0, height] (bottom=0, top=height)
      mesh.position.set(qx + qw * 0.5, this.height - (qy + qh * 0.5), 0);
      this.layerScenes[layer].add(mesh);

      this.panelEntries.push({ el, mesh, mat, layer, preset });
    }
    this.requestRender();
  }

  resize(width, height) {
    const w = Math.max(1, width);
    const h = Math.max(1, height);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (w === this.width && h === this.height && dpr === this.dpr) {
      this.syncFromDOM();
      return;
    }
    this.width = w;
    this.height = h;
    this.dpr = dpr;
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setSize(this.width, this.height, false);
    this.camera.right = this.width;
    this.camera.top = this.height;
    this.camera.updateProjectionMatrix();

    this.bgMat.uniforms.uViewportSize.value.set(this.width, this.height);
    this._disposeRenderTargets();
    this._createRenderTargets();
    this.syncFromDOM();
  }

  _runBlur(inputTex, targetOut, radius) {
    const bw = this.rtBlurTmp.width;
    const bh = this.rtBlurTmp.height;
    this.blurMat.uniforms.tInput.value = inputTex;
    this.blurMat.uniforms.uTexelSize.value.set(1 / bw, 1 / bh);
    this.blurMat.uniforms.uDirection.value.set(1, 0);
    this.blurMat.uniforms.uRadius.value = radius;
    this.renderer.setRenderTarget(this.rtBlurTmp);
    this.renderer.render(this.blurScene, this.quadCamera);

    this.blurMat.uniforms.tInput.value = this.rtBlurTmp.texture;
    this.blurMat.uniforms.uDirection.value.set(0, 1);
    this.renderer.setRenderTarget(targetOut);
    this.renderer.render(this.blurScene, this.quadCamera);
  }

  _blit(tex, target) {
    this.blitMat.uniforms.tMap.value = tex;
    this.renderer.setRenderTarget(target);
    this.renderer.render(this.blitScene, this.quadCamera);
  }

  _renderLayer(layerNum, sourceSharpTex, outTarget) {
    // Generate low & high blurs from current sharp source
    this._runBlur(sourceSharpTex, this.rtBlurLow, 1.4);
    this._runBlur(this.rtBlurLow.texture, this.rtBlurHigh, 3.6);
    this._runBlur(this.rtBlurHigh.texture, this.rtBlurHigh, 3.0);

    // Start target with sharp source copy
    this._blit(sourceSharpTex, outTarget);

    for (const entry of this.panelEntries) {
      if (entry.layer === layerNum) {
        entry.mat.uniforms.tSharp.value = sourceSharpTex;
        entry.mat.uniforms.tBlurLow.value = this.rtBlurLow.texture;
        entry.mat.uniforms.tBlurHigh.value = this.rtBlurHigh.texture;
      }
    }

    this.renderer.autoClear = false;
    this.renderer.setRenderTarget(outTarget);
    this.renderer.render(this.layerScenes[layerNum], this.camera);
    this.renderer.autoClear = true;
  }

  requestRender() {
    if (this._rafId) return;
    this._rafId = requestAnimationFrame(() => {
      this._rafId = 0;
      this.render();
    });
  }

  render() {
    if (!this.bgTexture) return;

    // Pass 1: Background -> rtBg
    this.renderer.setRenderTarget(this.rtBg);
    this.renderer.render(this.bgScene, this.quadCamera);

    // Pass 2: Layer 1 outer glass -> rtL1
    this._renderLayer(1, this.rtBg.texture, this.rtL1);

    // Pass 3: Layer 2 nested glass (search pill, composer, feed, right panel) -> rtL2
    this._renderLayer(2, this.rtL1.texture, this.rtL2);

    // Pass 4: Layer 3 inner cards & gel pills -> screen
    this._renderLayer(3, this.rtL2.texture, null);
  }

  dispose() {
    if (this._rafId) cancelAnimationFrame(this._rafId);
    this._disposeRenderTargets();
    if (this.bgTexture) this.bgTexture.dispose();
    this.panelGeo.dispose();
    this.renderer.dispose();
  }
}
