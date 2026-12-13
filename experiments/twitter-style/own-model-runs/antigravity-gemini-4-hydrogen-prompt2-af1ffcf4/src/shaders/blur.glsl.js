export const blurVertexShader = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

export const blurFragmentShader = /* glsl */ `
  precision highp float;
  uniform sampler2D tInput;
  uniform vec2 uTexelSize;
  uniform vec2 uDirection;
  uniform float uRadius;
  varying vec2 vUv;

  void main() {
    vec2 stepUv = uTexelSize * uDirection * uRadius;
    vec4 sum = texture2D(tInput, clamp(vUv, vec2(0.001), vec2(0.999))) * 0.2270270270;
    sum += texture2D(tInput, clamp(vUv + stepUv * 1.3846153846, vec2(0.001), vec2(0.999))) * 0.3162162162;
    sum += texture2D(tInput, clamp(vUv - stepUv * 1.3846153846, vec2(0.001), vec2(0.999))) * 0.3162162162;
    sum += texture2D(tInput, clamp(vUv + stepUv * 3.2307692308, vec2(0.001), vec2(0.999))) * 0.0702702703;
    sum += texture2D(tInput, clamp(vUv - stepUv * 3.2307692308, vec2(0.001), vec2(0.999))) * 0.0702702703;
    gl_FragColor = sum;
  }
`;

export const copyBackgroundVertexShader = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

// Maps viewport UV to wallpaper UV using CSS background-size: cover semantics
// so 1535x1024 matches 1:1 and arbitrary resizes crop cleanly without stretching.
export const copyBackgroundFragmentShader = /* glsl */ `
  precision highp float;
  uniform sampler2D tBg;
  uniform vec2 uViewportSize;
  uniform vec2 uBgSize;
  varying vec2 vUv;

  void main() {
    float vpAspect = uViewportSize.x / max(uViewportSize.y, 1.0);
    float bgAspect = uBgSize.x / max(uBgSize.y, 1.0);
    vec2 uv = vUv;
    if (vpAspect > bgAspect) {
      float scale = bgAspect / vpAspect;
      uv.y = (uv.y - 0.5) * scale + 0.5;
    } else {
      float scale = vpAspect / bgAspect;
      uv.x = (uv.x - 0.5) * scale + 0.5;
    }
    gl_FragColor = texture2D(tBg, clamp(uv, vec2(0.0), vec2(1.0)));
  }
`;
