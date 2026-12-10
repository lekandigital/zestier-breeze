// One WebGL canvas behind the HTML. It samples the wallpaper (or checkerboard) and
// draws every [data-glass] element as refracting glass, on demand (no animation loop).
//
// Passes, per change:
//   1. background  -> rtBg (cover-fit wallpaper, exact 1:1 at 1535x1024)
//   2. blur levels -> rtBlur1 (full res, small sigma), rtBlur2 (half res, large sigma)
//   3. screen      -> rtBg copy, then one quad per glass element (z order, then DOM order),
//                     then glints (additive)
// Colour stays in raw sRGB bytes end to end (ColorManagement off, NoColorSpace, no output
// conversion), so the shader maths matches PNG-space measurements and CSS compositing.
import * as THREE from 'three';
import { MATERIALS, MATERIALS_DARK, LIGHT, LIGHT_DARK, BG_GRADE_DARK, packMaterial } from './materials.js';

THREE.ColorManagement.enabled = false;

const SLOTS = 36;
const VERT_FULL = /* glsl */`void main(){ gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }`;

const FRAG_BG = /* glsl */`
uniform sampler2D tImg;
uniform vec2 uRes, uImgSize, uOff;
uniform float uScale;
uniform vec3 uMul, uAdd;
void main(){
  vec2 p = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  vec2 ip = (p - uOff) / uScale;
  vec3 c = texture2D(tImg, ip / uImgSize).rgb;
  gl_FragColor = vec4(c * uMul + uAdd, 1.0);
}`;

const FRAG_COPY = /* glsl */`
uniform sampler2D tSrc;
uniform vec2 uRes;
void main(){ gl_FragColor = vec4(texture2D(tSrc, gl_FragCoord.xy / uRes).rgb, 1.0); }`;

const FRAG_BLUR = /* glsl */`
uniform sampler2D tSrc;
uniform vec2 uOutRes, uDir;
uniform float uW[24];
uniform int uN;
void main(){
  vec2 uv = gl_FragCoord.xy / uOutRes;
  vec3 acc = texture2D(tSrc, uv).rgb * uW[0];
  for (int i = 1; i < 24; i++) {
    if (i >= uN) break;
    vec2 o = uDir * float(i) / uOutRes;
    acc += (texture2D(tSrc, uv + o).rgb + texture2D(tSrc, uv - o).rgb) * uW[i];
  }
  gl_FragColor = vec4(acc, 1.0);
}`;

const VERT_QUAD = /* glsl */`
uniform vec2 uRes;
uniform vec4 uQuad; // x, y, w, h in device px, top-left origin
void main(){
  vec2 px = vec2(uQuad.x + (position.x + 0.5) * uQuad.z, uQuad.y + (0.5 - position.y) * uQuad.w);
  gl_Position = vec4(px.x / uRes.x * 2.0 - 1.0, 1.0 - px.y / uRes.y * 2.0, 0.0, 1.0);
}`;

const GLSL_COMMON = /* glsl */`
uniform vec2 uRes;
uniform float uDpr;
uniform vec4 uFlare;      // x, y (device px), amp, gamma
uniform vec2 uFlareL;     // falloff lengths x, y (device px)
uniform vec3 uFlareColor;
uniform vec4 uFlareClip;  // clip rect (device px); w = 0 disables the flare
uniform float uFlareClipR;
uniform vec4 uRay;        // dir x, dir y, width, length (device px)
uniform float uRayAmp;

float bandf(float s, float a, float b) { return clamp(min(s + 0.5, b) - max(s - 0.5, a), 0.0, 1.0); }

// Rounded-rect SDF (device px) with an analytic outward normal (y down).
float sdRR(vec2 p, vec2 c, vec2 hs, float r, out vec2 n) {
  vec2 d = p - c;
  vec2 q = abs(d) - (hs - r);
  vec2 sg = vec2(d.x < 0.0 ? -1.0 : 1.0, d.y < 0.0 ? -1.0 : 1.0);
  vec2 qm = max(q, 0.0);
  float l = length(qm);
  if (q.x > 0.0 && q.y > 0.0) n = sg * (qm / max(l, 1e-4));
  // built explicitly so the zero component is +0.0 (atan(y, -0.0) differs on some GPUs)
  else n = q.x > q.y ? vec2(sg.x, 0.0) : vec2(0.0, sg.y);
  return l + min(max(q.x, q.y), 0.0) - r;
}

// Box-filling ellipse (CSS border-radius: 50% on a non-square box): first-order distance
// (k - 1) / |grad k| with k = |d / hs|, exact on the rim; normal along grad k.
float sdEllipse(vec2 p, vec2 c, vec2 hs, out vec2 n) {
  vec2 d = p - c;
  vec2 g = d / (hs * hs);
  float gl = length(g);
  float k = length(d / hs);
  n = gl > 1e-6 ? g / gl : vec2(0.0, -1.0);
  return gl > 1e-6 ? (k - 1.0) * k / gl : -min(hs.x, hs.y);
}
float sdShape(vec2 p, vec2 c, vec2 hs, float r, out vec2 n) {
  if (r < 0.0) return sdEllipse(p, c, hs, n);
  return sdRR(p, c, hs, min(r, min(hs.x, hs.y)), n);
}

float flareRaw(vec2 p) {
  if (uFlareClip.z <= 0.0 || uFlare.z <= 0.0) return 0.0;
  vec2 d = (p - uFlare.xy) / uFlareL;
  float f = uFlare.z * exp(-pow(max(length(d), 1e-4), uFlare.w));
  vec2 v = p - uFlare.xy;
  float along = dot(v, uRay.xy);
  float perp = dot(v, vec2(-uRay.y, uRay.x));
  float ray = along > 0.0 ? uRayAmp * exp(-(perp * perp) / (uRay.z * uRay.z)) * exp(-along / uRay.w) : 0.0;
  vec2 nn;
  float sd = sdRR(p, uFlareClip.xy + 0.5 * uFlareClip.zw, 0.5 * uFlareClip.zw, uFlareClipR, nn);
  return (f + ray) * clamp(0.5 - sd, 0.0, 1.0);
}
`;

const FRAG_GLASS = /* glsl */`
${GLSL_COMMON}
uniform vec4 uRect;      // shape box, device px, top-left origin
uniform float uRadius;   // device px
uniform vec4 uM[${SLOTS}];
uniform sampler2D tBg, tBlur1, tBlur2;

vec3 bgAt(sampler2D t, vec2 q) { return texture2D(t, vec2(q.x / uRes.x, 1.0 - q.y / uRes.y)).rgb; }
vec3 level(vec2 q, float l) {
  if (l <= 0.0) return bgAt(tBg, q);
  if (l <= 1.0) return mix(bgAt(tBg, q), bgAt(tBlur1, q), l);
  return mix(bgAt(tBlur1, q), bgAt(tBlur2, q), min(l - 1.0, 1.0));
}
float ang(vec4 k, float th) { return k.x * cos(th) + k.y * sin(th) + k.z * cos(2.0 * th) + k.w * sin(2.0 * th); }
// Blob centred at element coords b.xy (-1..1), radius b.z in CSS px, amplitude b.w.
float blob(vec4 b, vec2 u, vec2 hsCss) { vec2 d = (u - b.xy) * hsCss; return b.w * exp(-dot(d, d) / max(b.z * b.z, 1e-4)); }
// Rim glow profile over s (CSS px inside the edge): rises over 'rise' up to 'off', then
// falls as exp(-((s - off) / decay)^shape).
// Distance (CSS px) below the top boundary (dirSign < 0) or above the bottom one (dirSign > 0), straight
// along y and following the corner arcs. A top sheen measured this way has no seam on the medial axis.
float vertDist(vec2 p, vec2 c, vec2 hs, float r, float dirSign) {
  float rr = r < 0.0 ? min(hs.x, hs.y) : min(r, min(hs.x, hs.y));
  float ex = abs(p.x - c.x) - (hs.x - rr);
  float lift = ex > 0.0 ? rr - sqrt(max(rr * rr - ex * ex, 0.0)) : 0.0;
  float hh = hs.y - lift;
  return (dirSign < 0.0 ? p.y - (c.y - hh) : (c.y + hh) - p.y) / uDpr;
}
float glowProfile(float s, vec4 G, float rise) {
  float d = s - G.x;
  if (d < 0.0) return rise > 0.0 ? exp(-(d * d) / (rise * rise)) : 1.0;
  return exp(-pow(d / max(G.y, 1e-3), G.w));
}
float dirW(vec2 n, float deg, float pw) { float a = radians(deg); return pow(max(dot(n, vec2(cos(a), sin(a))), 0.0), pw); }

void main() {
  vec2 p = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  vec2 c = uRect.xy + 0.5 * uRect.zw;
  vec2 hs = 0.5 * uRect.zw;
  float r = uRadius;               // < 0: box-filling ellipse
  float shape = uM[0].y;
  vec2 n;
  float sd = sdShape(p, c, hs, r, n);
  float sPx = -sd;                 // device px inside the edge
  float s = sPx / uDpr;            // CSS px inside the edge
  float cov = clamp(sPx + 0.5, 0.0, 1.0);
  vec2 u = (p - c) / hs;           // -1..1 across the element
  vec2 hsCss = hs / uDpr;

  // ---- refraction: circular bevel + Snell, shift inward (convex lens)
  float B = uM[0].z, A = uM[0].w;
  float ior = uM[1].x, disp = uM[1].y, blurL = uM[1].z, flareK = uM[1].w;
  vec2 o;
  if (shape > 1.5) {
    // sphere (bubble): shift grows towards the rim across the whole disc
    float rr = clamp(length(p - c) / max(hs.x, 1.0), 0.0, 0.999);
    float ph = asin(rr) - asin(rr / ior);
    o = -(p - c) / max(length(p - c), 1e-3) * A * uDpr * ph / (asin(0.999) - asin(0.999 / ior));
  } else {
    float t = clamp(1.0 - s / max(B, 1e-3), 0.0, 0.995);
    float ph = asin(t) - asin(t / ior);
    float phMax = asin(0.995) - asin(0.995 / ior);
    o = -n * A * uDpr * ph / phMax;
  }
  vec3 bg;
  bg.r = level(p + o * (1.0 - disp), blurL).r;
  bg.g = level(p + o, blurL).g;
  bg.b = level(p + o * (1.0 + disp), blurL).b;
  float luma = dot(bg, vec3(0.299, 0.587, 0.114));
  bg = mix(vec3(luma), bg, uM[2].w);

  // ---- body
  vec3 col = bg * (uM[2].xyz + uM[24].xyz * u.x + uM[25].xyz * u.y) + uM[3].xyz + uM[26].xyz * u.x + uM[27].xyz * u.y;
  vec2 u01 = u * 0.5 + 0.5;
  col += uM[22].x * (1.0 - u01.y) + uM[22].y * u01.y + uM[22].z * (1.0 - u01.x) + uM[22].w * u01.x;
  float ha = uM[4].w + uM[5].x * u.x + uM[5].y * u.y + blob(uM[6], u, hsCss) + blob(uM[30], u, hsCss);
  col = mix(col, uM[4].xyz, clamp(ha, 0.0, 1.0));
  // rim band: between the edge and bandEnd the glass shows the refracted background nearly raw
  // (a clear tray rim around a frosted inner surface): body weight bandK there, 1 inside
  col = mix(bg, col, mix(uM[5].z, 1.0, smoothstep(uM[5].w - uM[3].w, uM[5].w + uM[3].w, s)));
  float F = flareRaw(p);
  col = mix(col, uFlareColor, clamp(flareK * F, 0.0, 1.0));
  // gloss band (glossy buttons): amp, v start, v end, softness
  vec4 gl = uM[18];
  if (gl.x > 0.0) {
    float g = smoothstep(gl.y - gl.w, gl.y + gl.w, u.y) * (1.0 - smoothstep(gl.z - gl.w, gl.z + gl.w, u.y));
    col = mix(col, uM[19].xyz, clamp(gl.x * g, 0.0, 1.0));
  }

  // ---- rims (mixed in order: top sheen, bottom glow, second line, inner line, outer line)
  float th = atan(n.y, n.x);
  // along-edge terms: u.x (left..right) and u.x * n.y (opposite trend on top and bottom edges)
  float Io = uM[7].w + ang(uM[9], th) + uM[8].z * F + blob(uM[16], u, hsCss) + blob(uM[17], u, hsCss)
           + uM[35].x * u.x + uM[35].y * u.x * n.y;
  float wo = clamp(Io * bandf(sPx, uM[8].x * uDpr, (uM[8].y + uM[8].w * n.x * n.x) * uDpr), 0.0, 1.0);
  float Ii = uM[10].w + ang(uM[12], th) + uM[11].z * F + uM[35].z * u.x + uM[35].w * u.x * n.y;
  float di = (s - uM[11].x - uM[11].w * n.x * n.x) / max(uM[11].y, 1e-3);   // line sits deeper at the caps
  float wi = clamp(Ii * exp(-0.5 * di * di), 0.0, 1.0);
  float I2 = uM[32].w + ang(uM[34], th) + uM[33].z * F;
  float d2 = (s - uM[33].x) / max(uM[33].y, 1e-3);
  float wl2 = clamp(I2 * exp(-0.5 * d2 * d2), 0.0, 1.0);
  // glows fade out before the centre line, where the SDF normal flips (no seam there)
  float hmin = min(hsCss.x, hsCss.y);
  float midFade = 1.0 - smoothstep(0.55 * hmin, 0.98 * hmin, s);
  // glowVert (uM[31].w): glows measured straight down/up from the top/bottom boundary (panels)
  bool vg = uM[31].w > 0.5;
  float sG = vg ? vertDist(p, c, hs, r, sin(radians(uM[23].x))) : s;
  float fG = vg ? 1.0 - smoothstep(0.55 * hsCss.y, 0.98 * hsCss.y, sG) : midFade;
  float gb = glowProfile(sG, uM[14], uM[31].y) * (vg ? 1.0 : dirW(n, uM[23].x, uM[14].z)) * fG;
  float wg = clamp((uM[13].w + uM[23].z * F + uM[33].w * u.x) * gb, 0.0, 1.0);
  float sG2 = vg ? vertDist(p, c, hs, r, sin(radians(uM[23].y))) : s;
  float fG2 = vg ? 1.0 - smoothstep(0.55 * hsCss.y, 0.98 * hsCss.y, sG2) : midFade;
  float gb2 = glowProfile(sG2, uM[29], uM[31].z) * (vg ? 1.0 : dirW(n, uM[23].y, uM[29].z)) * fG2;
  float w2 = clamp((uM[28].w + uM[23].w * F + uM[31].x * u.x) * gb2, 0.0, 1.0);
  col = mix(col, uM[28].xyz, w2);
  col = mix(col, uM[13].xyz, wg);
  col = mix(col, uM[32].xyz, wl2);
  col = mix(col, uM[10].xyz, wi);
  col = mix(col, uM[7].xyz, wo);
  col = clamp(col, 0.0, 1.0);

  // ---- outside: dark ring, soft glow, drop shadow
  float so = sd;  // device px outside
  float darkA = uM[15].x * bandf(so, uM[21].w * uDpr, uM[15].y * uDpr);
  float og = uM[15].z * exp(-max(so, 0.0) / max(uM[15].w * uDpr, 1e-3));
  vec4 sh = uM[20];
  float shA = 0.0;
  if (sh.x > 0.0) {
    vec2 ns;
    float sds = sdShape(p - vec2(0.0, sh.y * uDpr), c, hs, r, ns);
    shA = sh.x * (1.0 - smoothstep(-sh.z * uDpr, sh.z * uDpr, sds));
  }
  float outA = clamp(darkA + shA, 0.0, 1.0);
  vec3 outRGB = uM[21].xyz * og;

  float inside = cov;
  gl_FragColor = vec4(col * inside + outRGB * (1.0 - inside), inside + outA * (1.0 - inside));
}`;

// Additive glints (star sparkles): core glow + 4 rays.
const FRAG_GLINT = /* glsl */`
uniform vec2 uRes;
uniform float uDpr;
uniform vec4 uG;    // cx, cy (device px), size (css px), amp
uniform vec4 uG2;   // core sigma (css px), ray width (css px), rotation (rad), ray falloff
uniform vec3 uGCol;
void main(){
  vec2 p = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  vec2 d = (p - uG.xy) / uDpr;
  float cs = cos(uG2.z), sn = sin(uG2.z);
  d = vec2(cs * d.x + sn * d.y, -sn * d.x + cs * d.y);
  float rr = length(d);
  float core = exp(-rr * rr / (2.0 * uG2.x * uG2.x));
  float rays = exp(-abs(d.y) / uG2.y) * exp(-pow(abs(d.x) / uG.z, uG2.w))
             + exp(-abs(d.x) / uG2.y) * exp(-pow(abs(d.y) / uG.z, uG2.w));
  float a = uG.w * clamp(core + 0.55 * rays, 0.0, 1.5);
  gl_FragColor = vec4(uGCol * a, 0.0);
}`;

function gaussWeights(sigma) {
  const n = Math.min(24, Math.ceil(sigma * 3) + 1);
  const w = [];
  for (let i = 0; i < n; i++) w.push(Math.exp(-(i * i) / (2 * sigma * sigma)));
  const sum = w[0] + 2 * w.slice(1).reduce((a, b) => a + b, 0);
  const out = new Array(24).fill(0);
  w.forEach((v, i) => { out[i] = v / sum; });
  return { n, w: out };
}

// Corner radius in CSS px from the computed style; -1 means "box-filling ellipse"
// (border-radius >= 50% on a box that is not square).
function radiusPx(cs, w, h) {
  const v = cs.borderTopLeftRadius || '0px';
  const first = v.split(' ')[0];
  if (first.endsWith('%')) {
    const f = parseFloat(first) / 100;
    if (f >= 0.5 && Math.abs(w - h) > 0.01) return -1;
    return f * Math.min(w, h);
  }
  return parseFloat(first) || 0;
}

async function loadImage(url) {
  const img = new Image();
  img.src = url;
  await img.decode();
  return img;
}

export async function createGlassRenderer({ canvas, gl, html, onFail }) {
  let failed = false;
  const fail = (why) => { if (!failed) { failed = true; onFail(why); } };

  const renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false, alpha: false, depth: false, stencil: false, premultipliedAlpha: true, preserveDrawingBuffer: false });
  renderer.debug.onShaderError = () => fail('shader');
  renderer.setPixelRatio(1);
  renderer.sortObjects = false;
  renderer.autoClear = true;
  renderer.setClearColor(0x000000, 1);
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); fail('context lost'); });

  const dark = html.classList.contains('theme-dark');
  const mats = dark ? MATERIALS_DARK : MATERIALS;
  const light = dark ? LIGHT_DARK : LIGHT;
  const checker = html.classList.contains('bg-checker');
  const img = await loadImage(checker ? 'assets/checkerboard.png' : 'assets/wallpaper.png');
  const tex = new THREE.Texture(img);
  tex.colorSpace = THREE.NoColorSpace;
  tex.flipY = false;
  tex.generateMipmaps = false;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.needsUpdate = true;

  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const quadGeo = new THREE.PlaneGeometry(1, 1);
  const rtOpts = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, stencilBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false };
  const rt = { bg: new THREE.WebGLRenderTarget(1, 1, rtOpts), t1: new THREE.WebGLRenderTarget(1, 1, rtOpts), b1: new THREE.WebGLRenderTarget(1, 1, rtOpts), t2: new THREE.WebGLRenderTarget(1, 1, rtOpts), b2: new THREE.WebGLRenderTarget(1, 1, rtOpts) };
  Object.values(rt).forEach((t) => { t.texture.colorSpace = THREE.NoColorSpace; });

  const res = new THREE.Vector2(1, 1);
  const shared = {
    uRes: { value: res },
    uDpr: { value: 1 },
    uFlare: { value: new THREE.Vector4() },
    uFlareL: { value: new THREE.Vector2(1, 1) },
    uFlareColor: { value: new THREE.Vector3(1, 1, 1) },
    uFlareClip: { value: new THREE.Vector4() },
    uFlareClipR: { value: 0 },
    uRay: { value: new THREE.Vector4(0, 1, 1, 1) },
    uRayAmp: { value: 0 },
    tBg: { value: rt.bg.texture },
    tBlur1: { value: rt.b1.texture },
    tBlur2: { value: rt.b2.texture },
  };

  const fsMesh = (frag, uniforms) => {
    const m = new THREE.Mesh(quadGeo, new THREE.ShaderMaterial({ vertexShader: VERT_FULL, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
    m.frustumCulled = false;
    return m;
  };
  const grade = dark ? BG_GRADE_DARK : { mul: [1, 1, 1], add: [0, 0, 0] };
  const bgMesh = fsMesh(FRAG_BG, {
    tImg: { value: tex }, uRes: shared.uRes, uImgSize: { value: new THREE.Vector2(img.naturalWidth, img.naturalHeight) },
    uOff: { value: new THREE.Vector2() }, uScale: { value: 1 },
    uMul: { value: new THREE.Vector3(...grade.mul) }, uAdd: { value: new THREE.Vector3(...grade.add) },
  });
  const bgScene = new THREE.Scene(); bgScene.add(bgMesh);
  const blurU = { tSrc: { value: null }, uOutRes: { value: new THREE.Vector2() }, uDir: { value: new THREE.Vector2(1, 0) }, uW: { value: new Array(24).fill(0) }, uN: { value: 1 } };
  const blurScene = new THREE.Scene(); blurScene.add(fsMesh(FRAG_BLUR, blurU));
  const copyMesh = fsMesh(FRAG_COPY, { tSrc: { value: rt.bg.texture }, uRes: shared.uRes });
  copyMesh.renderOrder = -1;
  const scene = new THREE.Scene(); scene.add(copyMesh);

  const glassPool = [];
  const glintPool = [];
  const makeGlass = () => {
    const u = { ...shared, uQuad: { value: new THREE.Vector4() }, uRect: { value: new THREE.Vector4() }, uRadius: { value: 0 }, uM: { value: Array.from({ length: SLOTS }, () => new THREE.Vector4()) } };
    const m = new THREE.Mesh(quadGeo, new THREE.ShaderMaterial({ vertexShader: VERT_QUAD, fragmentShader: FRAG_GLASS, uniforms: u, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
    m.frustumCulled = false;
    scene.add(m);
    return m;
  };
  const makeGlint = () => {
    const u = { uRes: shared.uRes, uDpr: shared.uDpr, uQuad: { value: new THREE.Vector4() }, uG: { value: new THREE.Vector4() }, uG2: { value: new THREE.Vector4() }, uGCol: { value: new THREE.Vector3(1, 1, 1) } };
    const m = new THREE.Mesh(quadGeo, new THREE.ShaderMaterial({ vertexShader: VERT_QUAD, fragmentShader: FRAG_GLINT, uniforms: u, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
    m.frustumCulled = false;
    scene.add(m);
    return m;
  };

  const packed = new Map();
  const packFor = (name, el) => {
    const key = name + '|' + (el.dataset.glassParams || '');
    if (!packed.has(key)) {
      const base = mats[name] || mats.frame;
      const over = el.dataset.glassParams ? JSON.parse(el.dataset.glassParams) : {};
      const mat = { ...base, ...over };
      packed.set(key, { slots: packMaterial(mat), inset: mat.inset || [0, 0, 0, 0] });
    }
    return packed.get(key);
  };

  let W = 0, H = 0, dpr = 1, cssW = 1, cssH = 1;

  function resizeTargets(w, h) {
    rt.bg.setSize(w, h); rt.t1.setSize(w, h); rt.b1.setSize(w, h);
    const hw = Math.max(1, Math.round(w / 2)), hh = Math.max(1, Math.round(h / 2));
    rt.t2.setSize(hw, hh); rt.b2.setSize(hw, hh);
  }

  function blurPass(src, dst, dirX, dirY, sigma) {
    const g = gaussWeights(sigma);
    blurU.tSrc.value = src.texture;
    blurU.uOutRes.value.set(dst.width, dst.height);
    blurU.uDir.value.set(dirX, dirY);
    blurU.uW.value = g.w;
    blurU.uN.value = g.n;
    renderer.setRenderTarget(dst);
    renderer.render(blurScene, camera);
  }

  function renderBackground() {
    const iw = img.naturalWidth, ih = img.naturalHeight;
    const scale = Math.max(W / iw, H / ih);
    bgMesh.material.uniforms.uScale.value = scale;
    bgMesh.material.uniforms.uOff.value.set((W - iw * scale) / 2, (H - ih * scale) / 2);
    renderer.setRenderTarget(rt.bg);
    renderer.render(bgScene, camera);
    blurPass(rt.bg, rt.t1, 1, 0, 2.5 * dpr);
    blurPass(rt.t1, rt.b1, 0, 1, 2.5 * dpr);
    blurPass(rt.bg, rt.t2, 1, 0, 5 * dpr);
    blurPass(rt.t2, rt.b2, 0, 1, 5 * dpr);
  }

  function syncLight() {
    const L = light;
    const frameEl = document.querySelector('[data-glass="frame"]');
    shared.uFlare.value.set(0, 0, 0, L.flare.gamma);
    shared.uFlareClip.value.set(0, 0, 0, 0);
    if (frameEl && L.flare.amp > 0) {
      const r = frameEl.getBoundingClientRect();
      // The flare sits on the frame's top rim; its x follows the frame's width.
      const fx = r.left + (L.flare.x - 383) / 1102 * r.width;
      const fy = r.top + (L.flare.y - 25);
      shared.uFlare.value.set(fx * dpr, fy * dpr, L.flare.amp, L.flare.gamma);
      shared.uFlareL.value.set(L.flare.lx * dpr, L.flare.ly * dpr);
      shared.uFlareClip.value.set(Math.round(r.left * dpr), Math.round(r.top * dpr), Math.round(r.right * dpr) - Math.round(r.left * dpr), Math.round(r.bottom * dpr) - Math.round(r.top * dpr));
      shared.uFlareClipR.value = radiusPx(getComputedStyle(frameEl), r.width, r.height) * dpr;
      const a = (L.ray.angle * Math.PI) / 180;
      shared.uRay.value.set(Math.cos(a), Math.sin(a), L.ray.width * dpr, L.ray.length * dpr);
      shared.uRayAmp.value = L.ray.amp;
    }
    shared.uFlareColor.value.set(...L.flareColor.map((v) => v / 255));
  }

  function syncElements() {
    const bgOnly = html.classList.contains('debug-bgonly');
    const els = bgOnly ? [] : [...document.querySelectorAll('[data-glass]')];
    const items = [];
    els.forEach((el, i) => {
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) return;
      const cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none') return;
      items.push({ el, i, z: parseFloat(el.dataset.z || '1'), r, cs });
    });
    items.sort((a, b) => a.z - b.z || a.i - b.i);
    while (glassPool.length < items.length) glassPool.push(makeGlass());
    glassPool.forEach((m, k) => { m.visible = k < items.length; });
    items.forEach((it, k) => {
      const m = glassPool[k];
      const u = m.material.uniforms;
      // Exact device-px edges (no snapping): at DPR 1 with whole-px layout this is pixel-exact.
      // A material may nudge its shape by a sub-pixel inset (CSS px; negative = outward).
      const { slots, inset } = packFor(it.el.dataset.glass, it.el);
      const x0 = (it.r.left + inset[0]) * dpr, y0 = (it.r.top + inset[1]) * dpr;
      const x1 = (it.r.right - inset[2]) * dpr, y1 = (it.r.bottom - inset[3]) * dpr;
      slots.forEach((v, j) => u.uM.value[j].set(v[0], v[1], v[2], v[3]));
      const rr = radiusPx(it.cs, it.r.width, it.r.height);
      const rad = rr < 0 ? -1 : rr * dpr;
      u.uM.value[0].x = rad;
      u.uRect.value.set(x0, y0, x1 - x0, y1 - y0);
      u.uRadius.value = rad;
      const mat = slots;
      const glowR = mat[15][3] * 5 * dpr, shR = (Math.abs(mat[20][1]) + mat[20][2] * 2) * dpr;
      const M = Math.ceil(Math.max(4 * dpr, mat[15][1] * dpr + 2, mat[15][2] > 0 ? glowR : 0, mat[20][0] > 0 ? shR : 0)) + 2;
      const qx = Math.floor(x0) - M, qy = Math.floor(y0) - M;
      u.uQuad.value.set(qx, qy, Math.ceil(x1) + M - qx, Math.ceil(y1) + M - qy);
      m.renderOrder = k;
    });
    // glints
    const glints = bgOnly ? [] : [...document.querySelectorAll('[data-glint]')];
    while (glintPool.length < glints.length) glintPool.push(makeGlint());
    glintPool.forEach((m, k) => { m.visible = k < glints.length; });
    glints.forEach((el, k) => {
      const m = glintPool[k];
      const u = m.material.uniforms;
      const r = el.getBoundingClientRect();
      const cx = (r.left + r.width / 2) * dpr, cy = (r.top + r.height / 2) * dpr;
      const p = (el.dataset.glint || '').split(',').map(Number);
      const [size = 10, amp = 0.8, core = 2, rayW = 0.6, rot = 0, fall = 1.5] = p;
      u.uG.value.set(cx, cy, size, amp);
      u.uG2.value.set(core, rayW, (rot * Math.PI) / 180, fall);
      const ext = Math.ceil((size * 3 + core * 4) * dpr);
      u.uQuad.value.set(cx - ext, cy - ext, ext * 2, ext * 2);
      m.renderOrder = 10000 + k;
    });
  }

  let pendingBg = true;
  function renderNow() {
    if (failed || W === 0) return;
    if (pendingBg) { renderBackground(); pendingBg = false; }
    syncLight();
    syncElements();
    renderer.setRenderTarget(null);
    renderer.render(scene, camera);
  }

  let rafId = 0;
  const request = () => { if (!rafId) rafId = requestAnimationFrame(() => { rafId = 0; renderNow(); }); };

  function setSize(devW, devH, cw, ch) {
    if (devW === W && devH === H) return false;
    W = devW; H = devH; cssW = cw; cssH = ch;
    dpr = W / cssW;
    res.set(W, H);
    shared.uDpr.value = dpr;
    renderer.setSize(W, H, false);
    resizeTargets(W, H);
    pendingBg = true;
    return true;
  }

  const ro = new ResizeObserver((entries) => {
    for (const e of entries) {
      const box = e.devicePixelContentBoxSize && e.devicePixelContentBoxSize[0];
      const cw = e.contentRect.width, ch = e.contentRect.height;
      const dw = box ? box.inlineSize : Math.round(cw * devicePixelRatio);
      const dh = box ? box.blockSize : Math.round(ch * devicePixelRatio);
      setSize(dw, dh, cw, ch);
    }
    renderNow();
  });
  try { ro.observe(canvas, { box: 'device-pixel-content-box' }); } catch { ro.observe(canvas); }

  // First frame: size synchronously, compile, render.
  const cr = canvas.getBoundingClientRect();
  setSize(Math.round(cr.width * devicePixelRatio), Math.round(cr.height * devicePixelRatio), cr.width, cr.height);
  renderer.compile(scene, camera);
  syncElements();
  renderer.compile(scene, camera);
  renderNow();
  if (failed) throw new Error('glass renderer failed');

  window.addEventListener('resize', request);
  document.addEventListener('scroll', request, true);
  if (document.fonts) document.fonts.ready.then(request);

  return { renderNow, request, renderer };
}
