uniform sampler2D uTexA;
uniform vec2 uViewport;
uniform vec4 uRect;
uniform float uPad;
uniform float uScale;
uniform float uRadius;
uniform vec3 uTopColor;
uniform vec3 uMidColor;
uniform vec3 uBotColor;
uniform float uGlossStrength;
uniform float uOpacity;
uniform vec3 uState; // hover, press, focus

varying vec2 vLocalPx;
varying vec2 vScreenUv;

float sdCapsule(vec2 p, vec2 b, float r) {
  float rr = min(r, min(b.x, b.y));
  vec2 q = abs(p) - (b - vec2(rr));
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - rr;
}

vec3 shadeAeroPill(vec2 uvN, float d, float sc) {
  vec3 grad = mix(uTopColor, uMidColor, smoothstep(0.0, 0.50, uvN.y));
  grad = mix(grad, uBotColor, smoothstep(0.55, 1.0, uvN.y));
  grad += vec3(0.04, 0.08, 0.02) * exp(-pow((uvN.x - 0.25) * 1.4, 2.0)) * (1.0 - uvN.y);

  float edgeDark = smoothstep(-2.0 * sc, 0.0, d) * 0.03;
  grad *= (1.0 - edgeDark);

  float shelfCurve = 0.43 - 0.06 * pow((uvN.x - 0.35) * 1.4, 2.0);
  float shelfMask = smoothstep(shelfCurve + 0.06, shelfCurve - 0.16, uvN.y);
  float topGrad = mix(0.75, 0.12, clamp(uvN.y / max(shelfCurve, 0.1), 0.0, 1.0));
  float rim = exp(-pow((d + 0.7 * sc) / (0.8 * sc), 2.0));
  float botBounce = exp(-pow((uvN.y - 0.90) / 0.08, 2.0)) * 0.14;

  vec3 bg = texture2D(uTexA, clamp(vScreenUv, vec2(0.002), vec2(0.998))).rgb;
  vec3 base = mix(bg, grad, uOpacity);
  float lift = 1.0 + 0.18 * uState.x + 0.22 * uState.z - 0.12 * uState.y;
  base += vec3(0.92, 0.97, 1.0) * ((shelfMask * topGrad * uGlossStrength + rim * 0.34 + botBounce) * lift);
  return base;
}

void main() {
  float sc = max(uScale, 0.1);
  vec2 local = vLocalPx - vec2(uPad);
  vec2 halfB = uRect.zw * 0.5;
  float d = sdCapsule(local - halfB, halfB, uRadius * sc);

  float aa = smoothstep(0.9, -0.9, d);
  float padFade = smoothstep(uPad, uPad * 0.20, max(d, 0.0));
  float sh = exp(-max(d, 0.0) / (4.5 * sc)) * 0.16 * step(0.0, d) * padFade;
  float shPart = sh * (1.0 - aa);
  float alpha = aa + shPart;
  vec2 uvN = clamp(local / max(uRect.zw, vec2(1.0)), 0.0, 1.0);
  vec3 col = shadeAeroPill(uvN, d, sc);
  vec3 shCol = vec3(0.01, 0.12, 0.35);
  vec3 outRgb = (col * aa + shCol * shPart) / max(alpha, 1e-4);
  gl_FragColor = vec4(outRgb, alpha);
}
