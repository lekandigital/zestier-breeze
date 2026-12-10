// Live-refraction glass renderer (Three.js, WebGL2).
//
// The page layout is plain HTML. Every element with a data-glass attribute is a
// glass surface; this module reads their boxes and draws the glass into one
// full-viewport canvas that sits behind the HTML content.
//
// Glass is rendered in levels so nested glass refracts the glass beneath it:
//   level 0   the backdrop (wallpaper or checkerboard), drawn "cover"
//   level n   copy of level n-1 + every surface whose glass-nesting depth is n,
//             each sampling level n-1 (sharp + a Gaussian blur pyramid) through
//             its own refraction field
// Bubbles are drawn last; a light pass adds sun flares and sparkles.
import * as THREE from '../vendor/three-0.180.0/build/three.module.min.js';
import { materialFor } from './materials.js';
import { LIGHTS, LIGHT_TINT } from './lights.js';
import { GRADE } from './grade.js';

const STAGE_W = 1535;
const QUERY = new URLSearchParams(location.search);
const RAW_LEVEL = Number(QUERY.get('raw') || 0);       // debug: show raw see-through for one level
const NO_LIGHTS = QUERY.get('lights') === '0';
const NO_GRADE = QUERY.get('grade') === '0';                // debug: the wallpaper without its colour grade

let blankGrid = null;
const uniformSteps = (n) => Array.from({ length: n }, (_, i) => (n > 1 ? i / (n - 1) : 0));
function gridTexture(grid) {
  if (!grid) {
    blankGrid ??= Object.assign(new THREE.DataTexture(new Float32Array(4), 1, 1, THREE.RGBAFormat, THREE.FloatType), { needsUpdate: true });
    return blankGrid;
  }
  const { nx, ny } = grid, w = Math.max(nx, ny);
  const d = new Float32Array(w * (ny + 1) * 4);
  grid.c.forEach((c, k) => d.set([c[0], c[1], c[2], 1], ((k / nx | 0) * w + (k % nx)) * 4));
  const px = grid.px || uniformSteps(nx), py = grid.py || uniformSteps(ny);
  for (let i = 0; i < w; i++) d.set([px[Math.min(i, nx - 1)], py[Math.min(i, ny - 1)], 0, 1], (ny * w + i) * 4);
  const tex = new THREE.DataTexture(d, w, ny + 1, THREE.RGBAFormat, THREE.FloatType);
  tex.minFilter = tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}
// the wallpaper's colour grade (js/grade.js) as a small linear-filtered texture
function gradeTexture() {
  const { nx, ny, g } = GRADE;
  const d = new Uint16Array(nx * ny * 4), h = THREE.DataUtils.toHalfFloat;
  for (let k = 0; k < nx * ny; k++) d.set([h(g[3 * k]), h(g[3 * k + 1]), h(g[3 * k + 2]), h(1)], k * 4);
  const tex = new THREE.DataTexture(d, nx, ny, THREE.RGBAFormat, THREE.HalfFloatType);   // half floats filter everywhere
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}
const STAGE_H = 1024;

// ---------------------------------------------------------------- shaders
const FULLSCREEN_VS = /* glsl */`
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const BACKDROP_FS = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tImg;
uniform vec2 uImg;      // image size (px)
uniform vec2 uView;     // viewport (CSS px)
uniform sampler2D tGrade;   // colour grade: RGB gain per grid point (js/grade.js), bilinear
uniform vec3 uGrade;        // grid nx, ny, on/off
void main() {
  // "cover" fit, top-left origin
  vec2 p = vec2(vUv.x, 1.0 - vUv.y) * uView;
  float s = max(uView.x / uImg.x, uView.y / uImg.y);
  vec2 size = uImg * s;
  vec2 o = (uView - size) * 0.5;
  vec2 t = (p - o) / size;
  vec3 c = texture2D(tImg, vec2(t.x, 1.0 - t.y)).rgb;
  if (uGrade.z > 0.5) {
    vec2 g = (clamp(t, 0.0, 1.0) * (uGrade.xy - 1.0) + 0.5) / uGrade.xy;
    c *= texture2D(tGrade, g).rgb;
  }
  gl_FragColor = vec4(c, 1.0);
}`;

const COPY_FS = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tSrc;
uniform float uDither;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  vec3 c = texture2D(tSrc, vUv).rgb;
  c += (hash(gl_FragCoord.xy) - 0.5) / 255.0 * uDither;
  gl_FragColor = vec4(c, 1.0);
}`;

// the uncovered wallpaper below the horizon is slightly out of focus (depth of field), like the mockup's
// foreground grass; the glass still refracts the sharp image. Mixes the sharp level with the blur pyramid.
const DOF_FS = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tSrc, tB1, tB2;
uniform vec2 uImg, uView;
uniform vec3 uHz;       // horizon in image px: y = x0 + x1 * x + x2 * x^2
uniform float uDof;     // blur level at full depth (1 ~ 2 px, 2 ~ 6 px)
void main() {
  vec2 p = vec2(vUv.x, 1.0 - vUv.y) * uView;
  float s = max(uView.x / uImg.x, uView.y / uImg.y);
  vec2 q = (p - (uView - uImg * s) * 0.5) / s;          // image px ("cover" fit, as the backdrop)
  float hz = uHz.x + (uHz.y + uHz.z * q.x) * q.x;
  float lvl = uDof * smoothstep(hz - 20.0, hz + 40.0, q.y);
  vec3 c0 = texture2D(tSrc, vUv).rgb, c1 = texture2D(tB1, vUv).rgb, c2 = texture2D(tB2, vUv).rgb;
  gl_FragColor = vec4(lvl <= 1.0 ? mix(c0, c1, lvl) : mix(c1, c2, lvl - 1.0), 1.0);
}`;

// exact 2x2 box downsample (bilinear tap in the middle of each 2x2 block)
const DOWN_FS = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tSrc;
void main() { gl_FragColor = vec4(texture2D(tSrc, vUv).rgb, 1.0); }`;

const BLUR_FS = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tSrc;
uniform vec2 uStep;     // one texel along the blur direction
uniform float uSigma;   // in texels
void main() {
  vec3 acc = texture2D(tSrc, vUv).rgb;
  float wsum = 1.0;
  float k = -0.5 / (uSigma * uSigma);
  for (int i = 1; i <= 40; i++) {
    float fi = float(i);
    if (fi > uSigma * 3.0 + 1.0) break;
    float w = exp(fi * fi * k);
    acc += (texture2D(tSrc, vUv + uStep * fi).rgb + texture2D(tSrc, vUv - uStep * fi).rgb) * w;
    wsum += 2.0 * w;
  }
  gl_FragColor = vec4(acc / wsum, 1.0);
}`;

const GLASS_VS = /* glsl */`
uniform vec4 uQuad;     // quad (CSS px, top-left origin): x, y, w, h
uniform vec2 uView;
varying vec2 vP;
void main() {
  vec2 l = vec2(position.x + 0.5, 0.5 - position.y);
  vP = uQuad.xy + l * uQuad.zw;
  gl_Position = vec4(vP.x / uView.x * 2.0 - 1.0, 1.0 - vP.y / uView.y * 2.0, 0.0, 1.0);
}`;

const GLASS_FS = /* glsl */`
precision highp float;
varying vec2 vP;
uniform sampler2D tSrc, tB1, tB2, tB3, tB4;
uniform vec2 uView;     // viewport, CSS px
uniform vec2 uStage;    // stage origin, CSS px
uniform float uS;       // CSS px per stage px
uniform float uDpr;
uniform vec4 uRect;     // surface box, CSS px
uniform float uR;       // corner radius, CSS px
uniform int uShape;     // 0 rounded box, 1 sphere (bubble), 2 solid orb
uniform vec4 uOrb[6];   // orb look: top rgb + gradient start, bottom rgb + end, crescent (r, w, angle, k),
                        // inner line (r, w, top, bottom), its rgb + outline start, outline rgb + strength

uniform float uBlur, uBevel, uRefr, uRefrPow, uLens, uChroma, uSat, uBright;
uniform vec3 uTint;
uniform vec4 uFrostTop, uFrostBot, uFillTop, uFillMid, uFillBot;
uniform float uFillMidPos;
uniform vec4 uGloss; uniform vec3 uGlossColor;
uniform vec4 uEdgeGlow; uniform vec3 uEdgeColor;
uniform vec4 uRimO, uRimI; uniform float uRimIW; uniform vec3 uRimColor; uniform float uRing;
uniform vec3 uBand;          // clear band between the rim lines: mix back to the see-through colour (top, bottom, sides)
uniform vec4 uOutline; uniform vec3 uOutlineColor, uGlowColor;
uniform vec4 uSpec;
uniform vec4 uSpots[4]; uniform vec3 uSpotColor;
uniform sampler2D tRim;      // rim profiles: texel (k, side * M + m) = (B.rgb, A) at t = t0 + k   (js/rims.js)
uniform vec4 uRimLUT;        // x: profiles per side (0 = off), y: texels per profile, z: t0, w: tmax (where the body takes over)
uniform float uHover;
uniform sampler2D tBub;      // bubble look (js/bubbles.js): texel (angle, radius) = (B.rgb, A), linear, wraps in angle
uniform vec4 uBub;           // radial texels, angular texels, outer radius (x R), on
uniform float uRaw;          // 1 = show only what the glass sees (used to fit body fields)
uniform vec3 uT;             // transmission (multiplies what is seen through)
uniform vec2 uGridN;         // body light field: nx, ny control points (0 = none), at most 32 x 32
uniform sampler2D tGrid;     // texel (i, j < ny): additive light at control point (i, j);
                             // texel (i, ny): r = column position i, g = row position i (0..1, ascending)

// position (0..1) -> fractional control-point index along one axis (c = 0: columns, 1: rows)
float gridIndex(float v, int c, float n) {
  float idx = 0.0;
  int row = int(uGridN.y);
  for (int i = 0; i < 31; i++) {
    if (float(i + 1) >= n) break;
    float a = texelFetch(tGrid, ivec2(i, row), 0)[c], b = texelFetch(tGrid, ivec2(i + 1, row), 0)[c];
    idx += clamp((v - a) / max(b - a, 1e-5), 0.0, 1.0);
  }
  return idx;
}
vec3 bodyField(vec2 rel) {
  vec2 gi = vec2(gridIndex(rel.x, 0, uGridN.x), gridIndex(rel.y, 1, uGridN.y));
  // only control points within 3 cells matter (weights below 4e-6 beyond)
  int i0 = max(int(gi.x) - 3, 0), i1 = min(int(gi.x) + 4, int(uGridN.x) - 1);
  int j0 = max(int(gi.y) - 3, 0), j1 = min(int(gi.y) + 4, int(uGridN.y) - 1);
  vec3 acc = vec3(0.0); float ws = 0.0;
  for (int j = j0; j <= j1; j++) {
    for (int i = i0; i <= i1; i++) {
      vec2 dd = gi - vec2(float(i), float(j));
      float w = exp(-dot(dd, dd) * 1.39);   // sigma 0.6 cells
      acc += texelFetch(tGrid, ivec2(i, j), 0).rgb * w; ws += w;
    }
  }
  return acc / max(ws, 1e-5);
}

vec2 toUV(vec2 p) { return vec2(p.x / uView.x, 1.0 - p.y / uView.y); }

vec3 sampleLevel(vec2 p, float lvl) {
  vec2 uv = toUV(p);
  vec3 c0, c1; float f;
  if (lvl <= 1.0)      { c0 = texture2D(tSrc, uv).rgb; c1 = texture2D(tB1, uv).rgb; f = lvl; }
  else if (lvl <= 2.0) { c0 = texture2D(tB1, uv).rgb;  c1 = texture2D(tB2, uv).rgb; f = lvl - 1.0; }
  else if (lvl <= 3.0) { c0 = texture2D(tB2, uv).rgb;  c1 = texture2D(tB3, uv).rgb; f = lvl - 2.0; }
  else                 { c0 = texture2D(tB3, uv).rgb;  c1 = texture2D(tB4, uv).rgb; f = clamp(lvl - 3.0, 0.0, 1.0); }
  return mix(c0, c1, f);
}

float sdBox(vec2 p, vec2 b, float r) {
  vec2 q = abs(p) - b + r;
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}
vec2 gradBox(vec2 p, vec2 b, float r) {
  vec2 q = abs(p) - b + r;
  vec2 s = vec2(p.x < 0.0 ? -1.0 : 1.0, p.y < 0.0 ? -1.0 : 1.0);
  if (q.x > 0.0 && q.y > 0.0) return s * normalize(q);
  return q.x > q.y ? vec2(s.x, 0.0) : vec2(0.0, s.y);
}
// coverage of the band [a, b] (stage px from the edge) by a pixel of width pw centred at t
float band(float t, float a, float b, float pw) {
  return clamp((min(t + 0.5 * pw, b) - max(t - 0.5 * pw, a)) / pw, 0.0, 1.0);
}
// rim profile at distance t (stage px, + inside) for outward normal g, at relative position rel in the box:
// returns (B.rgb, A). Each side has M profiles along its length (start, ..., end), blended linearly.
vec4 rimProfile(float t, vec2 g, vec2 rel) {
  float f = clamp(t - uRimLUT.z, 0.0, uRimLUT.y - 1.001);
  int k = int(f); float fr = f - float(k);
  int M = max(int(uRimLUT.x + 0.5), 1);
  vec4 w = vec4(max(-g.y, 0.0), max(g.y, 0.0), max(-g.x, 0.0), max(g.x, 0.0));
  w *= w;
  w /= max(w.x + w.y + w.z + w.w, 1e-6);
  vec4 r = vec4(0.0);
  for (int side = 0; side < 4; side++) {
    if (w[side] <= 0.0) continue;
    float u = (side < 2 ? rel.x : rel.y) * float(M - 1);
    int m0 = clamp(int(floor(u)), 0, max(M - 2, 0));
    int m1 = min(m0 + 1, M - 1);
    float fm = clamp(u - float(m0), 0.0, 1.0);
    vec4 a = mix(texelFetch(tRim, ivec2(k, side * M + m0), 0), texelFetch(tRim, ivec2(k + 1, side * M + m0), 0), fr);
    vec4 b = mix(texelFetch(tRim, ivec2(k, side * M + m1), 0), texelFetch(tRim, ivec2(k + 1, side * M + m1), 0), fr);
    r += w[side] * mix(a, b, fm);
  }
  return r;
}
// weight a per-side parameter (top, bottom, sides) by the outward normal
float sideMix(vec3 v, vec2 g) {
  float wt = max(-g.y, 0.0), wb = max(g.y, 0.0), ws = abs(g.x);
  return (v.x * wt + v.y * wb + v.z * ws) / max(wt + wb + ws, 1e-4);
}

vec4 sphere(vec2 p, vec2 hb) {
  float R = hb.x;
  vec2 q = p / R;
  float rr = length(q);
  float pw = 1.0 / (R * uDpr);
  float cover = clamp((1.0 - rr) / pw + 0.5, 0.0, 1.0);
  bool lut = uBub.w > 0.5;
  if (lut ? rr >= uBub.z : cover <= 0.0) return lut ? vec4(0.0, 0.0, 0.0, 1.0) : vec4(0.0);
  float z = sqrt(max(1.0 - rr * rr, 0.0));
  // refraction through a ball: strong pull toward the centre near the rim (magnified, inverted edge)
  vec2 off = -q * R * uRefr * (1.0 - z);
  vec3 col = sampleLevel(vP + off, uBlur);
  if (uRaw > 0.5) return lut ? vec4(col * cover, 1.0 - cover) : vec4(col, 1.0) * cover;
  if (lut) {
    // fitted look: A * (what the ball shows) + B, polar texture; beyond the edge it acts on the backdrop
    // (blend: result = src.rgb + src.a * dst)
    vec2 uv = vec2(atan(q.y, q.x) / 6.2831853 + 0.5, (rr / uBub.z * (uBub.x - 1.0) + 0.5) / uBub.x);
    vec4 ab = texture2D(tBub, uv);
    return vec4(ab.rgb + cover * ab.a * col, (1.0 - cover) * ab.a);
  }
  col *= uTint;
  // solid body for the blue orb
  vec3 fill = mix(uFillTop.rgb, uFillBot.rgb, smoothstep(-0.95, 0.05, q.y));
  col = mix(col, fill, uFillMid.a);
  // light passing through brightens the lower right of the interior
  col += uEdgeGlow.x * smoothstep(0.1, 0.9, dot(q, vec2(0.55, 0.83))) * (1.0 - smoothstep(0.8, 1.0, rr));
  // milky Fresnel sheen: the film reflects the bright sky more toward the rim (and on the upper half)
  float fr = pow(smoothstep(0.15, 0.97, rr), max(uEdgeGlow.z, 0.1)) * (1.0 + uEdgeGlow.w * (-q.y));
  col = mix(col, uRimColor, clamp(uEdgeGlow.y * fr, 0.0, 1.0));
  // thin soap-film edge: a darker blue line right at the rim (stronger on the sides); rimO.w scales its width
  float e1 = 1.0 - 0.03 * uRimO.w;
  float edge = smoothstep(1.0 - 0.16 * uRimO.w, e1, rr) * (1.0 - 0.5 * smoothstep(e1, 1.0, rr));
  col = mix(col, uOutlineColor, clamp(edge * uRimO.y * (1.0 - uRimO.z * abs(q.y)), 0.0, 1.0));
  // light line just inside the edge: rimI = strength (top, bottom, sides), radius; rimIW = width (x R)
  col = mix(col, uRimColor, clamp(exp(-pow((rr - uRimI.w) / max(uRimIW, 1e-3), 2.0)) * sideMix(uRimI.xyz, q / max(rr, 1e-4)), 0.0, 1.0));
  // light caustic crescent inside the lower rim
  float caustic = exp(-pow((rr - 0.80) / 0.08, 2.0)) * smoothstep(-0.3, 0.7, q.y - 0.3 * q.x);
  col = mix(col, uRimColor, clamp(caustic * uRimO.x, 0.0, 1.0));
  // window reflections: a big soft one up and to the right, small ones around the rim
  float big = exp(-pow(length((q - vec2(0.28, -0.52)) * vec2(1.0, 1.3)) / max(uSpec.w, 0.01), 2.0));
  float sp = smoothstep(0.2, 0.08, length((q - vec2(0.36, -0.58)) * vec2(1.0, 1.25)));
  sp += 0.8 * smoothstep(0.09, 0.03, length(q - vec2(-0.52, -0.36)));
  sp += 0.7 * smoothstep(0.11, 0.04, length(q - vec2(-0.40, 0.62)));
  sp += 0.55 * smoothstep(0.09, 0.03, length(q - vec2(0.50, 0.55)));
  // crescent along the top (orb)
  float ang = atan(q.y, q.x);
  float cres = exp(-pow((rr - 0.80) / 0.09, 2.0)) * smoothstep(-2.35, -1.9, ang) * (1.0 - smoothstep(-1.2, -0.75, ang));
  col = mix(col, uSpotColor, clamp(sp * uSpec.x + cres * uSpec.y + big * uSpec.z, 0.0, 1.0));
  return vec4(col, 1.0) * cover;
}

// solid glossy orb (the blue ball by the bell): vertical gradient, top crescent, a light line inside the edge
// and a dark outline. The numbers were fitted to the mockup (materials.js).
vec4 orb(vec2 p, vec2 hb) {
  float R = hb.x;
  vec2 q = p / R;
  float rr = length(q);
  float cover = clamp((1.0 - rr) * R * uDpr + 0.5, 0.0, 1.0);
  if (cover <= 0.0) return vec4(0.0);
  vec3 col = mix(uOrb[0].rgb, uOrb[1].rgb, smoothstep(uOrb[0].w, uOrb[1].w, q.y));
  float a = atan(q.y, q.x) + 1.5707963;
  float c = exp(-pow((rr - uOrb[2].x) / uOrb[2].y, 2.0)) * exp(-pow(a / uOrb[2].z, 2.0));
  col = mix(col, vec3(1.0), clamp(uOrb[2].w * c, 0.0, 1.0));
  float l = exp(-pow((rr - uOrb[3].x) / uOrb[3].y, 2.0)) * mix(uOrb[3].z, uOrb[3].w, q.y * 0.5 + 0.5);
  col = mix(col, uOrb[4].rgb, clamp(l, 0.0, 1.0));
  col = mix(col, uOrb[5].rgb, clamp(uOrb[5].w * smoothstep(uOrb[4].w, 1.0, rr), 0.0, 1.0));
  return vec4(col, 1.0) * cover;
}

void main() {
  vec2 hb = uRect.zw * 0.5;
  vec2 c = uRect.xy + hb;
  vec2 p = vP - c;
  if (uShape == 1) { gl_FragColor = sphere(p, hb); return; }
  if (uShape == 2) { gl_FragColor = orb(p, hb); return; }

  float K = uS;                    // CSS px per stage px
  float pw = 1.0 / (uS * uDpr);    // one device pixel, in stage px
  float r = min(uR, min(hb.x, hb.y));
  float d = sdBox(p, hb, r) / K;   // stage px, negative inside
  vec2 g = gradBox(p, hb, r);
  float t = -d;
  float cover = clamp(0.5 - d / pw, 0.0, 1.0);
  bool lut = uRimLUT.x > 0.5;
  vec2 rel = clamp((vP - uRect.xy) / uRect.zw, 0.0, 1.0);

  // ---- fitted rim profile: outside the edge it tints whatever is already there (a sibling's tint
  // included), blended as  out = src.rgb + dst * src.a,  i.e.  A * dst + B, faded in over the reach's first 3 px
  if (lut && t < 0.0) {
    if (t < uRimLUT.z || uRaw > 0.5) { gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0); return; }
    vec4 rb = rimProfile(t, g, rel);
    float a = clamp((t - uRimLUT.z) / 3.0, 0.0, 1.0);
    gl_FragColor = vec4(rb.rgb * a, rb.a * a + 1.0 - a);
    return;
  }

  // ---- outside: thin dark contour + soft glow
  float dOut = max(d, 0.0);
  float aLine = uOutline.x * band(-d, -uOutline.y, 0.0, pw);
  float aGlow = uOutline.z * exp(-dOut / max(uOutline.w, 0.01)) * step(0.0, d);
  vec4 outside = vec4(uGlowColor, 1.0) * aGlow;
  outside = vec4(uOutlineColor, 1.0) * aLine + outside * (1.0 - aLine);
  if (cover <= 0.0) { gl_FragColor = outside; return; }

  // ---- bevel geometry
  float B = max(uBevel, 0.001);
  float u = clamp(1.0 - t / B, 0.0, 1.0);          // 1 at the edge, 0 where the top is flat
  float slope = u / sqrt(max(1.0 - u * u, 0.03));  // quarter-circle profile
  vec3 n = normalize(vec3(g * slope, 1.0));

  // ---- refraction: the bevel pulls the backdrop in from the centre side
  vec2 off = -g * uRefr * pow(u, uRefrPow) * K;
  off -= p * uLens;
  vec2 sp = vP + off;
  vec3 col;
  if (uChroma > 0.0) {
    col.r = sampleLevel(sp + off * uChroma, uBlur).r;
    col.g = sampleLevel(sp, uBlur).g;
    col.b = sampleLevel(sp - off * uChroma, uBlur).b;
  } else {
    col = sampleLevel(sp, uBlur);
  }

  vec3 seen = col;

  // ---- body
  float yRel = clamp((vP.y - uRect.y) / uRect.w, 0.0, 1.0);
  float xRel = clamp((vP.x - uRect.x) / uRect.z, 0.0, 1.0);
  if (uRaw > 0.5) { gl_FragColor = lut ? vec4(col, 0.0) : vec4(col, 1.0) * cover; return; }
  if (uGridN.x > 0.0) col = col * uT + bodyField(vec2(xRel, yRel));
  if (lut) {
    // rim lines, clear band and bevel light come from the fitted profile; the body takes over inside
    if (t < uRimLUT.w) {
      vec4 rb = rimProfile(t, g, rel);
      col = mix(rb.a * seen + rb.rgb, col, smoothstep(uRimLUT.w - 2.0, uRimLUT.w, t));
    }
    col += uHover * 0.06 * (1.0 - u);
    gl_FragColor = vec4(col, 0.0);   // replaces (see the blending of fitted surfaces)
    return;
  }
  float lum = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(lum), col, uSat) * uBright * uTint;
  vec4 frost = mix(uFrostTop, uFrostBot, yRel);
  col = mix(col, frost.rgb, frost.a);
  vec4 fill = yRel < uFillMidPos
    ? mix(uFillTop, uFillMid, yRel / uFillMidPos)
    : mix(uFillMid, uFillBot, (yRel - uFillMidPos) / (1.0 - uFillMidPos));
  col = mix(col, fill.rgb, fill.a);

  // top sheen
  float gl = uGloss.x * pow(clamp(1.0 - yRel / max(uGloss.y, 1e-3), 0.0, 1.0), uGloss.z);
  col = mix(col, uGlossColor, gl);

  // light caught just inside the rim (stronger along the bottom: Aero caustic)
  float eA = sideMix(vec3(uEdgeGlow.x, uEdgeGlow.y, uEdgeGlow.w), g);
  col = mix(col, uEdgeColor, clamp(eA * exp(-t / max(uEdgeGlow.z, 0.01)), 0.0, 1.0));

  // bevel specular (directional light)
  vec3 L = normalize(vec3(uSpec.z, uSpec.w, 0.35));
  vec3 H = normalize(L + vec3(0.0, 0.0, 1.0));
  col += uSpec.x * pow(max(dot(n, H), 0.0), max(uSpec.y, 1.0)) * step(0.001, u);

  // soft spots
  for (int i = 0; i < 4; i++) {
    vec4 s = uSpots[i];
    if (s.w > 0.0) {
      vec2 sc = uStage + s.xy * uS;
      float dd = length(vP - sc) / (s.z * uS);
      col += uSpotColor * s.w * exp(-dd * dd * 2.0);
    }
  }

  // ---- thin double rim: outer line | clear band | inner line | frosted body
  float aO = sideMix(uRimO.xyz, g);
  float aI = sideMix(uRimI.xyz, g);
  float aB = sideMix(uBand, g);
  float inBand = band(t, 0.0, uRimI.w, pw);
  col = mix(col, seen, clamp(inBand * aB, 0.0, 1.0));
  float lineO = band(t, 0.0, uRimO.w, pw);
  float lineI = band(t, uRimI.w, uRimI.w + uRimIW, pw);
  float seam = band(t, uRimI.w - 1.0, uRimI.w, pw);
  col *= 1.0 - uRing * clamp(seam * aI, 0.0, 1.0);
  col = mix(col, uRimColor, clamp(lineI * aI, 0.0, 1.0));
  col = mix(col, uRimColor, clamp(lineO * aO, 0.0, 1.0));
  col += uHover * 0.06 * (1.0 - u);

  vec4 inside = vec4(col, 1.0) * cover;
  gl_FragColor = inside + outside * (1.0 - cover);
}`;

// Light pass: sun glints, rays, sparkles and the edges of two huge off-screen
// bubbles, added on top of the finished glass. Each primitive is two vec4s:
//   A = (x, y, angle deg, length)   B = (width, intensity, mode, angle2 deg)
// modes: 0 glow, 1 core, 2 ray, 3 beam, 4 arc, 5 disc, 6 sparkle, 7 oval  (see js/lights.js)
const MAX_LIGHTS = 64;
const LIGHT_FS = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform vec2 uView, uStage;
uniform float uS;
uniform vec4 uLA[${MAX_LIGHTS}];
uniform vec4 uLB[${MAX_LIGHTS}];
uniform vec3 uLC[${MAX_LIGHTS}];
float angMask(float ang, float a0, float a1) {
  return clamp((ang - a0) / 8.0, 0.0, 1.0) * clamp((a1 - ang) / 8.0, 0.0, 1.0);
}
void main() {
  vec2 P = vec2(vUv.x, 1.0 - vUv.y) * uView;
  vec2 q = (P - uStage) / uS;            // stage px
  vec3 add = vec3(0.0);
  for (int i = 0; i < ${MAX_LIGHTS}; i++) {
    vec4 A = uLA[i], B = uLB[i];
    if (B.y <= 0.0) continue;
    vec2 d = q - A.xy;
    float r = length(d);
    int mode = int(B.z + 0.5);
    float v = 0.0;
    if (mode <= 1) {
      v = mode == 0 ? exp(-r / A.w) : exp(-r * r / (2.0 * B.x * B.x));
      if (B.w > 0.0) v *= clamp(q.y - B.w + 0.5, 0.0, 1.0);   // a2 > 0: only below y = a2
    } else if (mode == 2 || mode == 3) {
      float t = radians(A.z);
      float a = d.x * cos(t) + d.y * sin(t);
      float b = -d.x * sin(t) + d.y * cos(t);
      float w = B.x;
      if (mode == 2) {
        float along = a >= 0.0 ? exp(-a / A.w) : exp(-(a / w) * (a / w));
        v = along * exp(-(b / w) * (b / w));
      } else {
        float ww = w * (1.0 + max(a, 0.0) / A.w * 0.6);
        float along = a >= 0.0 ? exp(-a / A.w) : exp(-(a / 4.0) * (a / 4.0));
        v = along * exp(-(b / ww) * (b / ww));
      }
    } else if (mode == 4 || mode == 5) {
      float ang = degrees(atan(d.y, d.x));
      float m = angMask(ang, A.z, B.w);
      if (mode == 4) v = exp(-pow((r - A.w) / B.x, 2.0)) * m;
      else v = clamp((A.w - r) / 3.0 + 0.5, 0.0, 1.0) * exp(-max(A.w - r, 0.0) / B.x) * m;
    } else if (mode == 7) {
      float t = radians(A.z);
      float a = (d.x * cos(t) + d.y * sin(t)) / A.w;
      float b = (-d.x * sin(t) + d.y * cos(t)) / B.x;
      v = exp(-0.5 * (a * a + b * b));
    } else {
      float w = B.x;
      float star = exp(-abs(d.y) / (w * 0.15)) * exp(-abs(d.x) / w) + exp(-abs(d.x) / (w * 0.15)) * exp(-abs(d.y) / w);
      v = 0.6 * star + exp(-r * r / (w * w * 0.25));
    }
    add += uLC[i] * v;
  }
  // screen-blended over the frame (see the blend state below): 1 - (1 - light)(1 - frame)
  gl_FragColor = vec4(min(add, vec3(1.0)), 1.0);
}`;

// ---------------------------------------------------------------- helpers
function rtOpts(type) {
  return {
    type, format: THREE.RGBAFormat, depthBuffer: false, stencilBuffer: false,
    minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false,
    wrapS: THREE.ClampToEdgeWrapping, wrapT: THREE.ClampToEdgeWrapping,
  };
}
const vec4 = (a) => new THREE.Vector4(a[0] ?? 0, a[1] ?? 0, a[2] ?? 0, a[3] ?? 0);
const vec3 = (a) => new THREE.Vector3(a[0] ?? 0, a[1] ?? 0, a[2] ?? 0);

let blankRim = null;
function rimTexture(rim) {
  if (!rim) {
    blankRim ??= Object.assign(new THREE.DataTexture(new Float32Array(8), 2, 1, THREE.RGBAFormat, THREE.FloatType), { needsUpdate: true });
    return blankRim;
  }
  const tex = new THREE.DataTexture(new Float32Array(rim.d), rim.n, 4 * (rim.m || 1), THREE.RGBAFormat, THREE.FloatType);
  tex.minFilter = tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}

let blankBub = null;
function bubTexture(b) {
  if (!b) {
    blankBub ??= Object.assign(new THREE.DataTexture(new Uint16Array(4), 1, 1, THREE.RGBAFormat, THREE.HalfFloatType), { needsUpdate: true });
    return blankBub;
  }
  const d = new Uint16Array(b.d.length);
  for (let i = 0; i < d.length; i++) d[i] = THREE.DataUtils.toHalfFloat(b.d[i]);
  const tex = new THREE.DataTexture(d, b.nth, b.nr, THREE.RGBAFormat, THREE.HalfFloatType);
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.wrapS = THREE.RepeatWrapping;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}

function loadTexture(url) {
  return new Promise((resolve, reject) => {
    new THREE.TextureLoader().load(url, (tex) => {
      tex.colorSpace = THREE.NoColorSpace;
      tex.minFilter = THREE.LinearFilter;
      tex.magFilter = THREE.LinearFilter;
      tex.generateMipmaps = false;
      tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
      resolve(tex);
    }, undefined, reject);
  });
}

// ---------------------------------------------------------------- renderer
export async function createGlass({ canvas, stage, bgUrl }) {
  const renderer = new THREE.WebGLRenderer({
    canvas, antialias: false, alpha: false, depth: false, stencil: false,
    premultipliedAlpha: true, preserveDrawingBuffer: false, powerPreference: 'high-performance',
  });
  if (!renderer.capabilities.isWebGL2) throw new Error('WebGL2 required');
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;   // values are already sRGB; no conversions
  renderer.autoClear = false;
  const gl = renderer.getContext();
  const halfFloatOK = !!gl.getExtension('EXT_color_buffer_float') || !!gl.getExtension('EXT_color_buffer_half_float');
  const RT_TYPE = halfFloatOK ? THREE.HalfFloatType : THREE.UnsignedByteType;

  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const quadGeo = new THREE.PlaneGeometry(2, 2);
  const unitGeo = new THREE.PlaneGeometry(1, 1);

  function pass(fs, uniforms, blending = THREE.NoBlending) {
    const mat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VS, fragmentShader: fs, uniforms,
      depthTest: false, depthWrite: false, blending,
    });
    const scene = new THREE.Scene();
    scene.add(new THREE.Mesh(quadGeo, mat));
    return { mat, scene, u: uniforms };
  }
  const backdropPass = pass(BACKDROP_FS, { tImg: { value: null }, uImg: { value: new THREE.Vector2() }, uView: { value: new THREE.Vector2() },
    tGrade: { value: gradeTexture() }, uGrade: { value: new THREE.Vector3(GRADE.nx, GRADE.ny, 0) } });
  const copyPass = pass(COPY_FS, { tSrc: { value: null }, uDither: { value: 0 } });
  const dofPass = pass(DOF_FS, { tSrc: { value: null }, tB1: { value: null }, tB2: { value: null }, uImg: { value: new THREE.Vector2() },
    uView: { value: new THREE.Vector2() }, uHz: { value: new THREE.Vector3(643.4, 0.4393, -2.656e-4) }, uDof: { value: 0 } });
  const downPass = pass(DOWN_FS, { tSrc: { value: null } });
  const blurPass = pass(BLUR_FS, { tSrc: { value: null }, uStep: { value: new THREE.Vector2() }, uSigma: { value: 1 } });
  const MODES = { glow: 0, core: 1, ray: 2, beam: 3, arc: 4, disc: 5, spark: 6, oval: 7 };
  const lightPass = pass(LIGHT_FS, {
    uView: { value: new THREE.Vector2() }, uStage: { value: new THREE.Vector2() }, uS: { value: 1 },
    uLA: { value: Array.from({ length: MAX_LIGHTS }, (_, i) => { const l = LIGHTS[i]; return l ? new THREE.Vector4(l.x, l.y, l.a || 0, l.L || 10) : new THREE.Vector4(); }) },
    uLB: { value: Array.from({ length: MAX_LIGHTS }, (_, i) => { const l = LIGHTS[i]; return l ? new THREE.Vector4(l.w || 2, 1, MODES[l.mode], l.a2 || 0) : new THREE.Vector4(); }) },
    uLC: { value: Array.from({ length: MAX_LIGHTS }, (_, i) => { const l = LIGHTS[i]; const c = l ? (Array.isArray(l.I) ? l.I : [l.I, l.I, l.I]) : [0, 0, 0]; return vec3(c.map((v, k) => v * LIGHT_TINT[k])); }) },
  }, THREE.CustomBlending);
  Object.assign(lightPass.mat, {
    transparent: true, blendEquation: THREE.AddEquation,
    blendSrc: THREE.OneMinusDstColorFactor, blendDst: THREE.OneFactor,   // screen blend
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  });

  function run(p, target) {
    renderer.setRenderTarget(target);
    renderer.render(p.scene, camera);
  }

  // ---- surfaces
  const surfaces = [];
  const glassEls = [...stage.querySelectorAll('[data-glass]')];
  for (const el of glassEls) {
    const name = el.dataset.glass;
    const m = materialFor(name);
    let depth = 0;
    for (let a = el.parentElement; a && a !== stage; a = a.parentElement) if (a.hasAttribute('data-glass')) depth++;
    const level = m.shape >= 1 ? 99 : depth + 1;
    const spots = Array.from({ length: 4 }, (_, i) => vec4(m.spots[i] || [0, 0, 1, 0]));
    const uniforms = {
      tSrc: { value: null }, tB1: { value: null }, tB2: { value: null }, tB3: { value: null }, tB4: { value: null },
      uQuad: { value: new THREE.Vector4() }, uView: { value: new THREE.Vector2() }, uStage: { value: new THREE.Vector2() },
      uS: { value: 1 }, uDpr: { value: 1 }, uRect: { value: new THREE.Vector4() }, uR: { value: 0 }, uShape: { value: m.shape },
      uBlur: { value: m.blur }, uBevel: { value: m.bevel }, uRefr: { value: m.refr }, uRefrPow: { value: m.refrPow },
      uLens: { value: m.lens }, uChroma: { value: m.chroma }, uSat: { value: m.sat }, uBright: { value: m.bright },
      uTint: { value: vec3(m.tint) },
      uFrostTop: { value: vec4(m.frostTop) }, uFrostBot: { value: vec4(m.frostBot) },
      uFillTop: { value: vec4(m.fillTop) }, uFillMid: { value: vec4(m.fillMid) }, uFillBot: { value: vec4(m.fillBot) },
      uFillMidPos: { value: m.fillMidPos },
      uGloss: { value: vec4(m.gloss) }, uGlossColor: { value: vec3(m.glossColor) },
      uEdgeGlow: { value: vec4(m.edgeGlow) }, uEdgeColor: { value: vec3(m.edgeColor) },
      uRimO: { value: vec4(m.rimO) }, uRimI: { value: vec4(m.rimI) }, uRimIW: { value: m.rimIW },
      uRimColor: { value: vec3(m.rimColor) }, uRing: { value: m.ring }, uBand: { value: vec3(m.band) },
      uOutline: { value: vec4(m.outline) }, uOutlineColor: { value: vec3(m.outlineColor) }, uGlowColor: { value: vec3(m.glowColor) },
      uSpec: { value: vec4(m.spec) }, uSpots: { value: spots }, uSpotColor: { value: vec3(m.spotColor) },
      uHover: { value: 0 },
      uOrb: { value: Array.from({ length: 6 }, (_, i) => new THREE.Vector4(...(m.orb ? m.orb.slice(4 * i, 4 * i + 4) : [0, 0, 0, 0]))) },
      tBub: { value: bubTexture(m.bub) },
      uBub: { value: m.bub ? new THREE.Vector4(m.bub.nr, m.bub.nth, m.bub.rmax, 1) : new THREE.Vector4(2, 1, 1, 0) },
      uRaw: { value: RAW_LEVEL === level ? 1 : 0 },   // raw=99 shows what the bubbles see
      uT: { value: vec3(m.T) },
      uGridN: { value: new THREE.Vector2(m.grid ? m.grid.nx : 0, m.grid ? m.grid.ny : 0) },
      tGrid: { value: gridTexture(m.grid) },
      tRim: { value: rimTexture(m.rim) },
      uRimLUT: { value: m.rim ? new THREE.Vector4(m.rim.m || 1, m.rim.n, m.rim.t0, m.rim.tmax) : new THREE.Vector4(0, 2, 0, 0) },
    };
    // surfaces with fitted rims write  src.rgb + dst * src.a  (alpha 0 replaces, 1 keeps; see GLASS_FS);
    // the others are premultiplied 'over'
    const mat = new THREE.ShaderMaterial({
      vertexShader: GLASS_VS, fragmentShader: GLASS_FS, uniforms,
      depthTest: false, depthWrite: false, transparent: true,
      blending: THREE.CustomBlending, blendEquation: THREE.AddEquation,
      blendSrc: THREE.OneFactor, blendDst: m.rim || m.bub ? THREE.SrcAlphaFactor : THREE.OneMinusSrcAlphaFactor,
      blendSrcAlpha: m.rim || m.bub ? THREE.ZeroFactor : THREE.OneFactor, blendDstAlpha: m.rim || m.bub ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor,
    });
    const mesh = new THREE.Mesh(unitGeo, mat);
    mesh.frustumCulled = false;
    surfaces.push({ el, name, level, mat, mesh, u: uniforms, margin: Math.max(16, (m.outline[3] || 0) * 4) });
  }
  const levels = [...new Set(surfaces.map((s) => s.level))].sort((a, b) => a - b);
  const scenes = new Map(levels.map((l) => {
    const sc = new THREE.Scene();
    for (const s of surfaces) if (s.level === l) sc.add(s.mesh);
    return [l, sc];
  }));

  // ---- render targets
  let W = 0, H = 0, view = { w: 0, h: 0 }, dpr = 1;
  let rtA, rtB, blurRT = [];
  function makeTargets() {
    for (const t of [rtA, rtB, ...blurRT.flat()]) t && t.dispose();
    rtA = new THREE.WebGLRenderTarget(W, H, rtOpts(RT_TYPE));
    rtB = new THREE.WebGLRenderTarget(W, H, rtOpts(RT_TYPE));
    // pyramid: [downsampled, tmp, blurred] per octave
    blurRT = [1, 2, 4, 8].map((f) => {
      const w = Math.max(1, Math.round(W / f)), h = Math.max(1, Math.round(H / f));
      return [new THREE.WebGLRenderTarget(w, h, rtOpts(RT_TYPE)), new THREE.WebGLRenderTarget(w, h, rtOpts(RT_TYPE)), new THREE.WebGLRenderTarget(w, h, rtOpts(RT_TYPE))];
    });
  }

  // sigma (in that octave's texels) for blur levels 1..4  ->  ~2, 6, 16, 40 CSS px at DPR 1
  const SIGMAS = [2.0, 2.9, 3.9, 4.9];
  function blurChain(src) {
    let prev = src;
    const out = [];
    blurRT.forEach(([down, tmp, res], i) => {
      let base = src;
      if (i > 0) {
        downPass.u.tSrc.value = prev.texture;
        run(downPass, down);
        base = down;
        prev = down;
      }
      const sigma = SIGMAS[i] * dpr;
      blurPass.u.tSrc.value = base.texture;
      blurPass.u.uSigma.value = sigma;
      blurPass.u.uStep.value.set(1 / base.width, 0);
      run(blurPass, tmp);
      blurPass.u.tSrc.value = tmp.texture;
      blurPass.u.uStep.value.set(0, 1 / tmp.height);
      run(blurPass, res);
      out.push(res);
    });
    return out;
  }

  let bgTex = await loadTexture(bgUrl);
  // the grade belongs to the wallpaper; the checkerboard is shown as is
  const gradeFor = (url) => {
    const wall = !NO_GRADE && /wallpaper/.test(url);
    backdropPass.u.uGrade.value.z = wall ? 1 : 0;
    dofPass.u.uDof.value = wall ? 1.25 : 0;
  };
  gradeFor(bgUrl);
  let stageRect = { x: 0, y: 0, s: 1 };

  function layout() {
    const w = window.innerWidth, h = window.innerHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    const nW = Math.round(w * dpr), nH = Math.round(h * dpr);
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    if (nW !== W || nH !== H) { W = nW; H = nH; makeTargets(); }
    view = { w, h };
    const sr = stage.getBoundingClientRect();
    stageRect = { x: sr.left, y: sr.top, s: sr.width / STAGE_W };
    for (const s of surfaces) {
      const r = s.el.getBoundingClientRect();
      const cs = getComputedStyle(s.el);
      let rad = parseFloat(cs.borderTopLeftRadius) || 0;
      if (cs.borderTopLeftRadius.endsWith('%')) rad = Math.min(r.width, r.height) / 2;
      else rad *= stageRect.s;
      const m = s.margin * stageRect.s;
      s.u.uRect.value.set(r.left, r.top, r.width, r.height);
      s.u.uR.value = rad;
      s.u.uQuad.value.set(r.left - m, r.top - m, r.width + 2 * m, r.height + 2 * m);
      s.u.uView.value.set(w, h);
      s.u.uStage.value.set(stageRect.x, stageRect.y);
      s.u.uS.value = stageRect.s;
      s.u.uDpr.value = dpr;
    }
    backdropPass.u.uView.value.set(w, h);
    dofPass.u.uView.value.set(w, h);
    lightPass.u.uView.value.set(w, h);
    lightPass.u.uStage.value.set(stageRect.x, stageRect.y);
    lightPass.u.uS.value = stageRect.s;
  }

  function render() {
    // level 0: backdrop
    backdropPass.u.tImg.value = bgTex;
    backdropPass.u.uImg.value.set(bgTex.image.width, bgTex.image.height);
    run(backdropPass, rtA);
    let src = rtA, dst = rtB;
    for (const l of levels) {
      const blurs = blurChain(src);
      if (l === levels[0] && dofPass.u.uDof.value > 0) {
        dofPass.u.tSrc.value = src.texture; dofPass.u.tB1.value = blurs[0].texture; dofPass.u.tB2.value = blurs[1].texture;
        dofPass.u.uImg.value.copy(backdropPass.u.uImg.value);
        run(dofPass, dst);
      } else {
        copyPass.u.tSrc.value = src.texture;
        copyPass.u.uDither.value = 0;
        run(copyPass, dst);
      }
      for (const s of surfaces) {
        if (s.level !== l) continue;
        s.u.tSrc.value = src.texture;
        s.u.tB1.value = blurs[0].texture;
        s.u.tB2.value = blurs[1].texture;
        s.u.tB3.value = blurs[2].texture;
        s.u.tB4.value = blurs[3].texture;
      }
      renderer.setRenderTarget(dst);
      renderer.render(scenes.get(l), camera);
      [src, dst] = [dst, src];
    }
    // to screen, then additive light
    copyPass.u.tSrc.value = src.texture;
    copyPass.u.uDither.value = 1;
    run(copyPass, null);
    if (!NO_LIGHTS && !RAW_LEVEL) {
      renderer.setRenderTarget(null);
      renderer.render(lightPass.scene, camera);
    }
  }

  let queued = false;
  function invalidate() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; layout(); render(); });
  }

  async function setBackground(url) {
    const t = await loadTexture(url);
    bgTex.dispose();
    bgTex = t;
    gradeFor(url);
    invalidate();
  }

  function setHover(el, v) {
    for (const s of surfaces) if (s.el === el) s.u.uHover.value = v;
    invalidate();
  }

  layout();
  render();
  window.addEventListener('resize', invalidate);
  return { invalidate, setBackground, setHover, renderer, dispose() { renderer.dispose(); } };
}
