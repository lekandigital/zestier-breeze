import * as THREE from './vendor/three/three.module.js';

/**
 * Multi-pass Three.js WebGL2 Aero liquid-glass optical renderer.
 *
 * Pipeline:
 * 1. Base Pass: wallpaper / checkerboard + optional atmospheric sky/sun/bokeh grade -> rtBase
 * 2. Blur Pyramid: separable 2-pass Gaussian blur chain (4 progressive radii) -> rtBlur[0..3]
 * 3. Layered Glass Passes (ping-pong rtSceneA <-> rtSceneB):
 *    - Batch 0: Outer shell
 *    - Batch 1: Primary panels (nav, profile, search, gear, composer, feed, sidebar, footer)
 *    - Batch 2: Nested controls & cards (feature card, thumbnail, audience, post, gel pills, avatar rings, dividers)
 * 4. Optics Pass: refractive spherical water droplets & diffraction starburst flares
 * 5. Screen Blit: outputs final optical framebuffer to the WebGL canvas
 */

const BASE_W = 1535;
const BASE_H = 1024;

// Material catalog keyed by [data-glass] attribute value.
// kind: shader material ID; batch: compositing order (0..2);
// bevel: bevel width in stage px; bend: UV refraction offset in stage px;
// blur: frost diffusion level (0..4 mapped onto blur pyramid); milk: icy tint amount;
// disp: chromatic dispersion strength; shadow: outer shadow intensity.
const MATERIALS = {
  shell:        { kind: 1,  batch: 0, bevel: 10.5, bend: 15.0, blur: 0.45, milk: 0.04, disp: 0.08, shadow: 0.14, opacity: 1.0 },
  nav:          { kind: 2,  batch: 1, bevel: 9.0,  bend: 18.0, blur: 0.40, milk: 0.02, disp: 0.10, shadow: 0.22, opacity: 1.0 },
  profile:      { kind: 3,  batch: 1, bevel: 8.0,  bend: 14.0, blur: 1.45, milk: 0.24, disp: 0.08, shadow: 0.14, opacity: 1.0 },
  search:       { kind: 0,  batch: 1, bevel: 5.5,  bend: 13.0, blur: 0.02, milk: 0.00, disp: 0.12, shadow: 0.03, opacity: 1.0 },
  gear:         { kind: 14, batch: 1, bevel: 6.0,  bend: 11.0, blur: 0.15, milk: 0.06, disp: 0.10, shadow: 0.10, opacity: 1.0 },
  composer:     { kind: 4,  batch: 1, bevel: 7.5,  bend: 10.0, blur: 2.35, milk: 0.94, disp: 0.02, shadow: 0.10, opacity: 1.0 },
  feed:         { kind: 5,  batch: 1, bevel: 7.5,  bend: 10.0, blur: 2.25, milk: 0.87, disp: 0.02, shadow: 0.10, opacity: 1.0 },
  sidebar:      { kind: 6,  batch: 1, bevel: 7.5,  bend: 10.5, blur: 2.45, milk: 0.83, disp: 0.02, shadow: 0.10, opacity: 1.0 },
  footer:       { kind: 9,  batch: 1, bevel: 7.5,  bend: 13.0, blur: 1.80, milk: 0.26, disp: 0.06, shadow: 0.12, opacity: 1.0 },
  featureCard:  { kind: 7,  batch: 2, bevel: 7.2,  bend: 10.0, blur: 0.65, milk: 0.56, disp: 0.05, shadow: 0.06, opacity: 1.0 },
  featureThumb: { kind: 8,  batch: 3, bevel: 5.0,  bend: 7.0,  blur: 0.45, milk: 0.56, disp: 0.03, shadow: 0.03, opacity: 1.0 },
  audienceBtn:  { kind: 13, batch: 2, bevel: 5.5,  bend: 7.0,  blur: 0.55, milk: 0.84, disp: 0.02, shadow: 0.14, opacity: 1.0 },
  postBtn:      { kind: 12, batch: 2, bevel: 6.0,  bend: 8.5,  blur: 0.50, milk: 0.24, disp: 0.03, shadow: 0.10, opacity: 1.0 },
  showMore:     { kind: 15, batch: 2, bevel: 5.2,  bend: 9.0,  blur: 0.85, milk: 0.45, disp: 0.05, shadow: 0.12, opacity: 1.0 },
  gelHome:      { kind: 10, batch: 2, bevel: 7.0,  bend: 10.0, blur: 0.10, milk: 0.00, disp: 0.04, shadow: 0.14, opacity: 1.0 },
  gelCompose:   { kind: 11, batch: 2, bevel: 7.2,  bend: 10.0, blur: 0.10, milk: 0.00, disp: 0.04, shadow: 0.16, opacity: 1.0 },
  avatarRing:   { kind: 16, batch: 2, bevel: 2.5,  bend: 0.5,  blur: 0.10, milk: 0.06, disp: 0.00, shadow: 0.02, opacity: 1.0 },
  profileAvatar:{ kind: 17, batch: 2, bevel: 4.5,  bend: 6.0,  blur: 1.05, milk: 0.36, disp: 0.02, shadow: 0.04, opacity: 1.0 },
};

// Water droplets mapped in 1535x1024 stage coords: [cx, cy, r, mode]
// mode 0 = clear refractive droplet, mode 1 = solid blue glossy sphere, mode 2 = faint sidebar bubble
const DROPLETS = [
  [309.0, 257.5, 13.5, 1],
  [278.5, 640.5, 15.5, 0],
  [329.5, 679.5,  7.0, 0],
  [141.5, 857.0, 14.5, 0],
  [235.0, 867.0, 11.5, 0],
  [ 23.0,  34.0,  8.5, 0],
  [1511.5, 217.0, 9.5, 0],
  [1506.5, 369.5, 18.0, 0],
  [1503.0, 451.0, 5.5, 0],
  [1510.5, 869.5, 17.5, 0],
  [1431.0, 131.0, 8.0, 2],
  [1454.0, 154.5, 10.0, 2],
  [ 86.0, 799.0, 5.5, 0],
  [ 24.0, 996.0, 6.0, 0],
];

// Diffraction starburst flares in 1535x1024 stage coords: [x, y, radius, intensity, angleDeg]
const FLARES = [
  [ 49.0,  38.0, 18.0, 0.42, 12.0],
  [355.0,  38.3, 20.0, 0.48, 20.0],
  [448.5,  25.0, 22.0, 0.62, 18.0],
  [932.0,  25.0, 56.0, 0.96, 14.0],
  [1083.0, 25.0, 20.0, 0.48, 16.0],
  [1470.3, 32.3, 38.0, 0.86, 24.0],
  [211.0, 738.0, 18.0, 0.55, 15.0],
  [298.0, 987.0, 24.0, 0.65, 15.0],
  [959.0, 977.0, 22.0, 0.42, 12.0],
  [345.0, 886.0, 20.0, 0.50, 18.0],
  [1432.0, 189.0, 18.0, 0.52, 22.0],
];

const FULLSCREEN_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

const ATMOSPHERE_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uTexture;
  uniform vec2 uStageSize;
  uniform vec2 uCoverSize;
  uniform float uWallpaperMode;
  varying vec2 vUv;

  vec3 sampleBg(vec2 stagePt) {
    vec2 uv = (stagePt - uStageSize * 0.5) / uCoverSize + 0.5;
    return texture2D(uTexture, vec2(uv.x, 1.0 - uv.y)).rgb;
  }

  float sq(float v) { return v * v; }

  float gauss(vec2 p, vec2 c, vec2 s) {
    vec2 d = (p - c) / s;
    return exp(-dot(d, d));
  }

  void main() {
    vec2 p = vec2(vUv.x, 1.0 - vUv.y) * uStageSize;
    vec3 col = sampleBg(p);

    if (uWallpaperMode > 0.5) {
      // Match subtle upper-corner royal-blue sky depth & sun-bloom atmosphere of reference.png
      float topLeftCorner = gauss(p, vec2(15.0, 15.0), vec2(260.0, 140.0));
      float topRightCorner = gauss(p, vec2(1520.0, 15.0), vec2(240.0, 160.0));
      col = mix(col, vec3(0.015, 0.29, 0.62), 0.28 * topLeftCorner + 0.22 * topRightCorner);

      // Warm-cyan sunlit sky glow centered at top shell crown (x~885, y~48), fading before search pill
      float sunGlow = gauss(p, vec2(885.0, 48.0), vec2(115.0, 54.0)) * smoothstep(10.0, 28.0, p.y);
      col += vec3(0.32, 0.36, 0.32) * sunGlow;

      // Diagonal sunbeam fanning down-left from (932, 25) across top of composer
      vec2 beamD = p - vec2(932.0, 25.0);
      float beamAlong = -beamD.x * 0.65 + beamD.y * 0.76;
      float beamPerp = beamD.x * 0.76 + beamD.y * 0.65;
      float sunBeam = exp(-sq(beamPerp / 34.0)) * exp(-max(beamAlong, 0.0) / 145.0) * smoothstep(-10.0, 10.0, beamAlong) * step(24.0, p.y) * (1.0 - smoothstep(1030.0, 1100.0, p.x));
      col += vec3(0.16, 0.18, 0.18) * sunBeam;

      // Broad soft cyan sky band along left-to-mid top frame (x=420..880, y=24..95)
      float midTopSky = gauss(p, vec2(650.0, 56.0), vec2(240.0, 54.0)) * smoothstep(16.0, 30.0, p.y);
      col = mix(col, vec3(0.24, 0.62, 0.88), 0.22 * midTopSky);

      // Gentle rich blue sky behind mid-to-right half of search pill (x=1120..1420)
      float rightSearchSky = gauss(p, vec2(1245.0, 62.0), vec2(175.0, 52.0));
      col = mix(col, vec3(0.01, 0.34, 0.76), 0.24 * rightSearchSky);

      // Upper-right subtle circular lens-flare bokeh arc
      float arcDist = length(p - vec2(1470.0, 12.0));
      float arc = exp(-pow((arcDist - 120.0) / 22.0, 2.0));
      col = mix(col, vec3(0.05, 0.42, 0.78), 0.16 * arc * step(1400.0, p.x));

      // Subtle cool-sky reflection over bottom-left profile grass
      float profGrassGlow = gauss(p, vec2(195.0, 935.0), vec2(190.0, 65.0));
      col += vec3(0.04, 0.06, 0.04) * profGrassGlow;
    }

    gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
  }
`;

const BLUR_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uSource;
  uniform vec2 uTexelOffset;
  varying vec2 vUv;

  void main() {
    // 9-tap separable Gaussian kernel (sigma ~ 2.15 in current mip)
    vec3 sum = texture2D(uSource, vUv).rgb * 0.204164;
    sum += (texture2D(uSource, vUv + uTexelOffset * 1.407333).rgb
          + texture2D(uSource, vUv - uTexelOffset * 1.407333).rgb) * 0.304005;
    sum += (texture2D(uSource, vUv + uTexelOffset * 3.294215).rgb
          + texture2D(uSource, vUv - uTexelOffset * 3.294215).rgb) * 0.093913;
    gl_FragColor = vec4(sum, 1.0);
  }
`;

const BLIT_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uSource;
  varying vec2 vUv;
  void main() {
    gl_FragColor = texture2D(uSource, vUv);
  }
`;

const GLASS_VERT = /* glsl */ `
  varying vec2 vLocalUv;
  varying vec2 vStagePos;
  uniform vec2 uStageSize;
  uniform vec4 uRect; // x, y, w, h in top-left stage pixels
  void main() {
    // PlaneGeometry is [-0.5..0.5]
    vec2 local01 = vec2(uv.x, 1.0 - uv.y);
    vLocalUv = local01;
    vStagePos = uRect.xy + local01 * uRect.zw;
    vec2 ndc = (vStagePos / uStageSize) * 2.0 - 1.0;
    gl_Position = vec4(ndc.x, -ndc.y, 0.0, 1.0);
  }
`;

const GLASS_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uScene;
  uniform sampler2D uBlur0;
  uniform sampler2D uBlur1;
  uniform sampler2D uBlur2;
  uniform sampler2D uBlur3;

  uniform vec2 uStageSize;
  uniform vec4 uRect;       // x, y, w, h (inner panel rect)
  uniform float uPad;       // outer shadow margin in px
  uniform float uRadius;
  uniform float uKind;
  uniform float uBevel;
  uniform float uBend;
  uniform float uBlurLevel; // 0..4
  uniform float uMilk;
  uniform float uDisp;
  uniform float uShadow;
  uniform float uOpacity;
  uniform float uChecker;

  varying vec2 vLocalUv;
  varying vec2 vStagePos;

  float sq(float v) { return v * v; }

  float lobe(vec2 p, vec2 c, vec2 s) {
    vec2 d = (p - c) / s;
    return exp(-dot(d, d));
  }

  vec3 sampleScene(vec2 stagePt) {
    vec2 uv = clamp(stagePt / uStageSize, vec2(0.0005), vec2(0.9995));
    return texture2D(uScene, vec2(uv.x, 1.0 - uv.y)).rgb;
  }

  vec3 sampleFrosted(vec2 stagePt, float level) {
    vec2 uv = clamp(stagePt / uStageSize, vec2(0.0005), vec2(0.9995));
    vec2 tuv = vec2(uv.x, 1.0 - uv.y);
    vec3 c0 = texture2D(uScene, tuv).rgb;
    if (level <= 0.01) return c0;
    vec3 c1 = texture2D(uBlur0, tuv).rgb;
    if (level < 1.0) return mix(c0, c1, level);
    vec3 c2 = texture2D(uBlur1, tuv).rgb;
    if (level < 2.0) return mix(c1, c2, level - 1.0);
    vec3 c3 = texture2D(uBlur2, tuv).rgb;
    if (level < 3.0) return mix(c2, c3, level - 2.0);
    vec3 c4 = texture2D(uBlur3, tuv).rgb;
    return mix(c3, c4, clamp(level - 3.0, 0.0, 1.0));
  }

  void main() {
    // Convert padded quad local coords into exact panel coordinates
    vec2 panelSize = max(uRect.zw - 2.0 * uPad, vec2(1.0));
    vec2 panelOrigin = uRect.xy + vec2(uPad);
    vec2 rel = vStagePos - panelOrigin;
    vec2 p = rel / panelSize;
    vec2 centered = rel - panelSize * 0.5;
    float r = min(uRadius, min(panelSize.x, panelSize.y) * 0.5);

    vec2 q = abs(centered) - (panelSize * 0.5 - vec2(r));
    vec2 roundPart = max(q, vec2(0.0));
    float sd = length(roundPart) + min(max(q.x, q.y), 0.0) - r;

    // Anti-aliased coverage for the glass body
    float coverage = 1.0 - smoothstep(-0.6, 0.5, sd);
    vec3 underlying = sampleScene(vStagePos);

    // Subtle external drop shadow & bottom edge contrast outside glass boundary
    if (coverage <= 0.001) {
      float outDist = max(sd, 0.0);
      float dropSh = exp(-sq((outDist - 1.2) / 2.8)) * uShadow;
      float tightShadow = exp(-sq((outDist - 0.6) / 0.95)) * (uShadow * 0.65);
      // Directional shadow biased slightly downward
      float dirBias = mix(0.6, 1.25, clamp(p.y, 0.0, 1.0));
      vec3 shCol = underlying * (1.0 - (dropSh + tightShadow) * dirBias);
      gl_FragColor = vec4(shCol, 1.0);
      return;
    }

    vec2 axis = q.x > q.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
    vec2 normal = (length(roundPart) > 0.0005 ? normalize(roundPart) : axis) * sign(centered);
    float depth = max(-sd, 0.0);

    // Analytical 3D rounded-bevel slope profile: peaks steeply near edge, flattens smoothly inside
    float bevelEdge = exp(-depth / max(uBevel, 0.5));
    float slope = bevelEdge * smoothstep(0.05, 1.8, depth);
    float bendPx = uBend * slope;

    // Chromatic dispersion + frosted diffusion sampling
    float localBlur = uBlurLevel;
    if (uKind > 4.5 && uKind < 5.5) {
      // Feed panel stays softly frosted even over lower grass, just letting gentle green bleed through
      localBlur = mix(uBlurLevel, uBlurLevel * 0.78, smoothstep(0.66, 0.98, p.y));
    }

    vec2 baseSamplePt = vStagePos - normal * bendPx;
    vec3 glassBg;
    if (uDisp > 0.005 && localBlur < 1.2) {
      vec3 cR = sampleFrosted(vStagePos - normal * bendPx * (1.0 + uDisp), localBlur);
      vec3 cG = sampleFrosted(baseSamplePt, localBlur);
      vec3 cB = sampleFrosted(vStagePos - normal * bendPx * (1.0 - uDisp), localBlur);
      glassBg = vec3(cR.r, cG.g, cB.b);
    } else {
      glassBg = sampleFrosted(baseSamplePt, localBlur);
    }

    vec3 col = glassBg;
    vec2 lightDir = normalize(vec2(-0.62, -0.78));
    float light = 0.5 + 0.5 * dot(normal, lightDir);

    // Apply milk / ice diffusion base per material family
    vec3 iceTint = mix(vec3(0.955, 0.976, 1.0), vec3(0.84, 0.935, 0.985), p.y);
    float milkAmt = uMilk;

    if (uKind < 0.5) {
      // 0: Search pill (matches e7-glass-pill-search-bar.png: bright left shoulder, clear royal-blue center, tight diagonal right-bottom sheen)
      float tlGlare = lobe(p, vec2(0.04, 0.20), vec2(0.10, 0.42));
      float brGlare = lobe(p, vec2(0.87, 0.88), vec2(0.14, 0.20));
      float rightArc = lobe(p, vec2(0.968, 0.54), vec2(0.036, 0.34));
      float midDark = lobe(p, vec2(0.56, 0.44), vec2(0.28, 0.34));
      float lowerEdge = exp(-pow((1.0 - p.y) / 0.14, 2.0)) * lobe(p, vec2(0.68, 1.0), vec2(0.32, 0.22));

      float skyBlueBoost = 1.0 - uChecker;
      col = mix(col, vec3(0.012, 0.39, 0.80), 0.14 * skyBlueBoost);
      col = mix(col, vec3(0.01, 0.31, 0.73), 0.20 * midDark * skyBlueBoost);
      col = mix(col, vec3(0.80, 0.94, 1.0), 0.36 * tlGlare + 0.24 * brGlare + 0.24 * rightArc + 0.12 * lowerEdge);
      col = mix(col, vec3(0.93, 0.99, 1.0), bevelEdge * (0.08 + 0.22 * tlGlare + 0.26 * rightArc));
    } else if (uKind < 1.5) {
      // 1: Outer Main Shell (broad top sun wash across x=0.30..0.64, bright crown at x=0.50)
      float crown = lobe(p, vec2(0.50, 0.0), vec2(0.11, 0.045));
      float topBand = exp(-p.y * 10.0) * (0.10 + 0.44 * lobe(p, vec2(0.46, 0.0), vec2(0.26, 0.09)));
      float corner = lobe(p, vec2(0.988, 0.015), vec2(0.025, 0.04));
      float skyTop = exp(-p.y * 5.0) * (1.0 - uChecker) * (1.0 - smoothstep(0.56, 0.84, p.x) * 0.65);
      col = mix(col, vec3(0.08, 0.56, 0.90), 0.18 * skyTop);
      col = mix(col, vec3(0.90, 0.98, 1.0), topBand + crown * 0.54 + corner * 0.38 + bevelEdge * 0.10);
    } else if (uKind < 2.5) {
      // 2: Left Navigation Panel (balanced sky behind bird, glossy top-left & top-right edge highlights)
      float topSpec = exp(-p.y * 6.5) * (0.36 + 0.32 * lobe(p, vec2(0.50, 0.02), vec2(0.46, 0.12)));
      float topRightSpec = lobe(p, vec2(0.88, 0.05), vec2(0.24, 0.10));
      float topLeftEdge = lobe(p, vec2(0.08, 0.08), vec2(0.16, 0.14));
      float cobaltWash = lobe(p, vec2(0.48, 0.36), vec2(0.62, 0.34)) * (1.0 - uChecker);
      float bottomAqua = smoothstep(0.68, 1.0, p.y) * (1.0 - uChecker);
      col = mix(col, vec3(0.01, 0.44, 0.86), 0.38 * cobaltWash);
      col = mix(col, vec3(0.40, 0.80, 0.84), 0.14 * bottomAqua);
      col = mix(col, vec3(0.90, 0.98, 1.0), topSpec + 0.24 * topRightSpec + 0.18 * topLeftEdge + bevelEdge * 0.16);
    } else if (uKind < 3.5) {
      // 3: Bottom-left Profile Pill (soft mint-white frosted veil over grass + luminous rim)
      float topShine = exp(-p.y * 7.0) * 0.26;
      float cornerGlow = lobe(p, vec2(0.95, 0.10), vec2(0.14, 0.26)) + lobe(p, vec2(0.05, 0.85), vec2(0.12, 0.24));
      vec3 mintIce = mix(vec3(0.82, 0.94, 0.90), vec3(0.75, 0.90, 0.84), p.y);
      col = mix(col, mintIce, milkAmt);
      col = mix(col, vec3(0.95, 0.99, 0.97), topShine + 0.26 * cornerGlow + bevelEdge * 0.22);
    } else if (uKind < 4.5) {
      // 4: Composer Card (creamy frosted ice-white)
      iceTint = mix(vec3(0.945, 0.972, 1.0), vec3(0.90, 0.952, 0.996), p.y);
      float sheen = lobe(p, vec2(0.20, 0.15), vec2(0.55, 0.42));
      col = mix(col, iceTint, milkAmt);
      col = mix(col, vec3(0.98, 0.995, 1.0), 0.14 * sheen + bevelEdge * 0.12);
    } else if (uKind < 5.5) {
      // 5: Feed Timeline Card (creamy frosted milk -> gentle icy-mint translucency at bottom)
      iceTint = mix(vec3(0.945, 0.974, 1.0), vec3(0.91, 0.96, 0.985), smoothstep(0.55, 1.0, p.y));
      milkAmt = mix(uMilk, uMilk * 0.88, smoothstep(0.68, 0.98, p.y));
      float cloudSun = lobe(p, vec2(0.66, 0.44), vec2(0.45, 0.35));
      col = mix(col, iceTint, milkAmt);
      col = mix(col, vec3(0.97, 0.995, 1.0), 0.14 * cloudSun + bevelEdge * 0.10);
    } else if (uKind < 6.5) {
      // 6: Right Sidebar Panel
      iceTint = mix(vec3(0.92, 0.965, 1.0), vec3(0.88, 0.955, 0.97), smoothstep(0.55, 1.0, p.y));
      milkAmt = mix(uMilk, uMilk * 0.80, smoothstep(0.68, 0.99, p.y));
      float topFrost = lobe(p, vec2(0.32, 0.08), vec2(0.58, 0.25));
      col = mix(col, iceTint, milkAmt);
      col = mix(col, vec3(0.97, 0.995, 1.0), 0.14 * topFrost + bevelEdge * 0.12);
    } else if (uKind < 7.5) {
      // 7: Nested Right Feature Card (icy white-blue top-left -> soft sky right + strong top-right diagonal glare)
      vec3 cardSky = mix(vec3(0.90, 0.955, 0.995), vec3(0.66, 0.86, 0.98), clamp(p.x * 0.72 + p.y * 0.28, 0.0, 1.0));
      float diagGlare = lobe(p, vec2(0.90, 0.12), vec2(0.26, 0.38));
      float botRightGlare = lobe(p, vec2(0.94, 0.92), vec2(0.16, 0.26));
      float topLeftGlow = lobe(p, vec2(0.10, 0.12), vec2(0.38, 0.44));
      col = mix(col, cardSky, 0.60);
      col = mix(col, vec3(0.98, 0.996, 1.0), 0.42 * diagGlare + 0.22 * botRightGlare + 0.22 * topLeftGlow + bevelEdge * 0.22);
    } else if (uKind < 8.5) {
      // 8: Rounded Square Thumbnail inside Feature Card
      col = mix(col, vec3(0.87, 0.935, 0.992), 0.56);
      col = mix(col, vec3(0.98, 0.996, 1.0), bevelEdge * 0.22);
    } else if (uKind < 9.5) {
      // 9: Bottom-Right Footer Card (soft frosted icy-mint over grass)
      float topEdge = exp(-p.y * 6.5) * 0.22;
      col = mix(col, vec3(0.80, 0.92, 0.88), milkAmt);
      col = mix(col, vec3(0.92, 0.985, 0.96), topEdge + bevelEdge * 0.12);
    } else if (uKind < 10.5) {
      // 10: Active Home Gel Pill (bright upper cyan-white diagonal gloss dome -> deep royal cobalt below)
      float waveY = 0.40 + 0.08 * sin((p.x - 0.10) * 3.5);
      float upperDome = 1.0 - smoothstep(waveY - 0.09, waveY + 0.09, p.y);
      vec3 lowerBlue = mix(vec3(0.01, 0.25, 0.84), vec3(0.02, 0.28, 0.88), p.x);
      vec3 upperBlue = mix(vec3(0.42, 0.78, 1.0), vec3(0.04, 0.46, 0.94), smoothstep(0.0, 0.45, p.y));
      col = mix(lowerBlue, upperBlue, upperDome);
      float leftShine = lobe(p, vec2(0.22, 0.16), vec2(0.32, 0.26));
      col = mix(col, vec3(0.82, 0.95, 1.0), 0.40 * leftShine);
      col = mix(col, vec3(0.90, 0.98, 1.0), bevelEdge * 0.24);
    } else if (uKind < 11.5) {
      // 11: Compose Feather Gel Pill (smooth cerulean-to-aqua glow diagonally bright toward upper-right)
      vec3 baseAqua = mix(vec3(0.02, 0.50, 0.90), vec3(0.01, 0.40, 0.83), smoothstep(0.2, 0.95, p.y));
      float rightTopGlow = lobe(p, vec2(0.68, 0.18), vec2(0.45, 0.45));
      float topBand = exp(-p.y * 4.5) * 0.30;
      col = mix(baseAqua, vec3(0.18, 0.76, 0.99), clamp(0.45 * rightTopGlow + topBand, 0.0, 1.0));
      col = mix(col, vec3(0.82, 0.96, 1.0), bevelEdge * 0.22);
    } else if (uKind < 12.5) {
      // 12: Post Button (soft pale sky-blue frosted 3D pillow)
      vec3 topCol = vec3(0.68, 0.83, 0.99);
      vec3 botCol = vec3(0.50, 0.71, 0.96);
      col = mix(topCol, botCol, smoothstep(0.15, 0.88, p.y));
      col = mix(col, vec3(0.94, 0.98, 1.0), exp(-p.y * 5.0) * 0.34 + bevelEdge * 0.18);
    } else if (uKind < 13.5) {
      // 13: Audience ("Everyone") Pill (bright frosted pale icy-white)
      col = mix(col, vec3(0.94, 0.97, 1.0), 0.86);
      col = mix(col, vec3(0.99, 0.998, 1.0), exp(-p.y * 4.5) * 0.34 + bevelEdge * 0.18);
    } else if (uKind < 15.5) {
      // 14 (Gear) & 15 (Show-More circular glass lens)
      col = mix(col, iceTint, milkAmt);
      float tl = lobe(p, vec2(0.28, 0.24), vec2(0.32, 0.32));
      col = mix(col, vec3(0.94, 0.985, 1.0), 0.28 * tl + bevelEdge * 0.18);
    } else if (uKind < 16.5) {
      // 16: Feed Avatar Circle Rings
      col = mix(col, vec3(0.86, 0.93, 0.99), 0.14);
    } else {
      // 17: Profile Avatar Circle (soft frosted grass glass with luminous white ring)
      col = mix(col, vec3(0.84, 0.95, 0.90), milkAmt);
      col = mix(col, vec3(0.97, 0.996, 0.98), bevelEdge * 0.20);
    }

    // --- Signature Aero Double-Rim Optical Profile ---
    // Measured directly from e7-glass-pill-search-bar.png cross-section:
    // Peak 1 (razor-crisp outer rim) ~ 0.68px, Trough ~ 1.65px, Peak 2 (inner caustic rim) ~ 2.65px
    float outerPeak = exp(-sq((depth - 0.68) / 0.44));
    float darkTrough = exp(-sq((depth - 1.65) / 0.36));
    float innerPeak = exp(-sq((depth - 2.65) / 0.68));

    float rimStrength = (uKind > 9.5 && uKind < 12.5) ? 0.68 : 1.0;
    float outerIntensity = (0.48 + 0.38 * light) * rimStrength;
    float innerIntensity = (0.18 + 0.26 * (1.0 - light)) * rimStrength;

    if (uKind < 0.5) {
      // Search pill: razor-bright white outer rim + crisp dark refraction groove + lower-right inner caustic
      outerIntensity = 0.94;
      innerIntensity = 0.16 + 0.36 * clamp(normal.y + 0.35 * normal.x, 0.0, 1.0);
      col *= 1.0 - darkTrough * (0.14 + 0.06 * (1.0 - light));
    } else if (uKind > 2.5 && uKind < 3.5) {
      // Profile pill: bright icy white outer and inner rim over grass
      outerIntensity = 0.85 + 0.14 * light;
      innerIntensity = 0.44 + 0.20 * (1.0 - light);
      col *= 1.0 - darkTrough * 0.10;
    } else if (uKind > 3.5 && uKind < 8.5) {
      // Frosted light cards (composer, feed, sidebar, featureCard, featureThumb)
      outerIntensity = 0.78 + 0.20 * light;
      innerIntensity = 0.26 + 0.16 * (1.0 - light);
      col *= 1.0 - darkTrough * 0.04;
    } else if (uKind > 11.5 && uKind < 13.5) {
      // Audience & Post pills: clean bright edge without dark groove
      outerIntensity = 0.72 + 0.20 * light;
      innerIntensity = 0.14;
    } else if (uKind > 15.5 && uKind < 16.5) {
      // Feed Avatar rings: delicate crisp 1px edge border without dark bubble groove
      outerPeak = exp(-sq((depth - 0.55) / 0.42));
      outerIntensity = 0.42 + 0.22 * light;
      innerIntensity = 0.0;
    } else if (uKind > 16.5) {
      // Profile Avatar ring: crisp bright white circle
      outerPeak = exp(-sq((depth - 0.65) / 0.48));
      outerIntensity = 0.72 + 0.22 * light;
      innerIntensity = 0.08;
    } else {
      col *= 1.0 - darkTrough * (0.10 + 0.08 * (1.0 - light));
    }

    col = mix(col, vec3(0.95, 0.988, 1.0), outerPeak * outerIntensity);
    col = mix(col, vec3(0.80, 0.945, 1.0), innerPeak * innerIntensity);

    vec3 outCol = mix(underlying, col, uOpacity * coverage);
    gl_FragColor = vec4(clamp(outCol, 0.0, 1.0), 1.0);
  }
`;

const DROPLET_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uScene;
  uniform vec2 uStageSize;
  uniform vec2 uCenter;
  uniform float uRadius;
  uniform float uMode; // 0 = clear droplet, 1 = blue glossy dot, 2 = faint bubble
  varying vec2 vLocalUv;

  vec3 sampleScene(vec2 stagePt) {
    vec2 uv = clamp(stagePt / uStageSize, vec2(0.0005), vec2(0.9995));
    return texture2D(uScene, vec2(uv.x, 1.0 - uv.y)).rgb;
  }

  void main() {
    vec2 p = vLocalUv * 2.0 - 1.0; // [-1, 1] inside padded quad (radius occupies ~0.72)
    float rNorm = length(p) / 0.72;
    vec2 stagePt = uCenter + p * (uRadius / 0.72);
    vec3 bg = sampleScene(stagePt);

    if (rNorm > 1.04) {
      // Soft drop shadow beneath droplet
      float shDist = length(p - vec2(0.06, 0.09)) / 0.72;
      float sh = exp(-pow(max(shDist - 0.85, 0.0) / 0.28, 2.0)) * 0.20 * step(shDist, 1.45);
      gl_FragColor = vec4(bg * (1.0 - sh), 1.0);
      return;
    }

    float coverage = 1.0 - smoothstep(0.95, 1.03, rNorm);
    vec2 n2 = length(p) > 0.0001 ? normalize(p) : vec2(0.0);
    float z = sqrt(max(1.0 - rNorm * rNorm, 0.0));
    vec3 N = normalize(vec3(n2 * rNorm, z));

    if (uMode > 0.5 && uMode < 1.5) {
      // Mode 1: Glossy cobalt-blue dot in navigation panel
      vec3 base = mix(vec3(0.06, 0.36, 0.86), vec3(0.22, 0.62, 0.98), clamp(0.5 - p.y * 0.6, 0.0, 1.0));
      float rim = pow(clamp(rNorm, 0.0, 1.0), 4.0);
      float spec = exp(-dot(p - vec2(-0.24, -0.26), p - vec2(-0.24, -0.26)) / 0.045);
      float botGlow = exp(-pow(rNorm - 0.88, 2.0) / 0.015) * clamp(dot(n2, vec2(0.5, 0.8)), 0.0, 1.0);
      vec3 col = base;
      col *= 1.0 - 0.28 * rim * clamp(-dot(n2, vec2(-0.6, -0.7)), 0.0, 1.0);
      col = mix(col, vec3(0.75, 0.92, 1.0), 0.45 * spec + 0.55 * botGlow);
      gl_FragColor = vec4(mix(bg, col, coverage), 1.0);
      return;
    }

    // Spherical refraction (magnifies & bends background)
    vec2 refrPt = uCenter - p * uRadius * (0.62 + 0.55 * pow(rNorm, 2.0));
    vec3 refr = sampleScene(refrPt);

    // Internal dark upper-left rim + bright bottom-right caustic crescent + crisp specular highlight
    float fresnel = pow(1.0 - z, 2.2);
    float topDark = clamp(dot(n2, vec2(-0.55, -0.80)), 0.0, 1.0) * fresnel;
    float botCaustic = clamp(dot(n2, vec2(0.55, 0.80)), 0.0, 1.0) * exp(-pow(rNorm - 0.72, 2.0) / 0.08);
    float specPin = exp(-dot(p - vec2(-0.26, -0.28), p - vec2(-0.26, -0.28)) / 0.016);
    float rimLine = exp(-pow(rNorm - 0.96, 2.0) / 0.005);

    vec3 col = refr;
    col *= 1.0 - 0.42 * topDark;
    col = mix(col, vec3(0.88, 0.97, 1.0), 0.52 * botCaustic + 0.36 * rimLine);
    col = mix(col, vec3(1.0), 0.88 * specPin);

    float alpha = (uMode > 1.5) ? 0.42 * coverage : coverage;
    gl_FragColor = vec4(mix(bg, col, alpha), 1.0);
  }
`;

const FLARE_FRAG = /* glsl */ `
  precision highp float;
  uniform vec2 uCenter;
  uniform float uRadius;
  uniform float uIntensity;
  uniform float uAngle;
  varying vec2 vLocalUv;

  void main() {
    vec2 d = (vLocalUv * 2.0 - 1.0) * uRadius;
    float c = cos(uAngle);
    float s = sin(uAngle);
    vec2 r = vec2(c * d.x - s * d.y, s * d.x + c * d.y);

    float dist = length(d);
    float core = exp(-dist * dist / (uRadius * uRadius * 0.020));
    float halo = exp(-dist * dist / (uRadius * uRadius * 0.22)) * 0.34;
    // Attenuate upward bloom slightly above the rim center so flare cascades downward over glass
    halo *= mix(1.0, exp(-max(-d.y, 0.0) / (uRadius * 0.22)), step(d.y, 0.0));

    // 4-point diffraction spikes (horizontal + vertical + subtle diagonals)
    float spikeH = exp(-abs(r.y) / (uRadius * 0.032)) * exp(-abs(r.x) / (uRadius * 0.55));
    float spikeV = exp(-abs(r.x) / (uRadius * 0.032)) * exp(-abs(r.y) / (uRadius * 0.45));
    vec2 d45 = vec2(r.x + r.y, r.y - r.x) * 0.7071;
    float spikeD1 = exp(-abs(d45.y) / (uRadius * 0.025)) * exp(-abs(d45.x) / (uRadius * 0.28)) * 0.45;
    float spikeD2 = exp(-abs(d45.x) / (uRadius * 0.025)) * exp(-abs(d45.y) / (uRadius * 0.28)) * 0.45;

    float glow = (core + halo + 0.85 * (spikeH + spikeV) + spikeD1 + spikeD2) * uIntensity;
    glow *= 1.0 - smoothstep(uRadius * 0.75, uRadius, dist);
    vec3 flareColor = mix(vec3(0.68, 0.90, 1.0), vec3(1.0), clamp(core + 0.35, 0.0, 1.0));
    gl_FragColor = vec4(flareColor * glow, clamp(glow, 0.0, 1.0));
  }
`;

export function createGlassEngine(sceneEl) {
  const canvas = sceneEl.querySelector('canvas.glass-canvas');
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: false, preserveDrawingBuffer: true });
  if (!gl) throw new Error('WebGL 2 unavailable');

  const renderer = new THREE.WebGLRenderer({ canvas, context: gl, alpha: true, antialias: false });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.autoClear = false;
  renderer.setClearColor(0x000000, 0);

  const unitQuad = new THREE.PlaneGeometry(1, 1);
  const fullQuad = new THREE.PlaneGeometry(2, 2);
  const orthoCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  const textureLoader = new THREE.TextureLoader();
  const bgTextures = new Map();

  function loadTexture(key) {
    if (bgTextures.has(key)) return Promise.resolve(bgTextures.get(key));
    const path = key === 'checkerboard' ? 'assets/checkerboard.png' : 'assets/aero-bg.png';
    return new Promise((resolve, reject) => {
      textureLoader.load(
        path,
        (tex) => {
          tex.colorSpace = THREE.NoColorSpace;
          tex.minFilter = THREE.LinearFilter;
          tex.magFilter = THREE.LinearFilter;
          tex.wrapS = THREE.ClampToEdgeWrapping;
          tex.wrapT = THREE.ClampToEdgeWrapping;
          bgTextures.set(key, tex);
          resolve(tex);
        },
        undefined,
        () => reject(new Error(`Failed to load ${path}`))
      );
    });
  }

  function makeRT(w, h) {
    return new THREE.WebGLRenderTarget(w, h, {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat,
      type: THREE.UnsignedByteType,
      depthBuffer: false,
      stencilBuffer: false,
    });
  }

  // Render targets sized to stage & pyramid mips
  let rtWidth = BASE_W;
  let rtHeight = BASE_H;
  const rtBase = makeRT(rtWidth, rtHeight);
  const rtSceneA = makeRT(rtWidth, rtHeight);
  const rtSceneB = makeRT(rtWidth, rtHeight);

  // 4-level separable Gaussian blur pyramid
  const blurLevels = [
    { w: Math.round(BASE_W / 2), h: Math.round(BASE_H / 2) },
    { w: Math.round(BASE_W / 4), h: Math.round(BASE_H / 4) },
    { w: Math.round(BASE_W / 6), h: Math.round(BASE_H / 6) },
    { w: Math.round(BASE_W / 8), h: Math.round(BASE_H / 8) },
  ].map(({ w, h }) => ({ w, h, temp: makeRT(w, h), out: makeRT(w, h) }));

  const stageSize = new THREE.Vector2(BASE_W, BASE_H);
  const coverSize = new THREE.Vector2(BASE_W, BASE_H);

  // Reusable scenes for full-screen passes
  const atmMat = new THREE.ShaderMaterial({
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: ATMOSPHERE_FRAG,
    uniforms: {
      uTexture: { value: null },
      uStageSize: { value: stageSize },
      uCoverSize: { value: coverSize },
      uWallpaperMode: { value: 1 },
    },
    depthTest: false,
    depthWrite: false,
  });
  const atmScene = new THREE.Scene();
  atmScene.add(new THREE.Mesh(fullQuad, atmMat));

  const blurMat = new THREE.ShaderMaterial({
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: BLUR_FRAG,
    uniforms: {
      uSource: { value: null },
      uTexelOffset: { value: new THREE.Vector2() },
    },
    depthTest: false,
    depthWrite: false,
  });
  const blurScene = new THREE.Scene();
  blurScene.add(new THREE.Mesh(fullQuad, blurMat));

  const blitMat = new THREE.ShaderMaterial({
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: BLIT_FRAG,
    uniforms: { uSource: { value: null } },
    depthTest: false,
    depthWrite: false,
  });
  const blitScene = new THREE.Scene();
  blitScene.add(new THREE.Mesh(fullQuad, blitMat));

  // Shared single-compilation ShaderMaterial for all glass panes
  const glassMat = new THREE.ShaderMaterial({
    vertexShader: GLASS_VERT,
    fragmentShader: GLASS_FRAG,
    uniforms: {
      uScene: { value: null },
      uBlur0: { value: blurLevels[0].out.texture },
      uBlur1: { value: blurLevels[1].out.texture },
      uBlur2: { value: blurLevels[2].out.texture },
      uBlur3: { value: blurLevels[3].out.texture },
      uStageSize: { value: stageSize },
      uRect: { value: new THREE.Vector4() },
      uPad: { value: 5.0 },
      uRadius: { value: 20.0 },
      uKind: { value: 0 },
      uBevel: { value: 6 },
      uBend: { value: 12 },
      uBlurLevel: { value: 0 },
      uMilk: { value: 0 },
      uDisp: { value: 0 },
      uShadow: { value: 0 },
      uOpacity: { value: 1 },
      uChecker: { value: 0 },
    },
    depthTest: false,
    depthWrite: false,
  });
  const glassMesh = new THREE.Mesh(unitQuad, glassMat);
  glassMesh.frustumCulled = false;
  const glassScene = new THREE.Scene();
  glassScene.add(glassMesh);

  const panes = Array.from(sceneEl.querySelectorAll('[data-glass]'), (el) => {
    const spec = MATERIALS[el.dataset.glass];
    if (!spec) throw new Error(`Unknown glass material: ${el.dataset.glass}`);
    return { el, spec, rect: new THREE.Vector4(), pad: 5, radius: 20 };
  });

  // Droplet shader mesh (reused sequentially so overlapping droplets composite cleanly)
  const dropletMat = new THREE.ShaderMaterial({
    vertexShader: GLASS_VERT,
    fragmentShader: DROPLET_FRAG,
    uniforms: {
      uScene: { value: null },
      uStageSize: { value: stageSize },
      uRect: { value: new THREE.Vector4() },
      uCenter: { value: new THREE.Vector2() },
      uRadius: { value: 12 },
      uMode: { value: 0 },
    },
    depthTest: false,
    depthWrite: false,
  });
  const dropletMesh = new THREE.Mesh(unitQuad, dropletMat);
  dropletMesh.frustumCulled = false;
  const dropletScene = new THREE.Scene();
  dropletScene.add(dropletMesh);

  // Shared additive diffraction starburst flare shader
  const flareMat = new THREE.ShaderMaterial({
    vertexShader: GLASS_VERT,
    fragmentShader: FLARE_FRAG,
    uniforms: {
      uStageSize: { value: stageSize },
      uRect: { value: new THREE.Vector4() },
      uCenter: { value: new THREE.Vector2() },
      uRadius: { value: 20 },
      uIntensity: { value: 0.5 },
      uAngle: { value: 0 },
    },
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthTest: false,
    depthWrite: false,
  });
  const flareMesh = new THREE.Mesh(unitQuad, flareMat);
  flareMesh.frustumCulled = false;
  const flareScene = new THREE.Scene();
  flareScene.add(flareMesh);

  function syncLayout(bgTex) {
    const rect = sceneEl.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const scaleX = BASE_W / rect.width;
    const scaleY = BASE_H / rect.height;

    const targetW = Math.max(1, Math.round(rect.width * dpr));
    const targetH = Math.max(1, Math.round(rect.height * dpr));
    if (canvas.width !== targetW || canvas.height !== targetH) {
      renderer.setSize(rect.width, rect.height, false);
      renderer.setPixelRatio(dpr);
    }

    // Cover calculation in 1535x1024 logical stage coordinates
    const imgW = bgTex.image.naturalWidth || BASE_W;
    const imgH = bgTex.image.naturalHeight || BASE_H;
    const coverScale = Math.max(BASE_W / imgW, BASE_H / imgH);
    coverSize.set(imgW * coverScale, imgH * coverScale);

    const pad = 5;
    for (const pane of panes) {
      const box = pane.el.getBoundingClientRect();
      const style = getComputedStyle(pane.el);
      const x = (box.left - rect.left) * scaleX - pad;
      const y = (box.top - rect.top) * scaleY - pad;
      const w = box.width * scaleX + pad * 2;
      const h = box.height * scaleY + pad * 2;
      const radiusCss = parseFloat(style.borderTopLeftRadius) || 0;
      const radius = Math.min(radiusCss * scaleX, (box.width * scaleX) * 0.5, (box.height * scaleY) * 0.5);

      pane.rect.set(x, y, w, h);
      pane.pad = pad;
      pane.radius = radius;
    }
  }

  function renderToTarget(scene, target, clear = false) {
    renderer.setRenderTarget(target);
    if (clear) renderer.clear();
    renderer.render(scene, orthoCam);
  }

  async function paint(bgKey = 'wallpaper') {
    const bgTex = await loadTexture(bgKey);
    syncLayout(bgTex);

    const isChecker = bgKey === 'checkerboard' ? 1 : 0;

    // 1. Background + atmosphere pass -> rtBase
    atmMat.uniforms.uTexture.value = bgTex;
    atmMat.uniforms.uWallpaperMode.value = 1 - isChecker;
    renderToTarget(atmScene, rtBase, true);

    // 2. Build 4-level separable Gaussian blur pyramid
    let prevTex = rtBase.texture;
    for (const lvl of blurLevels) {
      blurMat.uniforms.uSource.value = prevTex;
      blurMat.uniforms.uTexelOffset.value.set(1 / lvl.w, 0);
      renderToTarget(blurScene, lvl.temp, true);

      blurMat.uniforms.uSource.value = lvl.temp.texture;
      blurMat.uniforms.uTexelOffset.value.set(0, 1 / lvl.h);
      renderToTarget(blurScene, lvl.out, true);
      prevTex = lvl.out.texture;
    }

    // 3. Seed ping-pong accumulation target rtSceneA with rtBase
    blitMat.uniforms.uSource.value = rtBase.texture;
    renderToTarget(blitScene, rtSceneA, true);

    let readRT = rtSceneA;
    let writeRT = rtSceneB;

    // 4. Layered back-to-front glass passes using single shared Glass shader
    for (let b = 0; b < 4; b++) {
      blitMat.uniforms.uSource.value = readRT.texture;
      renderToTarget(blitScene, writeRT, true);

      glassMat.uniforms.uScene.value = readRT.texture;
      glassMat.uniforms.uChecker.value = isChecker;
      for (const pane of panes) {
        if (pane.spec.batch !== b) continue;
        const s = pane.spec;
        glassMat.uniforms.uRect.value.copy(pane.rect);
        glassMat.uniforms.uPad.value = pane.pad;
        glassMat.uniforms.uRadius.value = pane.radius;
        glassMat.uniforms.uKind.value = s.kind;
        glassMat.uniforms.uBevel.value = s.bevel;
        glassMat.uniforms.uBend.value = s.bend;
        glassMat.uniforms.uBlurLevel.value = s.blur;
        glassMat.uniforms.uMilk.value = s.milk;
        glassMat.uniforms.uDisp.value = s.disp;
        glassMat.uniforms.uShadow.value = s.shadow;
        glassMat.uniforms.uOpacity.value = s.opacity;
        renderToTarget(glassScene, writeRT, false);
      }

      const tmp = readRT;
      readRT = writeRT;
      writeRT = tmp;
    }

    // 5. Refractive water droplets
    for (const [cx, cy, r, mode] of DROPLETS) {
      blitMat.uniforms.uSource.value = readRT.texture;
      renderToTarget(blitScene, writeRT, true);

      const span = (r / 0.72) * 2;
      dropletMat.uniforms.uScene.value = readRT.texture;
      dropletMat.uniforms.uRect.value.set(cx - span * 0.5, cy - span * 0.5, span, span);
      dropletMat.uniforms.uCenter.value.set(cx, cy);
      dropletMat.uniforms.uRadius.value = r;
      dropletMat.uniforms.uMode.value = mode;
      renderToTarget(dropletScene, writeRT, false);

      const tmp = readRT;
      readRT = writeRT;
      writeRT = tmp;
    }

    // 6. Diffraction starburst flares (wallpaper mode)
    if (!isChecker) {
      for (const [cx, cy, rad, intensity, angleDeg] of FLARES) {
        flareMat.uniforms.uRect.value.set(cx - rad, cy - rad, rad * 2, rad * 2);
        flareMat.uniforms.uCenter.value.set(cx, cy);
        flareMat.uniforms.uRadius.value = rad;
        flareMat.uniforms.uIntensity.value = intensity;
        flareMat.uniforms.uAngle.value = (angleDeg * Math.PI) / 180;
        renderToTarget(flareScene, readRT, false);
      }
    }

    // 7. Blit final optical buffer to visible canvas
    blitMat.uniforms.uSource.value = readRT.texture;
    renderer.setRenderTarget(null);
    renderer.clear();
    renderer.render(blitScene, orthoCam);
  }

  return { paint };
}
