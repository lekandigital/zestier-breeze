/**
 * GLSL shaders for the single-canvas Three.js Aero glass renderer.
 * - Separable Gaussian blur shader for precomputed frosted glass mip targets.
 * - Unified multi-panel SDF refraction, double-rim, directional highlight,
 *   and Aero atmospheric glint composite shader.
 */

export const QUAD_VERTEX_SHADER = /* glsl */ `
varying vec2 vUv;

void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`;

export const BLUR_FRAGMENT_SHADER = /* glsl */ `
precision highp float;

uniform sampler2D tInput;
uniform vec2 uTexelSize;
uniform vec2 uDirection;
uniform float uRadius;

varying vec2 vUv;

void main() {
  vec2 stepUv = uDirection * uTexelSize * uRadius;
  vec3 acc = texture2D(tInput, clamp(vUv, vec2(0.001), vec2(0.999))).rgb * 0.1621028;

  const float weights[4] = float[4](0.148957, 0.115876, 0.076252, 0.042442);
  const float offsets[4] = float[4](1.4, 3.3, 5.3, 7.4);

  for (int i = 0; i < 4; i++) {
    vec2 off = stepUv * offsets[i];
    vec3 a = texture2D(tInput, clamp(vUv + off, vec2(0.001), vec2(0.999))).rgb;
    vec3 b = texture2D(tInput, clamp(vUv - off, vec2(0.001), vec2(0.999))).rgb;
    acc += (a + b) * weights[i];
  }

  gl_FragColor = vec4(acc, 1.0);
}
`;

export const MAX_GLASS_PANELS = 24;

export const GLASS_FRAGMENT_SHADER = /* glsl */ `
precision highp float;

#define MAX_PANELS ${MAX_GLASS_PANELS}

uniform sampler2D uBgTex;
uniform sampler2D uBlurMidTex;
uniform sampler2D uBlurHeavyTex;
uniform vec2 uResolution;
uniform vec2 uTexSize;
uniform float uDpr;
uniform float uIsCheckerboard;
uniform float uShowAccents;
uniform int uPanelCount;

// x, y, width, height in CSS pixels (top-left origin)
uniform vec4 uPanelRect[MAX_PANELS];
// x: cornerRadius, y: bevelWidth, z: frostMix (0=clear, 1=milky), w: styleKind
// styleKind:
//   0 = clear structural container (nav-rail, main-frame)
//   1 = search pill / circular gear button (ultra-clear center, crisp double rim, opposing highlights)
//   2 = glossy Aero active pill (nav-active, nav-post)
//   3 = soft blue submit pill (compose-submit)
//   4 = milky frosted content card (composer, feed, right-panel, right-nested)
//   5 = clear-tinted glass card (profile-card, right-footer, avatars, inner boxes)
uniform vec4 uPanelParam[MAX_PANELS];
// r, g, b: base tint color, a: tint opacity
uniform vec4 uPanelTint[MAX_PANELS];
// x: refractionPx, y: outerRimBoost, z: innerRimBoost, w: shadowStrength
uniform vec4 uPanelOptics[MAX_PANELS];

varying vec2 vUv;

vec2 toCoverUv(vec2 cssPos) {
  float viewAspect = uResolution.x / max(uResolution.y, 1.0);
  float texAspect = uTexSize.x / max(uTexSize.y, 1.0);
  vec2 uv = vec2(cssPos.x / uResolution.x, 1.0 - cssPos.y / uResolution.y);
  if (viewAspect > texAspect) {
    float scale = texAspect / viewAspect;
    uv.y = (uv.y - 0.5) * scale + 0.5;
  } else {
    float scale = viewAspect / texAspect;
    uv.x = (uv.x - 0.5) * scale + 0.5;
  }
  return clamp(uv, vec2(0.001), vec2(0.999));
}

float sdRoundBox(vec2 p, vec2 center, vec2 halfSize, float radius) {
  float r = min(radius, min(halfSize.x, halfSize.y));
  vec2 q = abs(p - center) - (halfSize - r);
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

vec2 gradRoundBox(vec2 p, vec2 center, vec2 halfSize, float radius) {
  const float eps = 0.65;
  float dx = sdRoundBox(p + vec2(eps, 0.0), center, halfSize, radius)
           - sdRoundBox(p - vec2(eps, 0.0), center, halfSize, radius);
  float dy = sdRoundBox(p + vec2(0.0, eps), center, halfSize, radius)
           - sdRoundBox(p - vec2(0.0, eps), center, halfSize, radius);
  vec2 g = vec2(dx, dy);
  float len = length(g);
  return len > 1e-5 ? g / len : vec2(0.0, -1.0);
}

vec3 sampleBackground(vec2 cssPos, float blurAmount) {
  vec2 uv = toCoverUv(cssPos);
  vec3 sharp = texture2D(uBgTex, uv).rgb;
  if (blurAmount <= 0.001) return sharp;
  vec3 mid = texture2D(uBlurMidTex, uv).rgb;
  if (blurAmount <= 0.5) {
    return mix(sharp, mid, blurAmount * 2.0);
  }
  vec3 heavy = texture2D(uBlurHeavyTex, uv).rgb;
  return mix(mid, heavy, (blurAmount - 0.5) * 2.0);
}

float sparkleStar(vec2 p, vec2 center, float size) {
  vec2 d = p - center;
  float dist = length(d * vec2(0.75, 1.45));
  float core = exp(-dist * dist / (size * size * 0.055));
  float horiz = exp(-abs(d.y) / max(0.75, size * 0.035)) * exp(-abs(d.x) / (size * 2.1));
  float vert  = exp(-abs(d.x) / max(0.75, size * 0.035)) * exp(-abs(d.y) / (size * 0.22));
  return clamp(core * 1.15 + (horiz + vert) * 0.75, 0.0, 1.25);
}

vec3 shadeDropShadow(vec3 baseCol, vec2 p, vec2 center, vec2 halfSize, float radius, float strength) {
  if (strength <= 0.001) return baseCol;
  float dOff = sdRoundBox(p - vec2(0.0, 2.5), center, halfSize, radius);
  if (dOff > 0.0 && dOff < 18.0) {
    float sh = exp(-pow(dOff / 6.2, 1.65)) * strength;
    baseCol *= (1.0 - sh);
  }
  return baseCol;
}

float waterDroplet(vec2 p, vec2 center, float r, inout vec3 col) {
  vec2 d = p - center;
  float dist = length(d);
  if (dist > r + 4.0) return 0.0;
  float aa = smoothstep(r + 0.8, r - 0.6, dist);
  vec2 nd = d / max(r, 1.0);
  // Subtle lower rim brighten + upper internal shadow + crisp specular dot
  float bodyShade = mix(0.84, 1.18, smoothstep(-0.8, 0.85, nd.y));
  float spec = exp(-dot(nd - vec2(-0.34, -0.36), nd - vec2(-0.34, -0.36)) * 18.0);
  float rimBot = exp(-pow((dist - r * 0.86) / 1.2, 2.0)) * smoothstep(-0.1, 0.85, nd.y);
  float edgeShadow = exp(-pow((dist - r - 1.3) / 1.4, 2.0)) * 0.22;
  col *= (1.0 - edgeShadow);
  vec3 dropCol = col * bodyShade + vec3(0.55, 0.76, 0.95) * (rimBot * 0.45) + vec3(0.95) * (spec * 0.85);
  col = mix(col, dropCol, aa);
  return aa;
}

void main() {
  vec2 p = vec2(gl_FragCoord.x / uDpr, uResolution.y - gl_FragCoord.y / uDpr);

  // Start with crisp background
  vec3 color = sampleBackground(p, 0.0);

  // Ambient subtle top-edge flare outside main-frame when wallpaper mode
  vec2 flareCenter = vec2(uResolution.x * 0.598, 24.0);
  if (uShowAccents > 0.5 && uIsCheckerboard < 0.5) {
    vec2 fdOut = (p - flareCenter) / vec2(120.0, 18.0);
    float flareOut = exp(-dot(fdOut, fdOut) * 1.4);
    color = mix(color, vec3(0.84, 0.94, 1.0), clamp(flareOut * 0.35, 0.0, 0.45));
  }

  for (int i = 0; i < MAX_PANELS; i++) {
    if (i >= uPanelCount) break;

    vec4 rect = uPanelRect[i];
    if (rect.z <= 0.5 || rect.w <= 0.5) continue;

    // Fast bounding-box cull with margin for outer shadow & rim bloom
    float margin = 20.0;
    if (p.x < rect.x - margin || p.x > rect.x + rect.z + margin ||
        p.y < rect.y - margin || p.y > rect.y + rect.w + margin) {
      continue;
    }

    vec2 center = rect.xy + rect.zw * 0.5;
    vec2 halfSize = rect.zw * 0.5;
    vec4 param = uPanelParam[i];
    vec4 tint = uPanelTint[i];
    vec4 optics = uPanelOptics[i];

    float radius = param.x;
    float bevelWidth = max(param.y, 1.0);
    float frost = param.z;
    int kind = int(param.w + 0.5);

    float d = sdRoundBox(p, center, halfSize, radius);

    // Subtle soft drop shadow just outside the panel
    if (d > -0.5) {
      color = shadeDropShadow(color, p, center, halfSize, radius, optics.w);
    }

    // Main panel fill + refraction + double rim (clipped cleanly to panel AA edge)
    float aa = smoothstep(0.95, -0.75, d);
    if (aa <= 0.001 && d > 4.0) continue;

    vec2 n = gradRoundBox(p, center, halfSize, radius);
    vec2 localUv = clamp((p - rect.xy) / max(rect.zw, vec2(1.0)), 0.0, 1.0);

    // Bevel coordinate: 0 at outer edge (d=0), 1 at inner end of bevel (d=-bevelWidth)
    float bevelU = clamp(-d / bevelWidth, 0.0, 1.0);
    // Curved lens slope: flat 0 in center, rising smoothly toward outer rim
    float rimCurve = pow(1.0 - bevelU, 1.95);
    float refractPx = optics.x * rimCurve;

    // Directional bevel distortion (bends background inward near edge & caps)
    vec2 disp = -n * refractPx;
    float chromFactor = (uIsCheckerboard > 0.5) ? 0.0 : ((kind == 1 || kind == 0) ? 0.05 : 0.02);
    float chromSpread = chromFactor * refractPx;

    float interiorBlur = frost * (1.0 - 0.35 * rimCurve);
    vec3 refracted;
    if (chromSpread > 0.06) {
      refracted.r = sampleBackground(p + disp + n * chromSpread, interiorBlur).r;
      refracted.g = sampleBackground(p + disp, interiorBlur).g;
      refracted.b = sampleBackground(p + disp - n * chromSpread, interiorBlur).b;
    } else {
      refracted = sampleBackground(p + disp, interiorBlur);
    }

    vec3 glass = refracted;

    if (kind == 1) {
      // Search pill & gear circular button:
      // Clear blue center with subtle Fresnel veil + rich double rim + asymmetric opposing highlights
      float verticalEdge = smoothstep(0.24, 0.96, abs(localUv.y - 0.5) * 2.0);
      float checkerScale = (uIsCheckerboard > 0.5) ? 0.14 : 1.0;

      // Clear deep-blue center lift (preserves crisp sky transparency while lifting cyan slightly)
      float centerAlpha = mix(tint.a * 0.55, tint.a * 1.15, verticalEdge) * checkerScale;
      glass = mix(glass, tint.rgb, clamp(centerAlpha, 0.0, 0.36));

      // Strong left-cap soft glowing bevel + wide right-bottom creamy glass sheen
      float leftCapGlow = exp(-pow(localUv.x / 0.24, 2.0)) * smoothstep(0.98, 0.08, localUv.y) * smoothstep(1.0, 0.04, bevelU * 0.45);
      float botBand = smoothstep(0.56, 0.95, localUv.y) * smoothstep(1.0, 0.04, bevelU * 0.50);
      float botRightWeight = mix(0.45, 1.38, smoothstep(0.18, 0.88, localUv.x));
      float innerMilkyGlow = exp(-pow((d + 4.4) / 3.8, 2.0)) * smoothstep(-0.22, 0.85, n.y) * botRightWeight;
      float rightLowerBloom = smoothstep(0.60, 0.98, localUv.x) * smoothstep(0.20, 0.94, localUv.y) * smoothstep(1.0, 0.08, bevelU * 0.35);
      glass = mix(
        glass,
        vec3(0.74, 0.91, 1.0),
        clamp((innerMilkyGlow * 0.34 + botBand * 0.09 + leftCapGlow * 0.34 + rightLowerBloom * 0.26) * checkerScale, 0.0, 0.58)
      );

      // Subtle diagonal soft glare near top-right cap of pill
      float topRightSheen = smoothstep(0.78, 0.98, localUv.x) * smoothstep(0.54, 0.06, localUv.y);
      glass += vec3(0.12, 0.17, 0.22) * topRightSheen * (1.0 - uIsCheckerboard * 0.72);

      // Main frame top-flare localized softly into the far top-left corner of the pill (wallpaper mode only)
      if (uShowAccents > 0.5 && uIsCheckerboard < 0.5) {
        vec2 topLeftDist = (p - vec2(uResolution.x * 0.674, 34.0)) / vec2(78.0, 34.0);
        float flareBleed = exp(-dot(topLeftDist, topLeftDist));
        glass = mix(glass, vec3(0.84, 0.94, 1.0), flareBleed * 0.36);
      }

      // Double-rim profile:
      // 1) Sharp outer rim right at d ≈ -0.65 px
      // 2) Dark refraction valley at d ≈ -2.05 px
      // 3) Inner bright caustic rim at d ≈ -3.65 px
      float outerRim = exp(-pow((d + 0.65) / 0.88, 2.0));
      float trough   = exp(-pow((d + 2.05) / 0.78, 2.0));
      float innerRim = exp(-pow((d + 3.65) / 1.18, 2.0));

      // Opposing directional light anisotropy matching e7-glass-pill-search-bar.png:
      // - Left cap & top-left arc is brightest
      // - Top-right-mid dips softly around localUv.x ≈ 0.72
      // - Bottom-right arc is bright; bottom-left is softer
      vec2 keyDir = normalize(vec2(-0.64, -0.76));
      float keyDot = dot(n, keyDir);
      float topArc = clamp(-n.y, 0.0, 1.0);
      float botArc = clamp(n.y, 0.0, 1.0);
      float leftCap = clamp(-n.x, 0.0, 1.0);
      float rightCap = clamp(n.x, 0.0, 1.0);

      float topProfile = mix(1.18, 0.34, smoothstep(0.18, 0.73, localUv.x))
                       + 0.36 * smoothstep(0.74, 0.94, localUv.x);
      float botProfile = mix(0.48, 1.08, smoothstep(0.08, 0.78, localUv.x));
      float dirLight = topArc * topProfile
                     + botArc * botProfile
                     + leftCap * 1.18
                     + rightCap * 0.62;
      dirLight = clamp(dirLight * 0.96 + max(keyDot, 0.0) * 0.24, 0.35, 1.35);

      // Dark trough deepens edge separation without turning black
      glass *= (1.0 - trough * (0.15 + 0.08 * (1.0 - uIsCheckerboard)));

      vec3 outerCol = vec3(0.88, 0.965, 1.0);
      vec3 innerCol = vec3(0.72, 0.91, 1.0);
      glass = mix(glass, outerCol, clamp(outerRim * optics.y * dirLight, 0.0, 0.94));
      glass = mix(glass, innerCol, clamp(innerRim * optics.z * (0.58 + 0.56 * dirLight), 0.0, 0.80));

    } else if (kind == 2) {
      // Vivid glossy Aero blue pills (active Home nav & Post feather pill)
      bool isHomePill = rect.w < 54.0;
      vec3 topBlue = isHomePill ? vec3(0.08, 0.52, 0.96) : vec3(0.05, 0.54, 0.96);
      vec3 midBlue = isHomePill ? vec3(0.01, 0.31, 0.88) : vec3(0.01, 0.38, 0.90);
      vec3 botCyan = isHomePill ? vec3(0.04, 0.55, 0.94) : vec3(0.09, 0.72, 0.98);
      vec3 pillGrad = mix(topBlue, midBlue, smoothstep(0.08, 0.48, localUv.y));
      pillGrad = mix(pillGrad, botCyan, smoothstep(0.48, 0.95, localUv.y));

      // Top glossy Aqua reflection band + gentle left/right specular sweep
      float topGloss = smoothstep(0.46, 0.06, localUv.y) * smoothstep(0.0, 0.20, localUv.y);
      pillGrad += vec3(0.18, 0.26, 0.24) * topGloss * (isHomePill ? 0.52 : 0.62);
      float rightGloss = smoothstep(0.35, 0.88, localUv.x) * smoothstep(0.85, 0.12, localUv.y);
      pillGrad += vec3(0.14, 0.24, 0.28) * rightGloss * (isHomePill ? 0.34 : 0.44);
      if (isHomePill) {
        float leftFrost = exp(-pow((localUv.x - 0.08) / 0.14, 2.0)) * 0.22;
        pillGrad = mix(pillGrad, vec3(0.75, 0.91, 1.0), leftFrost);
      }

      float checkerKeep = (uIsCheckerboard > 0.5) ? 0.58 : 0.92;
      glass = mix(glass, pillGrad, checkerKeep);

      float outerRim = exp(-pow((d + 0.65) / 0.85, 2.0));
      float trough   = exp(-pow((d + 2.1) / 0.8, 2.0));
      float innerRim = exp(-pow((d + 3.7) / 1.1, 2.0));
      float dir = 0.68 + 0.36 * max(dot(n, normalize(vec2(-0.55, -0.82))), 0.0)
                + 0.24 * max(dot(n, normalize(vec2(0.55, 0.82))), 0.0);
      glass *= (1.0 - trough * 0.17);
      glass = mix(glass, vec3(0.86, 0.97, 1.0), clamp(outerRim * optics.y * dir, 0.0, 0.94));
      glass = mix(glass, vec3(0.60, 0.89, 1.0), clamp(innerRim * optics.z, 0.0, 0.68));

    } else if (kind == 3) {
      // Soft ice-blue glossy submit pill in composer
      vec3 topIce = vec3(0.67, 0.82, 0.99);
      vec3 botIce = vec3(0.51, 0.71, 0.97);
      vec3 submitGrad = mix(topIce, botIce, localUv.y);
      float topSheen = smoothstep(0.46, 0.06, localUv.y) * 0.14;
      submitGrad += vec3(0.14, 0.16, 0.18) * topSheen;
      float alpha = (uIsCheckerboard > 0.5) ? 0.64 : 0.89;
      glass = mix(glass, submitGrad, alpha);

      float outerRim = exp(-pow((d + 0.65) / 0.85, 2.0));
      float innerRim = exp(-pow((d + 3.0) / 1.0, 2.0));
      glass = mix(glass, vec3(0.94, 0.98, 1.0), clamp(outerRim * optics.y, 0.0, 0.92));
      glass = mix(glass, vec3(0.80, 0.92, 1.0), clamp(innerRim * optics.z, 0.0, 0.55));

    } else if (kind == 4) {
      // Milkier frosted content panels (composer, feed, right-panel, right-nested)
      float topLight = smoothstep(1.0, 0.0, localUv.y) * 0.05;
      float diagSheen = smoothstep(0.15, 0.95, localUv.x * 0.65 + (1.0 - localUv.y) * 0.45) * 0.06;
      float alpha = tint.a * ((uIsCheckerboard > 0.5) ? 0.72 : 1.0);
      vec3 milkyTint = tint.rgb + vec3(topLight + diagSheen);
      glass = mix(glass, milkyTint, clamp(alpha, 0.0, 0.95));

      // Extra soft right/top-right cloudy light sheen on frosted content cards + luminous lower feed grass reflection
      float rightLight = smoothstep(0.5, 0.98, localUv.x) * smoothstep(0.85, 0.08, localUv.y) * 0.08;
      glass = mix(glass, vec3(0.95, 0.985, 1.0), rightLight * (1.0 - uIsCheckerboard * 0.65));
      if (rect.w > 700.0 && rect.z > 600.0) {
        float midMask = exp(-pow((localUv.x - 0.48) / 0.35, 2.0));
        float lowerMist = smoothstep(0.74, 0.98, localUv.y) * midMask * 0.11 * (1.0 - uIsCheckerboard * 0.75);
        glass = mix(glass, vec3(0.86, 0.95, 0.94), lowerMist);
      }

      // Subtle inner edge lighting + double rim
      float outerRim = exp(-pow((d + 0.7) / 0.9, 2.0));
      float trough   = exp(-pow((d + 2.2) / 0.85, 2.0));
      float innerRim = exp(-pow((d + 3.8) / 1.25, 2.0));
      float dir = 0.70 + 0.34 * max(dot(n, normalize(vec2(-0.6, -0.8))), 0.0)
                + 0.20 * max(dot(n, normalize(vec2(0.5, 0.8))), 0.0);

      glass *= (1.0 - trough * 0.055);
      glass = mix(glass, vec3(0.95, 0.985, 1.0), clamp(outerRim * optics.y * dir, 0.0, 0.93));
      glass = mix(glass, vec3(0.88, 0.96, 1.0), clamp(innerRim * optics.z, 0.0, 0.60));

    } else if (kind == 6) {
      // Nested glass layers (right-nested, right-nested-thumb, audience-pill, avatars, right-more):
      // Inherit underlying composited frosted glass cleanly while refracting at the bevel and catching bright double rims
      float carry = mix(0.32, 0.80, bevelU);
      if (uIsCheckerboard > 0.5) carry *= 0.65;
      vec3 baseLayer = mix(glass, color, carry);
      float diagLight = smoothstep(0.25, 0.98, localUv.x * 0.65 + (1.0 - localUv.y) * 0.45);
      vec3 overlayTint = tint.rgb + vec3(diagLight * 0.06);
      float alpha = tint.a * ((uIsCheckerboard > 0.5) ? 0.55 : 1.0);
      glass = mix(baseLayer, overlayTint, clamp(alpha, 0.0, 0.85));

      // Extra soft icy highlight on top-right of nested promo card
      if (rect.z > 200.0) {
        float cornerGlow = smoothstep(0.45, 0.98, localUv.x) * smoothstep(0.78, 0.05, localUv.y);
        glass = mix(glass, vec3(0.92, 0.97, 1.0), cornerGlow * 0.28 * (1.0 - uIsCheckerboard * 0.7));
      }

      float outerRim = exp(-pow((d + 0.65) / 0.85, 2.0));
      float trough   = exp(-pow((d + 2.0) / 0.80, 2.0));
      float innerRim = exp(-pow((d + 3.4) / 1.15, 2.0));
      float dir = 0.72 + 0.32 * max(dot(n, normalize(vec2(-0.6, -0.8))), 0.0)
                + 0.20 * max(dot(n, normalize(vec2(0.55, 0.8))), 0.0);

      glass *= (1.0 - trough * 0.045);
      glass = mix(glass, vec3(0.96, 0.99, 1.0), clamp(outerRim * optics.y * dir, 0.0, 0.92));
      glass = mix(glass, vec3(0.88, 0.96, 1.0), clamp(innerRim * optics.z, 0.0, 0.56));

    } else {
      // kind == 0 (clear structural nav-rail & main-frame) or kind == 5 (clear-tinted cards)
      float edgeFresnel = smoothstep(28.0, 0.0, -d) * 0.14;
      float topGrad = smoothstep(0.55, 0.0, localUv.y) * 0.09;
      float checkerScale = (uIsCheckerboard > 0.5) ? 0.45 : 1.0;

      // Subtle interior haze/tint
      float alpha = (tint.a + edgeFresnel * 0.45 + topGrad * 0.45) * checkerScale;
      glass = mix(glass, tint.rgb, clamp(alpha, 0.0, 0.78));

      // Top-left corner & localized top-right corner sheen on clear structural frames
      if (kind == 0) {
        float isNav = (rect.z < 500.0) ? 1.0 : 0.0;
        float cornerTL = exp(-length((localUv - vec2(0.18, 0.03)) * vec2(1.7, 3.4)) * 1.85) * isNav;
        float navCornerTR = exp(-length((localUv - vec2(0.88, 0.03)) * vec2(2.2, 4.2)) * 2.1) * isNav;
        float cornerTR = exp(-length((localUv - vec2(0.985, 0.015)) * vec2(12.0, 14.0)) * 2.2);
        float upperNav = smoothstep(0.14, 0.0, localUv.y) * 0.16 * isNav;
        float mainTopBar = (1.0 - isNav) * smoothstep(0.085, 0.0, localUv.y) * smoothstep(0.66, 0.22, localUv.x) * smoothstep(0.04, 0.32, localUv.x) * 0.26;

        // Sunlight bloom & diagonal ray inside main-frame top area (actually visible above sky!)
        float mainSun = 0.0;
        if (isNav < 0.5 && uShowAccents > 0.5) {
          vec2 washCenter = vec2(uResolution.x * 0.580, 40.0);
          vec2 wd = (p - washCenter) / vec2(265.0, 44.0);
          float sunWash = exp(-dot(wd, wd) * 1.1);

          vec2 fd = (p - flareCenter) / vec2(170.0, 38.0);
          float flareGlow = exp(-dot(fd, fd) * 1.15);

          vec2 rayDelta = p - flareCenter;
          float rayProj = dot(rayDelta, normalize(vec2(0.76, 0.65)));
          float rayPerp = abs(dot(rayDelta, normalize(vec2(-0.65, 0.76))));
          float diagRay = smoothstep(-10.0, 160.0, rayProj) * exp(-rayProj / 145.0) * exp(-rayPerp / 24.0);
          mainSun = clamp(sunWash * 0.34 + flareGlow * 0.52 + diagRay * 0.28, 0.0, 0.74);
        }

        glass = mix(glass, vec3(0.88, 0.96, 1.0), clamp((cornerTL * 0.62 + navCornerTR * 0.42 + cornerTR * 0.60 + upperNav + mainTopBar + mainSun) * (1.0 - uIsCheckerboard * 0.75), 0.0, 0.80));
      }

      float outerRim = exp(-pow((d + 0.75) / 0.92, 2.0));
      float trough   = exp(-pow((d + 2.4) / 0.95, 2.0));
      float innerRim = exp(-pow((d + 4.3) / 1.35, 2.0));
      float dir = 0.66 + 0.38 * max(dot(n, normalize(vec2(-0.6, -0.8))), 0.0)
                + 0.22 * max(dot(n, normalize(vec2(0.6, 0.8))), 0.0);

      glass *= (1.0 - trough * 0.09);
      glass = mix(glass, vec3(0.92, 0.975, 1.0), clamp(outerRim * optics.y * dir, 0.0, 0.95));
      glass = mix(glass, vec3(0.78, 0.93, 1.0), clamp(innerRim * optics.z * dir, 0.0, 0.70));
    }

    // Crisp panel blending
    color = mix(color, glass, aa);

    // Outer ambient rim halo just outside the sharp border (soft 1-3px Aero glass bloom)
    if (d > 0.0 && d < 7.0) {
      float halo = exp(-pow(d / 2.2, 2.0)) * 0.16 * optics.y;
      color += vec3(0.55, 0.80, 0.98) * halo * (1.0 - uIsCheckerboard * 0.65);
    }
  }

  // Aero starburst glints & subtle droplets on outer glass rims (desktop wallpaper mode only)
  if (uShowAccents > 0.5 && uIsCheckerboard < 0.5 && uResolution.x >= 1510.0) {
    float glintMain = sparkleStar(p, vec2(uResolution.x * 0.598, 25.0), 48.0);
    float glintTR   = sparkleStar(p, vec2(uResolution.x * 0.956, 36.0), 26.0);
    float glintTL   = sparkleStar(p, vec2(44.0, 33.0), 20.0);
    float glintNavL = sparkleStar(p, vec2(33.0, 145.0), 12.0);
    float glintBotL = sparkleStar(p, vec2(84.0, 987.0), 14.0);
    color += vec3(0.90, 0.97, 1.0) * (glintMain * 0.78 + glintTR * 0.48 + glintTL * 0.42 + glintNavL * 0.26 + glintBotL * 0.30);

    // Subtle glossy Aero droplets matching reference.png accents
    waterDroplet(p, vec2(uResolution.x * 0.200, uResolution.y * 0.246), 10.5, color);
    waterDroplet(p, vec2(uResolution.x * 0.186, uResolution.y * 0.640), 13.5, color);
    waterDroplet(p, vec2(uResolution.x * 0.980, uResolution.y * 0.518), 11.5, color);
  }

  gl_FragColor = vec4(clamp(color, 0.0, 1.0), 1.0);
}
`;
