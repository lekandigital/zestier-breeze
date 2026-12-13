uniform sampler2D uTexA;
uniform sampler2D uTexB;
uniform vec2 uViewport;
uniform vec4 uRect;
uniform float uPad;
uniform float uScale;
uniform float uRadius;
uniform float uLodFrac;
uniform float uRefract;
uniform float uBevelW;
uniform vec3 uFrostColor;
uniform float uFrostMix;
uniform vec4 uRimWeights;   // top, side, bot, innerRimAlpha
uniform vec4 uOptics;       // grooveAlpha, innerOff, topBloom, diagSheen
uniform vec4 uShadow;       // blur, alpha, hover, press
uniform float uFocus;

varying vec2 vLocalPx;
varying vec2 vScreenUv;

float sdRoundBox(vec2 p, vec2 b, float r) {
  float rr = min(r, min(b.x, b.y));
  vec2 q = abs(p) - (b - vec2(rr));
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - rr;
}

vec2 boxGrad(vec2 p, vec2 b, float r) {
  float e = 0.75;
  float dx = sdRoundBox(p + vec2(e, 0.0), b, r) - sdRoundBox(p - vec2(e, 0.0), b, r);
  float dy = sdRoundBox(p + vec2(0.0, e), b, r) - sdRoundBox(p - vec2(0.0, e), b, r);
  return normalize(vec2(dx, dy) + vec2(1e-5));
}

vec3 sampleFrost(vec2 uv) {
  vec2 cuv = clamp(uv, vec2(0.002), vec2(0.998));
  return mix(texture2D(uTexA, cuv).rgb, texture2D(uTexB, cuv).rgb, uLodFrac);
}

vec3 shadeGlass(vec2 local, vec2 p, vec2 b, float d, float sc) {
  vec2 g = boxGrad(p, b, uRadius * sc);
  float edgeT = clamp(1.0 + d / max(uBevelW * sc, 1.0), 0.0, 1.0);
  vec2 uvOff = vec2(-g.x, g.y) * (edgeT * edgeT * uRefract * sc) / uViewport;
  vec3 bg = sampleFrost(vScreenUv + uvOff);

  vec3 glass = mix(bg, uFrostColor, uFrostMix);
  float dirW = mix(uRimWeights.y, g.y < 0.0 ? uRimWeights.x : uRimWeights.z, abs(g.y));
  float outerRim = exp(-pow((d + 0.65 * sc) / (0.72 * sc), 2.0)) * dirW;
  float groove = exp(-pow((d + 2.6 * sc) / (1.05 * sc), 2.0)) * uOptics.x;
  float botArc = smoothstep(0.35, 1.0, local.y / max(uRect.w, 1.0));
  float topArc = smoothstep(0.45, 0.0, local.y / max(uRect.w, 1.0));
  float cushion = exp(-pow((d + uOptics.y * sc) / (2.6 * sc), 2.0)) * uRimWeights.w * max(botArc, topArc * 0.65);

  float topY = clamp(local.y / max(uRect.w, 1.0), 0.0, 1.0);
  float topBloom = exp(-topY * 7.5) * uOptics.z;
  vec2 uvN = local / max(uRect.zw, vec2(1.0));
  float diag = abs((uvN.x - 0.88) * 0.9 - (uvN.y - 0.16) * 1.1);
  float sheen = exp(-pow(diag * 19.0, 2.0)) * exp(-pow(length(uvN - vec2(0.88, 0.16)) * 6.5, 2.0)) * uOptics.w;
  float botLuster = smoothstep(0.55, 1.0, uvN.y) * groove * 0.65;

  glass *= (1.0 - groove * 0.08);
  float boost = 1.0 + 0.22 * uShadow.z + 0.28 * uFocus - 0.10 * uShadow.w;
  glass += vec3(0.96, 0.99, 1.0) * ((outerRim + cushion + topBloom + sheen + botLuster) * boost);
  return glass;
}

void main() {
  float sc = max(uScale, 0.1);
  vec2 local = vLocalPx - vec2(uPad);
  vec2 halfB = uRect.zw * 0.5;
  vec2 p = local - halfB;
  float d = sdRoundBox(p, halfB, uRadius * sc);

  float aa = smoothstep(0.9, -0.9, d);
  float padFade = smoothstep(uPad, uPad * 0.22, max(d, 0.0));
  float sh = exp(-max(d, 0.0) / max(uShadow.x * sc, 1.0)) * uShadow.y * step(0.0, d) * padFade;
  float shPart = sh * (1.0 - aa);
  float alpha = aa + shPart;
  vec3 col = shadeGlass(local, p, halfB, d, sc);
  vec3 shCol = vec3(0.03, 0.11, 0.22);
  vec3 outRgb = (col * aa + shCol * shPart) / max(alpha, 1e-4);
  gl_FragColor = vec4(outRgb, alpha);
}
