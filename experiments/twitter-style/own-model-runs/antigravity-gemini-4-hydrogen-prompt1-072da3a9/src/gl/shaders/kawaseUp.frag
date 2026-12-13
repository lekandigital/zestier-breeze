uniform sampler2D uTex;
uniform vec2 uHalfPixel;
uniform float uOffset;

varying vec2 vUv;

void main() {
  vec2 off = uHalfPixel * uOffset;
  vec4 sum = vec4(0.0);

  vec2 card[4];
  card[0] = vec2(-2.0, 0.0);
  card[1] = vec2( 2.0, 0.0);
  card[2] = vec2( 0.0, 2.0);
  card[3] = vec2( 0.0,-2.0);

  vec2 diag[4];
  diag[0] = vec2(-1.0,  1.0);
  diag[1] = vec2( 1.0,  1.0);
  diag[2] = vec2( 1.0, -1.0);
  diag[3] = vec2(-1.0, -1.0);

  for (int i = 0; i < 4; i++) {
    sum += texture2D(uTex, clamp(vUv + card[i] * off, vec2(0.002), vec2(0.998)));
    sum += texture2D(uTex, clamp(vUv + diag[i] * off, vec2(0.002), vec2(0.998))) * 2.0;
  }
  gl_FragColor = sum / 12.0;
}
