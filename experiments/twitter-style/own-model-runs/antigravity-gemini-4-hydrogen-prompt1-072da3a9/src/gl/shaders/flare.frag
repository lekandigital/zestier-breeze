uniform sampler2D uFlareTex;
uniform float uIntensity;
uniform vec3 uTint;

varying vec2 vUv;

void main() {
  float f = texture2D(uFlareTex, vUv).r;
  float alpha = f * uIntensity;
  if (alpha < 0.002) discard;
  gl_FragColor = vec4(uTint * alpha, alpha);
}
