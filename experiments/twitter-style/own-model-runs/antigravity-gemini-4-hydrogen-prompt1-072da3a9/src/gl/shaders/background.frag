uniform sampler2D uTex;
uniform vec2 uTexelSize;
uniform vec2 uCoverScale;
uniform vec2 uCoverOffset;

varying vec2 vUv;

vec2 coverUv(vec2 uv) {
  return (uv - 0.5) * uCoverScale + 0.5 + uCoverOffset;
}

void main() {
  vec2 cuv = clamp(coverUv(vUv), vec2(0.001), vec2(0.999));
  gl_FragColor = texture2D(uTex, cuv);
}
