// Live glass renderer (Three.js, WebGL2).
//
// The page's HTML describes every glass surface: any element with a
// data-glass attribute is a pane whose box and border-radius are read from the
// DOM. Panes are grouped by nesting depth. The wallpaper is drawn into a
// render target first; then each depth is composited on top of the previous
// one, and every pane at that depth samples (and refracts) the finished image
// underneath it, including the panes it sits on. A small Gaussian pyramid of
// each layer provides the frost. A last pass adds glints and dithering.

import * as THREE from '../vendor/three-0.180.0/build/three.module.js';
import { MATERIALS } from './materials.js';

const MAX_SPARKS = 16;
const MAX_FLARES = 4;

// ------------------------------------------------------------------ shaders

const FULLSCREEN_VERT = /* glsl */ `
precision highp float;
in vec3 position;
void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }
`;

const BACKGROUND_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D tImg;
uniform vec2 uRes;
uniform vec4 uCover;   // image placement in device px, y down
out vec4 fragColor;
void main() {
  vec2 px = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  vec2 uv = (px - uCover.xy) / uCover.zw;
  fragColor = vec4(texture(tImg, uv).rgb, 1.0);
}
`;

const COPY_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D tInput;
uniform vec2 uRes;
out vec4 fragColor;
void main() { fragColor = vec4(texture(tInput, gl_FragCoord.xy / uRes).rgb, 1.0); }
`;

const BLUR_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D tInput;
uniform vec2 uInRes;
uniform vec2 uOutRes;
uniform vec2 uDir;
uniform float uSigma;   // in input texels
out vec4 fragColor;
void main() {
  vec2 uv = gl_FragCoord.xy / uOutRes;
  vec2 stepUv = uDir / uInRes;
  float sig = max(uSigma, 0.01);
  vec3 acc = texture(tInput, uv).rgb;
  float wsum = 1.0;
  for (int i = 1; i <= 32; i++) {
    float x = float(i);
    if (x > 3.0 * sig) break;
    float w = exp(-0.5 * x * x / (sig * sig));
    acc += w * (texture(tInput, uv + stepUv * x).rgb + texture(tInput, uv - stepUv * x).rgb);
    wsum += 2.0 * w;
  }
  fragColor = vec4(acc / wsum, 1.0);
}
`;

const GLASS_VERT = /* glsl */ `
precision highp float;
in vec3 position;
uniform vec2 uRes;
uniform vec4 uRect;     // centre x, centre y, half w, half h (device px, y down)
uniform float uMargin;  // room around the pane for its shadow and halo
out vec2 vPx;
void main() {
  vec2 h = uRect.zw + vec2(uMargin);
  vec2 px = uRect.xy + position.xy * vec2(h.x, -h.y);
  vPx = px;
  gl_Position = vec4(px.x / uRes.x * 2.0 - 1.0, 1.0 - px.y / uRes.y * 2.0, 0.0, 1.0);
}
`;

const GLASS_FRAG = /* glsl */ `
precision highp float;
in vec2 vPx;
out vec4 fragColor;

uniform vec2 uRes;
uniform sampler2D tSrc;   // the finished layer underneath
uniform sampler2D tB1;    // ... blurred ~2.5 px
uniform sampler2D tB2;    // ... ~8 px
uniform sampler2D tB3;    // ... ~20 px

uniform vec4 uRect;
uniform vec4 uGeom;      // radius (device px), bevel, inset, scale (device px per design px)
uniform vec4 uOptics;    // refract, blur level, chroma, kind
uniform vec4 uOverTop;   // body colour at the top (rgb 0-1, alpha)
uniform vec4 uOverBot;   // body colour at the bottom
uniform vec4 uOverRng;   // gradient start, end (fractions of height), band, saturation
uniform vec4 uLight;     // outer rim, inner rim, specular, bevel reflection
uniform vec4 uGloss;     // gloss, caustic glow, gloss cut, top sheen
uniform vec4 uGlowCol;   // caustic colour, rim tint
uniform vec4 uOuter;     // shadow, shadow size, halo, dark edge
uniform vec4 uState;     // hover, focus
uniform vec3 uSheenCol;  // colour of the light band under the top rim
uniform vec4 uOverH;     // horizontal fade of the body colour: start, end (fractions of width), factor
uniform vec4 uEdge;      // soft light inside the rim: side, top, bottom, width (design px)
uniform vec4 uExtra;     // specular exponent, inner-rim strength on flat edges, halo size, glow start (px)
uniform vec4 uBlob[5];   // soft pools of light: centre x, y, radius x, y (fractions of the box)
uniform float uBlobI[5]; // ... and their strengths
uniform float uLens;     // whole-lens magnification near the rim (design px)
uniform vec4 uRimX;      // outer rim brightness along the top: left, right; inner rim on the flat bottom; glow length (px, 0 = auto)
uniform vec2 uGlowRamp;  // caustic glow strength at the left and right ends
uniform float uRimBot;   // extra brightness of the outer rim along the bottom
uniform vec3 uPoolCol;   // colour of the pools of light
uniform float uRefractDir;
uniform float uRefractPow;

float sdRoundBox(vec2 p, vec2 b, float r) {
  vec2 q = abs(p) - b + r;
  return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - r;
}

vec3 bgAt(vec2 px, float lvl) {
  vec2 uv = vec2(px.x / uRes.x, 1.0 - px.y / uRes.y);
  vec3 c = texture(tSrc, uv).rgb;
  if (lvl > 0.001) {
    c = mix(c, texture(tB1, uv).rgb, clamp(lvl, 0.0, 1.0));
    if (lvl > 1.0) c = mix(c, texture(tB2, uv).rgb, clamp(lvl - 1.0, 0.0, 1.0));
    if (lvl > 2.0) c = mix(c, texture(tB3, uv).rgb, clamp(lvl - 2.0, 0.0, 1.0));
  }
  return c;
}

vec3 saturateBy(vec3 c, float s) {
  float l = dot(c, vec3(0.299, 0.587, 0.114));
  return clamp(mix(vec3(l), c, 1.0 + s), 0.0, 1.0);
}

// Shadow, halo and the dark hairline outside the rim, as premultiplied colour.
vec4 outsideFx(float d, float dShadow, float sc) {
  float dd = max(d, 0.0);
  float sh = uOuter.x * exp(-pow(max(dShadow, 0.0) / max(uOuter.y * sc, 1.0), 1.3));
  float dark = uOuter.w * exp(-dd / (0.85 * sc));
  float halo = uOuter.z * exp(-dd / (uExtra.z * sc));
  float aDark = 1.0 - (1.0 - sh) * (1.0 - dark);
  float aTot = 1.0 - (1.0 - aDark) * (1.0 - halo);
  return vec4(vec3(0.93, 0.97, 1.0) * halo, aTot);
}

vec4 shadeBox() {
  float sc = uGeom.w;
  vec2 p = vPx;
  vec2 q = p - uRect.xy;
  vec2 hs = uRect.zw;
  float r = min(uGeom.x, min(hs.x, hs.y));
  float d = sdRoundBox(q, hs, r);
  float dS = sdRoundBox(q - vec2(0.0, 0.3 * uOuter.y * sc), hs, r);
  vec4 outside = outsideFx(d, dS, sc);
  float cover = clamp(0.5 - d, 0.0, 1.0);
  // The outer rim line straddles the edge, so shading runs a little past it.
  if (d > 1.6 * sc) return outside;

  // Outward direction of the rim at this point.
  float e = 0.5;
  vec2 g = vec2(sdRoundBox(q + vec2(e, 0.0), hs, r) - sdRoundBox(q - vec2(e, 0.0), hs, r),
                sdRoundBox(q + vec2(0.0, e), hs, r) - sdRoundBox(q - vec2(0.0, e), hs, r));
  vec2 n2 = dot(g, g) > 1e-8 ? normalize(g) : vec2(0.0, -1.0);

  // n2 is only smooth within one corner radius of the rim (beyond that it
  // flips across the shape's medial axis), so every rim effect stays inside it.
  float t = max(-d, 0.0);
  float rimZone = max(r, 2.0 * sc);
  float zone = 1.0 - smoothstep(0.55 * rimZone, 0.95 * rimZone, t);

  // Bevel: the surface tilts outward near the rim and is flat inside.
  float bw = clamp(uGeom.y * sc, 0.75, 0.9 * rimZone);
  float edge = 1.0 - clamp(t / bw, 0.0, 1.0);
  float tilt = edge * edge;
  vec3 N = normalize(vec3(n2 * tilt * 1.6, 1.0));

  // Refraction through the bevel. uRefractDir > 0: the rim gathers light from
  // just outside the pane and squeezes it inward, so the wallpaper visibly
  // wraps around the edge; < 0: the rim magnifies what lies just inside.
  float prof = pow(edge, uRefractPow);
  vec2 off = n2 * (uOptics.x * sc) * prof * uRefractDir;
  // A lens-like pull toward the centre as well, so lines running into the
  // rim (not only along it) visibly bend as they cross the bevel.
  off -= (q / hs) * (uLens * sc) * prof;
  float lvl = uOptics.y;
  float ca = uOptics.z;
  vec3 col = ca > 0.0
    ? vec3(bgAt(p + off * (1.0 + ca), lvl).r, bgAt(p + off, lvl).g, bgAt(p + off * (1.0 - ca), lvl).b)
    : bgAt(p + off, lvl);
  col = saturateBy(col, uOverRng.w);

  float yl = clamp((q.y + hs.y) / (2.0 * hs.y), 0.0, 1.0);
  float inset = uGeom.z * sc;
  float inner = inset > 0.0 ? smoothstep(inset - 0.7 * sc, inset + 0.9 * sc, t) : 1.0;

  // Body colour (tint or milk), lighter in the clear band between the rims.
  float xl = clamp((q.x + hs.x) / (2.0 * hs.x), 0.0, 1.0);
  float gf = smoothstep(uOverRng.x, uOverRng.y, yl);
  float hf = mix(1.0, uOverH.z, smoothstep(uOverH.x, uOverH.y, xl));
  vec4 ov = mix(uOverTop, uOverBot, gf);
  ov.a *= mix(hf, 1.0, gf);
  col = mix(col, ov.rgb, ov.a * mix(uOverRng.z, 1.0, inner));

  // Aero gloss over the upper part of buttons.
  float gl = uGloss.x * (1.0 - smoothstep(uGloss.z * 0.2, uGloss.z, yl)) * inner;
  col = mix(col, vec3(1.0), gl);

  // Soft pools of light inside the glass (directional highlights).
  vec2 bl = vec2(xl, yl);
  float pool = 0.0;
  for (int i = 0; i < 5; i++) {
    vec2 dq = (bl - uBlob[i].xy) / max(uBlob[i].zw, vec2(1e-3));
    pool += uBlobI[i] * exp(-dot(dq, dq));
  }
  col = mix(col, uPoolCol, clamp(pool, 0.0, 1.0));

  // Soft light gathered just inside the rim (sides, top, bottom), and the
  // caustic glow above the bottom rim.
  float ti = max(t - inset, 0.0);
  float wTop = max(-n2.y, 0.0);
  float wBot = max(n2.y, 0.0);
  float el = uEdge.x * n2.x * n2.x + uEdge.y * hf * wTop * wTop + uEdge.z * wBot * wBot;
  el *= exp(-ti / max(uEdge.w * sc, 0.5)) * inner * zone;
  col = mix(col, uSheenCol, clamp(el, 0.0, 1.0));
  float glowLen = uRimX.w > 0.0 ? uRimX.w * sc : clamp(0.3 * hs.y, 2.0 * sc, 9.0 * sc);
  // The glow starts uExtra.w px inside the outer rim (by default at the inner rim).
  float gs = uExtra.w * sc;
  float glow = uGloss.y * exp(-max(t - gs, 0.0) / glowLen) * smoothstep(gs - 0.8 * sc, gs + 0.2 * sc, t)
             * smoothstep(0.0, 0.85, n2.y) * zone;
  glow *= mix(uGlowRamp.x, uGlowRamp.y, xl);
  col = mix(col, uGlowCol.rgb, clamp(glow, 0.0, 1.0));

  // The bevel reflects the bright sky, more so on its upper side.
  float fres = pow(tilt, 1.4);
  vec3 env = mix(vec3(0.70, 0.86, 1.0), vec3(1.0), smoothstep(0.4, -0.9, n2.y));
  col = mix(col, env, clamp(uLight.w * fres * (0.55 + 0.45 * max(-n2.y, 0.0)), 0.0, 1.0));

  // Directional glints: key light upper-left, fill light lower-right.
  vec3 V = vec3(0.0, 0.0, 1.0);
  vec3 H1 = normalize(normalize(vec3(-0.55, -0.80, 0.50)) + V);
  vec3 H2 = normalize(normalize(vec3(0.65, 0.60, 0.50)) + V);
  float sp = pow(max(dot(N, H1), 0.0), uExtra.x) + 0.55 * pow(max(dot(N, H2), 0.0), uExtra.x * 1.3);
  col = mix(col, vec3(1.0), clamp(uLight.z * sp, 0.0, 1.0));

  // Thin double rim: the glass edge (a line centred on the edge itself) and
  // the inner edge of the bevel.
  float lineO = exp(-pow(d / (0.62 * sc), 2.0));
  float lineI = inset > 0.0 ? exp(-pow((t - inset) / (0.58 * sc), 2.0)) : 0.0;
  float facing = dot(n2, normalize(vec2(-0.5, -0.86)));
  float diag = clamp(2.0 * abs(n2.x * n2.y), 0.0, 1.0);
  float iO = uLight.x * (0.62 + 0.30 * max(facing, 0.0) + 0.18 * diag);
  iO *= mix(1.0, mix(uRimX.x, uRimX.y, smoothstep(0.25, 0.65, xl)), max(-n2.y, 0.0));
  iO += uLight.x * uRimBot * max(n2.y, 0.0) * mix(uGlowRamp.x, uGlowRamp.y, xl);
  float iI = uLight.y * (0.30 + 0.50 * diag + 0.35 * max(facing, 0.0) + 0.20 * max(-facing, 0.0));
  iI *= mix(n2.y > 0.0 ? uRimX.z : uExtra.y, 1.0, smoothstep(0.15, 0.75, abs(n2.x)));
  vec3 rimC = mix(vec3(1.0), vec3(0.78, 0.90, 1.0), uGlowCol.w);
  col = mix(col, rimC, clamp(lineI * iI, 0.0, 1.0));

  // Interaction feedback.
  col = mix(col, vec3(1.0), 0.07 * uState.x);
  col = mix(col, vec3(0.88, 0.95, 1.0), clamp(0.35 * uState.y * lineI + 0.05 * uState.y, 0.0, 1.0));

  vec4 res = vec4(col, 1.0) * cover + outside * (1.0 - cover);
  float aO = clamp(lineO * (iO + 0.35 * uState.y), 0.0, 1.0);
  return res * (1.0 - aO) + vec4(rimC, 1.0) * aO;
}

vec4 shadeBead() {
  float sc = uGeom.w;
  vec2 p = vPx;
  vec2 q = p - uRect.xy;
  float R = uRect.z;
  float dist = length(q);
  float d = dist - R;
  float dS = length(q - vec2(0.0, 0.3 * uOuter.y * sc)) - R;
  vec4 outside = outsideFx(d, dS, sc);
  float cover = clamp(0.5 - d, 0.0, 1.0);
  if (cover <= 0.0) return outside;

  float rho = clamp(dist / R, 0.0, 1.0);
  vec2 n2 = dist > 1e-4 ? q / dist : vec2(0.0, -1.0);
  vec2 u = q / R;

  // A drop works like a tiny fisheye: the scene behind is flipped and squeezed.
  vec2 samp = uRect.xy - q * uOptics.x - n2 * R * 0.18 * pow(rho, 3.0);
  vec3 col = saturateBy(bgAt(samp, uOptics.y), uOverRng.w);

  vec4 ov = mix(uOverTop, uOverBot, smoothstep(-1.0, 1.0, u.y));
  col = mix(col, ov.rgb, ov.a);

  float ring = smoothstep(0.62, 0.98, rho);
  col = mix(col, col * vec3(0.55, 0.70, 0.92), ring * 0.55);
  float cg = smoothstep(-0.1, 0.8, u.y) * (1.0 - smoothstep(0.55, 0.95, rho));
  col = mix(col, uGlowCol.rgb, uGloss.y * cg);

  float rimL = exp(-pow((R - dist - 1.1 * sc) / (0.7 * sc), 2.0));
  float facing = dot(n2, normalize(vec2(-0.5, -0.86)));
  col = mix(col, vec3(0.92, 0.97, 1.0), clamp(rimL * uLight.x * (0.5 + 0.5 * abs(facing)), 0.0, 1.0));

  vec2 a = u - vec2(0.36, -0.42);
  vec2 b = u - vec2(-0.46, 0.50);
  float s1 = exp(-dot(a, a) / 0.022);
  float s2 = exp(-dot(b, b) / 0.012);
  float cres = smoothstep(0.55, 0.85, rho) * (1.0 - smoothstep(0.86, 1.0, rho)) * pow(max(facing, 0.0), 2.0);
  col += uLight.z * (s1 + 0.55 * s2);
  col = mix(col, vec3(1.0), clamp(cres * uGloss.x, 0.0, 1.0));

  return vec4(col, 1.0) * cover + outside * (1.0 - cover);
}

void main() {
  fragColor = uOptics.w > 0.5 ? shadeBead() : shadeBox();
}
`;

const PRESENT_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D tInput;
uniform vec2 uRes;
uniform vec4 uSpark[${MAX_SPARKS}];   // x, y, size, intensity (device px)
uniform int uSparkN;
uniform vec4 uFlareA[${MAX_FLARES}];  // x, y, rx, ry
uniform vec4 uFlareB[${MAX_FLARES}];  // angle (rad), intensity, clip line y (device px, 0 = none)
uniform int uFlareN;
uniform float uDither;
out vec4 fragColor;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
vec3 screenBlend(vec3 c, vec3 l) { return 1.0 - (1.0 - c) * (1.0 - clamp(l, 0.0, 1.0)); }

void main() {
  vec2 px = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  vec3 col = texture(tInput, gl_FragCoord.xy / uRes).rgb;

  for (int i = 0; i < ${MAX_FLARES}; i++) {
    if (i >= uFlareN) break;
    vec2 dq = px - uFlareA[i].xy;
    float a = -uFlareB[i].x;
    dq = mat2(cos(a), sin(a), -sin(a), cos(a)) * dq;
    dq /= uFlareA[i].zw;
    float gl = exp(-dot(dq, dq)) * uFlareB[i].y;
    // A flare can be cut off above a line (e.g. the top rim of the frame it shines in).
    if (uFlareB[i].z > 0.0) gl *= smoothstep(uFlareB[i].z - 2.0 * uFlareB[i].w, uFlareB[i].z + uFlareB[i].w, px.y);
    col = screenBlend(col, gl * vec3(0.92, 0.96, 1.0));
  }

  for (int i = 0; i < ${MAX_SPARKS}; i++) {
    if (i >= uSparkN) break;
    vec2 dq = (px - uSpark[i].xy) / uSpark[i].z;
    float r2 = dot(dq, dq);
    float core = exp(-r2 * 60.0) + 0.45 * exp(-r2 * 9.0);
    float rays = exp(-abs(dq.y) * 70.0) * exp(-abs(dq.x) * 2.6)
               + exp(-abs(dq.x) * 70.0) * exp(-abs(dq.y) * 2.6);
    vec2 dr = vec2(dq.x + dq.y, dq.x - dq.y) * 0.70710678;
    float diag = exp(-abs(dr.y) * 90.0) * exp(-abs(dr.x) * 5.5)
               + exp(-abs(dr.x) * 90.0) * exp(-abs(dr.y) * 5.5);
    float g = uSpark[i].w * (core + 0.75 * rays + 0.3 * diag);
    col = screenBlend(col, g * vec3(1.0, 0.99, 0.96));
  }

  col += uDither * (hash(gl_FragCoord.xy) - 0.5) / 255.0;
  fragColor = vec4(col, 1.0);
}
`;

// ------------------------------------------------------------------ helpers

const rgba = (c) => new THREE.Vector4(c[0] / 255, c[1] / 255, c[2] / 255, c.length > 3 ? c[3] : 1);

function parseRadius(value, w, h) {
  const v = parseFloat(value) || 0;
  return String(value).trim().endsWith('%') ? (Math.min(w, h) * v) / 100 : v;
}

function loadImage(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`could not load ${url}`));
    img.src = url;
  });
}

// ------------------------------------------------------------------ renderer

export async function createGlass({ canvas, context, stage, bgUrl }) {
  THREE.ColorManagement.enabled = false;

  const renderer = new THREE.WebGLRenderer({
    canvas, context, antialias: false, alpha: false, depth: false, stencil: false,
    powerPreference: 'high-performance',
  });
  renderer.autoClear = false;
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

  const floatOK = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
  const rtType = floatOK ? THREE.HalfFloatType : THREE.UnsignedByteType;
  const makeRT = () => new THREE.WebGLRenderTarget(1, 1, {
    type: rtType, depthBuffer: false, stencilBuffer: false, generateMipmaps: false,
    minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter,
  });

  const cam = new THREE.Camera();
  const quad = new THREE.PlaneGeometry(2, 2);
  const raw = (frag, uniforms, extra = {}) => new THREE.RawShaderMaterial({
    glslVersion: THREE.GLSL3, vertexShader: FULLSCREEN_VERT, fragmentShader: frag, uniforms,
    depthTest: false, depthWrite: false, blending: THREE.NoBlending, ...extra,
  });
  const fsMesh = (mat) => { const m = new THREE.Mesh(quad, mat); m.frustumCulled = false; return m; };

  const bgMat = raw(BACKGROUND_FRAG, { tImg: { value: null }, uRes: { value: new THREE.Vector2() }, uCover: { value: new THREE.Vector4() } });
  const copyMat = raw(COPY_FRAG, { tInput: { value: null }, uRes: { value: new THREE.Vector2() } });
  const blurMat = raw(BLUR_FRAG, {
    tInput: { value: null }, uInRes: { value: new THREE.Vector2() }, uOutRes: { value: new THREE.Vector2() },
    uDir: { value: new THREE.Vector2() }, uSigma: { value: 1 },
  });
  const presentMat = raw(PRESENT_FRAG, {
    tInput: { value: null }, uRes: { value: new THREE.Vector2() },
    uSpark: { value: Array.from({ length: MAX_SPARKS }, () => new THREE.Vector4()) }, uSparkN: { value: 0 },
    uFlareA: { value: Array.from({ length: MAX_FLARES }, () => new THREE.Vector4()) },
    uFlareB: { value: Array.from({ length: MAX_FLARES }, () => new THREE.Vector4()) }, uFlareN: { value: 0 },
    uDither: { value: 1 },
  });
  const bgMesh = fsMesh(bgMat);
  const copyMesh = fsMesh(copyMat);
  const blurMesh = fsMesh(blurMat);
  const presentMesh = fsMesh(presentMat);

  // Layer images (ping-pong) and the blur pyramid of the current layer.
  const layers = [makeRT(), makeRT()];
  const pyr = { b1: makeRT(), t1: makeRT(), b2: makeRT(), t2: makeRT(), b3: makeRT(), t3: makeRT() };

  let bgTexture = null;
  let width = 0, height = 0, dpr = 1;
  let panes = [];            // measured glass elements
  let sparks = [], flares = [];
  const meshes = new Map();  // element -> mesh
  const state = new Map();   // element -> { hover, focus }
  let raf = 0;
  let disposed = false;
  const refractParam = new URLSearchParams(location.search).get('refract');
  const refractOverride = refractParam === 'in' ? -1 : refractParam === 'out' ? 1 : null;

  async function setBackground(url) {
    const img = await loadImage(url);
    const tex = new THREE.Texture(img);
    tex.flipY = false;
    tex.generateMipmaps = false;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.needsUpdate = true;
    if (bgTexture) bgTexture.dispose();
    bgTexture = tex;
    bgMat.uniforms.tImg.value = tex;
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.round(window.innerWidth * dpr));
    const h = Math.max(1, Math.round(window.innerHeight * dpr));
    if (w !== width || h !== height) {
      width = w; height = h;
      renderer.setPixelRatio(1);
      renderer.setSize(w, h, false);
      layers.forEach((rt) => rt.setSize(w, h));
      pyr.b1.setSize(w, h); pyr.t1.setSize(w, h);
      const w2 = Math.max(1, Math.round(w / 2)), h2 = Math.max(1, Math.round(h / 2));
      const w4 = Math.max(1, Math.round(w / 4)), h4 = Math.max(1, Math.round(h / 4));
      pyr.t2.setSize(w2, h2); pyr.b2.setSize(w2, h2);
      pyr.t3.setSize(w4, h4); pyr.b3.setSize(w4, h4);
    }
  }

  function makePaneMesh() {
    const mat = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: GLASS_VERT, fragmentShader: GLASS_FRAG,
      uniforms: {
        uRes: { value: new THREE.Vector2() }, uMargin: { value: 0 },
        tSrc: { value: null }, tB1: { value: null }, tB2: { value: null }, tB3: { value: null },
        uRect: { value: new THREE.Vector4() }, uGeom: { value: new THREE.Vector4() },
        uOptics: { value: new THREE.Vector4() }, uOverTop: { value: new THREE.Vector4() },
        uOverBot: { value: new THREE.Vector4() }, uOverRng: { value: new THREE.Vector4() },
        uLight: { value: new THREE.Vector4() }, uGloss: { value: new THREE.Vector4() },
        uGlowCol: { value: new THREE.Vector4() }, uOuter: { value: new THREE.Vector4() },
        uState: { value: new THREE.Vector4() }, uSheenCol: { value: new THREE.Vector3() },
        uRefractDir: { value: 1 }, uRefractPow: { value: 1.5 }, uOverH: { value: new THREE.Vector4(0, 1, 1, 0) },
        uEdge: { value: new THREE.Vector4() }, uExtra: { value: new THREE.Vector4() },
        uBlob: { value: Array.from({ length: 5 }, () => new THREE.Vector4()) },
        uBlobI: { value: [0, 0, 0, 0, 0] }, uLens: { value: 0 },
        uRimX: { value: new THREE.Vector4() }, uGlowRamp: { value: new THREE.Vector2() }, uRimBot: { value: 0 },
        uPoolCol: { value: new THREE.Vector3() },
      },
      transparent: true, depthTest: false, depthWrite: false,
      blending: THREE.CustomBlending, blendEquation: THREE.AddEquation,
      blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    });
    const mesh = new THREE.Mesh(quad, mat);
    mesh.frustumCulled = false;
    return mesh;
  }

  // Read every glass element's box, radius and depth from the DOM.
  function measure() {
    panes = [];
    let order = 0;
    for (const el of stage.querySelectorAll('[data-glass]')) {
      const mat = MATERIALS[el.dataset.glass];
      if (!mat) continue;
      const r = el.getBoundingClientRect();
      if (r.width < 1 || r.height < 1) continue;
      const scale = r.width / (el.offsetWidth || r.width);
      const cs = getComputedStyle(el);
      const radius = parseRadius(cs.borderTopLeftRadius, el.offsetWidth, el.offsetHeight) * scale;
      let level = 1;
      for (let a = el.parentElement; a && a !== stage; a = a.parentElement) if (a.hasAttribute('data-glass')) level += 1;
      panes.push({ el, mat, level, order: order++, x: r.left, y: r.top, w: r.width, h: r.height, radius, scale });
    }

    const readVar = (cs, name) => parseFloat(cs.getPropertyValue(name)) || 0;
    sparks = [];
    for (const el of stage.querySelectorAll('[data-sparkle]')) {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      const scale = r.width / (el.offsetWidth || r.width || 1);
      sparks.push({ x: r.left + r.width / 2, y: r.top + r.height / 2, s: readVar(cs, '--s') * scale, a: readVar(cs, '--a') });
    }
    // A flare inside a pane is drawn right after that pane's level, under the
    // panes it holds; one outside every pane goes on top of everything.
    flares = [];
    for (const el of stage.querySelectorAll('[data-flare]')) {
      const cs = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      const st = stage.getBoundingClientRect();
      const scale = st.width / (stage.offsetWidth || st.width);
      const box = (el.offsetParent || stage).getBoundingClientRect();
      let level = 0;
      for (let a = el.parentElement; a && a !== stage; a = a.parentElement) if (a.hasAttribute('data-glass')) level += 1;
      flares.push({
        level,
        x: r.left + r.width / 2, y: r.top + r.height / 2,
        rx: readVar(cs, '--rx') * scale, ry: readVar(cs, '--ry') * scale,
        rot: (readVar(cs, '--rot') * Math.PI) / 180, a: readVar(cs, '--a'),
        clip: cs.getPropertyValue('--clip').trim() ? box.top + readVar(cs, '--clip') * scale : 0,
      });
    }
  }

  function updatePane(p) {
    let mesh = meshes.get(p.el);
    if (!mesh) { mesh = makePaneMesh(); meshes.set(p.el, mesh); }
    const m = p.mat;
    const u = mesh.material.uniforms;
    const sc = p.scale * dpr;
    const hw = (p.w / 2) * dpr, hh = (p.h / 2) * dpr;
    u.uRes.value.set(width, height);
    u.uRect.value.set((p.x + p.w / 2) * dpr, (p.y + p.h / 2) * dpr, hw, hh);
    const margin = Math.max(3, m.shadow > 0 ? m.shadowSize * 2.8 : 0, m.halo > 0 ? m.haloSize * 3.8 : 0, m.dark > 0 ? 5 : 0);
    u.uMargin.value = margin * sc;
    u.uGeom.value.set(p.radius * dpr, m.bevel, m.inset, sc);
    u.uOptics.value.set(m.refract, m.blur, m.chroma, m.kind);
    u.uOverTop.value.copy(rgba(m.overTop));
    u.uOverBot.value.copy(rgba(m.overBot));
    const designH = p.h / p.scale;
    let r0, r1;
    if (Array.isArray(m.range)) [r0, r1] = m.range;
    else [r0, r1] = m.range.px.map((v) => v / designH);
    const cut = typeof m.glossCut === 'object' ? m.glossCut.px / designH : m.glossCut;
    u.uOverRng.value.set(r0, r1, m.band, m.sat);
    u.uLight.value.set(m.rimO, m.rimI, m.spec, m.fres);
    u.uGloss.value.set(m.gloss, m.glow, cut, m.sheen);
    const gc = rgba(m.glowCol);
    u.uGlowCol.value.set(gc.x, gc.y, gc.z, m.rimTint);
    const sh = rgba(m.sheenCol);
    u.uSheenCol.value.set(sh.x, sh.y, sh.z);
    u.uOuter.value.set(m.shadow, m.shadowSize, m.halo, m.dark);
    u.uRefractDir.value = refractOverride ?? m.refractDir;
    u.uRefractPow.value = m.refractPow;
    u.uOverH.value.set(m.hfade[0], m.hfade[1], m.hfade[2], 0);
    const edge = m.edge || [0, m.sheen, 0, 4];
    u.uEdge.value.set(edge[0], edge[1], edge[2], edge[3]);
    u.uExtra.value.set(m.specPow, m.rimIFlat, m.haloSize, m.glowStart ?? m.inset);
    const pools = m.pools || [];
    for (let i = 0; i < 5; i++) {
      const b = pools[i] || [0.5, 0.5, 1, 1, 0];
      u.uBlob.value[i].set(b[0], b[1], b[2], b[3]);
      u.uBlobI.value[i] = b[4];
    }
    u.uLens.value = m.lens;
    u.uRimX.value.set(m.rimTop[0], m.rimTop[1], m.rimIFlatBot ?? m.rimIFlat, m.glowLen);
    u.uGlowRamp.value.set(m.glowRamp[0], m.glowRamp[1]);
    u.uRimBot.value = m.rimBot;
    const pc = rgba(m.poolCol || m.sheenCol);
    u.uPoolCol.value.set(pc.x, pc.y, pc.z);
    const s = state.get(p.el) || {};
    u.uState.value.set(s.hover ? 1 : 0, s.focus ? 1 : 0, 0, 0);
    mesh.renderOrder = p.order;
    return mesh;
  }

  function blurPass(src, srcW, srcH, dst, dstW, dstH, dir, sigma) {
    const u = blurMat.uniforms;
    u.tInput.value = src.texture;
    u.uInRes.value.set(srcW, srcH);
    u.uOutRes.value.set(dstW, dstH);
    u.uDir.value.set(dir[0], dir[1]);
    u.uSigma.value = sigma;
    renderer.setRenderTarget(dst);
    renderer.render(blurMesh, cam);
  }

  // Gaussian pyramid of a finished layer: ~2.5 px, ~8 px and ~20 px.
  function buildPyramid(src) {
    const w = width, h = height;
    const w2 = pyr.b2.width, h2 = pyr.b2.height, w4 = pyr.b3.width, h4 = pyr.b3.height;
    const k = dpr;
    blurPass(src, w, h, pyr.t1, w, h, [1, 0], 2.5 * k);
    blurPass(pyr.t1, w, h, pyr.b1, w, h, [0, 1], 2.5 * k);
    blurPass(pyr.b1, w, h, pyr.t2, w2, h2, [1, 0], 7.6 * k);
    blurPass(pyr.t2, w2, h2, pyr.b2, w2, h2, [0, 1], 3.8 * k);
    blurPass(pyr.b2, w2, h2, pyr.t3, w4, h4, [1, 0], 9.2 * k);
    blurPass(pyr.t3, w4, h4, pyr.b3, w4, h4, [0, 1], 4.6 * k);
  }

  function coverRect() {
    const img = bgTexture.image;
    const vw = width, vh = height;
    const s = Math.max(vw / img.width, vh / img.height);
    const w = img.width * s, h = img.height * s;
    return [(vw - w) / 2, (vh - h) / 2, w, h];
  }

  function render() {
    raf = 0;
    if (disposed || !bgTexture) return;
    resize();
    measure();

    // Layer 0: the wallpaper (or checkerboard), cover-fitted like the CSS background.
    bgMat.uniforms.uRes.value.set(width, height);
    bgMat.uniforms.uCover.value.set(...coverRect());
    renderer.setRenderTarget(layers[0]);
    renderer.render(bgMesh, cam);

    const visible = panes.filter((p) => !p.mat.hoverOnly || (state.get(p.el) || {}).hover);
    const maxLevel = visible.reduce((m, p) => Math.max(m, p.level), 0);
    let src = layers[0];
    let dst = layers[1];
    for (let level = 1; level <= maxLevel; level++) {
      buildPyramid(src);
      copyMat.uniforms.tInput.value = src.texture;
      copyMat.uniforms.uRes.value.set(width, height);
      renderer.setRenderTarget(dst);
      renderer.render(copyMesh, cam);

      const scene = new THREE.Scene();
      for (const p of visible) {
        if (p.level !== level) continue;
        const mesh = updatePane(p);
        const u = mesh.material.uniforms;
        u.tSrc.value = src.texture;
        u.tB1.value = pyr.b1.texture;
        u.tB2.value = pyr.b2.texture;
        u.tB3.value = pyr.b3.texture;
        scene.add(mesh);
      }
      renderer.render(scene, cam);
      [src, dst] = [dst, src];

      // Light that lives inside this level's glass, under the next level.
      if (flares.some((f) => f.level === level)) {
        setLights(src, flares.filter((f) => f.level === level), [], 0);
        renderer.setRenderTarget(dst);
        renderer.render(presentMesh, cam);
        [src, dst] = [dst, src];
      }
    }

    // Present: copy to the canvas with the top-level flares, the glints and a
    // little dithering.
    setLights(src, flares.filter((f) => f.level === 0 || f.level > maxLevel), sparks, 1);
    renderer.setRenderTarget(null);
    renderer.render(presentMesh, cam);
  }

  function setLights(input, fl, sp, dither) {
    const pu = presentMat.uniforms;
    pu.tInput.value = input.texture;
    pu.uRes.value.set(width, height);
    pu.uDither.value = dither;
    pu.uSparkN.value = Math.min(sp.length, MAX_SPARKS);
    sp.slice(0, MAX_SPARKS).forEach((s, i) => pu.uSpark.value[i].set(s.x * dpr, s.y * dpr, s.s * dpr, s.a));
    pu.uFlareN.value = Math.min(fl.length, MAX_FLARES);
    fl.slice(0, MAX_FLARES).forEach((f, i) => {
      pu.uFlareA.value[i].set(f.x * dpr, f.y * dpr, f.rx * dpr, f.ry * dpr);
      pu.uFlareB.value[i].set(f.rot, f.a, f.clip * dpr, 1.5 * dpr);
    });
  }

  function requestRender() {
    if (!raf && !disposed) raf = requestAnimationFrame(render);
  }

  // Hover and focus states feed the shader (and reveal hover-only panes).
  const glassOf = (node) => (node && node.closest ? node.closest('[data-glass]') : null);
  function setState(el, key, on) {
    if (!el) return;
    const s = state.get(el) || {};
    if (!!s[key] === on) return;
    s[key] = on;
    state.set(el, s);
    requestRender();
  }
  const onOver = (e) => { const el = glassOf(e.target); if (el && el.tagName !== 'SPAN') setState(el, 'hover', true); };
  const onOut = (e) => {
    const el = glassOf(e.target);
    if (el && !el.contains(e.relatedTarget)) setState(el, 'hover', false);
  };
  const onFocusIn = (e) => setState(glassOf(e.target), 'focus', true);
  const onFocusOut = (e) => setState(glassOf(e.target), 'focus', false);
  stage.addEventListener('pointerover', onOver);
  stage.addEventListener('pointerout', onOut);
  stage.addEventListener('focusin', onFocusIn);
  stage.addEventListener('focusout', onFocusOut);
  window.addEventListener('resize', requestRender);

  await setBackground(bgUrl);

  return {
    renderer,
    renderNow() { if (raf) { cancelAnimationFrame(raf); raf = 0; } render(); },
    requestRender,
    async setBackground(url) { await setBackground(url); requestRender(); },
    dispose() {
      disposed = true;
      if (raf) cancelAnimationFrame(raf);
      stage.removeEventListener('pointerover', onOver);
      stage.removeEventListener('pointerout', onOut);
      stage.removeEventListener('focusin', onFocusIn);
      stage.removeEventListener('focusout', onFocusOut);
      window.removeEventListener('resize', requestRender);
    },
  };
}
