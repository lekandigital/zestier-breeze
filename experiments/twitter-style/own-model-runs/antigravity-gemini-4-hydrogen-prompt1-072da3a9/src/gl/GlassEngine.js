import * as THREE from "three";
import fullscreenVert from "./shaders/fullscreen.vert?raw";
import panelVert from "./shaders/panel.vert?raw";
import backgroundFrag from "./shaders/background.frag?raw";
import kawaseDownFrag from "./shaders/kawaseDown.frag?raw";
import kawaseUpFrag from "./shaders/kawaseUp.frag?raw";
import glassPanelFrag from "./shaders/glassPanel.frag?raw";
import aeroPillFrag from "./shaders/aeroPill.frag?raw";
import dropletFrag from "./shaders/droplet.frag?raw";
import flareFrag from "./shaders/flare.frag?raw";

import dropNormUrl from "../assets/droplet_normal.png";
import dropMaskUrl from "../assets/droplet_mask.png";
import dropGlintUrl from "../assets/droplet_glint.png";
import flareUrl from "../assets/flare_starburst.png";

const PANEL_PRESETS = {
  "outer-shell": {
    radius: 28, pad: 18, lod: 0.70, refract: 14, bevelW: 16,
    frostColor: [0.85, 0.94, 1.0], frostMix: 0.07,
    rimWeights: [0.82, 0.42, 0.48, 0.14], optics: [0.05, 5.0, 0.08, 0.08],
    shadow: [8, 0.16], order: 5
  },
  "sidebar-card": {
    radius: 26, pad: 18, lod: 0.18, refract: 14, bevelW: 18,
    frostColor: [0.92, 0.97, 1.0], frostMix: 0.06,
    rimWeights: [0.86, 0.52, 0.62, 0.22], optics: [0.06, 5.2, 0.48, 0.18],
    shadow: [9, 0.18], order: 10
  },
  "profile-card": {
    radius: 24, pad: 16, lod: 0.45, refract: 14, bevelW: 16,
    frostColor: [0.92, 0.96, 0.99], frostMix: 0.16,
    rimWeights: [0.76, 0.48, 0.52, 0.16], optics: [0.07, 5.0, 0.18, 0.06],
    shadow: [8, 0.16], order: 10
  },
  "profile-avatar-ring": {
    radius: 32, pad: 6, lod: 1.05, refract: 8, bevelW: 9,
    frostColor: [0.91, 0.95, 0.99], frostMix: 0.14,
    rimWeights: [0.42, 0.32, 0.38, 0.0], optics: [0.04, 4.0, 0.03, 0.0],
    shadow: [3, 0.04], order: 22
  },
  "right-bottom-card": {
    radius: 22, pad: 16, lod: 0.70, refract: 12, bevelW: 16,
    frostColor: [0.92, 0.96, 0.985], frostMix: 0.20,
    rimWeights: [0.68, 0.44, 0.50, 0.14], optics: [0.05, 5.0, 0.14, 0.06],
    shadow: [8, 0.14], order: 10
  },
  "right-tall-card": {
    radius: 24, pad: 16, lod: 1.15, refract: 12, bevelW: 16,
    frostColor: [0.89, 0.96, 1.0], frostMix: 0.24,
    rimWeights: [0.74, 0.46, 0.50, 0.12], optics: [0.06, 5.0, 0.26, 0.08],
    shadow: [8, 0.15], order: 10
  },
  "right-tall-inner": {
    radius: 18, pad: 6, lod: 2.85, refract: 3, bevelW: 6,
    frostColor: [0.95, 0.98, 1.0], frostMix: 0.74,
    rimWeights: [0.08, 0.05, 0.06, 0.0], optics: [0.0, 3.0, 0.08, 0.02],
    shadow: [2, 0.02], order: 12
  },
  "composer-card": {
    radius: 22, pad: 14, lod: 3.35, refract: 6, bevelW: 11,
    frostColor: [0.97, 0.988, 1.0], frostMix: 0.84,
    rimWeights: [0.60, 0.38, 0.46, 0.06], optics: [0.02, 5.0, 0.06, 0.02],
    shadow: [7, 0.09], order: 15
  },
  "composer-inner": {
    radius: 16, pad: 4, lod: 3.50, refract: 1, bevelW: 4,
    frostColor: [0.972, 0.99, 1.0], frostMix: 0.85,
    rimWeights: [0.05, 0.03, 0.04, 0.0], optics: [0.0, 3.0, 0.02, 0.0],
    shadow: [2, 0.01], order: 18
  },
  "feed-card": {
    radius: 22, pad: 14, lod: 3.45, refract: 8, bevelW: 12,
    frostColor: [0.96, 0.985, 1.0], frostMix: 0.78,
    rimWeights: [0.52, 0.34, 0.42, 0.06], optics: [0.02, 5.0, 0.04, 0.01],
    shadow: [7, 0.09], order: 15
  },
  "search-pill": {
    radius: 21, pad: 12, lod: 0.14, refract: 10, bevelW: 9,
    frostColor: [0.92, 0.975, 1.0], frostMix: 0.22,
    rimWeights: [0.90, 0.52, 0.84, 0.26], optics: [0.14, 5.4, 0.07, 0.05],
    shadow: [5, 0.09], order: 20
  },
  "gear-btn": {
    radius: 22, pad: 12, lod: 0.16, refract: 10, bevelW: 9,
    frostColor: [0.91, 0.97, 1.0], frostMix: 0.22,
    rimWeights: [0.86, 0.52, 0.76, 0.24], optics: [0.12, 4.8, 0.06, 0.05],
    shadow: [5, 0.09], order: 20
  },
  "audience-pill": {
    radius: 17, pad: 10, lod: 3.05, refract: 5, bevelW: 7,
    frostColor: [0.97, 0.99, 1.0], frostMix: 0.80,
    rimWeights: [0.34, 0.22, 0.30, 0.04], optics: [0.02, 4.0, 0.03, 0.01],
    shadow: [4, 0.05], order: 22
  },
  "right-inset-card": {
    radius: 18, pad: 10, lod: 2.55, refract: 8, bevelW: 10,
    frostColor: [0.91, 0.975, 1.0], frostMix: 0.68,
    rimWeights: [0.54, 0.34, 0.42, 0.08], optics: [0.04, 5.0, 0.05, 0.16],
    shadow: [5, 0.07], order: 22
  },
  "right-inset-thumb": {
    radius: 16, pad: 6, lod: 2.85, refract: 4, bevelW: 6,
    frostColor: [0.93, 0.98, 1.0], frostMix: 0.72,
    rimWeights: [0.22, 0.15, 0.20, 0.02], optics: [0.01, 3.5, 0.02, 0.02],
    shadow: [3, 0.03], order: 24
  },
  "down-arrow-btn": {
    radius: 22, pad: 8, lod: 2.50, refract: 8, bevelW: 8,
    frostColor: [0.94, 0.975, 1.0], frostMix: 0.64,
    rimWeights: [0.50, 0.34, 0.42, 0.08], optics: [0.05, 4.5, 0.03, 0.02],
    shadow: [4, 0.10], order: 24
  },
  "avatar-ring": {
    radius: 32, pad: 6, lod: 3.10, refract: 3, bevelW: 6,
    frostColor: [0.89, 0.945, 0.99], frostMix: 0.68,
    rimWeights: [0.16, 0.14, 0.16, 0.0], optics: [0.05, 3.0, 0.01, 0.0],
    shadow: [2, 0.02], order: 22
  },
  "popover-glass": {
    radius: 18, pad: 16, lod: 3.10, refract: 12, bevelW: 14,
    frostColor: [0.95, 0.985, 1.0], frostMix: 0.86,
    rimWeights: [0.68, 0.46, 0.54, 0.14], optics: [0.08, 6.0, 0.10, 0.08],
    shadow: [12, 0.28], order: 42
  }
};

const PILL_PRESETS = {
  "nav-active-pill": {
    radius: 24, pad: 16, opacity: 0.85, gloss: 0.34,
    top: [0.22, 0.60, 0.96], mid: [0.04, 0.35, 0.88], bot: [0.04, 0.28, 0.85],
    order: 26
  },
  "compose-pill": {
    radius: 29, pad: 16, opacity: 0.88, gloss: 0.32,
    top: [0.18, 0.64, 0.97], mid: [0.04, 0.46, 0.91], bot: [0.03, 0.38, 0.87],
    order: 26
  },
  "post-pill": {
    radius: 21, pad: 12, opacity: 0.94, gloss: 0.03,
    top: [0.76, 0.86, 0.99], mid: [0.68, 0.80, 0.99], bot: [0.64, 0.77, 0.98],
    order: 26
  }
};

// Stage-coordinate droplets (cx, cy, w, h, cellIndex, refract, opacity)
const DROPLET_SPECS = [
  [309.5, 254.0, 29, 29, 0, 26, 0.95],
  [281.0, 622.0, 42, 44, 1, 32, 0.94],
  [307.0, 606.0, 14, 14, 3, 20, 0.90],
  [288.0, 666.0, 16, 16, 3, 20, 0.88],
  [1503.0, 372.0, 38, 42, 1, 30, 0.94],
  [1491.0, 442.0, 18, 20, 2, 22, 0.90],
  [1511.0, 217.0, 18, 20, 0, 22, 0.86],
  [1520.0, 537.0, 24, 26, 2, 24, 0.88],
  [84.0, 854.0, 22, 22, 0, 22, 0.88],
  [144.0, 862.0, 18, 18, 3, 20, 0.88],
  [274.0, 871.0, 16, 18, 3, 20, 0.88],
  [24.0, 1004.0, 24, 24, 0, 24, 0.88],
  [224.0, 1001.0, 20, 20, 3, 22, 0.88],
  [336.0, 1008.0, 18, 18, 3, 22, 0.86]
];

const FLARE_SPECS = [
  [448.0, 25.5, 76, 76, 0.65],
  [934.0, 29.0, 260, 200, 1.00],
  [1475.0, 29.0, 145, 140, 0.88],
  [353.0, 36.0, 82, 82, 0.62],
  [48.0, 33.0, 74, 74, 0.58]
];

function loadTexture(url) {
  return new Promise((resolve) => {
    const tex = new THREE.TextureLoader().load(url, (loaded) => {
      loaded.minFilter = THREE.LinearFilter;
      loaded.magFilter = THREE.LinearFilter;
      loaded.wrapS = THREE.ClampToEdgeWrapping;
      loaded.wrapT = THREE.ClampToEdgeWrapping;
      loaded.generateMipmaps = false;
      resolve(loaded);
    });
  });
}

export class GlassEngine {
  constructor(canvas, bgManager, getStageInfo) {
    this.canvas = canvas;
    this.bgManager = bgManager;
    this.getStageInfo = getStageInfo;
    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      powerPreference: "high-performance",
      preserveDrawingBuffer: true
    });
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.autoClear = false;
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

    this.orthoCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 10);
    this.orthoCam.position.z = 1;

    this.uiScene = new THREE.Scene();
    this.passScene = new THREE.Scene();
    this.quadGeo = new THREE.PlaneGeometry(2, 2);
    this.unitGeo = new THREE.PlaneGeometry(1, 1);

    this.bgQuadMat = new THREE.ShaderMaterial({
      vertexShader: fullscreenVert,
      fragmentShader: backgroundFrag,
      uniforms: {
        uTex: { value: null },
        uTexelSize: { value: new THREE.Vector2(1 / 1535, 1 / 1024) },
        uCoverScale: { value: new THREE.Vector2(1, 1) },
        uCoverOffset: { value: new THREE.Vector2(0, 0) }
      },
      depthTest: false,
      depthWrite: false
    });
    this.passMesh = new THREE.Mesh(this.quadGeo, this.bgQuadMat);
    this.passScene.add(this.passMesh);

    this.downMat = new THREE.ShaderMaterial({
      vertexShader: fullscreenVert,
      fragmentShader: kawaseDownFrag,
      uniforms: {
        uTex: { value: null },
        uHalfPixel: { value: new THREE.Vector2(0.001, 0.001) },
        uOffset: { value: 1.0 }
      },
      depthTest: false,
      depthWrite: false
    });

    this.upMat = new THREE.ShaderMaterial({
      vertexShader: fullscreenVert,
      fragmentShader: kawaseUpFrag,
      uniforms: {
        uTex: { value: null },
        uHalfPixel: { value: new THREE.Vector2(0.001, 0.001) },
        uOffset: { value: 1.0 }
      },
      depthTest: false,
      depthWrite: false
    });

    this.bgScreenMesh = new THREE.Mesh(this.quadGeo, this.bgQuadMat);
    this.bgScreenMesh.renderOrder = 0;
    this.bgScreenMesh.frustumCulled = false;
    this.uiScene.add(this.bgScreenMesh);

    this.pyramid = [];
    this.downRTs = [];
    this.panels = new Map();
    this.pills = new Map();
    this.droplets = [];
    this.flares = [];
    this.dynamicPopovers = new Map();
    this.needsBlurUpdate = true;
    this.activeNavY = null;
    this.targetNavY = null;
    this.vw = window.innerWidth;
    this.vh = window.innerHeight;
  }

  async init() {
    const [normTex, maskTex, glintTex, flareTex] = await Promise.all([
      loadTexture(dropNormUrl),
      loadTexture(dropMaskUrl),
      loadTexture(dropGlintUrl),
      loadTexture(flareUrl)
    ]);
    this.dropTextures = { normTex, maskTex, glintTex };
    this.flareTex = flareTex;

    this.createDroplets();
    this.createFlares();
    this.resize(window.innerWidth, window.innerHeight);
  }

  createRenderTarget(w, h) {
    return new THREE.WebGLRenderTarget(Math.max(2, w), Math.max(2, h), {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat,
      type: THREE.UnsignedByteType,
      depthBuffer: false,
      stencilBuffer: false
    });
  }

  rebuildRenderTargets() {
    for (const rt of this.pyramid) rt.dispose();
    for (const rt of this.downRTs) rt.dispose();
    this.pyramid = [];
    this.downRTs = [];

    const baseW = Math.max(64, Math.min(Math.round(this.vw * this.dpr), 1920));
    const baseH = Math.max(64, Math.round(baseW * (this.vh / Math.max(1, this.vw))));

    // Level 0 = full cover-mapped background, levels 1..4 = smooth dual-Kawase pyramid
    this.pyramid.push(this.createRenderTarget(baseW, baseH));
    for (let i = 1; i <= 5; i++) {
      const div = 1 << i;
      const w = Math.max(8, Math.round(baseW / div));
      const h = Math.max(8, Math.round(baseH / div));
      this.downRTs.push(this.createRenderTarget(w, h));
      if (i <= 4) {
        this.pyramid.push(this.createRenderTarget(w, h));
      }
    }
    this.needsBlurUpdate = true;
  }

  resize(vw, vh) {
    this.vw = Math.max(1, vw);
    this.vh = Math.max(1, vh);
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setSize(this.vw, this.vh, false);
    this.rebuildRenderTargets();
    this.syncFromDOM(true);
  }

  makeGlassMaterial(preset) {
    return new THREE.ShaderMaterial({
      vertexShader: panelVert,
      fragmentShader: glassPanelFrag,
      uniforms: {
        uTexA: { value: null },
        uTexB: { value: null },
        uViewport: { value: new THREE.Vector2(this.vw, this.vh) },
        uRect: { value: new THREE.Vector4(0, 0, 100, 100) },
        uPad: { value: preset.pad },
        uScale: { value: 1.0 },
        uRadius: { value: preset.radius },
        uLodFrac: { value: 0.0 },
        uRefract: { value: preset.refract },
        uBevelW: { value: preset.bevelW },
        uFrostColor: { value: new THREE.Vector3(...preset.frostColor) },
        uFrostMix: { value: preset.frostMix },
        uRimWeights: { value: new THREE.Vector4(...preset.rimWeights) },
        uOptics: { value: new THREE.Vector4(...preset.optics) },
        uShadow: { value: new THREE.Vector4(preset.shadow[0], preset.shadow[1], 0, 0) },
        uFocus: { value: 0 }
      },
      transparent: true,
      depthTest: false,
      depthWrite: false
    });
  }

  makePillMaterial(preset) {
    return new THREE.ShaderMaterial({
      vertexShader: panelVert,
      fragmentShader: aeroPillFrag,
      uniforms: {
        uTexA: { value: null },
        uViewport: { value: new THREE.Vector2(this.vw, this.vh) },
        uRect: { value: new THREE.Vector4(0, 0, 100, 40) },
        uPad: { value: preset.pad },
        uScale: { value: 1.0 },
        uRadius: { value: preset.radius },
        uTopColor: { value: new THREE.Vector3(...preset.top) },
        uMidColor: { value: new THREE.Vector3(...preset.mid) },
        uBotColor: { value: new THREE.Vector3(...preset.bot) },
        uGlossStrength: { value: preset.gloss },
        uOpacity: { value: preset.opacity },
        uState: { value: new THREE.Vector3(0, 0, 0) }
      },
      transparent: true,
      depthTest: false,
      depthWrite: false
    });
  }

  registerGlassMesh(key, presetKey) {
    if (this.panels.has(key)) return this.panels.get(key);
    const preset = PANEL_PRESETS[presetKey];
    const mat = this.makeGlassMaterial(preset);
    const mesh = new THREE.Mesh(this.unitGeo, mat);
    mesh.renderOrder = preset.order;
    mesh.frustumCulled = false;
    this.uiScene.add(mesh);
    const entry = { mesh, mat, preset, hover: 0, press: 0, focus: 0, targetHover: 0, targetPress: 0, targetFocus: 0 };
    this.panels.set(key, entry);
    return entry;
  }

  registerPillMesh(key, presetKey) {
    if (this.pills.has(key)) return this.pills.get(key);
    const preset = PILL_PRESETS[presetKey];
    const mat = this.makePillMaterial(preset);
    const mesh = new THREE.Mesh(this.unitGeo, mat);
    mesh.renderOrder = preset.order;
    mesh.frustumCulled = false;
    this.uiScene.add(mesh);
    const entry = { mesh, mat, preset, hover: 0, press: 0, focus: 0, targetHover: 0, targetPress: 0, targetFocus: 0 };
    this.pills.set(key, entry);
    return entry;
  }

  createDroplets() {
    const cellRects = [
      [0.0, 0.5, 0.5, 0.5],
      [0.5, 0.5, 0.5, 0.5],
      [0.0, 0.0, 0.5, 0.5],
      [0.5, 0.0, 0.5, 0.5]
    ];
    for (const [cx, cy, w, h, cellIdx, refract, opacity] of DROPLET_SPECS) {
      const mat = new THREE.ShaderMaterial({
        vertexShader: panelVert,
        fragmentShader: dropletFrag,
        uniforms: {
          uTexBg: { value: null },
          uDropNorm: { value: this.dropTextures.normTex },
          uDropMask: { value: this.dropTextures.maskTex },
          uDropGlint: { value: this.dropTextures.glintTex },
          uViewport: { value: new THREE.Vector2(this.vw, this.vh) },
          uRect: { value: new THREE.Vector4(0, 0, w, h) },
          uPad: { value: 0 },
          uCellRect: { value: new THREE.Vector4(...cellRects[cellIdx]) },
          uRefract: { value: refract },
          uOpacity: { value: opacity }
        },
        transparent: true,
        depthTest: false,
        depthWrite: false
      });
      const mesh = new THREE.Mesh(this.unitGeo, mat);
      mesh.renderOrder = 30;
      mesh.frustumCulled = false;
      this.uiScene.add(mesh);
      this.droplets.push({ mesh, mat, cx, cy, w, h, refract });
    }
  }

  createFlares() {
    for (const [cx, cy, w, h, intensity] of FLARE_SPECS) {
      const mat = new THREE.ShaderMaterial({
        vertexShader: panelVert,
        fragmentShader: flareFrag,
        uniforms: {
          uFlareTex: { value: this.flareTex },
          uViewport: { value: new THREE.Vector2(this.vw, this.vh) },
          uRect: { value: new THREE.Vector4(0, 0, w, h) },
          uPad: { value: 0 },
          uIntensity: { value: intensity },
          uTint: { value: new THREE.Vector3(0.95, 0.985, 1.0) }
        },
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthTest: false,
        depthWrite: false
      });
      const mesh = new THREE.Mesh(this.unitGeo, mat);
      mesh.renderOrder = 35;
      mesh.frustumCulled = false;
      this.uiScene.add(mesh);
      this.flares.push({ mesh, mat, cx, cy, w, h });
    }
  }

  setInteractionState(key, { hover, press, focus }) {
    const target = this.panels.get(key) || this.pills.get(key);
    if (!target) return;
    if (hover !== undefined) target.targetHover = hover ? 1 : 0;
    if (press !== undefined) target.targetPress = press ? 1 : 0;
    if (focus !== undefined) target.targetFocus = focus ? 1 : 0;
  }

  syncFromDOM(immediate = false) {
    const { scale, stageRect } = this.getStageInfo();

    const glassEls = document.querySelectorAll("[data-glass-id]");
    const seenIds = new Set();
    const feedEl = document.getElementById("feed-card");
    const feedRect = feedEl ? feedEl.getBoundingClientRect() : null;

    glassEls.forEach((el) => {
      const id = el.getAttribute("data-glass-id");
      const preset = el.getAttribute("data-glass-preset");
      const isPill = preset in PILL_PRESETS;
      const cs = getComputedStyle(el);
      const isVisible = cs.display !== "none" && cs.visibility !== "hidden" && !el.classList.contains("is-hidden");

      if (!isVisible) {
        const existing = this.panels.get(id) || this.pills.get(id);
        if (existing) existing.mesh.visible = false;
        return;
      }

      const r = el.getBoundingClientRect();
      if (r.width < 1 || r.height < 1) {
        const existing = this.panels.get(id) || this.pills.get(id);
        if (existing) existing.mesh.visible = false;
        return;
      }

      // Clip/hide scrolled feed avatars outside #feed-card bounds
      if (preset === "avatar-ring" && feedRect && (r.top < feedRect.top - 2 || r.bottom > feedRect.bottom + 2)) {
        const existing = this.panels.get(id);
        if (existing) existing.mesh.visible = false;
        return;
      }

      seenIds.add(id);
      const entry = isPill ? this.registerPillMesh(id, preset) : this.registerGlassMesh(id, preset);
      entry.mesh.visible = true;

      let rectY = r.top;
      if (id === "nav-active-pill") {
        this.targetNavY = r.top;
        if (this.activeNavY === null || immediate) {
          this.activeNavY = r.top;
        }
        rectY = this.activeNavY;
      }

      entry.mat.uniforms.uViewport.value.set(this.vw, this.vh);
      entry.mat.uniforms.uRect.value.set(r.left, rectY, r.width, r.height);
      entry.mat.uniforms.uScale.value = scale;
      entry.mat.uniforms.uPad.value = entry.preset.pad * scale;
    });

    // Hide any dynamic panel/avatar meshes no longer present in DOM
    for (const [id, entry] of this.panels.entries()) {
      if (!seenIds.has(id)) {
        entry.mesh.visible = false;
      }
    }

    // Position droplets & flares relative to the centered stage
    for (const d of this.droplets) {
      d.mat.uniforms.uViewport.value.set(this.vw, this.vh);
      const dw = d.w * scale;
      const dh = d.h * scale;
      const x = stageRect.left + d.cx * scale - dw * 0.5;
      const y = stageRect.top + d.cy * scale - dh * 0.5;
      d.mat.uniforms.uRect.value.set(x, y, dw, dh);
      d.mat.uniforms.uRefract.value = d.refract * scale;
    }

    for (const f of this.flares) {
      f.mat.uniforms.uViewport.value.set(this.vw, this.vh);
      const fw = f.w * scale;
      const fh = f.h * scale;
      const x = stageRect.left + f.cx * scale - fw * 0.5;
      const y = stageRect.top + f.cy * scale - fh * 0.5;
      f.mat.uniforms.uRect.value.set(x, y, fw, fh);
    }
  }

  updateCoverUniforms() {
    const tex = this.bgManager.texture;
    if (!tex) return;
    const va = this.vw / Math.max(1, this.vh);
    const ta = this.bgManager.sourceWidth / Math.max(1, this.bgManager.sourceHeight);
    let sx = 1.0;
    let sy = 1.0;
    if (va > ta) {
      sy = ta / va;
    } else {
      sx = va / ta;
    }
    this.bgQuadMat.uniforms.uTex.value = tex;
    this.bgQuadMat.uniforms.uCoverScale.value.set(sx, sy);
    this.bgQuadMat.uniforms.uCoverOffset.value.set(0, 0);
  }

  rebuildBlurPyramid() {
    if (!this.bgManager.texture || this.pyramid.length < 5) return;
    this.updateCoverUniforms();

    // 1. Render cover-aspect background into pyramid[0]
    this.passMesh.material = this.bgQuadMat;
    this.renderer.setRenderTarget(this.pyramid[0]);
    this.renderer.render(this.passScene, this.orthoCam);

    // 2. Dual-Kawase Downsample chain: pyramid[0] -> downRTs[0..4]
    this.passMesh.material = this.downMat;
    let prev = this.pyramid[0];
    for (let i = 0; i < this.downRTs.length; i++) {
      const dst = this.downRTs[i];
      this.downMat.uniforms.uTex.value = prev.texture;
      this.downMat.uniforms.uHalfPixel.value.set(0.5 / prev.width, 0.5 / prev.height);
      this.downMat.uniforms.uOffset.value = 1.15;
      this.renderer.setRenderTarget(dst);
      this.renderer.render(this.passScene, this.orthoCam);
      prev = dst;
    }

    // 3. Dual-Kawase Upsample chain into smooth pyramid[4..1]
    this.passMesh.material = this.upMat;
    let upSrc = this.downRTs[4];
    for (let level = 4; level >= 1; level--) {
      const dst = this.pyramid[level];
      this.upMat.uniforms.uTex.value = upSrc.texture;
      this.upMat.uniforms.uHalfPixel.value.set(0.5 / upSrc.width, 0.5 / upSrc.height);
      this.upMat.uniforms.uOffset.value = 1.25;
      this.renderer.setRenderTarget(dst);
      this.renderer.render(this.passScene, this.orthoCam);
      upSrc = dst;
    }

    this.renderer.setRenderTarget(null);
    this.needsBlurUpdate = false;
  }

  bindPyramidTextures() {
    if (this.pyramid.length < 5) return;
    for (const entry of this.panels.values()) {
      const lod = Math.max(0, Math.min(3.999, entry.preset.lod));
      const lo = Math.floor(lod);
      const hi = Math.min(4, lo + 1);
      entry.mat.uniforms.uTexA.value = this.pyramid[lo].texture;
      entry.mat.uniforms.uTexB.value = this.pyramid[hi].texture;
      entry.mat.uniforms.uLodFrac.value = lod - lo;
    }
    for (const entry of this.pills.values()) {
      entry.mat.uniforms.uTexA.value = this.pyramid[1].texture;
    }
    for (const d of this.droplets) {
      d.mat.uniforms.uTexBg.value = this.pyramid[0].texture;
    }
  }

  stepAnimations(dt) {
    const k = 1 - Math.exp(-dt * 18);
    if (this.activeNavY !== null && this.targetNavY !== null) {
      this.activeNavY += (this.targetNavY - this.activeNavY) * (1 - Math.exp(-dt * 16));
      if (Math.abs(this.targetNavY - this.activeNavY) < 0.05) {
        this.activeNavY = this.targetNavY;
      }
    }

    for (const entry of this.panels.values()) {
      entry.hover += (entry.targetHover - entry.hover) * k;
      entry.press += (entry.targetPress - entry.press) * k;
      entry.focus += (entry.targetFocus - entry.focus) * k;
      entry.mat.uniforms.uShadow.value.z = entry.hover;
      entry.mat.uniforms.uShadow.value.w = entry.press;
      entry.mat.uniforms.uFocus.value = entry.focus;
    }

    for (const entry of this.pills.values()) {
      entry.hover += (entry.targetHover - entry.hover) * k;
      entry.press += (entry.targetPress - entry.press) * k;
      entry.focus += (entry.targetFocus - entry.focus) * k;
      entry.mat.uniforms.uState.value.set(entry.hover, entry.press, entry.focus);
    }
  }

  render(dt = 0.016) {
    if (!this.bgManager.texture) return;
    if (this.bgManager.tick() || this.needsBlurUpdate) {
      this.rebuildBlurPyramid();
    }
    this.stepAnimations(dt);
    this.syncFromDOM(false);
    this.bindPyramidTextures();
    this.updateCoverUniforms();

    this.renderer.setRenderTarget(null);
    this.renderer.clear();
    this.renderer.render(this.uiScene, this.orthoCam);
  }
}
