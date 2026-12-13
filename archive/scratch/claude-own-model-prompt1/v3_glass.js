// ---------- shared GLSL: sample a blur pyramid at a stage point with sigma in css px ----------
const PYR_GLSL = `
  uniform sampler2D uL0, uL1, uL2, uL3, uL4, uL5, uL6;
  vec3 lv(int i, vec2 uv){
    if (i <= 0) return texture(uL0, uv).rgb; if (i == 1) return texture(uL1, uv).rgb; if (i == 2) return texture(uL2, uv).rgb;
    if (i == 3) return texture(uL3, uv).rgb; if (i == 4) return texture(uL4, uv).rgb; if (i == 5) return texture(uL5, uv).rgb;
    return texture(uL6, uv).rgb;
  }
  vec3 pyr(vec2 uv, float s){           // s = blur sigma in css px; level k holds sigma 2^k
    if (s < 0.3) return lv(0, uv);
    if (s < 2.0) return mix(lv(0, uv), lv(1, uv), s / 2.0);
    float f = clamp(log2(s), 1.0, 6.0); int k = int(floor(f)); float t = f - float(k);
    if (k >= 6) return lv(6, uv);
    return mix(lv(k, uv), lv(k + 1, uv), t);
  }`;

// ---------- depth of field: the reference's grass is out of focus (measured blur, wallpaper px) ----------
const dofPass = pass(PYR_GLSL + `
  uniform vec2 uRes; uniform float uDpr; uniform vec4 uBg; uniform float uOn; out vec4 o;
  void main(){
    vec2 uv = gl_FragCoord.xy / uRes;
    vec2 css = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y) / uDpr;
    vec2 wp = (css - uBg.xy) / uBg.z;                                   // wallpaper px
    float side = min(wp.x, ${STAGE_W}.0 - wp.x);
    float s = uOn * smoothstep(560.0, 900.0, wp.y) * (3.0 + 9.0 * clamp((side - 20.0) / 400.0, 0.0, 1.0));
    o = vec4(pyr(uv, s * uBg.z), 1.0);
  }`, { uL0: { value: null }, uL1: { value: null }, uL2: { value: null }, uL3: { value: null }, uL4: { value: null }, uL5: { value: null }, uL6: { value: null },
        uRes: { value: new THREE.Vector2() }, uDpr: { value: 1 }, uBg: { value: new THREE.Vector4() }, uOn: { value: 1 } });

// ---------- glass panel shader ----------
const GLASS_VS = `
  in vec3 position;
  uniform vec2 uRes; uniform float uDpr; uniform vec3 uStage; uniform vec4 uRect; uniform float uMargin;
  out vec2 vSp;   // stage px
  void main(){
    vec2 a = vec2(position.x, -position.y) * 0.5 + 0.5;               // 0..1, y down
    vec2 sp = uRect.xy - uMargin + a * (uRect.zw + 2.0 * uMargin);    // stage px
    vSp = sp;
    vec2 css = uStage.xy + sp * uStage.z;
    vec2 dev = css * uDpr;
    gl_Position = vec4(dev.x / uRes.x * 2.0 - 1.0, 1.0 - dev.y / uRes.y * 2.0, 0.0, 1.0);
  }`;
const GLASS_FS = `
  precision highp float;
  in vec2 vSp; out vec4 o;
  uniform vec2 uRes; uniform float uDpr; uniform vec3 uStage; uniform vec4 uRect; uniform float uR;
  ${PYR_GLSL}
  uniform float uSigma; uniform float uTs[6]; uniform float uGs[6]; uniform vec3 uFs[6]; uniform int uNS;
  uniform vec4 uLt[2]; uniform float uLtA[2]; uniform vec3 uLtC[2];
  uniform float uRefract, uBevel, uDark, uGlow, uSheen, uUo, uWo, uWi;
  uniform vec4 uRimO, uRimI, uInset;                 // T, R, B, L
  uniform vec4 uBand0, uBand1; uniform float uBandOn, uBandSigma;   // xyz fill, w g (top / bottom)
  uniform vec3 uLine; uniform float uLineA;

  vec3 blurAt(vec2 sp, float sigma){
    vec2 css = uStage.xy + sp * uStage.z; vec2 dev = css * uDpr;
    return pyr(vec2(dev.x, uRes.y - dev.y) / uRes, sigma * uStage.z);
  }
  float sdBox(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
  float side4(vec4 v, vec2 n){                       // per-side value blended by the outward normal
    vec4 w = vec4(max(-n.y, 0.0), max(n.x, 0.0), max(n.y, 0.0), max(-n.x, 0.0));
    return dot(v, w) / max(dot(w, vec4(1.0)), 1e-4);
  }
  void main(){
    vec2 c = uRect.xy + uRect.zw * 0.5; vec2 b = uRect.zw * 0.5;
    vec2 p = vSp - c;
    float d = sdBox(p, b, uR);
    float px = 1.0 / max(uStage.z * uDpr, 1e-3);   // one device pixel in stage px
    vec2 e = vec2(0.5, 0.0);
    vec2 n = normalize(vec2(sdBox(p + e.xy, b, uR) - sdBox(p - e.xy, b, uR), sdBox(p + e.yx, b, uR) - sdBox(p - e.yx, b, uR)) + 1e-6);
    float u = -d;                                   // depth inside, stage px
    // inner rim rect
    vec2 i0 = uRect.xy + vec2(uInset.w, uInset.x); vec2 i1 = uRect.xy + uRect.zw - vec2(uInset.y, uInset.z);
    float ri = max(uR - dot(uInset, vec4(0.25)), 1.0);
    float di = sdBox(vSp - 0.5 * (i0 + i1), 0.5 * (i1 - i0), ri);
    float t = clamp((vSp.y - uRect.y) / uRect.w, 0.0, 1.0);
    float g = uGs[0]; vec3 fill = uFs[0];
    for (int i = 0; i < 5; i++) {
      if (i + 1 >= uNS) break;
      if (t >= uTs[i]) { float w = clamp((t - uTs[i]) / max(uTs[i + 1] - uTs[i], 1e-4), 0.0, 1.0); g = mix(uGs[i], uGs[i + 1], w); fill = mix(uFs[i], uFs[i + 1], w); }
    }
    float prof = u < uBevel ? pow(1.0 - clamp(u / uBevel, 0.0, 1.0), 2.0) : 0.0;
    vec2 sp = vSp - n * uRefract * prof;
    vec3 col = g * blurAt(sp, uSigma) + (1.0 - g) * fill / 255.0;
    for (int k = 0; k < 2; k++) {
      if (uLtA[k] <= 0.0) continue;
      vec2 lq = (vSp - uLt[k].xy) / uLt[k].zw;
      col = mix(col, uLtC[k] / 255.0, clamp(uLtA[k] * exp(-dot(lq, lq)), 0.0, 1.0));
    }
    if (uSheen > 0.0) {
      float sh = smoothstep(0.55, 0.05, t) * smoothstep(-0.02, 0.12, t);
      col = mix(col, vec3(1.0), uSheen * sh);
    }
    // bevel band between the two rim lines: its own frost
    if (uBandOn > 0.5) {
      float bg_ = mix(uBand0.w, uBand1.w, t); vec3 bf = mix(uBand0.xyz, uBand1.xyz, t) / 255.0;
      vec3 bandCol = bg_ * blurAt(sp, uBandSigma) + (1.0 - bg_) * bf;
      col = mix(col, bandCol, clamp(0.5 + di / px, 0.0, 1.0));
    }
    // rim lines (white), alpha per side
    float aO = side4(uRimO, n) * exp(-pow((u - uUo) / uWo, 2.0));
    float aI = side4(uRimI, n) * exp(-pow(di / uWi, 2.0));
    col = mix(col, vec3(1.0), clamp(aO, 0.0, 1.0));
    col = mix(col, vec3(1.0), clamp(aI, 0.0, 1.0));
    if (uLineA > 0.0) col = mix(col, uLine / 255.0, uLineA * exp(-pow((u - 0.6) / 0.7, 2.0)));
    // layers: glass (coverage) -> outer glow -> dark hairline straddling the edge
    float cov = clamp(0.5 - d / px, 0.0, 1.0);
    vec4 acc = vec4(col * cov, cov);                                   // premultiplied
    float ga = uGlow * exp(-max(d, 0.0) / 6.0) * step(0.0, d);
    acc = vec4(vec3(1.0) * ga, ga) + acc * (1.0 - ga);
    float da = uDark * exp(-pow((d - 0.1) / 0.8, 2.0));
    acc = vec4(vec3(0.0, 0.12, 0.35) * da, da) + acc * (1.0 - da);
    o = vec4(acc.rgb / max(acc.a, 1e-4), acc.a);
  }`;

const panels = [];
function preciseRect(el) {
  // inline styles carry sub-pixel positions; offsetLeft rounds, so sum inline lefts instead
  let x = 0, y = 0, n = el;
  while (n && n !== stage) {
    x += parseFloat(n.style.left) || 0; y += parseFloat(n.style.top) || 0;
    n = n.parentElement;
  }
  return [x, y, parseFloat(el.style.width), parseFloat(el.style.height)];
}
const four = (v) => Array.isArray(v) ? v : [v, v, v, v];
const sceneA = new THREE.Scene(), sceneB = new THREE.Scene();
for (const el of document.querySelectorAll('[data-glass]')) {
  const name = el.dataset.glass; const m = M[name]; if (!m) continue;
  const rect = preciseRect(el);
  const st = (i) => m.stops[Math.min(i, m.stops.length - 1)];
  const L = m.lights || [];
  const band = m.band || [0, 0, [0, 0, 0], [0, 0, 0]];
  const u = {
    uRes: { value: new THREE.Vector2() }, uDpr: { value: 1 }, uStage: { value: new THREE.Vector3() },
    uRect: { value: new THREE.Vector4(...rect) }, uMargin: { value: 14 }, uR: { value: m.r },
    uL0: { value: null }, uL1: { value: null }, uL2: { value: null }, uL3: { value: null }, uL4: { value: null }, uL5: { value: null }, uL6: { value: null },
    uSigma: { value: m.sigma },
    uTs: { value: Array.from({ length: 6 }, (_, i) => st(i)[0]) },
    uGs: { value: Array.from({ length: 6 }, (_, i) => st(i)[1]) },
    uFs: { value: Array.from({ length: 6 }, (_, i) => new THREE.Vector3(...st(i)[2])) },
    uNS: { value: m.stops.length },
    uLt: { value: [0, 1].map((k) => new THREE.Vector4(...(L[k] ? L[k].slice(0, 4) : [0, 0, 1, 1]))) },
    uLtA: { value: [0, 1].map((k) => (L[k] ? L[k][4] : 0)) },
    uLtC: { value: [0, 1].map((k) => new THREE.Vector3(...(L[k] ? L[k][5] : [255, 255, 255]))) },
    uRefract: { value: m.refract }, uBevel: { value: m.bevel },
    uRimO: { value: new THREE.Vector4(...four(m.rimO)) }, uRimI: { value: new THREE.Vector4(...four(m.rimI)) },
    uInset: { value: new THREE.Vector4(...four(m.inset)) }, uUo: { value: m.uo ?? 1.4 }, uWo: { value: m.wo ?? 0.8 }, uWi: { value: m.wi ?? 0.8 },
    uBand0: { value: new THREE.Vector4(...band[2], band[0]) }, uBand1: { value: new THREE.Vector4(...band[3], band[1]) },
    uBandOn: { value: m.band ? 1 : 0 }, uBandSigma: { value: m.bandSigma ?? m.sigma },
    uDark: { value: m.dark }, uGlow: { value: m.glow }, uSheen: { value: m.sheen || 0 },
    uLine: { value: new THREE.Vector3(...(m.line || [255, 255, 255])) }, uLineA: { value: m.line ? (m.lineA ?? 0.9) : 0 },
  };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: GLASS_VS, fragmentShader: GLASS_FS, uniforms: u,
    transparent: true, depthTest: false, depthWrite: false, blending: THREE.NormalBlending });
  const mesh = new THREE.Mesh(quadGeo, mat); mesh.frustumCulled = false;
  (m.level === 0 ? sceneA : sceneB).add(mesh);
  panels.push({ el, name, m, u, mesh });
}

