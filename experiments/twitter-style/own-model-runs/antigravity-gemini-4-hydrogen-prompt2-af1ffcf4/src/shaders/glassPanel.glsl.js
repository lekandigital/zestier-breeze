export const glassPanelVertexShader = /* glsl */ `
  varying vec2 vLocalPx;
  varying vec2 vScreenUv;
  uniform vec2 uPanelSize;
  uniform vec4 uPanelRect; // x, y (top-left CSS px), w, h
  uniform vec2 uViewportSize;

  void main() {
    // PlaneGeometry(1, 1) centered at origin -> uv in [0,1]
    vec2 local01 = position.xy + 0.5; // (0,0) bottom-left, (1,1) top-right in GL
    // Convert to CSS pixel space relative to panel center, Y down
    vLocalPx = vec2(local01.x - 0.5, 0.5 - local01.y) * uPanelSize;

    // Screen UV in GL texture coords (origin bottom-left)
    float cssX = uPanelRect.x + local01.x * uPanelSize.x;
    float cssYTop = uPanelRect.y + (1.0 - local01.y) * uPanelSize.y;
    vScreenUv = vec2(cssX / uViewportSize.x, 1.0 - cssYTop / uViewportSize.y);

    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

export const glassPanelFragmentShader = /* glsl */ `
  precision highp float;

  varying vec2 vLocalPx;
  varying vec2 vScreenUv;

  uniform sampler2D tSharp;
  uniform sampler2D tBlurLow;
  uniform sampler2D tBlurHigh;
  uniform vec2 uViewportSize;
  uniform vec2 uPanelSize;
  uniform float uRadius;
  uniform float uPadPx;        // extra quad margin for outer shadow/glow

  // Optical & material parameters
  uniform float uBevelWidth;   // px width of refracting bevel
  uniform float uRefractPx;    // max UV shift in CSS px at bevel rim
  uniform float uDispersion;   // chromatic split px at rim
  uniform float uFrost;        // 0 = clear glass, 1 = milky frosted content panel
  uniform float uMilkTop;      // top milk veil opacity
  uniform float uMilkBot;      // bottom milk veil opacity
  uniform vec3  uMilkColor;    // milky tint RGB
  uniform vec3  uCenterTint;   // clear blue center tint RGB
  uniform float uCenterTintAmt;// strength of clear center tint
  uniform float uOuterRimStr;  // crisp outer specular rim strength
  uniform float uInnerRimStr;  // secondary inner double-rim ridge strength
  uniform float uInnerRimPos;  // inward px distance of inner rim peak
  uniform float uRimAsym;      // directional top-left/bottom-right asymmetry
  uniform float uShoulderGlow; // diagonal interior caustic / corner sheen
  uniform float uShadowStr;    // exterior contact shadow strength
  uniform float uIsBlueGel;    // 0 = glass, 1 = glossy blue Aero gel button
  uniform float uSunFlare;     // 0..1 top-rim star glint (for outer frame)
  uniform float uSunFlareX;    // normalized X of top sun glint
  uniform float uTopCrown;     // 0..1 extra soft white frost along top edge (for left nav crown)
  uniform float uGelCyan;      // 0..1 cyan boost for compose feather gel pill
  uniform float uIsDroplet;    // 0..1 spherical refractive water droplet
  uniform float uCheckerMode;  // 1.0 when checkerboard is active (keeps grid crystal legible)

  // Signed distance to rounded box in CSS pixels (negative inside, positive outside)
  float sdRoundedBox(vec2 p, vec2 halfSize, float r) {
    float rr = min(r, min(halfSize.x, halfSize.y));
    vec2 q = abs(p) - (halfSize - vec2(rr));
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - rr;
  }

  // Analytical unit inward normal (points from edge toward center)
  vec2 sdRoundedBoxNormal(vec2 p, vec2 halfSize, float r) {
    float eps = 0.5;
    float dx = sdRoundedBox(p + vec2(eps, 0.0), halfSize, r) - sdRoundedBox(p - vec2(eps, 0.0), halfSize, r);
    float dy = sdRoundedBox(p + vec2(0.0, eps), halfSize, r) - sdRoundedBox(p - vec2(0.0, eps), halfSize, r);
    vec2 g = vec2(dx, dy);
    float len = length(g);
    return len > 1e-5 ? (-g / len) : vec2(0.0, 1.0);
  }

  vec3 sampleLayeredGlass(vec2 uv, float frostAmt) {
    vec2 clamped = clamp(uv, vec2(0.0005), vec2(0.9995));
    vec3 sharp = texture2D(tSharp, clamped).rgb;
    vec3 blurL = texture2D(tBlurLow, clamped).rgb;
    vec3 blurH = texture2D(tBlurHigh, clamped).rgb;
    if (frostAmt <= 0.35) {
      return mix(sharp, blurL, clamp(frostAmt / 0.35, 0.0, 1.0));
    }
    return mix(blurL, blurH, clamp((frostAmt - 0.35) / 0.65, 0.0, 1.0));
  }

  void main() {
    vec2 innerSize = max(uPanelSize - vec2(uPadPx * 2.0), vec2(2.0));
    vec2 halfSize = innerSize * 0.5;
    float sd = sdRoundedBox(vLocalPx, halfSize, uRadius);

    // Distance inward from outer edge (d > 0 inside, d < 0 outside)
    float d = -sd;

    // Discard pixels well outside the panel & outer halo
    if (d < -uPadPx) discard;

    // Optional spherical water droplet mode (suppressed in checkerboard calibration mode)
    if (uIsDroplet > 0.5) {
      if (uCheckerMode > 0.5 || d < -2.0) discard;
      float rNorm = clamp(1.0 - d / max(halfSize.x, 1.0), 0.0, 1.0);
      vec2 nDrop = vLocalPx / max(halfSize.x, 1.0);
      float dropAlpha = smoothstep(-0.7, 0.7, d);
      // Spherical lens refraction flips/magnifies background inside droplet
      vec2 dropShift = vec2(-nDrop.x, nDrop.y) * (1.0 - rNorm * rNorm) * halfSize.x * 0.45 / uViewportSize;
      vec3 dCol = texture2D(tSharp, clamp(vScreenUv + dropShift, vec2(0.001), vec2(0.999))).rgb;
      // Top-left crisp white specular highlight & bottom crescent rim
      float spec = exp(-pow(length(nDrop - vec2(-0.36, -0.38)) / 0.24, 2.0)) * 0.85;
      float botRim = smoothstep(0.55, 0.96, rNorm) * clamp(dot(normalize(nDrop + 1e-4), normalize(vec2(0.45, 0.88))), 0.0, 1.0) * 0.55;
      float darkRim = smoothstep(0.75, 1.0, rNorm) * clamp(dot(normalize(nDrop + 1e-4), normalize(vec2(-0.4, -0.8))), 0.0, 1.0) * 0.25;
      float dropShadow = exp(-pow(length(nDrop - vec2(0.15, 0.25)) - 0.95, 2.0) / 0.06) * step(d, 0.2) * 0.28;
      dCol = dCol * (1.0 - darkRim) + vec3(0.92, 0.97, 1.0) * (spec + botRim);
      vec3 outDrop = mix(vec3(0.02, 0.14, 0.25), dCol, dropAlpha);
      gl_FragColor = vec4(outDrop, max(dropAlpha, dropShadow));
      return;
    }

    // Smooth AA alpha at outer rim (reaches ~1.0 before rim peak)
    float insideAlpha = smoothstep(-0.75, 0.30, d);

    // Inward normal in CSS px coords (x right, y down)
    vec2 nIn = sdRoundedBoxNormal(vLocalPx, halfSize, uRadius);
    // Convert to GL texture coords for UV displacement (x right, y up)
    vec2 nUv = vec2(nIn.x, -nIn.y);

    // Normalized panel coords [-1, 1]
    vec2 np = vLocalPx / max(halfSize, vec2(1.0));

    // ---- 1. BEVEL CURVE & LIVE REFRACTION ----
    float bevelT = clamp(1.0 - d / max(uBevelWidth, 1.0), 0.0, 1.0);
    // Steep near rim, smoothly flattening to 0 in center
    float refractCurve = pow(bevelT, 1.55);
    // Slight convex lens bend across the outer half of the bevel, flipping subtly at inner ridge
    float shiftPx = uRefractPx * refractCurve * insideAlpha;
    vec2 pxToUv = 1.0 / uViewportSize;

    // Sample refracted background (with subtle chromatic dispersion right at the curved rim)
    vec2 uvMain = vScreenUv - nUv * shiftPx * pxToUv;
    vec3 refracted;
    if (uDispersion > 0.01 && bevelT > 0.2) {
      float disp = uDispersion * pow(bevelT, 2.0);
      vec2 uvR = vScreenUv - nUv * (shiftPx + disp) * pxToUv;
      vec2 uvB = vScreenUv - nUv * max(0.0, shiftPx - disp) * pxToUv;
      refracted = vec3(
        sampleLayeredGlass(uvR, uFrost * mix(1.0, 0.35, bevelT * 0.6)).r,
        sampleLayeredGlass(uvMain, uFrost * mix(1.0, 0.35, bevelT * 0.6)).g,
        sampleLayeredGlass(uvB, uFrost * mix(1.0, 0.35, bevelT * 0.6)).b
      );
    } else {
      refracted = sampleLayeredGlass(uvMain, uFrost * mix(1.0, 0.45, bevelT * 0.5));
    }

    // ---- 2. INTERIOR TINT, CLEAR BLUE CENTER & MILKY FROST ----
    vec3 glass = refracted;

    if (uIsBlueGel > 0.5) {
      // Glossy Frutiger Aero royal-to-cyan blue gel button (Home / Compose)
      float vT = clamp(vLocalPx.y / max(halfSize.y, 1.0) * 0.5 + 0.5, 0.0, 1.0);
      vec3 topBlue = mix(vec3(0.08, 0.46, 0.96), vec3(0.10, 0.62, 0.98), uGelCyan);
      vec3 midBlue = mix(vec3(0.00, 0.28, 0.85), vec3(0.00, 0.50, 0.89), uGelCyan);
      vec3 botBlue = mix(vec3(0.02, 0.50, 0.94), vec3(0.04, 0.66, 0.97), uGelCyan);
      vec3 gelBase = mix(topBlue, midBlue, smoothstep(0.0, 0.52, vT));
      gelBase = mix(gelBase, botBlue, smoothstep(0.56, 1.0, vT));
      // Subtle translucent blend with refracted background
      glass = mix(refracted * vec3(0.28, 0.58, 1.05), gelBase, 0.88);

      // Classic Aero upper specular gloss highlight
      float glossMask = smoothstep(0.44, 0.34, vT) * smoothstep(0.0, 4.5, d);
      float glossGrad = mix(0.62, 0.10, smoothstep(0.04, 0.40, vT));
      float endFade = smoothstep(1.0, 0.76, abs(np.x));
      glass = mix(glass, vec3(0.86, 0.96, 1.0), glossMask * glossGrad * endFade);
    } else {
      // Clear center icy-blue glass clarity tint (attenuates softly in checkerboard mode so grid pops)
      float tintScale = mix(1.0, 0.42, uCheckerMode);
      glass = mix(glass, uCenterTint, uCenterTintAmt * tintScale);

      // Milky translucent veil for content panels + optional top crown gloss (left nav)
      float vT = clamp(vLocalPx.y / max(halfSize.y, 1.0) * 0.5 + 0.5, 0.0, 1.0);
      float milkAlpha = mix(uMilkTop, uMilkBot, vT);
      if (uTopCrown > 0.01) {
        float crownBias = 0.65 + 0.45 * smoothstep(-0.5, 0.8, np.x);
        milkAlpha += exp(-vT * 6.5) * uTopCrown * crownBias;
      }
      milkAlpha *= mix(1.0, 0.70, uCheckerMode);
      // Slightly less milky right at the clear refractive outer bevel edge
      milkAlpha *= mix(0.42, 1.0, smoothstep(0.0, uBevelWidth * 0.80, d));
      glass = mix(glass, uMilkColor, clamp(milkAlpha, 0.0, 0.94));
    }

    // ---- 3. DIRECTIONAL ASYMMETRIC HIGHLIGHTS & CAUSTIC SHOULDERS ----
    // Primary directional light from top-left (-0.50, -0.86 in CSS px space)
    vec2 lightDir = normalize(vec2(-0.50, -0.86));
    float dirTopLeft = clamp(dot(nIn, -lightDir), 0.0, 1.0);
    float dirBotRight = clamp(dot(nIn, lightDir), 0.0, 1.0);

    // Asymmetric directional weight along perimeter (outer rim crisp all around, brightest top-left & bottom)
    float rimDirWeight = mix(
      1.0,
      0.66 + 0.42 * pow(dirTopLeft, 0.85) + 0.30 * pow(dirBotRight, 1.0),
      uRimAsym
    );

    // Localized top-left & bottom-right diagonal shoulder glow while leaving center crystal clear
    float tlCorner = smoothstep(0.15, -0.94, np.x) * smoothstep(0.45, -0.85, np.y);
    float brCorner = smoothstep(0.25, 0.96, np.x) * smoothstep(-0.20, 0.92, np.y);
    float trDim = smoothstep(0.05, 0.85, np.x) * smoothstep(0.15, -0.85, np.y);

    // Broad soft bevel interior glow: soft ice-white highlight along bottom/top bevels, clear center
    float bevelShelf = exp(-pow(max(d - 3.0, 0.0) / max(uBevelWidth * 0.65, 2.5), 2.0));
    float botEdgeBias = smoothstep(-0.15, 0.95, np.y);
    float topEdgeBias = smoothstep(0.15, -0.95, np.y);
    float shoulderSheen = (tlCorner * 0.44 + brCorner * 0.36) * uShoulderGlow * smoothstep(0.0, 2.6, d);
    float bevelSheen = bevelShelf * (0.34 * topEdgeBias + 0.56 * botEdgeBias) * uShoulderGlow;
    float interiorSheen = shoulderSheen + bevelSheen;
    glass += vec3(0.96, 0.98, 1.0) * interiorSheen * (1.0 - trDim * 0.35);

    // ---- 4. THIN DOUBLE RIM (OUTER SPECULAR + CLEAR VALLEY + INNER RIDGE) ----
    // Smooth outer specular rim centered at d ~ 0.40 px inside perimeter
    float outerPeak = exp(-pow((d - 0.40) / 0.56, 2.0));
    // Clear valley around d = 1.80 px separates outer specular from inner bevel cleanly
    float valley = exp(-pow((d - 1.80) / 0.54, 2.0));
    // Soft inner bevel ridge around d = uInnerRimPos (~3.4 px)
    float innerPeak = exp(-pow((d - uInnerRimPos) / 1.30, 2.0));

    glass *= (1.0 - valley * 0.16 * uOuterRimStr);

    vec3 outerRimColor = vec3(0.95, 0.985, 1.0);
    vec3 innerRimColor = vec3(0.86, 0.94, 1.0);

    float capBoost = 1.0 + 0.16 * smoothstep(0.72, 0.98, abs(np.x));
    float outerIntensity = outerPeak * uOuterRimStr * rimDirWeight;
    float innerIntensity = innerPeak * uInnerRimStr * (0.64 + 0.36 * rimDirWeight) * capBoost;

    // Top-rim sun glint & delicate starburst rays (for main outer frame)
    if (uSunFlare > 0.01) {
      float panelX01 = np.x * 0.5 + 0.5;
      float dxSun = (panelX01 - uSunFlareX) * innerSize.x;
      float dySun = vLocalPx.y + halfSize.y; // 0 at top edge
      float rimGlint = exp(-pow(dxSun / 26.0, 2.0)) * exp(-pow(dySun / 2.2, 2.0));
      float wideHalo = exp(-pow(dxSun / 95.0, 2.0)) * exp(-pow(dySun / 36.0, 2.0));
      float sunCore = exp(-pow(length(vec2(dxSun * 0.75, dySun * 1.25)) / 30.0, 2.0)) * 0.32;
      vec2 sVec = vec2(dxSun, dySun);
      float rayA = exp(-abs(sVec.x * 0.34 - sVec.y * 0.94) / 2.0) * exp(-length(sVec) / 50.0);
      float rayB = exp(-abs(sVec.x * 0.34 + sVec.y * 0.94) / 2.0) * exp(-length(sVec) / 48.0);
      // Smooth upper-left search pill corner highlight (dx=95..130, dy=0..18)
      float cornerSpot = exp(-pow(length(vec2(dxSun - 110.0, dySun - 8.0)) / 24.0, 2.0)) * 0.30;
      // Wide delicate atmospheric wash down toward Composer upper-right
      float beam2Cross = dxSun * 0.65 - dySun * 0.76;
      float diagBeam2 = exp(-pow(beam2Cross / 88.0, 2.0)) * smoothstep(260.0, 0.0, dySun) * smoothstep(-50.0, 60.0, dxSun + dySun) * 0.24;
      // Top-right corner glare & top-left subtle rim glint
      float dxTR = (1.0 - panelX01) * innerSize.x;
      float trGlare = exp(-pow(length(vec2(dxTR - 16.0, dySun - 10.0)) / 28.0, 2.0)) * 0.44;
      float leftGlint = exp(-pow(length(vec2(panelX01 * innerSize.x - 100.0, dySun - 2.0)) / 36.0, 2.0)) * 0.46;
      float sunScale = mix(1.0, 0.35, uCheckerMode);
      outerIntensity += (rimGlint * 1.50 + wideHalo * 0.40 + (rayA + rayB) * 0.75 + trGlare + leftGlint) * uSunFlare * sunScale;
      glass += vec3(0.92, 0.96, 1.0) * (cornerSpot + diagBeam2 + wideHalo * 0.22 + sunCore + trGlare * 0.20) * uSunFlare * sunScale;
    }

    glass = mix(glass, outerRimColor, clamp(outerIntensity, 0.0, 0.95));
    glass = mix(glass, innerRimColor, clamp(innerIntensity, 0.0, 0.66));

    // ---- 5. SMOOTH EXTERIOR CONTACT SHADOW & COMPOSITE ALPHA ----
    float outsideMask = smoothstep(-0.15, -0.95, d);
    float shadowBotWeight = 0.35 + 0.65 * smoothstep(-0.2, 0.9, nIn.y);
    float outerShadow = exp(-pow((d + 1.35) / 1.10, 2.0)) * outsideMask * uShadowStr * shadowBotWeight;
    float outerGlow = exp(-pow((d + 0.25) / 0.60, 2.0)) * smoothstep(0.15, -0.75, d) * uOuterRimStr * 0.44 * rimDirWeight;

    vec3 extColor = mix(vec3(0.02, 0.14, 0.34), outerRimColor, clamp(outerGlow / max(outerShadow + outerGlow, 1e-4), 0.0, 1.0));
    float extAlpha = clamp(outerShadow + outerGlow, 0.0, 0.85);

    vec3 outColor = mix(extColor, glass, insideAlpha);
    float outAlpha = clamp(mix(extAlpha, 1.0, insideAlpha), 0.0, 1.0);

    gl_FragColor = vec4(outColor, outAlpha);
  }
`;
