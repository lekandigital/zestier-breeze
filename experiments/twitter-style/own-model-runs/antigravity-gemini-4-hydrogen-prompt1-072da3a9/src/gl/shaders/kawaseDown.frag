uniform sampler2D uTex;
uniform vec2 uHalfPixel;
uniform float uOffset;

varying vec2 vUv;

void main() {
  vec4 sum = texture2D(uTex, vUv) * 4.0;
  vec2 off = uHalfPixel * uOffset;
  vec2 dirs[4];
  dirs[0] = vec2(-1.0, -1.0);
  dirs[1] = vec2( 1.0,  1.0);
  dirs[2] = vec2( 1.0, -1.0);
  dirs[3] = vec2(-1.0,  1.0);
  for (int i = 0; i < 4; i++) {
    sum += texture2D(uTex, clamp(vUv + dirs[i] * off, vec2(0.002), vec2(0.998)));
  }
  gl_FragColor = sum * 0.125;
}
