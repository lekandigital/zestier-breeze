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
  shell:        { kind: 1,  batch: 0, bevel: 10.5, bend: 15.0, blur: 0.45, milk: 0.04, disp: 0.08, shadow: 0.05, opacity: 1.0 },
  nav:          { kind: 2,  batch: 1, bevel: 9.0,  bend: 18.0, blur: 0.40, milk: 0.02, disp: 0.10, shadow: 0.05, opacity: 1.0 },
  profile:      { kind: 3,  batch: 1, bevel: 7.6,  bend: 14.0, blur: 1.40, milk: 0.21, disp: 0.08, shadow: 0.11, opacity: 1.0 },
  search:       { kind: 0,  batch: 1, bevel: 5.5,  bend: 13.0, blur: 0.02, milk: 0.00, disp: 0.12, shadow: 0.01, opacity: 1.0 },
  gear:         { kind: 14, batch: 1, bevel: 6.0,  bend: 11.0, blur: 0.15, milk: 0.06, disp: 0.10, shadow: 0.10, opacity: 1.0 },
  composer:     { kind: 4,  batch: 1, bevel: 7.5,  bend: 10.0, blur: 2.35, milk: 0.94, disp: 0.02, shadow: 0.10, opacity: 1.0 },
  feed:         { kind: 5,  batch: 1, bevel: 7.5,  bend: 10.0, blur: 2.25, milk: 0.87, disp: 0.02, shadow: 0.10, opacity: 1.0 },
  sidebar:      { kind: 6,  batch: 1, bevel: 8.2,  bend: 10.5, blur: 2.35, milk: 0.74, disp: 0.02, shadow: 0.10, opacity: 1.0 },
  footer:       { kind: 9,  batch: 1, bevel: 7.2,  bend: 13.0, blur: 1.75, milk: 0.25, disp: 0.06, shadow: 0.12, opacity: 1.0 },
  featureCard:  { kind: 7,  batch: 2, bevel: 7.2,  bend: 10.0, blur: 0.65, milk: 0.56, disp: 0.05, shadow: 0.06, opacity: 1.0 },
  featureThumb: { kind: 8,  batch: 3, bevel: 5.0,  bend: 7.0,  blur: 0.45, milk: 0.56, disp: 0.03, shadow: 0.03, opacity: 1.0 },
  audienceBtn:  { kind: 13, batch: 2, bevel: 5.5,  bend: 7.0,  blur: 0.55, milk: 0.84, disp: 0.02, shadow: 0.14, opacity: 1.0 },
  postBtn:      { kind: 12, batch: 2, bevel: 6.0,  bend: 8.5,  blur: 0.50, milk: 0.24, disp: 0.03, shadow: 0.10, opacity: 1.0 },
  showMore:     { kind: 15, batch: 2, bevel: 5.0,  bend: 9.0,  blur: 0.85, milk: 0.72, disp: 0.05, shadow: 0.12, opacity: 1.0 },
  gelHome:      { kind: 10, batch: 2, bevel: 7.0,  bend: 10.0, blur: 0.10, milk: 0.00, disp: 0.04, shadow: 0.14, opacity: 1.0 },
  gelCompose:   { kind: 11, batch: 2, bevel: 7.2,  bend: 10.0, blur: 0.10, milk: 0.00, disp: 0.04, shadow: 0.16, opacity: 1.0 },
  avatarRing:   { kind: 16, batch: 2, bevel: 2.5,  bend: 0.5,  blur: 0.10, milk: 0.06, disp: 0.00, shadow: 0.02, opacity: 1.0 },
  profileAvatar:{ kind: 17, batch: 2, bevel: 4.5,  bend: 6.0,  blur: 1.75, milk: 0.52, disp: 0.02, shadow: 0.04, opacity: 1.0 },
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
  [ 85.5, 800.0, 4.0, 2],
  [ 24.0, 996.0, 6.0, 0],
];

// Diffraction starburst flares in 1535x1024 stage coords: [x, y, radius, intensity, angleDeg, topAtten]
const FLARES = [
  [ 49.0,  38.0, 18.0, 0.44, 12.0, 0.25],
  [354.0,  37.0, 20.0, 0.50, 20.0, 0.25],
  [448.0,  25.0, 22.0, 0.62, 18.0, 0.65],
  [934.0,  26.5, 52.0, 0.90, 15.0, 0.95],
  [1083.0, 26.0, 20.0, 0.50, 16.0, 0.65],
  [1470.0, 30.0, 52.0, 1.22, 24.0, 0.12],
  [213.0, 735.0, 18.0, 0.55, 15.0, 0.20],
  [299.0, 982.0, 24.0, 0.66, 15.0, 0.20],
  [337.0, 886.0, 20.0, 0.54, 18.0, 0.20],
  [959.0, 977.0, 22.0, 0.42, 12.0, 0.20],
  [1410.0, 192.0, 18.0, 0.56, 22.0, 0.20],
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
      // Sunlit crown glow centered at top shell crown (912, 44), illuminating left shoulder of search pill
      float sunGlow = gauss(p, vec2(912.0, 44.0), vec2(150.0, 56.0)) * smoothstep(10.0, 26.0, p.y);
      col += vec3(0.32, 0.36, 0.32) * sunGlow;

      // Diagonal sunbeam fanning down-left from (931, 25) across top of composer
      vec2 beamD = p - vec2(931.0, 25.0);
      float beamAlong = -beamD.x * 0.65 + beamD.y * 0.76;
      float beamPerp = beamD.x * 0.76 + beamD.y * 0.65;
      float sunBeam = exp(-sq(beamPerp / 34.0)) * exp(-max(beamAlong, 0.0) / 145.0) * smoothstep(-10.0, 10.0, beamAlong) * step(24.0, p.y) * (1.0 - smoothstep(1060.0, 1140.0, p.x));
      col += vec3(0.21, 0.24, 0.22) * sunBeam;

      // Crisp azure-cerulean sky wash across upper shell crown & around search pill (x=500..1460, y=24..95)
      float midTopSky = gauss(p, vec2(680.0, 56.0), vec2(250.0, 52.0)) * smoothstep(18.0, 30.0, p.y);
      col = mix(col, vec3(0.15, 0.61, 0.91), 0.22 * midTopSky);

      float rightSearchSky = gauss(p, vec2(1215.0, 62.0), vec2(205.0, 48.0)) * smoothstep(18.0, 34.0, p.y);
      col = mix(col, vec3(0.11, 0.56, 0.90), 0.22 * rightSearchSky);

      // Upper-right subtle circular lens-flare bokeh arc
      float arcDist = length(p - vec2(1470.0, 12.0));
      float arc = exp(-pow((arcDist - 120.0) / 22.0, 2.0));
      col = mix(col, vec3(0.06, 0.44, 0.80), 0.12 * arc * step(1400.0, p.x));

      // Subtle cool-sky reflection over bottom-left profile grass
      float profGrassGlow = gauss(p, vec2(195.0, 935.0), vec2(190.0, 65.0));
      col += vec3(0.03, 0.05, 0.03) * profGrassGlow;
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

const GLOSS_COMPOSITE_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uGloss;
  uniform float uWeight;
  varying vec2 vUv;
  void main() {
    vec4 g = texture2D(uGloss, vUv);
    // Studio specular light reflected by Blender Cycles 3D bevels
    gl_FragColor = vec4(g.rgb * g.a * uWeight, g.a * uWeight);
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
  uniform sampler2D uCyclesRefract;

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

    // Analytical 3D rounded-bevel slope profile + Blender Cycles raytraced 3D refraction map
    float bevelEdge = exp(-depth / max(uBevel, 0.5));
    float slope = bevelEdge * smoothstep(0.05, 1.8, depth);
    float bendPx = uBend * slope;

    vec2 stUV = clamp(vStagePos / uStageSize, vec2(0.0005), vec2(0.9995));
    vec4 cycRefr = texture2D(uCyclesRefract, vec2(stUV.x, 1.0 - stUV.y));
    vec2 cycOffset = (cycRefr.rg - 0.5) * 51.0;
    vec2 totalRefract = mix(-normal * bendPx, cycOffset, 0.72 * smoothstep(0.02, 0.25, cycRefr.b));

    // Chromatic dispersion + frosted diffusion sampling
    float localBlur = uBlurLevel;
    if (uKind > 4.5 && uKind < 5.5) {
      // Feed panel stays softly frosted even over lower grass, just letting gentle green bleed through
      localBlur = mix(uBlurLevel, uBlurLevel * 0.78, smoothstep(0.66, 0.98, p.y));
    }

    vec2 baseSamplePt = vStagePos + totalRefract;
    vec3 glassBg;
    if (uDisp > 0.005 && localBlur < 1.2 && dot(totalRefract, totalRefract) > 0.02) {
      vec3 cR = sampleFrosted(vStagePos + totalRefract * (1.0 + uDisp), localBlur);
      vec3 cG = sampleFrosted(baseSamplePt, localBlur);
      vec3 cB = sampleFrosted(vStagePos + totalRefract * (1.0 - uDisp), localBlur);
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
      // 0: Search pill (compact top-left glare, clear cobalt under magnifier, crisp top-right shoulder specular cushion)
      float tlGlare = lobe(p, vec2(0.048, 0.17), vec2(0.080, 0.19));
      float topLeftSweep = lobe(p, vec2(0.16, 0.025), vec2(0.20, 0.085));
      float topRightSweep = lobe(p, vec2(0.86, 0.036), vec2(0.13, 0.08));
      float trShoulder = lobe(p, vec2(0.885, 0.115), vec2(0.115, 0.095));
      float blGlare = lobe(p, vec2(0.075, 0.86), vec2(0.08, 0.18));
      float trGlare = lobe(p, vec2(0.918, 0.20), vec2(0.068, 0.17));
      float brGlare = lobe(p, vec2(0.895, 0.84), vec2(0.095, 0.20));
      float rightArc = lobe(p, vec2(0.968, 0.51), vec2(0.028, 0.30));
      float midDark = lobe(p, vec2(0.55, 0.46), vec2(0.28, 0.36));
      float magSky = lobe(p, vec2(0.115, 0.50), vec2(0.075, 0.38));
      float topMidLift = exp(-sq((p.x - 0.52) / 0.34)) * exp(-sq((p.y - 0.22) / 0.13));
      float lowerEdge = exp(-pow((1.0 - p.y) / 0.15, 2.0)) * lobe(p, vec2(0.62, 1.0), vec2(0.36, 0.24));

      float skyBlueBoost = 1.0 - uChecker;
      col = mix(col, vec3(0.04, 0.48, 0.86), 0.04 * skyBlueBoost + 0.05 * topMidLift * skyBlueBoost);
      col = mix(col, vec3(0.015, 0.42, 0.84), 0.19 * magSky * skyBlueBoost);
      col = mix(col, vec3(0.03, 0.41, 0.80), 0.07 * midDark * skyBlueBoost);
      col = mix(col, vec3(0.76, 0.93, 1.0), 0.32 * tlGlare + 0.16 * topLeftSweep + 0.10 * topRightSweep + 0.30 * trShoulder + 0.04 * blGlare + 0.15 * trGlare + 0.30 * brGlare + 0.12 * rightArc + 0.15 * lowerEdge + 0.05 * topMidLift);
      col = mix(col, vec3(0.84, 0.96, 1.0), bevelEdge * (0.05 + 0.20 * tlGlare + 0.12 * topLeftSweep + 0.08 * topRightSweep + 0.14 * trShoulder + 0.12 * trGlare + 0.18 * brGlare + 0.12 * rightArc));
    } else if (uKind < 1.5) {
      // 1: Outer Main Shell (sunlit top crown + luminous sky body + gentle sunlit-grass warmth beneath footer)
      float crown = lobe(p, vec2(0.495, 0.0), vec2(0.11, 0.045));
      float topMask = 1.0 - smoothstep(0.64, 0.75, p.x);
      float topBand = exp(-p.y * 10.0) * (0.06 + 0.44 * lobe(p, vec2(0.47, 0.0), vec2(0.26, 0.09))) * topMask;
      float corner = lobe(p, vec2(0.985, 0.016), vec2(0.028, 0.045));
      float skyTop = exp(-p.y * 6.5) * (1.0 - uChecker) * (1.0 - smoothstep(0.64, 0.78, p.x));
      float bodyFrost = smoothstep(0.075, 0.14, p.y) * (1.0 - smoothstep(0.76, 0.86, p.y));
      float botGrassMist = smoothstep(0.83, 0.92, p.y) * (1.0 - smoothstep(0.955, 0.995, p.y));
      col = mix(col, vec3(0.08, 0.54, 0.89), 0.18 * skyTop);
      col = mix(col, vec3(0.76, 0.92, 0.99), 0.32 * bodyFrost);
      col = mix(col, vec3(0.74, 0.93, 0.78), 0.18 * botGrassMist);
      col = mix(col, vec3(0.88, 0.97, 1.0), topBand + crown * 0.54 + corner * 0.56 + bevelEdge * 0.09);
    } else if (uKind < 2.5) {
      // 2: Left Navigation Panel (balanced horizontal top dome, crisp cerulean sky, cyan bottom edge)
      float topDome = exp(-p.y * 9.0) * (0.52 + 0.24 * lobe(p, vec2(0.50, 0.03), vec2(0.38, 0.09)));
      float topCapHaze = exp(-sq((p.y - 0.035) / 0.028)) * 0.18;
      float topRightSpec = lobe(p, vec2(0.85, 0.04), vec2(0.18, 0.065));
      float topLeftEdge = lobe(p, vec2(0.08, 0.06), vec2(0.12, 0.09));
      float upperCobalt = lobe(p, vec2(0.46, 0.34), vec2(0.55, 0.20)) * (1.0 - uChecker);
      float lowerCool = smoothstep(0.66, 0.85, p.y) * (1.0 - smoothstep(0.85, 0.92, p.y)) * (1.0 - uChecker);
      float botRimWash = smoothstep(0.86, 0.98, p.y) * (1.0 - uChecker);
      col = mix(col, vec3(0.02, 0.48, 0.88), 0.14 * upperCobalt);
      col = mix(col, vec3(0.05, 0.39, 0.66), 0.14 * lowerCool);
      col = mix(col, vec3(0.62, 0.90, 0.92), 0.10 * botRimWash);
      col = mix(col, vec3(0.70, 0.93, 1.0), clamp(topDome + topCapHaze + 0.08 * topLeftEdge, 0.0, 0.88));
      col = mix(col, vec3(0.94, 0.99, 1.0), 0.36 * topRightSpec + bevelEdge * 0.16);
    } else if (uKind < 3.5) {
      // 3: Bottom-left Profile Pill (bright top-left & top-right specular shoulders + cool mint-ice-blue glass)
      float tlCorner = lobe(p, vec2(0.14, 0.14), vec2(0.18, 0.34));
      float trCorner = lobe(p, vec2(0.93, 0.14), vec2(0.13, 0.24));
      vec3 mintIce = mix(vec3(0.66, 0.91, 0.94), vec3(0.72, 0.92, 0.92), p.y);
      col = mix(col, mintIce, milkAmt);
      col = mix(col, vec3(0.92, 0.99, 0.98), 0.08 * exp(-p.y * 9.0) + 0.48 * tlCorner + 0.26 * trCorner + bevelEdge * 0.18);
    } else if (uKind < 4.5) {
      // 4: Composer Card (creamy frosted ice-white all the way out to 3px double bevel)
      iceTint = mix(vec3(0.945, 0.972, 1.0), vec3(0.90, 0.952, 0.996), p.y);
      float sheen = lobe(p, vec2(0.20, 0.15), vec2(0.55, 0.42));
      float innerGate = smoothstep(1.2, 3.8, depth);
      col = mix(col, iceTint, milkAmt * mix(0.68, 1.0, innerGate));
      col = mix(col, vec3(0.98, 0.995, 1.0), 0.14 * sheen * innerGate + bevelEdge * 0.12);
    } else if (uKind < 5.5) {
      // 5: Feed Timeline Card (creamy frosted milk -> gentle icy-mint translucency at bottom over grass)
      iceTint = mix(vec3(0.945, 0.974, 1.0), vec3(0.82, 0.94, 0.96), smoothstep(0.58, 0.98, p.y));
      milkAmt = mix(uMilk, uMilk * 0.88, smoothstep(0.68, 0.98, p.y));
      float innerGate = smoothstep(1.2, 3.8, depth);
      float cloudSun = lobe(p, vec2(0.66, 0.44), vec2(0.45, 0.35));
      col = mix(col, iceTint, milkAmt * mix(0.68, 1.0, innerGate));
      col = mix(col, vec3(0.97, 0.995, 1.0), 0.14 * cloudSun * innerGate + bevelEdge * 0.10);
    } else if (uKind < 6.5) {
      // 6: Right Sidebar Panel (8px translucent outer glass bevel -> inner frosted panel)
      iceTint = mix(vec3(0.89, 0.955, 0.996), vec3(0.83, 0.935, 0.975), smoothstep(0.55, 1.0, p.y));
      milkAmt = mix(uMilk, uMilk * 0.78, smoothstep(0.68, 0.99, p.y));
      float innerGate = smoothstep(5.5, 9.2, depth);
      float topFrost = lobe(p, vec2(0.32, 0.09), vec2(0.62, 0.28));
      col = mix(col, iceTint, milkAmt * mix(0.32, 1.0, innerGate));
      col = mix(col, vec3(0.97, 0.995, 1.0), 0.20 * topFrost * innerGate + bevelEdge * 0.10);
    } else if (uKind < 7.5) {
      // 7: Nested Right Feature Card (icy white-blue top-left -> soft sky right + strong top-right diagonal glare)
      vec3 cardSky = mix(vec3(0.92, 0.965, 0.996), vec3(0.68, 0.87, 0.98), clamp(p.x * 0.72 + p.y * 0.28, 0.0, 1.0));
      float diagGlare = lobe(p, vec2(0.90, 0.12), vec2(0.26, 0.38));
      float botRightGlare = lobe(p, vec2(0.94, 0.92), vec2(0.16, 0.26));
      float topLeftGlow = lobe(p, vec2(0.10, 0.12), vec2(0.38, 0.44));
      float topBarSheen = exp(-p.y * 16.0) * 0.26;
      col = mix(col, cardSky, 0.62);
      col = mix(col, vec3(0.98, 0.996, 1.0), topBarSheen + 0.42 * diagGlare + 0.22 * botRightGlare + 0.22 * topLeftGlow + bevelEdge * 0.22);
    } else if (uKind < 8.5) {
      // 8: Rounded Square Thumbnail inside Feature Card
      col = mix(col, vec3(0.87, 0.935, 0.992), 0.56);
      col = mix(col, vec3(0.98, 0.996, 1.0), bevelEdge * 0.22);
    } else if (uKind < 9.5) {
      // 9: Bottom-Right Footer Card (soft frosted icy-mint over grass + luminous lower edge)
      float topEdge = exp(-p.y * 7.5) * 0.13;
      float botGlow = exp(-pow((1.0 - p.y) / 0.14, 2.0)) * 0.20;
      col = mix(col, vec3(0.77, 0.92, 0.87), milkAmt);
      col = mix(col, vec3(0.92, 0.985, 0.96), topEdge + botGlow + bevelEdge * 0.14);
    } else if (uKind < 10.5) {
      // 10: Active Home Gel Pill (bright cerulean wave top [65,158,243] -> pure deep royal blue [1,100,231])
      float waveY = 0.42 + 0.07 * sin((p.x - 0.10) * 3.5);
      float upperDome = 1.0 - smoothstep(waveY - 0.08, waveY + 0.08, p.y);
      vec3 lowerBlue = mix(vec3(0.004, 0.37, 0.90), vec3(0.006, 0.40, 0.92), p.x);
      vec3 upperBlue = mix(vec3(0.25, 0.62, 0.96), vec3(0.02, 0.44, 0.93), smoothstep(0.0, 0.44, p.y));
      col = mix(lowerBlue, upperBlue, upperDome);
      float leftShine = lobe(p, vec2(0.22, 0.16), vec2(0.28, 0.22));
      col = mix(col, vec3(0.76, 0.93, 1.0), 0.24 * leftShine);
      col = mix(col, mix(vec3(0.86, 0.96, 1.0), vec3(0.04, 0.64, 0.98), smoothstep(0.45, 0.80, p.y)), bevelEdge * 0.20);
    } else if (uKind < 11.5) {
      // 11: Compose Feather Gel Pill (bright cyan-aqua top -> pure deep cerulean bottom, pure cyan lower rim)
      vec3 baseAqua = mix(vec3(0.05, 0.58, 0.92), vec3(0.004, 0.45, 0.85), smoothstep(0.18, 0.88, p.y));
      float rightTopGlow = lobe(p, vec2(0.68, 0.18), vec2(0.42, 0.38));
      float topBand = exp(-p.y * 5.2) * 0.32;
      col = mix(baseAqua, vec3(0.16, 0.76, 0.99), clamp(0.40 * rightTopGlow + topBand, 0.0, 1.0));
      col = mix(col, mix(vec3(0.82, 0.96, 1.0), vec3(0.04, 0.66, 0.96), smoothstep(0.45, 0.80, p.y)), bevelEdge * 0.20);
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
    } else if (uKind < 14.5) {
      // 14: Gear circular glass lens
      col = mix(col, iceTint, milkAmt);
      float tl = lobe(p, vec2(0.28, 0.24), vec2(0.32, 0.32));
      col = mix(col, vec3(0.94, 0.985, 1.0), 0.28 * tl + bevelEdge * 0.18);
    } else if (uKind < 15.5) {
      // 15: Show-More circular glass lens (cool icy-cyan frost matching sidebar)
      col = mix(col, vec3(0.76, 0.90, 0.93), milkAmt);
      float tl = lobe(p, vec2(0.28, 0.24), vec2(0.32, 0.32));
      col = mix(col, vec3(0.95, 0.99, 1.0), 0.26 * tl + bevelEdge * 0.20);
    } else if (uKind < 16.5) {
      // 16: Feed Avatar Circle Rings
      col = mix(col, vec3(0.81, 0.90, 0.97), 0.20);
    } else {
      // 17: Profile Avatar Circle (cool frosted icy-aqua-mint disc with luminous white ring)
      col = mix(col, vec3(0.82, 0.95, 1.0), milkAmt);
      col = mix(col, vec3(0.97, 0.996, 1.0), bevelEdge * 0.24);
    }

    // --- Signature Aero Double-Rim Optical Profile ---
    // Calibrated per panel against reference.png and e7-glass-pill-search-bar.png
    float outerPeak = exp(-sq((depth - 0.68) / 0.44));
    float darkTrough = exp(-sq((depth - 1.65) / 0.36));
    float innerPeak = exp(-sq((depth - 2.65) / 0.68));
    vec3 outerCol = vec3(0.95, 0.988, 1.0);
    vec3 innerCol = vec3(0.80, 0.945, 1.0);

    float rimStrength = (uKind > 9.5 && uKind < 12.5) ? 0.68 : 1.0;
    float outerIntensity = (0.48 + 0.38 * light) * rimStrength;
    float innerIntensity = (0.18 + 0.26 * (1.0 - light)) * rimStrength;

    if (uKind < 0.5) {
      // Search pill: bright sky-white outer rim fading softly on mid/right top, compact 2.5px stage-scale right shoulder caustic
      outerPeak = exp(-sq((depth - 0.68) / 0.56));
      darkTrough = exp(-sq((depth - 1.65) / 0.38));
      float topOuterFalloff = mix(1.0, mix(1.0, 0.62, smoothstep(0.36, 0.68, p.x)) * mix(1.0, 0.84, smoothstep(0.78, 0.96, p.x)), step(p.y, 0.44));
      float rightShoulder = smoothstep(0.74, 0.94, p.x);
      outerCol = mix(vec3(0.86, 0.96, 1.0), vec3(0.68, 0.90, 1.0), rightShoulder * step(p.y, 0.46));
      innerCol = mix(vec3(0.56, 0.86, 1.0), vec3(0.86, 0.96, 1.0), rightShoulder);
      innerPeak = mix(exp(-sq((depth - 3.0) / 1.15)), exp(-sq((depth - 2.5) / 0.95)), rightShoulder);
      outerIntensity = 0.90 * topOuterFalloff;
      float lowCaustic = (0.16 + 0.52 * clamp(normal.x * 0.25 + 0.5, 0.0, 1.0)) * smoothstep(0.28, 0.68, p.y);
      float shoulderCaustic = rightShoulder * 0.24 * (1.0 - 0.45 * smoothstep(0.42, 0.62, p.y));
      innerIntensity = clamp(lowCaustic + shoulderCaustic, 0.0, 0.68);
      col *= 1.0 - darkTrough * (0.09 + 0.04 * (1.0 - light));
    } else if (uKind > 0.5 && uKind < 1.5) {
      // Outer shell: crisp double bevel measured at y=25 outer & y=30 inner caustic, green grass-safe bottom
      outerPeak = exp(-sq((depth - 1.2) / 0.65));
      darkTrough = exp(-sq((depth - 4.2) / 0.85));
      innerPeak = exp(-sq((depth - 6.0) / 0.90));
      outerCol = mix(vec3(0.82, 0.93, 1.0), vec3(0.74, 0.90, 0.78), smoothstep(0.85, 0.99, p.y));
      innerCol = vec3(0.36, 0.82, 1.0);
      float botFade = 1.0 - 0.22 * smoothstep(0.90, 0.99, p.y);
      outerIntensity = (0.76 + 0.18 * light) * botFade;
      innerIntensity = (0.34 + 0.14 * light) * botFade;
      col *= 1.0 - darkTrough * 0.22 * botFade;
    } else if (uKind > 1.5 && uKind < 2.5) {
      // Navigation panel: wide double rim matching measured y=27 outer / y=30 trough / y=33 inner (and x=361 / 359 / 355)
      outerPeak = exp(-sq((depth - 1.1) / 0.62));
      darkTrough = exp(-sq((depth - 3.9) / 0.78));
      innerPeak = exp(-sq((depth - 6.4) / 0.90));
      outerCol = vec3(0.88, 0.96, 1.0);
      innerCol = vec3(0.76, 0.94, 1.0);
      outerIntensity = 0.76 + 0.16 * light;
      innerIntensity = 0.44 + 0.16 * (1.0 - light);
      col *= 1.0 - darkTrough * 0.22;
    } else if (uKind > 2.5 && uKind < 3.5) {
      // Profile pill: outer rim at depth~1.1px (y=886/988), wide inner caustic at depth~6.6px (y=891/982)
      outerPeak = exp(-sq((depth - 1.1) / 0.58));
      darkTrough = exp(-sq((depth - 3.8) / 0.75));
      innerPeak = exp(-sq((depth - 6.6) / 0.88));
      outerIntensity = 0.86 + 0.12 * light;
      innerIntensity = 0.44 + 0.16 * (1.0 - light);
      col *= 1.0 - darkTrough * 0.04;
    } else if (uKind > 3.5 && uKind < 5.5) {
      // Composer (4) & Feed (5): crisp frosted double bevel
      float feedBotFade = (uKind > 4.5 && uKind < 5.5) ? (1.0 - 0.26 * smoothstep(0.95, 1.0, p.y)) : 1.0;
      outerIntensity = (0.78 + 0.20 * light) * feedBotFade;
      innerIntensity = (0.28 + 0.16 * (1.0 - light)) * feedBotFade;
      col *= 1.0 - darkTrough * 0.04;
    } else if (uKind > 5.5 && uKind < 6.5) {
      // Sidebar (6): 8px translucent outer glass bevel -> crisp inner frost rim
      outerPeak = exp(-sq((depth - 0.75) / 0.48));
      darkTrough = exp(-sq((depth - 4.4) / 1.0));
      innerPeak = exp(-sq((depth - 8.2) / 1.10));
      outerIntensity = 0.90 + 0.14 * light;
      innerIntensity = 0.70;
      col *= 1.0 - darkTrough * 0.04;
    } else if (uKind > 6.5 && uKind < 8.5) {
      // FeatureCard (7) & FeatureThumb (8)
      outerIntensity = 0.80 + 0.18 * light;
      innerIntensity = 0.30 + 0.14 * (1.0 - light);
      col *= 1.0 - darkTrough * 0.04;
    } else if (uKind > 8.5 && uKind < 9.5) {
      // Footer card: outer rim + inner caustic at depth~4.4px (stronger on lower rim)
      float lowBoost = 1.0 + 0.22 * smoothstep(0.65, 1.0, p.y);
      outerPeak = exp(-sq((depth - 0.8) / 0.55));
      innerPeak = exp(-sq((depth - 4.4) / 0.80));
      outerIntensity = (0.76 + 0.18 * light) * lowBoost;
      innerIntensity = 0.34 * lowBoost;
      col *= 1.0 - darkTrough * 0.08;
    } else if (uKind > 9.5 && uKind < 12.5) {
      // Home & Compose gels: icy white glint on top edge, pure cyan-aqua rim on bottom so no white ring appears
      vec3 botCyan = vec3(0.02, 0.62, 0.96);
      float isBot = smoothstep(0.42, 0.76, p.y);
      outerCol = mix(vec3(0.92, 0.985, 1.0), botCyan, isBot);
      innerCol = mix(vec3(0.75, 0.94, 1.0), botCyan, isBot);
      outerIntensity = (0.50 + 0.32 * light) * rimStrength * mix(1.0, 0.55, isBot);
      innerIntensity = 0.18 * rimStrength * mix(1.0, 0.65, isBot);
      col *= 1.0 - darkTrough * 0.05;
    } else if (uKind > 11.5 && uKind < 13.5) {
      // Audience & Post pills: clean bright edge without dark groove
      outerIntensity = 0.72 + 0.20 * light;
      innerIntensity = 0.14;
    } else if (uKind > 15.5 && uKind < 16.5) {
      // Feed Avatar rings: delicate crisp 1px edge border with shaded bottom-right azure contour
      outerPeak = exp(-sq((depth - 0.55) / 0.42));
      outerCol = mix(vec3(0.95, 0.99, 1.0), vec3(0.64, 0.80, 0.95), 1.0 - light);
      outerIntensity = 0.44 + 0.22 * light;
      innerIntensity = 0.0;
    } else if (uKind > 16.5) {
      // Profile Avatar ring: crisp bright white circle
      outerPeak = exp(-sq((depth - 0.65) / 0.48));
      outerIntensity = 0.72 + 0.22 * light;
      innerIntensity = 0.08;
    } else {
      col *= 1.0 - darkTrough * (0.10 + 0.08 * (1.0 - light));
    }

    col = mix(col, outerCol, outerPeak * outerIntensity);
    col = mix(col, innerCol, innerPeak * innerIntensity);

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
  uniform float uTopAtten;
  varying vec2 vLocalUv;

  void main() {
    vec2 d = (vLocalUv * 2.0 - 1.0) * uRadius;
    float c = cos(uAngle);
    float s = sin(uAngle);
    vec2 r = vec2(c * d.x - s * d.y, s * d.x + c * d.y);

    float dist = length(d);
    float rawAtten = exp(-max(-d.y - 2.0, 0.0) / (uRadius * 0.16));
    float aboveAtten = mix(1.0, mix(1.0, rawAtten, uTopAtten), step(d.y, -2.0));
    float core = exp(-dist * dist / (uRadius * uRadius * 0.016)) * aboveAtten;
    float halo = exp(-dist * dist / (uRadius * uRadius * 0.21)) * 0.34 * aboveAtten;

    // 4-point diffraction spikes (horizontal + vertical + subtle diagonals)
    float spikeH = exp(-abs(r.y) / (uRadius * 0.030)) * exp(-abs(r.x) / (uRadius * 0.54));
    float spikeV = exp(-abs(r.x) / (uRadius * 0.030)) * exp(-abs(r.y) / (uRadius * 0.44)) * aboveAtten;
    vec2 d45 = vec2(r.x + r.y, r.y - r.x) * 0.7071;
    float spikeD1 = exp(-abs(d45.y) / (uRadius * 0.025)) * exp(-abs(d45.x) / (uRadius * 0.28)) * 0.44 * aboveAtten;
    float spikeD2 = exp(-abs(d45.x) / (uRadius * 0.025)) * exp(-abs(d45.y) / (uRadius * 0.28)) * 0.44 * aboveAtten;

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

  function loadAssetTexture(path) {
    if (bgTextures.has(path)) return Promise.resolve(bgTextures.get(path));
    return new Promise((resolve, reject) => {
      textureLoader.load(
        path,
        (tex) => {
          tex.colorSpace = THREE.NoColorSpace;
          tex.minFilter = THREE.LinearFilter;
          tex.magFilter = THREE.LinearFilter;
          tex.wrapS = THREE.ClampToEdgeWrapping;
          tex.wrapT = THREE.ClampToEdgeWrapping;
          bgTextures.set(path, tex);
          resolve(tex);
        },
        undefined,
        () => reject(new Error(`Failed to load ${path}`))
      );
    });
  }

  function loadTexture(key) {
    const path = key === 'checkerboard' ? 'assets/checkerboard.png' : 'assets/aero-bg.png';
    return loadAssetTexture(path);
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

  const glossMat = new THREE.ShaderMaterial({
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: GLOSS_COMPOSITE_FRAG,
    uniforms: {
      uGloss: { value: null },
      uWeight: { value: 0.28 },
    },
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthTest: false,
    depthWrite: false,
  });
  const glossScene = new THREE.Scene();
  glossScene.add(new THREE.Mesh(fullQuad, glossMat));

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
      uCyclesRefract: { value: null },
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
      uTopAtten: { value: 1.0 },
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
    const [bgTex, cyclesRefractTex, cyclesGlossTex] = await Promise.all([
      loadTexture(bgKey),
      loadAssetTexture('assets/aero-refract.png'),
      loadAssetTexture('assets/aero-cycles-gloss.png'),
    ]);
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

    // 4. Layered back-to-front glass passes using Cycles 3D refraction + analytical bevels
    glassMat.uniforms.uCyclesRefract.value = cyclesRefractTex;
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

    // 5. Refractive water droplets (single blit source since droplets are disjoint)
    blitMat.uniforms.uSource.value = readRT.texture;
    renderToTarget(blitScene, writeRT, true);
    dropletMat.uniforms.uScene.value = readRT.texture;
    for (const [cx, cy, r, mode] of DROPLETS) {
      const span = (r / 0.72) * 2;
      dropletMat.uniforms.uRect.value.set(cx - span * 0.5, cy - span * 0.5, span, span);
      dropletMat.uniforms.uCenter.value.set(cx, cy);
      dropletMat.uniforms.uRadius.value = r;
      dropletMat.uniforms.uMode.value = mode;
      renderToTarget(dropletScene, writeRT, false);
    }
    {
      const tmp = readRT;
      readRT = writeRT;
      writeRT = tmp;
    }

    // 6. Blender Cycles studio bevel reflection pass + diffraction starburst flares
    glossMat.uniforms.uGloss.value = cyclesGlossTex;
    glossMat.uniforms.uWeight.value = isChecker ? 0.20 : 0.28;
    renderToTarget(glossScene, readRT, false);

    if (!isChecker) {
      for (const [cx, cy, rad, intensity, angleDeg, topAtten] of FLARES) {
        flareMat.uniforms.uRect.value.set(cx - rad, cy - rad, rad * 2, rad * 2);
        flareMat.uniforms.uCenter.value.set(cx, cy);
        flareMat.uniforms.uRadius.value = rad;
        flareMat.uniforms.uIntensity.value = intensity;
        flareMat.uniforms.uAngle.value = (angleDeg * Math.PI) / 180;
        flareMat.uniforms.uTopAtten.value = topAtten;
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
