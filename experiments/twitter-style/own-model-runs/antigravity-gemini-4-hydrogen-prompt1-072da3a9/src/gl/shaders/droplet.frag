uniform sampler2D uTexBg;
uniform sampler2D uDropNorm;
uniform sampler2D uDropMask;
uniform sampler2D uDropGlint;
uniform vec2 uViewport;
uniform vec4 uCellRect;   // uOff, vOff, uScale, vScale inside 2x2 atlas
uniform float uRefract;
uniform float uOpacity;

varying vec2 vUv;
varying vec2 vScreenUv;

void main() {
  vec2 atlasUv = uCellRect.xy + vUv * uCellRect.zw;
  vec4 msk = texture2D(uDropMask, atlasUv);
  float cov = smoothstep(0.08, 0.32, msk.r);
  if (cov <= 0.005) discard;

  vec3 nrm = texture2D(uDropNorm, atlasUv).xyz * 2.0 - 1.0;
  nrm = normalize(vec3(nrm.x, nrm.y, max(nrm.z, 0.15)));

  vec3 refr = refract(vec3(0.0, 0.0, -1.0), nrm, 1.0 / 1.333);
  vec2 uvShift = (refr.xy * 2.6 - nrm.xy * 0.45) * uRefract / uViewport;
  vec3 bg = texture2D(uTexBg, clamp(vScreenUv + uvShift, vec2(0.002), vec2(0.998))).rgb;

  // Meniscus dark rim using thickness falloff (msk.g) + smooth bright outer edge
  float darkRing = exp(-pow((msk.g - 0.22) / 0.14, 2.0));
  float outerRim = exp(-pow((msk.g - 0.05) / 0.08, 2.0));
  float specKey = pow(max(dot(nrm, normalize(vec3(-0.32, 0.60, 0.72))), 0.0), 42.0);
  float causticArc = pow(max(dot(nrm, normalize(vec3(0.16, -0.82, 0.54))), 0.0), 9.0) * (1.0 - msk.g * 0.70);
  float bakedGlint = texture2D(uDropGlint, atlasUv).r;

  vec3 water = bg * (1.0 - 0.38 * darkRing) + vec3(0.96, 0.99, 1.0) * (specKey * 1.25 + causticArc * 0.78 + bakedGlint * 0.22 + outerRim * 0.42);
  gl_FragColor = vec4(water, cov * uOpacity);
}
