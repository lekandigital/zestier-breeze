const imageCoordinates = `
const vec2 frame = vec2(1535.0, 1024.0);

vec2 imageUV(vec2 pixel) {
  return vec2(pixel.x / frame.x, 1.0 - pixel.y / frame.y);
}

float bell(float v, float center, float spread) {
  float t = (v - center) / spread;
  return exp(-t * t);
}

float spot(vec2 pixel, vec2 center, vec2 spread) {
  vec2 t = (pixel - center) / spread;
  return exp(-dot(t, t));
}
`

export const vertex = `
precision highp float;
in vec3 position;
uniform vec4 uRect;
out vec2 vPixel;

void main() {
  vPixel = uRect.xy + vec2(position.x + 0.5, 0.5 - position.y) * uRect.zw;
  gl_Position = vec4(vPixel / vec2(1535.0, 1024.0) * vec2(2.0, -2.0) + vec2(-1.0, 1.0), 0.0, 1.0);
}
`

export const backdrop = `
precision highp float;
uniform sampler2D uSource;
uniform bool uGrade;
in vec2 vPixel;
out vec4 pixelColor;
${imageCoordinates}

void main() {
  vec3 color = texture(uSource, imageUV(vPixel)).rgb;
  if (uGrade) {
    float topShade = exp(-vPixel.y / 102.0);
    float leftShade = bell(vPixel.x, 115.0, 385.0);
    float centerLight = bell(vPixel.x, 910.0, 162.0);
    color -= topShade * (1.0 - 0.93 * centerLight) *
      (vec3(0.0, 0.032, 0.061) + leftShade * vec3(0.0, 0.013, 0.055));
    color += spot(vPixel, vec2(15.0, 385.0), vec2(175.0, 140.0)) * vec3(0.035, 0.038, 0.011);
    color -= spot(vPixel, vec2(1535.0, 410.0), vec2(82.0, 250.0)) * vec3(0.010, 0.016, 0.017);
    float grass = smoothstep(0.01, 0.26, color.g - color.b);
    color = mix(color, color * vec3(1.04, 0.98, 0.90), grass);
  }
  pixelColor = vec4(color, 1.0);
}
`

export const surface = `
precision highp float;
uniform sampler2D uSource;
uniform vec4 uBounds;
uniform float uRadius;
uniform float uBevel;
uniform float uRoughness;
uniform float uShadow;
uniform int uKind;
uniform bool uChecker;
in vec2 vPixel;
out vec4 pixelColor;
${imageCoordinates}

float roundedBox(vec2 point, vec2 halfSize, float radius) {
  vec2 corner = abs(point) - halfSize + radius;
  return length(max(corner, 0.0)) + min(max(corner.x, corner.y), 0.0) - radius;
}

vec3 readImage(vec2 coordinate) {
  return texture(uSource, imageUV(coordinate)).rgb;
}

vec3 softenedImage(vec2 point, float spread) {
  vec2 radius = vec2(spread);
  vec3 color = readImage(point) * 0.26;
  color += (readImage(point + vec2(radius.x, 0.0)) + readImage(point - vec2(radius.x, 0.0))) * 0.12;
  color += (readImage(point + vec2(0.0, radius.y)) + readImage(point - vec2(0.0, radius.y))) * 0.12;
  color += (readImage(point + radius * vec2(0.7, 0.7)) + readImage(point - radius * vec2(0.7, 0.7))) * 0.065;
  color += (readImage(point + radius * vec2(0.7, -0.7)) + readImage(point - radius * vec2(0.7, -0.7))) * 0.065;
  return color;
}

void main() {
  vec2 size = uBounds.zw;
  vec2 local = vPixel - uBounds.xy;
  vec2 uv = local / size;
  vec2 center = local - size * 0.5;
  float radius = min(uRadius, min(size.x, size.y) * 0.5);
  float edge = roundedBox(center, size * 0.5, radius);
  float depth = max(0.0, -edge);
  float coverage = 1.0 - smoothstep(-0.4, 0.6, edge);
  float shadowEdge = roundedBox(center - vec2(0.0, 3.0), size * 0.5, radius);
  float shadow = uShadow * bell(max(shadowEdge, 0.0), 0.0, 4.5);
  vec3 shadowColor = vec3(0.018, 0.17, 0.33);
  if (edge > 0.6) {
    pixelColor = vec4(shadowColor, shadow);
    return;
  }

  vec2 dx = vec2(0.25, 0.0);
  vec2 dy = dx.yx;
  vec2 normal = vec2(
    roundedBox(center + dx, size * 0.5, radius) - roundedBox(center - dx, size * 0.5, radius),
    roundedBox(center + dy, size * 0.5, radius) - roundedBox(center - dy, size * 0.5, radius)
  );
  normal /= max(length(normal), 0.01);

  // The steepest part of the bevel displaces the backdrop the most.
  // A wider shoulder eases the displaced image into the quiet, flat center.
  float bevel = 0.68 * bell(depth, 2.1, 3.1) + 0.30 * exp(-depth / 9.0);
  vec2 point = vPixel - normal * uBevel * bevel;
  if (!uChecker) {
    if (uKind == 1) point.y += 11.0 * smoothstep(0.50, 0.89, uv.y);
    if (uKind == 2) {
      point.y += 15.0 * bell(uv.y, 0.43, 0.135) - 11.0 * bell(uv.y, 0.59, 0.12);
    }
    if (uKind == 7) point.y += 12.0 * smoothstep(0.55, 0.82, uv.y);
  }

  float roughness = uRoughness * (uChecker ? 0.48 : 1.0);
  if (uKind == 7) roughness *= 1.0 + 0.42 * smoothstep(0.65, 0.95, uv.y);
  vec3 color = softenedImage(point, roughness);
  vec2 colorSplit = normal * bevel * (uKind == 4 ? 0.45 : 0.65);
  color.r += (readImage(point + colorSplit).r - readImage(point).r) * 0.43;
  color.b += (readImage(point - colorSplit).b - readImage(point).b) * 0.43;

  vec3 rimColor = vec3(0.88, 0.97, 1.0);
  vec3 shoulderColor = rimColor;
  float facing = dot(normal, vec2(-0.59, -0.81));
  float rim = 0.47 + 0.16 * max(facing, 0.0) + 0.10 * max(-facing, 0.0);
  float innerRim = 0.20 + 0.12 * max(facing, 0.0);
  float outerLine = bell(depth, 0.95, 0.72);
  float innerLine = bell(depth, 4.7, 0.84);
  float rimShadow = 0.11 * bell(depth, 2.5, 0.85);
  float shoulder = bell(depth, 5.5, 5.0) * (0.06 + 0.05 * max(facing, 0.0));
  vec3 frost = vec3(0.925, 0.966, 0.995);

  if (uKind == 1) {
    color = mix(color, vec3(0.20, 0.62, 0.85), 0.10);
    color = mix(color, vec3(0.12, 0.69, 0.97),
      0.42 * spot(local, vec2(170.0, 68.0), vec2(420.0, 280.0)));
    float lightWidth = local.x < 548.0 ? 190.0 : mix(149.0, 103.0, smoothstep(5.0, 82.0, local.y));
    color = mix(color, vec3(0.94, 0.979, 1.0),
      0.98 * spot(local, vec2(548.0, 9.0), vec2(lightWidth, 70.0)));
    color += vec3(0.0, 0.026, 0.032) * exp(-local.y / 160.0);
    color = mix(color, vec3(0.44, 0.72, 0.90),
      0.32 * bell(local.y, 107.0, 26.0));
    color = mix(color, vec3(0.65, 0.85, 0.94),
      0.26 * spot(uv, vec2(0.08, 0.39), vec2(0.34, 0.22)));
    color = mix(color, vec3(0.89, 0.96, 1.0),
      0.40 * spot(local, vec2(1080.0, 10.0), vec2(35.0, 97.0)));
    color = mix(color, vec3(0.59, 0.82, 0.95), 0.07 * smoothstep(0.72, 1.0, uv.y));
    rim += 0.20 * (1.0 - uv.x);
    innerRim += 0.17;
    innerLine = bell(depth, 3.15, 0.78);
    rimShadow = 0.09 * bell(depth, 4.65, 0.83);
    shoulder += 0.14 * bell(depth, 8.0, 7.0);
  } else if (uKind == 2) {
    color = mix(color, vec3(0.0, 0.65, 0.96), 0.19 * (1.0 - smoothstep(0.78, 0.99, uv.y)));
    float sweep = 0.61 * spot(local, vec2(150.0, 3.0), vec2(280.0, 69.0));
    color = mix(color, vec3(0.80, 0.95, 1.0), sweep);
    color += vec3(0.0, 0.044, 0.068) * bell(local.y, 59.0, 122.0);
    color = mix(color, vec3(0.92, 0.98, 1.0),
      0.25 * spot(local, vec2(313.0, 11.0), vec2(101.0, 61.0)));
    color = mix(color, vec3(0.69, 0.85, 0.67),
      0.18 * bell(uv.y, 0.965, 0.11));
    color = mix(color, vec3(0.82, 0.96, 0.93),
      0.29 * spot(local, vec2(285.0, 781.0), vec2(92.0, 70.0)));
    rim += 0.26;
    innerRim += 0.20;
    innerLine = bell(depth, 6.25, 0.78);
    rimShadow = 0.085 * bell(depth, 3.9, 0.75);
    shoulder = bell(depth, 8.7, 6.0) * (normal.x > 0.5 ? 0.47 : 0.22);
  } else if (uKind == 3 || uKind == 9) {
    color = mix(color, vec3(0.46, 0.76, 0.56), uKind == 3 ? 0.46 : 0.35);
    color = mix(color, vec3(0.88, 0.98, 0.88),
      (uKind == 3 ? 0.34 : 0.20) * spot(uv, vec2(0.02, 0.08), vec2(0.42, 0.58)));
    rimColor = vec3(0.92, 1.0, 0.92);
    rim += 0.23;
    innerRim += 0.15;
    shoulder += 0.15 * bell(depth, 7.0, 7.0);
  } else if (uKind == 4) {
    vec3 blue = vec3(0.014, 0.392, 0.774);
    color = mix(color, blue, uChecker ? 0.16 : 0.66);
    float upperLeft = spot(local, vec2(-9.0, 2.0), vec2(87.0, 34.0));
    float lowerRight = spot(local, vec2(size.x + 4.0, size.y), vec2(55.0, 21.0));
    color = mix(color, vec3(0.69, 0.87, 1.0), 0.49 * upperLeft);
    color = mix(color, vec3(0.61, 0.82, 0.96), 0.56 * lowerRight);
    float top = 1.0 - smoothstep(0.36, 0.64, uv.y);
    float left = bell(uv.x, 0.12, 0.37);
    float right = bell(uv.x, 0.88, 0.42);
    float cap = bell(uv.x, 0.0, 0.075) + bell(uv.x, 1.0, 0.075);
    rim = mix(0.49 + 0.43 * right, 0.17 + 0.83 * left + 0.19 * right, top);
    rim = max(rim, 0.88 * cap);
    rimColor = vec3(0.965, 0.996, 1.0);
    outerLine = bell(depth, mix(0.35, 0.63, top), 0.71);
    innerLine = bell(depth, mix(3.2, 2.95, top), mix(1.03, 0.89, top));
    float endFlash = bell(local.x, size.x - 15.0, 22.0);
    innerRim = mix(0.20, 0.055 + 0.085 * left + 0.25 * cap + 0.68 * endFlash, top);
    rimShadow = 0.08 * bell(depth, 1.53, 0.57);
    shoulderColor = vec3(0.51, 0.81, 0.99);
    shoulder = bell(depth, 4.7, mix(4.7, 5.0, top)) * mix(0.17 + 0.16 * right, 0.06 + 0.12 * left, top);
    shoulder += 0.25 * spot(local, vec2(size.x - 10.0, 0.8), vec2(33.0, 6.8));
  } else if (uKind == 5) {
    color = mix(color, vec3(0.20, 0.52, 0.77), 0.37);
    color = mix(color, rimColor, 0.20 * bell(uv.y, 0.98, 0.55) + 0.38 * spot(uv, vec2(0.19, 0.04), vec2(0.51, 0.29)));
    rim += 0.23;
    innerRim += 0.12;
    innerLine = bell(depth, 2.5, 0.57);
  } else if (uKind == 6 || uKind == 7 || uKind == 8) {
    float opacity;
    if (uKind == 6) {
      opacity = 0.95 - 0.11 * smoothstep(0.60, 1.0, uv.x);
      color = mix(color, frost, opacity * (uChecker ? 0.65 : 1.0));
      color = mix(color, vec3(1.0), 0.49 * spot(uv, vec2(0.77, 0.04), vec2(0.20, 0.66)));
    } else if (uKind == 7) {
      float meadow = smoothstep(0.70, 1.0, uv.y);
      float right = smoothstep(0.50, 0.93, uv.x);
      float clearing = smoothstep(0.825, 1.02, uv.y);
      opacity = mix(0.92 - 0.13 * right, 0.91, smoothstep(0.69, 0.82, uv.y)) - 0.28 * clearing;
      opacity -= 0.10 * spot(uv, vec2(0.15, 0.42), vec2(0.26, 0.16));
      frost = mix(vec3(0.918, 0.959, 0.986), vec3(0.755, 0.923, 0.909), meadow);
      color = mix(color, frost, opacity * (uChecker ? 0.65 : 1.0));
      color = mix(color, vec3(0.96, 0.99, 1.0),
        0.21 * spot(uv, vec2(0.12, 0.21), vec2(0.37, 0.16)));
    } else {
      float trough = spot(uv, vec2(0.67, 0.32), vec2(0.54, 0.34));
      opacity = 0.91 - 0.28 * trough;
      opacity += 0.07 * spot(uv, vec2(0.06, 0.03), vec2(0.34, 0.23));
      frost = mix(vec3(0.92, 0.963, 0.99), vec3(0.81, 0.93, 0.94), smoothstep(0.86, 1.0, uv.y));
      color = mix(color, frost, opacity * (uChecker ? 0.66 : 1.0));
    }
    float meadow = smoothstep(0.76, 1.0, uv.y) * (uKind == 6 ? 0.0 : 1.0);
    rimColor = mix(vec3(0.99, 0.998, 1.0), vec3(0.91, 0.99, 0.96), meadow);
    rim = 0.81 - 0.27 * meadow;
    innerRim = 0.74 - 0.18 * meadow;
    outerLine = bell(depth, 1.17, 1.0);
    innerLine = bell(depth, uKind == 8 ? 7.9 : 5.25, 1.20);
    rimShadow = bell(depth, 3.15, 0.90) * 0.055;
    vec3 bevelTint = mix(vec3(0.57, 0.78, 0.97), vec3(0.47, 0.68, 0.57), meadow);
    vec3 bevelImage = mix(softenedImage(point, roughness), bevelTint, uChecker ? 0.36 : 0.78);
    color = mix(color, bevelImage, bell(depth, 3.35, 2.65) * 0.82);
    shoulder = bell(depth, uKind == 8 ? 8.1 : 6.4, 5.1) * 0.18;
  } else if (uKind == 10 || uKind == 11 || uKind == 12) {
    vec3 blue = vec3(0.0, 0.32, 0.88);
    if (uKind == 11) blue = vec3(0.0, 0.45, 0.82);
    if (uKind == 12) blue = vec3(0.11, 0.52, 0.94);
    color = mix(color, blue, 0.92);
    float slope = uv.y + 0.39 * uv.x;
    vec3 gloss = uKind == 11 ? vec3(0.13, 0.81, 1.0) : vec3(0.42, 0.81, 1.0);
    float shine = 0.54 * bell(slope, 0.09, 0.56);
    if (uKind == 10) {
      shine *= 1.0 - 0.66 * smoothstep(0.47, 0.57, slope);
      color = mix(color, vec3(0.29, 0.16, 0.91), 0.49 * smoothstep(0.57, 1.0, uv.x));
    }
    if (uKind == 11) shine = 0.78 * bell(uv.y + 0.26 * uv.x, 0.18, 0.52);
    color = mix(color, gloss, shine);
    color = mix(color, vec3(0.03, 0.78, 0.98), bell(uv.y, 0.98, 0.16) * 0.37);
    rimColor = vec3(0.74, 0.96, 1.0);
    rim = 0.59 + 0.32 * max(facing, 0.0);
    innerRim = 0.32;
    innerLine = bell(depth, 2.8, 0.78);
  } else if (uKind == 13 || uKind == 14) {
    if (uKind == 13) {
      color = mix(color, vec3(0.57, 0.83, 0.94), 0.37);
      color = mix(color, vec3(0.92, 0.98, 0.99), 0.59 * bell(uv.y, -0.06, 0.58));
      color = mix(color, vec3(0.38, 0.72, 0.87),
        0.35 * spot(uv, vec2(0.56, 0.85), vec2(0.65, 0.62)));
      color = mix(color, vec3(0.96, 1.0, 1.0),
        0.85 * spot(uv, vec2(0.89, 0.10), vec2(0.064, 0.12)));
      color = mix(color, vec3(0.96, 1.0, 1.0),
        0.66 * spot(uv, vec2(0.95, 0.27), vec2(0.036, 0.064)));
      rim = 0.84;
      innerRim = 0.22;
    } else {
      color = mix(color, vec3(0.87, 0.94, 0.98), 0.31);
      rim = 0.91;
      innerRim = 0.04;
      shoulder *= 0.22;
      rimShadow = 0.01;
      outerLine = bell(depth, 0.50, 0.67);
    }
  } else if (uKind == 15 || uKind == 16 || uKind == 19) {
    vec3 tint = uKind == 16 ? vec3(0.31, 0.57, 0.93) : vec3(0.76, 0.85, 0.96);
    color = mix(color, tint, uKind == 16 ? 0.75 : 0.47);
    color = mix(color, vec3(0.95, 0.99, 1.0),
      0.62 * bell(uv.y, 0.04, 0.39) + 0.12 * bell(uv.x, 0.0, 0.43));
    rim = 0.34;
    innerRim = 0.08;
    rimShadow = 0.022;
    innerLine = bell(depth, 2.9, 0.7);
  } else if (uKind == 17 || uKind == 18) {
    if (uKind == 17) {
      color = mix(color, vec3(0.59, 0.80, 0.91), 0.26);
      rimColor = vec3(0.45, 0.70, 0.93);
      rim = 0.47;
      outerLine = bell(depth, 0.30, 0.50);
    } else {
      color = mix(color, vec3(0.76, 0.86, 0.76), 0.42);
      color = mix(color, vec3(0.91, 0.98, 0.96), 0.22 * bell(uv.y, 0.05, 0.57));
      rim = 0.68;
    }
    innerRim = 0.04;
    rimShadow = 0.0;
    shoulder *= 0.10;
  }

  color *= 1.0 - rimShadow;
  color = mix(color, shoulderColor, shoulder);
  color = mix(color, rimColor, innerLine * innerRim);
  color = mix(color, rimColor, outerLine * rim);
  float alpha = coverage + (1.0 - coverage) * shadow;
  pixelColor = vec4(mix(shadowColor, color, coverage / max(alpha, 0.001)), alpha);
}
`
