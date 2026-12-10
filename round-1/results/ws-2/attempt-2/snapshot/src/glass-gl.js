import * as THREE from '../vendor/three-0.180.0/build/three.module.js';

const FULLSCREEN_VERT = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const QUAD_VERT = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const BG_COPY_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uTex;
uniform vec2 uUvScale;
uniform vec2 uUvOffset;
varying vec2 vUv;

void main() {
  vec2 uv = vUv * uUvScale + uUvOffset;
  gl_FragColor = texture2D(uTex, clamp(uv, 0.0, 1.0));
}
`;

const BLIT_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uTex;
varying vec2 vUv;
void main() {
  gl_FragColor = texture2D(uTex, vUv);
}
`;

// Separable 9-tap Gaussian blur operating in linear light and storing sRGB
const BLUR_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uTex;
uniform vec2 uTexelStep;
varying vec2 vUv;

vec3 srgbToLin(vec3 c) {
  return pow(max(c, vec3(0.0)), vec3(2.2));
}
vec3 linToSrgb(vec3 c) {
  return pow(clamp(c, vec3(0.0), vec3(1.0)), vec3(1.0 / 2.2));
}

void main() {
  vec3 acc = vec3(0.0);
  acc += srgbToLin(texture2D(uTex, clamp(vUv - 4.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.016216;
  acc += srgbToLin(texture2D(uTex, clamp(vUv - 3.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.054054;
  acc += srgbToLin(texture2D(uTex, clamp(vUv - 2.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.121621;
  acc += srgbToLin(texture2D(uTex, clamp(vUv - 1.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.194594;
  acc += srgbToLin(texture2D(uTex, clamp(vUv, 0.001, 0.999)).rgb) * 0.227027;
  acc += srgbToLin(texture2D(uTex, clamp(vUv + 1.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.194594;
  acc += srgbToLin(texture2D(uTex, clamp(vUv + 2.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.121621;
  acc += srgbToLin(texture2D(uTex, clamp(vUv + 3.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.054054;
  acc += srgbToLin(texture2D(uTex, clamp(vUv + 4.0 * uTexelStep, 0.001, 0.999)).rgb) * 0.016216;
  gl_FragColor = vec4(linToSrgb(acc), 1.0);
}
`;

// Unified Aero Glass Shader:
// - Analytical rounded-box SDF with subpixel AA
// - Sculpted bevel height profile with recessed double-rim groove + inner rim crest
// - Physical Snell's law refraction + subtle chromatic dispersion near bevel
// - Clear blue center (Beer-Lambert absorption + subtle internal depth) or frosted milk
// - Directional specular highlights + internal bottom-bevel caustic bounce
const AERO_GLASS_FRAG = /* glsl */ `
precision highp float;

uniform sampler2D uBgSharp;
uniform sampler2D uBgBlurSmall;
uniform sampler2D uBgBlurLarge;
uniform vec2 uResolution;
uniform float uScaleU;

uniform vec2 uCenter;       // Top-left pixel coords
uniform vec2 uHalfSize;     // Half-width, half-height in pixels
uniform float uRadius;      // Corner radius in pixels

uniform float uBevelWidth;
uniform float uRefractPx;
uniform float uDispersion;
uniform float uFrost;       // 0 = crystal clear, 1 = heavy frost
uniform vec3 uAbsorption;   // Multiplicative optical glass filter (linear)
uniform vec3 uTintColor;    // Scatter/gel tint (linear)
uniform float uTintAlpha;   // Interior scatter opacity
uniform float uRimOuter;    // Outer crisp rim strength
uniform float uRimInner;    // Inner secondary rim strength
uniform float uGrooveDark;  // Optical dark groove between double rims
uniform float uSpecular;    // Directional highlight intensity
uniform float uCaustic;     // Internal bottom bevel bounce intensity
uniform float uShadowAlpha; // Drop shadow intensity
uniform float uStyle;       // 0 = glass, 1 = inner-chrome-only, 2 = blue-gel, 3 = featured-grad
uniform vec3 uGelTop;
uniform vec3 uGelMid;
uniform vec3 uGelBot;

varying vec2 vUv;

vec3 srgbToLin(vec3 c) {
  return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec3 linToSrgb(vec3 c) {
  return pow(clamp(c, vec3(0.0), vec3(1.0)), vec3(1.0 / 2.2));
}

float sdRoundBox(vec2 p, vec2 b, float r) {
  vec2 q = abs(p) - b + vec2(r);
  return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - r;
}

vec2 gradRoundBox(vec2 p, vec2 b, float r) {
  float eps = max(0.65, 0.65 * uScaleU);
  float dx = sdRoundBox(p + vec2(eps, 0.0), b, r) - sdRoundBox(p - vec2(eps, 0.0), b, r);
  float dy = sdRoundBox(p + vec2(0.0, eps), b, r) - sdRoundBox(p - vec2(0.0, eps), b, r);
  vec2 g = vec2(dx, dy);
  float len = length(g);
  return len > 1e-5 ? g / len : vec2(0.0, -1.0);
}

vec3 sampleBackdrop(vec2 screenPx, float blurAmt) {
  vec2 uv = vec2(screenPx.x / uResolution.x, 1.0 - screenPx.y / uResolution.y);
  uv = clamp(uv, vec2(0.001), vec2(0.999));
  vec3 cSharp = srgbToLin(texture2D(uBgSharp, uv).rgb);
  vec3 cSmall = srgbToLin(texture2D(uBgBlurSmall, uv).rgb);
  vec3 cLarge = srgbToLin(texture2D(uBgBlurLarge, uv).rgb);
  if (blurAmt < 0.35) {
    return mix(cSharp, cSmall, blurAmt / 0.35);
  }
  return mix(cSmall, cLarge, (blurAmt - 0.35) / 0.65);
}

void main() {
  // Convert gl_FragCoord (bottom-up) to screen top-left coordinates
  vec2 screenPx = vec2(gl_FragCoord.x, uResolution.y - gl_FragCoord.y);
  vec2 p = screenPx - uCenter;
  float r = min(uRadius, min(uHalfSize.x, uHalfSize.y));
  float d = sdRoundBox(p, uHalfSize, r);

  // Soft outer drop shadow (d > 0)
  float shadowSpread = max(10.0 * uScaleU, 4.0);
  float shadowDist = max(d - 1.5 * uScaleU, 0.0);
  float shadow = uShadowAlpha * exp(-pow(shadowDist / shadowSpread, 1.45)) * smoothstep(shadowSpread * 2.2, 0.0, d);
  // Subtle ambient shadow darkening on background behind panel
  vec3 shadowCol = vec3(0.0, 0.05, 0.16);

  if (d > 1.2) {
    if (shadow < 0.002) discard;
    gl_FragColor = vec4(linToSrgb(shadowCol), shadow);
    return;
  }

  float aa = smoothstep(0.9, -0.7, d);
  float t = max(-d, 0.0); // Inward distance from rim in pixels
  float uPx = max(uScaleU, 0.5);
  float bevelW = max(uBevelWidth, 4.0 * uPx);
  float s = clamp(t / bevelW, 0.0, 1.0);

  vec2 g = gradRoundBox(p, uHalfSize, r); // Outward unit normal in Y-down space

  // Sculpted Aero glass surface slope:
  // 1) Smooth wide convex chamfer curve tapering cleanly to flat center
  float mainSlope = pow(1.0 - smoothstep(0.0, 1.0, s), 1.35);
  // 2) Precision thin double-rim profile: crisp outer lip, narrow optical groove, delicate inner crest
  float lipSlope = 0.72 * exp(-pow((t - 0.55 * uPx) / (0.65 * uPx), 2.0));
  float grooveSlope = -0.58 * exp(-pow((t - 1.90 * uPx) / (0.60 * uPx), 2.0));
  float innerCrestSlope = 0.44 * exp(-pow((t - 3.35 * uPx) / (0.85 * uPx), 2.0));

  float totalSlope = mainSlope * 1.18 + lipSlope + grooveSlope + innerCrestSlope;
  // Gentle continuous dome curvature in the center for realistic directional sheen
  vec2 pNorm = p / max(uHalfSize, vec2(1.0));
  vec2 domeXY = pNorm * vec2(0.04, 0.10);

  vec3 N = normalize(vec3(g * (totalSlope * 0.94) + domeXY, 1.0));

  // Snell's Law refraction through glass slab
  vec3 I = vec3(0.0, 0.0, -1.0);
  vec3 R = refract(I, N, 1.0 / 1.48);

  // Smoothly taper refraction across the entire bevel band while keeping center razor-sharp
  float bevelMask = 1.0 - smoothstep(0.0, 1.0, s);
  float shiftGain = uRefractPx * mix(0.03, 1.0, pow(bevelMask, 0.78));
  vec2 refractOffset = R.xy * shiftGain;

  // Keep center crystal clear; lightly soften only extreme sub-pixel edge if frosted
  float localBlur = clamp(uFrost + 0.04 * uFrost * exp(-t / (1.8 * uPx)), 0.0, 1.0);

  vec3 refracted;
  if (uDispersion > 0.001 && bevelMask > 0.02) {
    float disp = uDispersion * bevelMask;
    float rCh = sampleBackdrop(screenPx + refractOffset * (1.0 - disp), localBlur).r;
    float gCh = sampleBackdrop(screenPx + refractOffset, localBlur).g;
    float bCh = sampleBackdrop(screenPx + refractOffset * (1.0 + disp), localBlur).b;
    refracted = vec3(rCh, gCh, bCh);
  } else {
    refracted = sampleBackdrop(screenPx + refractOffset, localBlur);
  }

  // Optical glass transmission & Beer-Lambert blue center absorption
  vec3 glassColor = refracted * uAbsorption;

  if (uStyle > 1.5 && uStyle < 2.5) {
    // Glossy Blue Aero Gel Pill (Home / Post buttons)
    float yRel = clamp(pNorm.y * 0.5 + 0.5, 0.0, 1.0);
    vec3 gelBase = mix(uGelTop, uGelMid, smoothstep(0.04, 0.48, yRel));
    gelBase = mix(gelBase, uGelBot, smoothstep(0.56, 0.96, yRel));
    glassColor = mix(glassColor, gelBase, uTintAlpha);

    // Sleek glossy sky reflection arch along upper bevel without chalky washout
    float gelDome = smoothstep(0.46, 0.08, yRel) * (1.0 - smoothstep(0.0, 0.12, yRel) * 0.4);
    float sideFade = 1.0 - 0.35 * pow(abs(pNorm.x), 2.4);
    glassColor += vec3(0.28, 0.62, 0.96) * gelDome * sideFade * 0.22;
  } else if (uStyle > 2.5) {
    // Featured card: frosted ice-white left blending into bright translucent cyan sky on right
    float xRel = clamp(pNorm.x * 0.5 + 0.5, 0.0, 1.0);
    vec3 featTint = mix(uTintColor, vec3(0.40, 0.78, 1.00), smoothstep(0.18, 0.95, xRel));
    float featAlpha = mix(uTintAlpha, uTintAlpha * 0.64, smoothstep(0.20, 0.95, xRel));
    glassColor = mix(glassColor, featTint, featAlpha);
  } else {
    // Standard Clear / Frosted Aero Glass
    float edgeScatter = 0.06 * exp(-pow((t - 4.2 * uPx) / (3.8 * uPx), 2.0));
    float effTint = clamp(uTintAlpha + edgeScatter * (1.0 - uFrost * 0.6), 0.0, 0.95);
    glassColor = mix(glassColor, uTintColor, effTint);
  }

  // Directional Lighting & Fresnel
  vec3 L1 = normalize(vec3(0.60, -0.70, 0.38));  // Upper-right sun key
  vec3 L2 = normalize(vec3(-0.48, -0.78, 0.40)); // Upper-left sky fill
  vec3 V = vec3(0.0, 0.0, 1.0);
  vec3 H1 = normalize(L1 + V);
  vec3 H2 = normalize(L2 + V);

  float spec1 = pow(max(dot(N, H1), 0.0), 72.0);
  float spec2 = pow(max(dot(N, H2), 0.0), 48.0);
  float fresnel = pow(1.0 - clamp(N.z, 0.0, 1.0), 3.2);

  // Directional surface reflection sheen confined cleanly to upper-right / upper-left shoulders
  float diagSheen = smoothstep(0.0, -0.90, pNorm.y) * (0.22 + 0.78 * smoothstep(-0.10, 0.92, pNorm.x));
  float leftSheen = smoothstep(0.05, -0.90, pNorm.y) * smoothstep(0.35, -0.95, pNorm.x);

  // Thin Double Rim construction:
  // 1) Crisp hairline outer rim (t ~ 0.42px)
  float outerBand = exp(-pow((t - 0.42 * uPx) / (0.50 * uPx), 2.0));
  // 2) Thin optical groove between outer & inner rim (t ~ 1.75px)
  float grooveBand = exp(-pow((t - 1.75 * uPx) / (0.55 * uPx), 2.0));
  // 3) Delicate translucent inner secondary rim (t ~ 3.25px)
  float innerBand = exp(-pow((t - 3.25 * uPx) / (0.82 * uPx), 2.0));

  // Directional rim modulation (stronger on top/bottom & upper-right/left light facing edges)
  float dirTop = clamp(-g.y * 0.5 + 0.5, 0.12, 1.0);
  float dirKey = clamp(dot(g, normalize(vec2(0.62, -0.75))) * 0.5 + 0.5, 0.22, 1.0);
  float dirBottom = clamp(g.y * 0.5 + 0.5, 0.0, 1.0);

  // Apply optical dark groove between double rims for crisp visual separation
  glassColor *= 1.0 - grooveBand * uGrooveDark * mix(0.60, 1.0, 1.0 - uFrost * 0.45);

  // Internal lower-bevel caustic bounce (soft cyan-white glow along lower bevel, stronger toward right)
  float rightBias = mix(0.42, 1.52, smoothstep(-0.35, 0.85, pNorm.x));
  float causticBand = exp(-pow((t - 5.8 * uPx) / (6.4 * uPx), 2.0)) * pow(dirBottom, 1.4) * rightBias;
  glassColor += vec3(0.54, 0.84, 1.0) * causticBand * uCaustic;

  // Directional specular highlights & Fresnel rim reflections
  vec3 specLight = vec3(0.88, 0.96, 1.0) * (spec1 * 0.78 + spec2 * 0.36) * uSpecular;
  specLight += vec3(0.76, 0.92, 1.0) * fresnel * 0.30 * uSpecular;
  specLight += vec3(0.82, 0.94, 1.0) * (diagSheen * 0.15 + leftSheen * 0.08) * uSpecular * (1.0 - uFrost * 0.55);

  // Double-rim additive specular lines
  vec3 outerRimLight = vec3(0.92, 0.97, 1.0) * outerBand * uRimOuter * mix(0.36, 1.12, max(dirTop * 0.86, dirBottom * 0.74));
  vec3 innerRimLight = vec3(0.76, 0.92, 1.0) * innerBand * uRimInner * mix(0.34, 1.10, max(dirKey, dirBottom * 0.58));

  vec3 finalLin = glassColor + specLight + outerRimLight + innerRimLight;

  // Inner-chrome mode: only render the beveled double-rim & subtle inner shadow (transparent inside)
  if (uStyle > 0.5 && uStyle < 1.5) {
    float rimMask = clamp(outerBand * 0.95 + innerBand * 0.78 + grooveBand * 0.55, 0.0, 1.0) * aa;
    vec3 chromeCol = mix(glassColor, finalLin, 0.92);
    if (rimMask < 0.005) discard;
    gl_FragColor = vec4(linToSrgb(chromeCol), rimMask * 0.78);
    return;
  }

  // Blend outer drop shadow smoothly outside edge into crisp glass edge
  vec3 outCol = mix(shadowCol, finalLin, aa);
  float outAlpha = max(shadow, aa);
  gl_FragColor = vec4(linToSrgb(outCol), outAlpha);
}
`;

// Final Aero Overlay Shader: stage-locked refractive water droplets + directional sun starbursts
const OVERLAY_FRAG = /* glsl */ `
precision highp float;

uniform sampler2D uBgSharp;
uniform vec2 uResolution;
uniform vec2 uStageOrigin; // Top-left pixel offset of .aero-stage in viewport
uniform float uScaleU;

varying vec2 vUv;

vec3 srgbToLin(vec3 c) {
  return pow(max(c, vec3(0.0)), vec3(2.2));
}
vec3 linToSrgb(vec3 c) {
  return pow(clamp(c, vec3(0.0), vec3(1.0)), vec3(1.0 / 2.2));
}

vec3 evalDroplet(vec2 stagePx, vec2 screenPx, vec2 center, float radius, vec3 baseLin) {
  vec2 d = (stagePx - center) / radius;
  float r2 = dot(d, d);
  if (r2 > 1.45) return baseLin;

  // Soft cast shadow beneath droplet
  vec2 shD = (stagePx - (center + vec2(1.5, 2.8))) / (radius * 1.12);
  float sh = exp(-dot(shD, shD) * 2.2) * 0.34;
  vec3 col = baseLin * (1.0 - sh * smoothstep(0.75, 1.1, sqrt(r2)));

  if (r2 >= 1.0) return col;

  float z = sqrt(max(1.0 - r2, 0.0));
  vec3 N = normalize(vec3(d.x, d.y, z * 1.15));
  vec3 R = refract(vec3(0.0, 0.0, -1.0), N, 1.0 / 1.333);
  vec2 samplePx = screenPx + R.xy * radius * max(uScaleU, 0.5) * 0.95;
  vec2 uv = clamp(vec2(samplePx.x / uResolution.x, 1.0 - samplePx.y / uResolution.y), 0.001, 0.999);
  vec3 refr = srgbToLin(texture2D(uBgSharp, uv).rgb);

  refr *= vec3(0.86, 0.95, 1.02);
  float lowerCaustic = smoothstep(0.1, 0.95, d.y) * smoothstep(0.45, 0.92, sqrt(r2));
  refr += vec3(0.45, 0.72, 0.95) * lowerCaustic * 0.45;

  vec3 H = normalize(normalize(vec3(0.45, -0.75, 0.48)) + vec3(0.0, 0.0, 1.0));
  float spec = pow(max(dot(N, H), 0.0), 64.0);
  float rim = pow(1.0 - z, 3.2);
  refr += vec3(0.95, 0.98, 1.0) * spec * 1.1 + vec3(0.65, 0.86, 1.0) * rim * 0.5;

  float edgeAA = smoothstep(1.0, 0.88, sqrt(r2));
  return mix(col, refr, edgeAA);
}

vec3 evalStarburst(vec2 stagePx, vec2 center, float size, float intensity) {
  vec2 d = (stagePx - center) / max(size, 1.0);
  float dist = length(d);
  if (dist > 3.8) return vec3(0.0);

  float core = exp(-dist * dist * 52.0);
  float halo = exp(-dist * 2.2) * 0.22;
  float rayH = exp(-abs(d.y) * 28.0) * exp(-abs(d.x) * 0.85) * 0.70;
  float rayV = exp(-abs(d.x) * 24.0) * exp(-abs(d.y) * 1.9) * 0.30;
  vec2 dRot = vec2(d.x * 0.7071 - d.y * 0.7071, d.x * 0.7071 + d.y * 0.7071);
  float rayD = (exp(-abs(dRot.y) * 26.0) * exp(-abs(dRot.x) * 2.0) + exp(-abs(dRot.x) * 26.0) * exp(-abs(dRot.y) * 2.0)) * 0.20;

  return vec3(0.86, 0.96, 1.0) * (core + halo + rayH + rayV + rayD) * intensity;
}

void main() {
  vec2 screenPx = vec2(gl_FragCoord.x, uResolution.y - gl_FragCoord.y);
  float u = max(uScaleU, 0.5);
  vec2 stagePx = (screenPx - uStageOrigin) / u;
  vec3 colLin = srgbToLin(texture2D(uBgSharp, vUv).rgb);

  // Subtle Aero water droplets anchored to .aero-stage coordinates (1535x1024 space)
  colLin = evalDroplet(stagePx, screenPx, vec2(309.0, 254.0), 11.5, colLin);
  colLin = evalDroplet(stagePx, screenPx, vec2(291.0, 628.0), 13.5, colLin);
  colLin = evalDroplet(stagePx, screenPx, vec2(330.0, 645.0), 5.5, colLin);
  colLin = evalDroplet(stagePx, screenPx, vec2(1509.0, 355.0), 13.0, colLin);
  colLin = evalDroplet(stagePx, screenPx, vec2(1514.0, 424.0), 5.5, colLin);
  colLin = evalDroplet(stagePx, screenPx, vec2(1512.0, 875.0), 11.0, colLin);

  // Directional top-rim sun starbursts + soft diagonal header light beam matching reference
  vec2 sunP = (stagePx - vec2(928.0, 25.0)) / 240.0;
  float sunWash = exp(-dot(sunP, sunP) * 1.35) * smoothstep(-0.06, 0.32, sunP.y) * 0.22;
  colLin += vec3(0.84, 0.94, 1.0) * sunWash;

  colLin += evalStarburst(stagePx, vec2(928.0, 25.0), 54.0, 0.78);
  colLin += evalStarburst(stagePx, vec2(612.0, 25.0), 34.0, 0.28);
  colLin += evalStarburst(stagePx, vec2(1468.0, 41.0), 34.0, 0.46);
  colLin += evalStarburst(stagePx, vec2(335.0, 31.0), 26.0, 0.28);

  gl_FragColor = vec4(linToSrgb(colLin), 1.0);
}
`;

function createRT(w, h) {
  return new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), {
    minFilter: THREE.LinearFilter,
    magFilter: THREE.LinearFilter,
    format: THREE.RGBAFormat,
    type: THREE.UnsignedByteType,
    depthBuffer: false,
    stencilBuffer: false,
  });
}

const PRESETS = {
  'clear-rail': {
    bevel: 14, refract: 16, dispersion: 0.045, frost: 0.28,
    absorption: [0.72, 0.92, 1.03], tint: [0.10, 0.58, 0.94], tintAlpha: 0.06,
    rimOuter: 0.84, rimInner: 0.38, grooveDark: 0.38, specular: 0.88, caustic: 0.20,
    shadow: 0.24, style: 0,
  },
  'clear-window': {
    bevel: 14, refract: 16, dispersion: 0.04, frost: 0.05,
    absorption: [0.76, 0.93, 1.03], tint: [0.08, 0.56, 0.94], tintAlpha: 0.05,
    rimOuter: 0.86, rimInner: 0.42, grooveDark: 0.40, specular: 0.90, caustic: 0.18,
    shadow: 0.26, style: 0,
  },
  'inner-chrome': {
    bevel: 8, refract: 6, dispersion: 0.01, frost: 0.02,
    absorption: [0.90, 0.97, 1.02], tint: [0.60, 0.86, 1.0], tintAlpha: 0.02,
    rimOuter: 0.22, rimInner: 0.16, grooveDark: 0.22, specular: 0.34, caustic: 0.08,
    shadow: 0.0, style: 1,
  },
  'search-pill': {
    bevel: 12.5, refract: 19.0, dispersion: 0.06, frost: 0.0,
    absorption: [0.22, 0.64, 1.02], tint: [0.008, 0.30, 0.78], tintAlpha: 0.14,
    rimOuter: 0.78, rimInner: 0.34, grooveDark: 0.44, specular: 0.88, caustic: 0.22,
    shadow: 0.22, style: 0,
  },
  'clear-circle': {
    bevel: 10.0, refract: 14.5, dispersion: 0.05, frost: 0.02,
    absorption: [0.28, 0.68, 1.02], tint: [0.012, 0.32, 0.80], tintAlpha: 0.14,
    rimOuter: 0.78, rimInner: 0.36, grooveDark: 0.42, specular: 0.88, caustic: 0.20,
    shadow: 0.20, style: 0,
  },
  'clear-avatar-subtle': {
    bevel: 7, refract: 8, dispersion: 0.02, frost: 0.34,
    absorption: [0.92, 1.00, 1.00], tint: [0.74, 0.90, 0.96], tintAlpha: 0.10,
    rimOuter: 0.44, rimInner: 0.18, grooveDark: 0.12, specular: 0.40, caustic: 0.10,
    shadow: 0.03, style: 0,
  },
  'clear-card': {
    bevel: 12, refract: 14, dispersion: 0.035, frost: 0.50,
    absorption: [0.92, 1.02, 0.98], tint: [0.76, 0.92, 1.0], tintAlpha: 0.07,
    rimOuter: 0.76, rimInner: 0.36, grooveDark: 0.34, specular: 0.76, caustic: 0.16,
    shadow: 0.20, style: 0,
  },
  'clear-card-bright': {
    bevel: 12, refract: 14, dispersion: 0.035, frost: 0.50,
    absorption: [0.94, 1.02, 0.98], tint: [0.80, 0.94, 1.0], tintAlpha: 0.12,
    rimOuter: 0.78, rimInner: 0.38, grooveDark: 0.34, specular: 0.80, caustic: 0.18,
    shadow: 0.18, style: 0,
  },
  'frosted-card': {
    bevel: 10.5, refract: 11, dispersion: 0.02, frost: 0.94,
    absorption: [0.97, 1.00, 1.01], tint: [0.92, 0.96, 1.00], tintAlpha: 0.64,
    rimOuter: 0.62, rimInner: 0.32, grooveDark: 0.18, specular: 0.62, caustic: 0.12,
    shadow: 0.08, style: 0,
  },
  'featured-card': {
    bevel: 9, refract: 9.0, dispersion: 0.02, frost: 0.78,
    absorption: [0.94, 0.98, 1.02], tint: [0.84, 0.93, 1.00], tintAlpha: 0.54,
    rimOuter: 0.60, rimInner: 0.32, grooveDark: 0.16, specular: 0.86, caustic: 0.14,
    shadow: 0.07, style: 3,
  },
  'frosted-thumb': {
    bevel: 7.5, refract: 7.0, dispersion: 0.015, frost: 0.76,
    absorption: [0.94, 0.98, 1.01], tint: [0.80, 0.91, 0.99], tintAlpha: 0.36,
    rimOuter: 0.36, rimInner: 0.14, grooveDark: 0.10, specular: 0.42, caustic: 0.08,
    shadow: 0.02, style: 0,
  },
  'frosted-avatar': {
    bevel: 6.5, refract: 6.5, dispersion: 0.015, frost: 0.76,
    absorption: [0.92, 0.97, 1.02], tint: [0.70, 0.86, 0.98], tintAlpha: 0.32,
    rimOuter: 0.38, rimInner: 0.14, grooveDark: 0.08, specular: 0.38, caustic: 0.08,
    shadow: 0.02, style: 0,
  },
  'frosted-circle': {
    bevel: 7.5, refract: 8, dispersion: 0.02, frost: 0.78,
    absorption: [0.92, 0.97, 1.02], tint: [0.80, 0.91, 0.99], tintAlpha: 0.38,
    rimOuter: 0.62, rimInner: 0.30, grooveDark: 0.18, specular: 0.62, caustic: 0.12,
    shadow: 0.06, style: 0,
  },
  'frosted-pill': {
    bevel: 8, refract: 8, dispersion: 0.02, frost: 0.78,
    absorption: [0.95, 0.98, 1.02], tint: [0.88, 0.94, 1.00], tintAlpha: 0.52,
    rimOuter: 0.64, rimInner: 0.32, grooveDark: 0.18, specular: 0.64, caustic: 0.14,
    shadow: 0.06, style: 0,
  },
  'blue-gel-home': {
    bevel: 9.5, refract: 9.5, dispersion: 0.03, frost: 0.24,
    absorption: [0.36, 0.72, 1.04], tint: [0.008, 0.26, 0.80], tintAlpha: 0.86,
    rimOuter: 0.78, rimInner: 0.42, grooveDark: 0.36, specular: 0.76, caustic: 0.20,
    shadow: 0.20, style: 2,
    gelTop: [0.14, 0.56, 0.96], gelMid: [0.004, 0.13, 0.76], gelBot: [0.02, 0.34, 0.90],
  },
  'blue-gel-post': {
    bevel: 10.5, refract: 10.0, dispersion: 0.03, frost: 0.20,
    absorption: [0.40, 0.80, 1.04], tint: [0.008, 0.38, 0.86], tintAlpha: 0.86,
    rimOuter: 0.78, rimInner: 0.42, grooveDark: 0.34, specular: 0.78, caustic: 0.22,
    shadow: 0.20, style: 2,
    gelTop: [0.10, 0.64, 0.98], gelMid: [0.004, 0.24, 0.78], gelBot: [0.03, 0.48, 0.92],
  },
  'blue-gel-soft': {
    bevel: 8.5, refract: 8.0, dispersion: 0.02, frost: 0.52,
    absorption: [0.68, 0.88, 1.04], tint: [0.24, 0.52, 0.96], tintAlpha: 0.74,
    rimOuter: 0.52, rimInner: 0.26, grooveDark: 0.18, specular: 0.56, caustic: 0.08,
    shadow: 0.05, style: 2,
    gelTop: [0.50, 0.74, 1.00], gelMid: [0.20, 0.46, 0.96], gelBot: [0.34, 0.60, 0.98],
  },
};

export class AeroGlassEngine {
  constructor(canvas) {
    this.canvas = canvas;
    this.width = window.innerWidth;
    this.height = window.innerHeight;
    this.dpr = 1; // Keep crisp 1:1 viewport px coordinates (DPR=1 in benchmark; scales smoothly if DPR>1)
    this.textures = {};
    this.currentBg = 'wallpaper';
    this.disposed = false;
    this.items = [];

    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: false,
      alpha: false,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true,
    });
    this.renderer.toneMapping = THREE.NoToneMapping;
    this.renderer.autoClear = false;

    this.orthoCam = new THREE.OrthographicCamera(0, 1, 1, 0, -10, 10);
    this.unitCam = new THREE.OrthographicCamera(-0.5, 0.5, 0.5, -0.5, -1, 1);

    this.quadGeo = new THREE.PlaneGeometry(1, 1);

    this.bgScene = new THREE.Scene();
    this.bgMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: BG_COPY_FRAG,
      uniforms: {
        uTex: { value: null },
        uUvScale: { value: new THREE.Vector2(1, 1) },
        uUvOffset: { value: new THREE.Vector2(0, 0) },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.bgScene.add(new THREE.Mesh(this.quadGeo, this.bgMat));

    this.blitScene = new THREE.Scene();
    this.blitMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: BLIT_FRAG,
      uniforms: { uTex: { value: null } },
      depthTest: false,
      depthWrite: false,
    });
    this.blitScene.add(new THREE.Mesh(this.quadGeo, this.blitMat));

    this.blurScene = new THREE.Scene();
    this.blurMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: BLUR_FRAG,
      uniforms: {
        uTex: { value: null },
        uTexelStep: { value: new THREE.Vector2(0, 0) },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.blurScene.add(new THREE.Mesh(this.quadGeo, this.blurMat));

    this.overlayScene = new THREE.Scene();
    this.overlayMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: OVERLAY_FRAG,
      uniforms: {
        uBgSharp: { value: null },
        uResolution: { value: new THREE.Vector2(1535, 1024) },
        uStageOrigin: { value: new THREE.Vector2(0, 0) },
        uScaleU: { value: 1.0 },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.overlayScene.add(new THREE.Mesh(this.quadGeo, this.overlayMat));

    this.layerScenes = {
      1: new THREE.Scene(),
      2: new THREE.Scene(),
      3: new THREE.Scene(),
    };

    this._initRenderTargets();
    this.resize(window.innerWidth, window.innerHeight);
  }

  _initRenderTargets() {
    const w = Math.max(1, Math.round(this.width * this.dpr));
    const h = Math.max(1, Math.round(this.height * this.dpr));
    const hw = Math.max(1, Math.round(w / 2));
    const hh = Math.max(1, Math.round(h / 2));
    const qw = Math.max(1, Math.round(w / 4));
    const qh = Math.max(1, Math.round(h / 4));

    if (this.rts) {
      Object.values(this.rts).forEach((rt) => rt.dispose());
    }

    this.rts = {
      sharp: createRT(w, h),
      blur0S: createRT(hw, hh),
      blur0L: createRT(qw, qh),
      blur0TmpH: createRT(hw, hh),
      blur0TmpQ: createRT(qw, qh),

      comp1: createRT(w, h),
      blur1S: createRT(hw, hh),
      blur1L: createRT(qw, qh),
      blur1TmpH: createRT(hw, hh),
      blur1TmpQ: createRT(qw, qh),

      comp2: createRT(w, h),
      blur2S: createRT(hw, hh),
      blur2L: createRT(qw, qh),
      blur2TmpH: createRT(hw, hh),
      blur2TmpQ: createRT(qw, qh),

      comp3: createRT(w, h),
    };
  }

  async loadBackgrounds() {
    const loader = new THREE.TextureLoader();
    const loadTex = (url) =>
      new Promise((resolve, reject) => {
        loader.load(
          url,
          (tex) => {
            tex.colorSpace = THREE.NoColorSpace;
            tex.wrapS = THREE.ClampToEdgeWrapping;
            tex.wrapT = THREE.ClampToEdgeWrapping;
            tex.minFilter = THREE.LinearFilter;
            tex.magFilter = THREE.LinearFilter;
            tex.generateMipmaps = false;
            resolve(tex);
          },
          undefined,
          reject
        );
      });

    const [wallpaper, checker] = await Promise.all([
      loadTex('assets/wallpaper.png'),
      loadTex('assets/checkerboard.png'),
    ]);

    this.textures.wallpaper = wallpaper;
    this.textures.checker = checker;
    this._updateBgMapping();
  }

  setBackground(mode) {
    this.currentBg = mode === 'checker' ? 'checker' : 'wallpaper';
    this._updateBgMapping();
    this.render();
  }

  _updateBgMapping() {
    const tex = this.textures[this.currentBg];
    if (!tex || !tex.image) return;
    this.bgMat.uniforms.uTex.value = tex;

    const imgW = tex.image.width || 1535;
    const imgH = tex.image.height || 1024;
    const viewAspect = this.width / Math.max(1, this.height);
    const imgAspect = imgW / imgH;

    // Match CSS background-size: cover; background-position: center center
    let scaleX = 1;
    let scaleY = 1;
    if (viewAspect > imgAspect) {
      scaleY = imgAspect / viewAspect;
    } else if (viewAspect < imgAspect) {
      scaleX = viewAspect / imgAspect;
    }
    this.bgMat.uniforms.uUvScale.value.set(scaleX, scaleY);
    this.bgMat.uniforms.uUvOffset.value.set((1 - scaleX) * 0.5, (1 - scaleY) * 0.5);
  }

  resize(width, height) {
    this.width = Math.max(1, width);
    this.height = Math.max(1, height);
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);

    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setSize(this.width, this.height, false);

    const pw = this.width * this.dpr;
    const ph = this.height * this.dpr;
    this.orthoCam.left = 0;
    this.orthoCam.right = pw;
    this.orthoCam.top = ph;
    this.orthoCam.bottom = 0;
    this.orthoCam.updateProjectionMatrix();

    this._initRenderTargets();
    this._updateBgMapping();
  }

  _createGlassMaterial(presetName) {
    const p = PRESETS[presetName] || PRESETS['clear-card'];
    const gelTop = p.gelTop || [0.4, 0.75, 1.0];
    const gelMid = p.gelMid || [0.05, 0.25, 0.85];
    const gelBot = p.gelBot || [0.15, 0.52, 0.95];

    return new THREE.ShaderMaterial({
      vertexShader: QUAD_VERT,
      fragmentShader: AERO_GLASS_FRAG,
      uniforms: {
        uBgSharp: { value: null },
        uBgBlurSmall: { value: null },
        uBgBlurLarge: { value: null },
        uResolution: { value: new THREE.Vector2(this.width * this.dpr, this.height * this.dpr) },
        uScaleU: { value: 1.0 },
        uCenter: { value: new THREE.Vector2(0, 0) },
        uHalfSize: { value: new THREE.Vector2(50, 20) },
        uRadius: { value: 20 },
        uBevelWidth: { value: p.bevel },
        uRefractPx: { value: p.refract },
        uDispersion: { value: p.dispersion },
        uFrost: { value: p.frost },
        uAbsorption: { value: new THREE.Vector3(...p.absorption) },
        uTintColor: { value: new THREE.Vector3(...p.tint) },
        uTintAlpha: { value: p.tintAlpha },
        uRimOuter: { value: p.rimOuter },
        uRimInner: { value: p.rimInner },
        uGrooveDark: { value: p.grooveDark },
        uSpecular: { value: p.specular },
        uCaustic: { value: p.caustic },
        uShadowAlpha: { value: p.shadow },
        uStyle: { value: p.style },
        uGelTop: { value: new THREE.Vector3(...gelTop) },
        uGelMid: { value: new THREE.Vector3(...gelMid) },
        uGelBot: { value: new THREE.Vector3(...gelBot) },
      },
      transparent: true,
      depthTest: false,
      depthWrite: false,
    });
  }

  syncElements(elements) {
    // Clear existing meshes
    for (const scene of Object.values(this.layerScenes)) {
      while (scene.children.length > 0) {
        const child = scene.children[0];
        scene.remove(child);
        if (child.material) child.material.dispose();
      }
    }
    this.items = [];

    const scaleU = Math.min(this.width / 1535, this.height / 1024);
    const pw = this.width * this.dpr;
    const ph = this.height * this.dpr;

    for (const el of elements) {
      const presetName = el.dataset.glass;
      if (!presetName || presetName === 'nav-hover') continue;
      const preset = PRESETS[presetName];
      if (!preset) continue;

      const rect = el.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) continue;

      const layerRaw = el.dataset.layer || '2';
      let targetLayer = 2;
      let order = 10;
      if (layerRaw === '1') { targetLayer = 1; order = 1; }
      else if (layerRaw === '1b') { targetLayer = 2; order = 0; }
      else if (layerRaw === '2') { targetLayer = 2; order = 10; }
      else if (layerRaw === '3') { targetLayer = 3; order = 10; }
      else if (layerRaw === '3b') { targetLayer = 3; order = 20; }

      const style = getComputedStyle(el);
      const radiusCss = parseFloat(style.borderTopLeftRadius) || 0;
      const radiusPx = Math.min(radiusCss * this.dpr, (Math.min(rect.width, rect.height) * this.dpr) * 0.5);

      const mat = this._createGlassMaterial(presetName);
      const mesh = new THREE.Mesh(this.quadGeo, mat);
      mesh.renderOrder = order;

      const shadowPad = Math.max(24 * scaleU * this.dpr, 12);
      const cx = (rect.left + rect.width * 0.5) * this.dpr;
      const cy = (rect.top + rect.height * 0.5) * this.dpr;
      const wPx = rect.width * this.dpr;
      const hPx = rect.height * this.dpr;

      // Orthographic camera is bottom-up Y: 0..ph
      mesh.position.set(cx, ph - cy, 0);
      mesh.scale.set(wPx + shadowPad * 2, hPx + shadowPad * 2, 1);

      const u = mat.uniforms;
      u.uResolution.value.set(pw, ph);
      u.uScaleU.value = scaleU * this.dpr;
      u.uCenter.value.set(cx, cy);
      u.uHalfSize.value.set(wPx * 0.5, hPx * 0.5);
      u.uRadius.value = radiusPx;
      u.uBevelWidth.value = preset.bevel * scaleU * this.dpr;
      u.uRefractPx.value = preset.refract * scaleU * this.dpr;

      this.layerScenes[targetLayer].add(mesh);
      this.items.push({ el, mesh, mat, targetLayer, presetName });
    }
  }

  _runBlurPyramid(srcRT, smallRT, largeRT, tmpHRT, tmpQRT) {
    // 1) Small blur (1/2 res)
    this.blurMat.uniforms.uTex.value = srcRT.texture;
    this.blurMat.uniforms.uTexelStep.value.set(1.5 / smallRT.width, 0);
    this.renderer.setRenderTarget(tmpHRT);
    this.renderer.render(this.blurScene, this.unitCam);

    this.blurMat.uniforms.uTex.value = tmpHRT.texture;
    this.blurMat.uniforms.uTexelStep.value.set(0, 1.5 / smallRT.height);
    this.renderer.setRenderTarget(smallRT);
    this.renderer.render(this.blurScene, this.unitCam);

    // 2) Large blur (1/4 res, 2 passes from smallRT)
    this.blurMat.uniforms.uTex.value = smallRT.texture;
    this.blurMat.uniforms.uTexelStep.value.set(1.8 / largeRT.width, 0);
    this.renderer.setRenderTarget(tmpQRT);
    this.renderer.render(this.blurScene, this.unitCam);

    this.blurMat.uniforms.uTex.value = tmpQRT.texture;
    this.blurMat.uniforms.uTexelStep.value.set(0, 1.8 / largeRT.height);
    this.renderer.setRenderTarget(largeRT);
    this.renderer.render(this.blurScene, this.unitCam);

    // Extra pass for silky frost over high-frequency checkerboard
    this.blurMat.uniforms.uTex.value = largeRT.texture;
    this.blurMat.uniforms.uTexelStep.value.set(2.4 / largeRT.width, 0);
    this.renderer.setRenderTarget(tmpQRT);
    this.renderer.render(this.blurScene, this.unitCam);

    this.blurMat.uniforms.uTex.value = tmpQRT.texture;
    this.blurMat.uniforms.uTexelStep.value.set(0, 2.4 / largeRT.height);
    this.renderer.setRenderTarget(largeRT);
    this.renderer.render(this.blurScene, this.unitCam);
  }

  _assignLayerBackdrops(layerNum, sharpRT, smallRT, largeRT) {
    for (const item of this.items) {
      if (item.targetLayer === layerNum) {
        item.mat.uniforms.uBgSharp.value = sharpRT.texture;
        item.mat.uniforms.uBgBlurSmall.value = smallRT.texture;
        item.mat.uniforms.uBgBlurLarge.value = largeRT.texture;
      }
    }
  }

  render() {
    if (this.disposed || !this.textures[this.currentBg]) return;
    const rts = this.rts;

    // Pass 0: Render crisp background + blur pyramid
    this.renderer.setRenderTarget(rts.sharp);
    this.renderer.clear();
    this.renderer.render(this.bgScene, this.unitCam);
    this._runBlurPyramid(rts.sharp, rts.blur0S, rts.blur0L, rts.blur0TmpH, rts.blur0TmpQ);

    // Pass 1: Blit sharp -> comp1, draw Layer 1 outer glass windows
    this.blitMat.uniforms.uTex.value = rts.sharp.texture;
    this.renderer.setRenderTarget(rts.comp1);
    this.renderer.render(this.blitScene, this.unitCam);
    this._assignLayerBackdrops(1, rts.sharp, rts.blur0S, rts.blur0L);
    this.renderer.render(this.layerScenes[1], this.orthoCam);
    this._runBlurPyramid(rts.comp1, rts.blur1S, rts.blur1L, rts.blur1TmpH, rts.blur1TmpQ);

    // Pass 2: Blit comp1 -> comp2, draw Layer 2 pills, cards & header controls
    this.blitMat.uniforms.uTex.value = rts.comp1.texture;
    this.renderer.setRenderTarget(rts.comp2);
    this.renderer.render(this.blitScene, this.unitCam);
    this._assignLayerBackdrops(2, rts.comp1, rts.blur1S, rts.blur1L);
    this.renderer.render(this.layerScenes[2], this.orthoCam);
    this._runBlurPyramid(rts.comp2, rts.blur2S, rts.blur2L, rts.blur2TmpH, rts.blur2TmpQ);

    // Pass 3: Blit comp2 -> comp3, draw Layer 3 nested badges/buttons
    this.blitMat.uniforms.uTex.value = rts.comp2.texture;
    this.renderer.setRenderTarget(rts.comp3);
    this.renderer.render(this.blitScene, this.unitCam);
    this._assignLayerBackdrops(3, rts.comp2, rts.blur2S, rts.blur2L);
    this.renderer.render(this.layerScenes[3], this.orthoCam);

    // Pass 4: Final composite to screen with stage-anchored droplets & directional starburst glints
    const stageEl = document.getElementById('aero-stage');
    const stageRect = stageEl ? stageEl.getBoundingClientRect() : { left: 0, top: 0, width: this.width, height: this.height };
    const scaleU = Math.min(this.width / 1535, this.height / 1024) * this.dpr;
    this.overlayMat.uniforms.uBgSharp.value = rts.comp3.texture;
    this.overlayMat.uniforms.uResolution.value.set(this.width * this.dpr, this.height * this.dpr);
    this.overlayMat.uniforms.uStageOrigin.value.set(stageRect.left * this.dpr, stageRect.top * this.dpr);
    this.overlayMat.uniforms.uScaleU.value = scaleU;

    this.renderer.setRenderTarget(null);
    this.renderer.render(this.overlayScene, this.unitCam);
  }

  dispose() {
    this.disposed = true;
    for (const scene of Object.values(this.layerScenes)) {
      while (scene.children.length > 0) {
        const child = scene.children[0];
        scene.remove(child);
        if (child.material) child.material.dispose();
      }
    }
    Object.values(this.rts).forEach((rt) => rt.dispose());
    Object.values(this.textures).forEach((tex) => tex.dispose());
    this.quadGeo.dispose();
    this.bgMat.dispose();
    this.blitMat.dispose();
    this.blurMat.dispose();
    this.overlayMat.dispose();
    this.renderer.dispose();
  }
}
