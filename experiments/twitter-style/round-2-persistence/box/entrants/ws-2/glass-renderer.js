import * as THREE from './vendor/three-0.180.0/build/three.module.js';

const STAGE_W = 1535;
const STAGE_H = 1024;

const FULLSCREEN_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

const PASS_FRAG = /* glsl */ `
  uniform sampler2D uTex;
  varying vec2 vUv;
  void main() {
    gl_FragColor = texture2D(uTex, vUv);
  }
`;

const BG_FRAG = /* glsl */ `
  precision highp float;
  uniform sampler2D uTex;
  uniform vec2 uRes;
  varying vec2 vUv;

  void main() {
    float imgAspect = 1535.0 / 1024.0;
    float viewAspect = uRes.x / max(uRes.y, 1.0);
    vec2 uv = vUv;
    if (viewAspect > imgAspect) {
      float scaleY = imgAspect / viewAspect;
      uv.y = (uv.y - 0.5) * scaleY + 0.5;
    } else if (viewAspect < imgAspect) {
      float scaleX = viewAspect / imgAspect;
      uv.x = (uv.x - 0.5) * scaleX + 0.5;
    }
    gl_FragColor = texture2D(uTex, clamp(uv, vec2(0.0005), vec2(0.9995)));
  }
`;

const BLUR_FRAG = /* glsl */ `
  uniform sampler2D uTex;
  uniform vec2 uDir;
  uniform vec2 uRes;
  varying vec2 vUv;

  void main() {
    vec2 px = uDir / uRes;
    vec4 sum = vec4(0.0);
    sum += texture2D(uTex, vUv - px * 4.0) * 0.051;
    sum += texture2D(uTex, vUv - px * 3.0) * 0.0918;
    sum += texture2D(uTex, vUv - px * 2.0) * 0.12245;
    sum += texture2D(uTex, vUv - px * 1.0) * 0.1531;
    sum += texture2D(uTex, vUv) * 0.1633;
    sum += texture2D(uTex, vUv + px * 1.0) * 0.1531;
    sum += texture2D(uTex, vUv + px * 2.0) * 0.12245;
    sum += texture2D(uTex, vUv + px * 3.0) * 0.0918;
    sum += texture2D(uTex, vUv + px * 4.0) * 0.051;
    gl_FragColor = sum;
  }
`;

const FLARE_FRAG = /* glsl */ `
  precision highp float;
  uniform vec2 uRes;
  uniform vec3 uStage; // (stageX, stageY, scale)
  uniform float uMode; // 0 = shell bloom behind pills, 1 = crisp rim sparkles on top, 2 = soft sun ray
  varying vec2 vUv;

  float starSparkle(vec2 p, vec2 c, float size, float rot) {
    vec2 d = p - c;
    float cs = cos(rot), sn = sin(rot);
    d = vec2(d.x * cs - d.y * sn, d.x * sn + d.y * cs);
    float core = exp(-length(d) / (size * 0.22));
    float halo = exp(-length(d) / (size * 0.72)) * 0.40;
    float rayH = exp(-abs(d.y) / max(size * 0.06, 0.75)) * exp(-abs(d.x) / (size * 0.85));
    float rayV = exp(-abs(d.x) / max(size * 0.06, 0.75)) * exp(-abs(d.y) / (size * 0.85));
    return clamp(core * 0.88 + halo + (rayH + rayV) * 0.45, 0.0, 1.2);
  }

  void main() {
    vec2 vp = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
    // Map viewport pixel back to 1535x1024 stage coordinates
    vec2 p = (vp - uStage.xy) / max(uStage.z, 0.01);
    vec3 col = vec3(0.0);

    if (uMode < 0.5) {
      // Tightened MainShell sun bloom at (931, 25) so SearchPill center stays deep cobalt blue
      float maskMain = smoothstep(378.0, 392.0, p.x) * smoothstep(1490.0, 1478.0, p.x) *
                       smoothstep(22.0, 32.0, p.y);
      vec2 d1 = p - vec2(931.0, 25.0);
      float bloom1 = exp(-length(vec2(d1.x * 0.56, d1.y * 0.86)) / 78.0) * 0.56 * maskMain;
      float angle1 = atan(d1.y, d1.x);
      float rays1 = pow(max(0.0, cos((angle1 - 2.05) * 2.0)), 6.0) * exp(-length(d1) / 160.0) * 0.14 * maskMain;
      float rays2 = pow(max(0.0, cos((angle1 - 0.95) * 3.0)), 8.0) * exp(-length(d1) / 120.0) * 0.09 * maskMain;

      float tlMain = exp(-length((p - vec2(392.0, 34.0)) * vec2(0.75, 1.25)) / 52.0) * 0.18 * maskMain;
      float trMain = exp(-length(p - vec2(1469.0, 29.0)) / 32.0) * 0.48 * maskMain;
      float trOuterArc = exp(-length((p - vec2(1480.0, 28.0)) * vec2(0.85, 0.72)) / 68.0) * 0.24 * smoothstep(1465.0, 1490.0, p.x);

      col += vec3(0.92, 0.97, 1.0) * (bloom1 + rays1 + rays2 + tlMain + trMain + trOuterArc);
    } else if (uMode < 1.5) {
      float s = 0.0;
      s += starSparkle(p, vec2(931.0, 25.0), 19.0, 0.04) * 0.90;
      s += starSparkle(p, vec2(1469.0, 29.0), 21.0, 0.0) * 0.98;
      s += starSparkle(p, vec2(656.0, 26.0), 9.5, 0.0) * 0.48;
      s += starSparkle(p, vec2(578.0, 26.0), 7.5, 0.0) * 0.34;
      s += starSparkle(p, vec2(147.0, 770.0), 11.0, 0.15) * 0.45;
      s += starSparkle(p, vec2(128.0, 825.0), 10.0, 0.0) * 0.40;
      s += starSparkle(p, vec2(342.0, 886.0), 10.0, 0.2) * 0.38;
      s += starSparkle(p, vec2(276.0, 987.0), 11.0, 0.1) * 0.44;
      s += starSparkle(p, vec2(1122.0, 971.0), 9.0, 0.15) * 0.36;
      s += starSparkle(p, vec2(1197.0, 847.0), 10.0, 0.0) * 0.40;
      s += starSparkle(p, vec2(335.0, 122.0), 8.0, 0.2) * 0.34;
      // Soft Aero bokeh glints near bottom of feed and lower left sidebar
      s += exp(-pow(length(p - vec2(855.0, 965.0)) / 9.5, 2.0)) * 0.14;
      s += exp(-pow(length(p - vec2(888.0, 922.0)) / 7.5, 2.0)) * 0.12;
      s += exp(-pow(length(p - vec2(665.0, 932.0)) / 6.5, 2.0)) * 0.11;
      s += exp(-pow(length(p - vec2(272.0, 692.0)) / 18.0, 2.0)) * 0.08;
      s += exp(-pow(length((p - vec2(840.0, 900.0)) * vec2(0.45, 1.0)) / 110.0, 2.0)) * 0.09;
      col += vec3(0.94, 0.98, 1.0) * s;
    } else {
      vec2 d1 = p - vec2(931.0, 25.0);
      float sunRay = exp(-abs(d1.x * 0.85 + d1.y * 0.52) / 52.0) * exp(-length(d1) / 195.0) *
                     smoothstep(24.0, 45.0, p.y) * smoothstep(260.0, 120.0, p.y) * 0.14;
      col += vec3(0.96, 0.99, 1.0) * sunRay;
    }

    gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
  }
`;

const GLASS_FRAG = /* glsl */ `
  precision highp float;

  uniform sampler2D uBgSharp;
  uniform sampler2D uBgBlur;
  uniform vec2 uRes;
  uniform float uScale;

  uniform vec4 uBox;          // center (x, y), half-size (hw, hh) in viewport pixels
  uniform float uRadius;

  uniform float uBevelW;
  uniform float uRefractPx;
  uniform float uChromatic;
  uniform float uInnerRimDist;
  uniform float uOuterRimStr;
  uniform float uInnerRimStr;
  uniform float uTroughDark;
  uniform float uBlurMix;
  uniform vec4 uTintTop;
  uniform vec4 uTintBot;
  uniform vec3 uBlueBoost;
  uniform float uShadowAlpha;
  uniform float uShadowSpread;
  uniform float uTopGlow;
  uniform float uBotGlow;
  uniform float uCapGlow;
  uniform float uDirectional;
  uniform float uStyleMode;

  varying vec2 vUv;

  float sdRoundBox(vec2 p, vec2 b, float r) {
    vec2 q = abs(p) - b + r;
    return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - r;
  }

  vec2 sdRoundBoxGrad(vec2 p, vec2 b, float r) {
    float e = 0.35;
    float dx = sdRoundBox(p + vec2(e, 0.0), b, r) - sdRoundBox(p - vec2(e, 0.0), b, r);
    float dy = sdRoundBox(p + vec2(0.0, e), b, r) - sdRoundBox(p - vec2(0.0, e), b, r);
    vec2 g = vec2(dx, dy);
    float len = length(g);
    return len > 1e-5 ? g / len : vec2(0.0, -1.0);
  }

  vec3 sampleBackdrop(vec2 pxCoord, float blurAmt) {
    vec2 uv = vec2(pxCoord.x / uRes.x, 1.0 - pxCoord.y / uRes.y);
    uv = clamp(uv, vec2(0.0005), vec2(0.9995));
    vec3 sharp = texture2D(uBgSharp, uv).rgb;
    if (blurAmt <= 0.001) return sharp;
    vec3 blurred = texture2D(uBgBlur, uv).rgb;
    return mix(sharp, blurred, blurAmt);
  }

  void main() {
    vec2 p = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
    vec2 rel = p - uBox.xy;
    vec2 hs = uBox.zw;
    float r = min(uRadius, min(hs.x, hs.y));

    float sc = max(uScale, 0.1);
    float bevelW = uBevelW * sc;
    float refractPx = uRefractPx * sc;
    float innerRimDist = uInnerRimDist * sc;
    float shadowSpread = uShadowSpread * sc;

    float d = sdRoundBox(rel, hs, r);
    if (d > shadowSpread + 4.0 * sc) discard;

    vec3 bgBase = sampleBackdrop(p, 0.0);

    if (d > 0.45) {
      float shadow = exp(-pow(max(d, 0.0) / max(shadowSpread, 0.5), 1.5)) * uShadowAlpha;
      float dOff = sdRoundBox(rel - vec2(0.4, 1.5) * sc, hs, r);
      float dropSh = exp(-pow(max(dOff, 0.0) / max(shadowSpread * 1.15, 0.8), 1.45)) * uShadowAlpha * 0.75;
      float totSh = clamp(shadow * 0.35 + dropSh, 0.0, 0.55);
      float outerHalo = exp(-pow(max(d, 0.0) / max(0.95 * sc, 0.5), 2.0)) * 0.13 * uOuterRimStr;
      float alpha = clamp(totSh + outerHalo, 0.0, 1.0);
      vec3 shadowTint = vec3(0.0, 0.06, 0.20);
      vec3 haloTint = vec3(0.76, 0.92, 1.0);
      vec3 col = alpha > 1e-4 ? (shadowTint * totSh + haloTint * outerHalo) / alpha : vec3(0.0);
      gl_FragColor = vec4(col, alpha);
      return;
    }

    float distIn = -d;
    vec2 dirOut = sdRoundBoxGrad(rel, hs, r);

    vec2 L_tl = normalize(vec2(-0.62, -0.78));
    vec2 L_br = normalize(vec2(0.55, 0.83));
    float dotTL = clamp(dot(dirOut, L_tl), 0.0, 1.0);
    float dotBR = clamp(dot(dirOut, L_br), 0.0, 1.0);
    float dotTop = clamp(-dirOut.y, 0.0, 1.0);
    float dotBot = clamp(dirOut.y, 0.0, 1.0);
    float dotLeft = clamp(-dirOut.x, 0.0, 1.0);
    float dotRight = clamp(dirOut.x, 0.0, 1.0);

    float nx = clamp(rel.x / max(hs.x, 1.0), -1.0, 1.0);
    float ny = clamp(rel.y / max(hs.y, 1.0), -1.0, 1.0);
    float vFrac = clamp((rel.y + hs.y) / max(hs.y * 2.0, 1.0), 0.0, 1.0);

    // 1. 3D Curved Bevel / Spherical Lens Snell Refraction
    vec2 offR, offG, offB;
    float localBlur = uBlurMix;

    if (abs(uStyleMode - 3.0) < 0.25) {
      float rad = min(hs.x, hs.y);
      vec2 np = rel / max(rad, 1.0);
      float r2 = clamp(dot(np, np), 0.0, 0.99);
      float nz = sqrt(1.0 - r2);
      vec3 N = normalize(vec3(np.x * 1.1, np.y * 1.1, nz));
      vec3 V = vec3(0.0, 0.0, -1.0);
      offR = refract(V, N, 1.0 / 1.33).xy * refractPx;
      offG = refract(V, N, 1.0 / 1.34).xy * refractPx;
      offB = refract(V, N, 1.0 / 1.35).xy * refractPx;
    } else {
      float tBevel = clamp(distIn / max(bevelW, 1.0), 0.0, 1.0);
      // Smooth monotonic bevel slope so checkerboard lines bend cleanly without inversion pockets
      float slope = pow(1.0 - tBevel, 1.55) * (1.0 - smoothstep(0.72, 1.0, tBevel));
      vec3 N = normalize(vec3(dirOut.x * slope * 1.25, dirOut.y * slope * 1.25, 1.0));
      vec3 V = vec3(0.0, 0.0, -1.0);
      offR = refract(V, N, 1.0 / (1.52 - uChromatic * 0.035)).xy * refractPx;
      offG = refract(V, N, 1.0 / 1.52).xy * refractPx;
      offB = refract(V, N, 1.0 / (1.52 + uChromatic * 0.035)).xy * refractPx;

      if (abs(uStyleMode - 6.0) < 0.25) {
        float topBlur = pow(clamp(1.0 - vFrac / 0.28, 0.0, 1.0), 1.4) * 0.42;
        localBlur = max(localBlur, topBlur);
      }
      localBlur = mix(localBlur, max(localBlur, 0.12), slope * 0.35);
    }

    float cr = sampleBackdrop(p + offR, localBlur).r;
    float cg = sampleBackdrop(p + offG, localBlur).g;
    float cb = sampleBackdrop(p + offB, localBlur).b;
    vec3 refracted = vec3(cr, cg, cb);

    // 2. Interior Glass Color / Frost / Aero Gloss
    vec3 glassColor = refracted * (1.0 - vec3(0.08, 0.02, 0.0) * uBlueBoost.x)
                    + vec3(0.002, 0.030, 0.024) * uBlueBoost;

    // Style 8 (SearchPill / clear cobalt glass): deep clear blue center
    if (abs(uStyleMode - 8.0) < 0.25) {
      glassColor = refracted * vec3(0.86, 0.96, 1.03) + vec3(0.0, 0.022, 0.026);
    }

    vec4 tintMix = mix(uTintTop, uTintBot, vFrac);
    if (abs(uStyleMode - 6.0) < 0.25) {
      float topFrost = pow(clamp(1.0 - vFrac / 0.24, 0.0, 1.0), 1.35);
      float cornerBloom = (exp(-pow(length(vec2((nx + 0.45) * 0.65, (vFrac - 0.03) * 5.2)) / 0.72, 2.0)) * 0.50 +
                           exp(-pow(length(vec2((nx - 0.80) * 0.9, (vFrac - 0.04) * 5.5)) / 0.55, 2.0)) * 0.38);
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - vec3(0.92, 0.97, 1.0) * clamp(topFrost * 0.68 + cornerBloom, 0.0, 0.80));
      tintMix = vec4(uTintBot.rgb, uTintBot.a * smoothstep(0.65, 1.0, vFrac));
    }
    if (abs(uStyleMode - 7.0) < 0.25) {
      float midSkyWindow = exp(-pow((vFrac - 0.48) / 0.24, 2.0)) * (0.22 + 0.14 * clamp(nx, 0.0, 1.0));
      tintMix.a = clamp(tintMix.a - midSkyWindow, 0.54, 0.88);
    }
    glassColor = mix(glassColor, tintMix.rgb, tintMix.a);

    if (abs(uStyleMode - 1.0) < 0.25) {
      float topSmooth = pow(smoothstep(0.28, -0.95, ny), 1.45) * 0.46;
      float leftGlow = smoothstep(0.5, -0.9, nx) * smoothstep(0.4, -0.8, ny) * 0.18;
      float botBounce = smoothstep(0.35, 0.96, ny) * 0.14;
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - vec3(0.78, 0.93, 1.0) * clamp(topSmooth + leftGlow, 0.0, 0.60));
      glassColor += vec3(0.01, 0.15, 0.30) * botBounce;
    }

    if (abs(uStyleMode - 4.0) < 0.25) {
      float topGloss = smoothstep(0.25, -0.95, ny) * 0.18;
      float botBounce = smoothstep(0.45, 0.98, ny) * 0.14;
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - vec3(0.84, 0.94, 1.0) * topGloss);
      glassColor += vec3(0.02, 0.12, 0.22) * botBounce;
    }

    if (abs(uStyleMode - 2.0) < 0.25) {
      vec2 sp = p - (uBox.xy + vec2(hs.x * 0.72, -hs.y * 0.68));
      float dDiag = abs(sp.x * 0.65 + sp.y * 0.76);
      float gl1 = exp(-length(sp) / max(22.0 * sc, 2.0)) * 0.86;
      float gl2 = exp(-dDiag / max(12.0 * sc, 2.0)) * exp(-length(sp) / max(60.0 * sc, 2.0)) * 0.40;
      float rightAzure = smoothstep(-0.2, 0.9, nx) * 0.28;
      glassColor = mix(glassColor, vec3(0.42, 0.76, 0.98), rightAzure);
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - vec3(0.95, 0.98, 1.0) * clamp(gl1 + gl2, 0.0, 0.90));
    }

    if (abs(uStyleMode - 3.0) < 0.25) {
      float rad = min(hs.x, hs.y);
      vec2 np = rel / max(rad, 1.0);
      float rLen = length(np);
      float topDark = exp(-pow(length(np - vec2(-0.35, -0.42)) / 0.55, 2.0)) * 0.08;
      float caustic = exp(-pow(length(np - vec2(0.32, 0.45)) / 0.52, 2.0)) * 0.28;
      float specDot = exp(-pow(length(np - vec2(-0.36, -0.44)) / 0.16, 2.0)) * 0.72;
      float rimFres = pow(smoothstep(0.62, 0.98, rLen), 2.0) * 0.34;
      glassColor *= (1.0 - topDark);
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - vec3(0.86, 0.96, 1.0) * clamp(caustic + specDot + rimFres, 0.0, 0.85));
    }

    // 3. Double Rim, Refractive Trough & Directional Bevel Glow
    float troughDist = abs(distIn - (innerRimDist * 0.48));
    float trough = exp(-pow(troughDist / max(innerRimDist * 0.32, 0.42), 2.0)) * uTroughDark;
    glassColor *= (1.0 - trough);

    float topBand = exp(-pow(distIn / max(bevelW * 0.38, 1.0), 1.65)) * pow(dotTop, 1.15);
    float botBand = exp(-pow(distIn / max(bevelW * 1.35, 1.5), 1.30)) * pow(dotBot, 1.05);
    float capBand = exp(-pow(distIn / max(bevelW * 1.30, 1.8), 1.35));

    float topLeftSheen = topBand * pow(clamp(0.95 - nx * 0.55, 0.0, 1.0), 1.35) * uTopGlow;
    float botRightSheen = botBand * pow(clamp(0.45 + nx * 0.58, 0.0, 1.0), 1.05) * uBotGlow;
    float leftCapSheen = capBand * pow(dotLeft, 1.15) * smoothstep(0.85, -0.85, ny) * uCapGlow;
    float rightCapSheen = capBand * pow(dotRight, 1.15) * smoothstep(-0.75, 0.85, ny) * uCapGlow;

    float fresnelSpec = clamp(topLeftSheen + botRightSheen + leftCapSheen + rightCapSheen, 0.0, 0.56);
    vec3 specTint = vec3(0.76, 0.92, 1.0);
    glassColor = 1.0 - (1.0 - glassColor) * (1.0 - specTint * fresnelSpec);

    float outerRimProfile = exp(-pow(max(distIn - 0.32 * sc, 0.0) / max(0.74 * sc, 0.4), 2.0));
    float dirOuter = mix(1.0,
      0.38 + 0.82 * pow(dotTL, 0.78) + 0.64 * pow(dotBR, 0.95) + 0.24 * dotBot + 0.24 * dotTop,
      uDirectional);
    float trAtten = 1.0 - 0.24 * pow(clamp(dot(dirOut, normalize(vec2(0.85, -0.52))), 0.0, 1.0), 2.0) * uDirectional;
    float outerRim = outerRimProfile * uOuterRimStr * dirOuter * trAtten;

    float innerRimProfile = exp(-pow((distIn - innerRimDist) / max(0.82 * sc, 0.4), 2.0));
    float dirInner = mix(1.0,
      0.16 + 0.88 * pow(dotTL, 1.0) + 0.74 * pow(dotBR, 1.05) + 0.24 * dotBot,
      uDirectional);
    float innerRim = innerRimProfile * uInnerRimStr * dirInner * trAtten;

    vec3 rimColOuter = abs(uStyleMode - 5.0) < 0.25 ? vec3(0.56, 0.78, 0.99) : vec3(0.94, 0.98, 1.0);
    vec3 rimColInner = abs(uStyleMode - 5.0) < 0.25 ? vec3(0.78, 0.91, 1.0) : vec3(0.80, 0.94, 1.0);
    if (abs(uStyleMode - 5.0) < 0.25) {
      glassColor = mix(glassColor, rimColOuter, clamp(outerRim * 0.90, 0.0, 0.90));
      glassColor = mix(glassColor, rimColInner, clamp(innerRim * 0.45, 0.0, 0.55));
    } else {
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - rimColOuter * clamp(outerRim, 0.0, 0.98));
      glassColor = 1.0 - (1.0 - glassColor) * (1.0 - rimColInner * clamp(innerRim, 0.0, 0.82));
    }

    float edgeCov = smoothstep(0.45, -0.55, d);
    vec3 finalCol = mix(bgBase, clamp(glassColor, 0.0, 1.0), edgeCov);
    gl_FragColor = vec4(finalCol, edgeCov);
  }
`;

export const GLASS_PRESETS = {
  'shell': {
    bevelW: 7.5,
    refractPx: 9.0,
    chromatic: 0.12,
    innerRimDist: 5.5,
    outerRimStr: 0.86,
    innerRimStr: 0.56,
    troughDark: 0.10,
    blurMix: 0.0,
    tintTop: [0.80, 0.93, 1.0, 0.03],
    tintBot: [0.75, 0.90, 1.0, 0.015],
    blueBoost: [0.05, 0.10, 0.08],
    shadowAlpha: 0.15,
    shadowSpread: 5.5,
    topGlow: 0.24,
    botGlow: 0.14,
    capGlow: 0.14,
    directional: 1.0,
    styleMode: 0,
  },
  'shell-sidebar': {
    bevelW: 8.0,
    refractPx: 10.0,
    chromatic: 0.14,
    innerRimDist: 5.8,
    outerRimStr: 0.92,
    innerRimStr: 0.68,
    troughDark: 0.10,
    blurMix: 0.04,
    tintTop: [0.92, 0.97, 1.0, 0.56],
    tintBot: [0.76, 0.94, 0.94, 0.08],
    blueBoost: [0.08, 0.20, 0.14],
    shadowAlpha: 0.18,
    shadowSpread: 6.0,
    topGlow: 0.48,
    botGlow: 0.22,
    capGlow: 0.20,
    directional: 1.0,
    styleMode: 6,
  },
  'card-clear-frost': {
    bevelW: 8.5,
    refractPx: 12.0,
    chromatic: 0.15,
    innerRimDist: 5.8,
    outerRimStr: 0.90,
    innerRimStr: 0.64,
    troughDark: 0.12,
    blurMix: 0.58,
    tintTop: [0.88, 0.95, 0.95, 0.18],
    tintBot: [0.76, 0.90, 0.88, 0.09],
    blueBoost: [0.04, 0.10, 0.12],
    shadowAlpha: 0.22,
    shadowSpread: 5.5,
    topGlow: 0.28,
    botGlow: 0.24,
    capGlow: 0.18,
    directional: 1.0,
    styleMode: 0,
  },
  'pill-clear': {
    bevelW: 7.8,
    refractPx: 9.5,
    chromatic: 0.16,
    innerRimDist: 3.3,
    outerRimStr: 1.00,
    innerRimStr: 0.56,
    troughDark: 0.24,
    blurMix: 0.0,
    tintTop: [0.02, 0.28, 0.78, 0.0],
    tintBot: [0.68, 0.88, 1.0, 0.035],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.09,
    shadowSpread: 1.5,
    topGlow: 0.44,
    botGlow: 0.58,
    capGlow: 0.42,
    directional: 1.0,
    styleMode: 8,
  },
  'circle-clear': {
    bevelW: 7.0,
    refractPx: 9.5,
    chromatic: 0.16,
    innerRimDist: 3.1,
    outerRimStr: 0.94,
    innerRimStr: 0.54,
    troughDark: 0.20,
    blurMix: 0.04,
    tintTop: [0.72, 0.90, 1.0, 0.03],
    tintBot: [0.74, 0.91, 1.0, 0.05],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.10,
    shadowSpread: 1.8,
    topGlow: 0.36,
    botGlow: 0.42,
    capGlow: 0.34,
    directional: 1.0,
    styleMode: 8,
  },
  'card-frosted': {
    bevelW: 7.5,
    refractPx: 9.5,
    chromatic: 0.10,
    innerRimDist: 5.5,
    outerRimStr: 0.94,
    innerRimStr: 0.68,
    troughDark: 0.05,
    blurMix: 1.0,
    tintTop: [0.97, 0.985, 1.0, 0.90],
    tintBot: [0.95, 0.975, 1.0, 0.88],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.10,
    shadowSpread: 4.5,
    topGlow: 0.22,
    botGlow: 0.14,
    capGlow: 0.10,
    directional: 1.0,
    styleMode: 0,
  },
  'card-frosted-feed': {
    bevelW: 7.5,
    refractPx: 9.5,
    chromatic: 0.10,
    innerRimDist: 5.5,
    outerRimStr: 0.92,
    innerRimStr: 0.65,
    troughDark: 0.05,
    blurMix: 1.0,
    tintTop: [0.95, 0.98, 1.0, 0.87],
    tintBot: [0.83, 0.94, 0.98, 0.74],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.10,
    shadowSpread: 4.5,
    topGlow: 0.20,
    botGlow: 0.14,
    capGlow: 0.10,
    directional: 1.0,
    styleMode: 0,
  },
  'card-frosted-right': {
    bevelW: 8.0,
    refractPx: 10.5,
    chromatic: 0.12,
    innerRimDist: 5.8,
    outerRimStr: 0.92,
    innerRimStr: 0.66,
    troughDark: 0.06,
    blurMix: 1.0,
    tintTop: [0.93, 0.97, 1.0, 0.84],
    tintBot: [0.88, 0.95, 0.98, 0.74],
    blueBoost: [0.04, 0.10, 0.14],
    shadowAlpha: 0.12,
    shadowSpread: 4.5,
    topGlow: 0.26,
    botGlow: 0.18,
    capGlow: 0.12,
    directional: 1.0,
    styleMode: 7,
  },
  'card-nested': {
    bevelW: 7.5,
    refractPx: 8.5,
    chromatic: 0.10,
    innerRimDist: 4.2,
    outerRimStr: 0.88,
    innerRimStr: 0.44,
    troughDark: 0.04,
    blurMix: 0.35,
    tintTop: [0.86, 0.94, 1.0, 0.36],
    tintBot: [0.64, 0.85, 0.99, 0.24],
    blueBoost: [0.08, 0.18, 0.16],
    shadowAlpha: 0.08,
    shadowSpread: 4.0,
    topGlow: 0.24,
    botGlow: 0.20,
    capGlow: 0.15,
    directional: 1.0,
    styleMode: 2,
  },
  'card-nested-inner': {
    bevelW: 5.0,
    refractPx: 6.0,
    chromatic: 0.06,
    innerRimDist: 2.5,
    outerRimStr: 0.92,
    innerRimStr: 0.32,
    troughDark: 0.03,
    blurMix: 0.2,
    tintTop: [0.90, 0.96, 1.0, 0.26],
    tintBot: [0.78, 0.91, 0.99, 0.20],
    blueBoost: [0.04, 0.08, 0.10],
    shadowAlpha: 0.05,
    shadowSpread: 2.5,
    topGlow: 0.14,
    botGlow: 0.12,
    capGlow: 0.10,
    directional: 1.0,
    styleMode: 5,
  },
  'pill-aero-blue': {
    bevelW: 6.5,
    refractPx: 8.0,
    chromatic: 0.10,
    innerRimDist: 3.0,
    outerRimStr: 0.92,
    innerRimStr: 0.56,
    troughDark: 0.10,
    blurMix: 0.15,
    tintTop: [0.04, 0.42, 0.98, 0.84],
    tintBot: [0.00, 0.25, 0.88, 0.90],
    blueBoost: [0.0, 0.08, 0.30],
    shadowAlpha: 0.24,
    shadowSpread: 4.0,
    topGlow: 0.22,
    botGlow: 0.18,
    capGlow: 0.20,
    directional: 1.0,
    styleMode: 1,
  },
  'pill-aero-cyan': {
    bevelW: 7.0,
    refractPx: 8.5,
    chromatic: 0.10,
    innerRimDist: 3.2,
    outerRimStr: 0.88,
    innerRimStr: 0.54,
    troughDark: 0.10,
    blurMix: 0.15,
    tintTop: [0.06, 0.62, 0.99, 0.84],
    tintBot: [0.00, 0.44, 0.90, 0.90],
    blueBoost: [0.0, 0.10, 0.28],
    shadowAlpha: 0.24,
    shadowSpread: 4.5,
    topGlow: 0.24,
    botGlow: 0.18,
    capGlow: 0.20,
    directional: 1.0,
    styleMode: 4,
  },
  'pill-frosted-btn': {
    bevelW: 6.0,
    refractPx: 7.5,
    chromatic: 0.08,
    innerRimDist: 2.5,
    outerRimStr: 0.95,
    innerRimStr: 0.36,
    troughDark: 0.02,
    blurMix: 0.25,
    tintTop: [0.97, 0.99, 1.0, 0.84],
    tintBot: [0.92, 0.96, 1.0, 0.72],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.09,
    shadowSpread: 3.0,
    topGlow: 0.18,
    botGlow: 0.14,
    capGlow: 0.12,
    directional: 1.0,
    styleMode: 0,
  },
  'pill-periwinkle': {
    bevelW: 6.5,
    refractPx: 7.5,
    chromatic: 0.10,
    innerRimDist: 2.8,
    outerRimStr: 0.92,
    innerRimStr: 0.50,
    troughDark: 0.04,
    blurMix: 0.2,
    tintTop: [0.68, 0.82, 1.0, 0.84],
    tintBot: [0.54, 0.72, 0.98, 0.88],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.12,
    shadowSpread: 3.5,
    topGlow: 0.26,
    botGlow: 0.18,
    capGlow: 0.16,
    directional: 1.0,
    styleMode: 4,
  },
  'avatar-clear': {
    bevelW: 5.5,
    refractPx: 7.0,
    chromatic: 0.08,
    innerRimDist: 2.4,
    outerRimStr: 0.80,
    innerRimStr: 0.32,
    troughDark: 0.05,
    blurMix: 0.4,
    tintTop: [0.85, 0.93, 0.92, 0.22],
    tintBot: [0.76, 0.88, 0.84, 0.18],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.08,
    shadowSpread: 2.5,
    topGlow: 0.20,
    botGlow: 0.14,
    capGlow: 0.12,
    directional: 1.0,
    styleMode: 0,
  },
  'avatar-frosted': {
    bevelW: 5.0,
    refractPx: 6.0,
    chromatic: 0.06,
    innerRimDist: 2.2,
    outerRimStr: 0.88,
    innerRimStr: 0.34,
    troughDark: 0.04,
    blurMix: 0.35,
    tintTop: [0.82, 0.92, 0.99, 0.44],
    tintBot: [0.76, 0.89, 0.99, 0.38],
    blueBoost: [0.0, 0.04, 0.12],
    shadowAlpha: 0.04,
    shadowSpread: 2.0,
    topGlow: 0.18,
    botGlow: 0.12,
    capGlow: 0.10,
    directional: 0.0,
    styleMode: 5,
  },
  'circle-frosted': {
    bevelW: 5.0,
    refractPx: 6.5,
    chromatic: 0.08,
    innerRimDist: 2.2,
    outerRimStr: 0.90,
    innerRimStr: 0.42,
    troughDark: 0.05,
    blurMix: 0.25,
    tintTop: [0.92, 0.96, 1.0, 0.68],
    tintBot: [0.80, 0.90, 0.98, 0.56],
    blueBoost: [0.0, 0.0, 0.0],
    shadowAlpha: 0.15,
    shadowSpread: 3.0,
    topGlow: 0.22,
    botGlow: 0.18,
    capGlow: 0.12,
    directional: 1.0,
    styleMode: 0,
  },
  'bead-blue': {
    bevelW: 13.0,
    refractPx: 11.0,
    chromatic: 0.15,
    innerRimDist: 2.0,
    outerRimStr: 0.55,
    innerRimStr: 0.18,
    troughDark: 0.14,
    blurMix: 0.0,
    tintTop: [0.14, 0.50, 0.98, 0.65],
    tintBot: [0.04, 0.36, 0.92, 0.70],
    blueBoost: [0.0, 0.14, 0.34],
    shadowAlpha: 0.18,
    shadowSpread: 2.2,
    topGlow: 0.15,
    botGlow: 0.15,
    capGlow: 0.08,
    directional: 1.0,
    styleMode: 3,
  },
  'droplet': {
    bevelW: 16.0,
    refractPx: 12.0,
    chromatic: 0.16,
    innerRimDist: 1.8,
    outerRimStr: 0.58,
    innerRimStr: 0.16,
    troughDark: 0.16,
    blurMix: 0.0,
    tintTop: [0.84, 0.95, 1.0, 0.06],
    tintBot: [0.88, 0.97, 1.0, 0.10],
    blueBoost: [0.08, 0.18, 0.14],
    shadowAlpha: 0.12,
    shadowSpread: 1.8,
    topGlow: 0.12,
    botGlow: 0.20,
    capGlow: 0.08,
    directional: 1.0,
    styleMode: 3,
  },
};

const BG_DROPLET = { x: 20, y: 24, w: 30, h: 30, r: 15 };

const WATER_DROPLETS = [
  { x: 263, y: 625, w: 30, h: 30, r: 15 },
  { x: 314, y: 590, w: 16, h: 16, r: 8 },
  { x: 112, y: 836, w: 26, h: 26, r: 13 },
  { x: 214, y: 851, w: 22, h: 22, r: 11 },
  { x: 28,  y: 862, w: 16, h: 16, r: 8 },
  { x: 1493, y: 353, w: 30, h: 30, r: 15 },
  { x: 1495, y: 785, w: 26, h: 26, r: 13 },
];

export class AeroGlassRenderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.vw = STAGE_W;
    this.vh = STAGE_H;
    this.stageX = 0;
    this.stageY = 0;
    this.scale = 1;

    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: false,
      alpha: false,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true,
    });
    this.renderer.setPixelRatio(1);
    this.renderer.setSize(STAGE_W, STAGE_H, false);

    this.orthoCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quadGeo = new THREE.PlaneGeometry(2, 2);

    this.textures = {};
    this.currentBgKey = 'wallpaper';
    this.elements = [];

    const rtOpts = {
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      format: THREE.RGBAFormat,
      type: THREE.UnsignedByteType,
      depthBuffer: false,
      stencilBuffer: false,
    };
    this.rtBase = new THREE.WebGLRenderTarget(STAGE_W, STAGE_H, rtOpts);
    this.rtShell = new THREE.WebGLRenderTarget(STAGE_W, STAGE_H, rtOpts);
    this.rtLayer1 = new THREE.WebGLRenderTarget(STAGE_W, STAGE_H, rtOpts);
    this.rtLayer2 = new THREE.WebGLRenderTarget(STAGE_W, STAGE_H, rtOpts);
    this.rtBlurA = new THREE.WebGLRenderTarget(Math.round(STAGE_W / 2), Math.round(STAGE_H / 2), rtOpts);
    this.rtBlurB = new THREE.WebGLRenderTarget(Math.round(STAGE_W / 2), Math.round(STAGE_H / 2), rtOpts);

    this.passMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: PASS_FRAG,
      uniforms: { uTex: { value: null } },
      depthTest: false,
      depthWrite: false,
    });
    this.passScene = new THREE.Scene();
    this.passScene.add(new THREE.Mesh(this.quadGeo, this.passMat));

    this.bgMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: BG_FRAG,
      uniforms: {
        uTex: { value: null },
        uRes: { value: new THREE.Vector2(STAGE_W, STAGE_H) },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.bgScene = new THREE.Scene();
    this.bgScene.add(new THREE.Mesh(this.quadGeo, this.bgMat));

    this.blurMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: BLUR_FRAG,
      uniforms: {
        uTex: { value: null },
        uDir: { value: new THREE.Vector2(1, 0) },
        uRes: { value: new THREE.Vector2(STAGE_W / 2, STAGE_H / 2) },
      },
      depthTest: false,
      depthWrite: false,
    });
    this.blurScene = new THREE.Scene();
    this.blurScene.add(new THREE.Mesh(this.quadGeo, this.blurMat));

    this.flareMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: FLARE_FRAG,
      uniforms: {
        uRes: { value: new THREE.Vector2(STAGE_W, STAGE_H) },
        uStage: { value: new THREE.Vector3(0, 0, 1) },
        uMode: { value: 0.0 },
      },
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthTest: false,
      depthWrite: false,
    });
    this.flareScene = new THREE.Scene();
    this.flareScene.add(new THREE.Mesh(this.quadGeo, this.flareMat));

    this.glassMat = new THREE.ShaderMaterial({
      vertexShader: FULLSCREEN_VERT,
      fragmentShader: GLASS_FRAG,
      uniforms: {
        uBgSharp: { value: null },
        uBgBlur: { value: null },
        uRes: { value: new THREE.Vector2(STAGE_W, STAGE_H) },
        uScale: { value: 1.0 },
        uBox: { value: new THREE.Vector4(0, 0, 100, 100) },
        uRadius: { value: 20 },
        uBevelW: { value: 8 },
        uRefractPx: { value: 10 },
        uChromatic: { value: 0.15 },
        uInnerRimDist: { value: 3 },
        uOuterRimStr: { value: 0.8 },
        uInnerRimStr: { value: 0.55 },
        uTroughDark: { value: 0.12 },
        uBlurMix: { value: 0.0 },
        uTintTop: { value: new THREE.Vector4(0.8, 0.9, 1.0, 0.05) },
        uTintBot: { value: new THREE.Vector4(0.8, 0.9, 1.0, 0.05) },
        uBlueBoost: { value: new THREE.Vector3(0.3, 0.6, 0.4) },
        uShadowAlpha: { value: 0.2 },
        uShadowSpread: { value: 3.0 },
        uTopGlow: { value: 0.3 },
        uBotGlow: { value: 0.4 },
        uCapGlow: { value: 0.25 },
        uDirectional: { value: 1.0 },
        uStyleMode: { value: 0.0 },
      },
      transparent: true,
      depthTest: false,
      depthWrite: false,
    });
    this.glassScene = new THREE.Scene();
    this.glassScene.add(new THREE.Mesh(this.quadGeo, this.glassMat));
  }

  setViewport(vw, vh, stageX, stageY, scale) {
    const w = Math.max(1, Math.round(vw));
    const h = Math.max(1, Math.round(vh));
    this.stageX = stageX;
    this.stageY = stageY;
    this.scale = scale;

    if (w !== this.vw || h !== this.vh) {
      this.vw = w;
      this.vh = h;
      this.renderer.setSize(w, h, false);
      this.rtBase.setSize(w, h);
      this.rtShell.setSize(w, h);
      this.rtLayer1.setSize(w, h);
      this.rtLayer2.setSize(w, h);
      const bw = Math.max(256, Math.round(w / 2));
      const bh = Math.max(256, Math.round(h / 2));
      this.rtBlurA.setSize(bw, bh);
      this.rtBlurB.setSize(bw, bh);
      this.blurMat.uniforms.uRes.value.set(bw, bh);
    }

    this.bgMat.uniforms.uRes.value.set(this.vw, this.vh);
    this.flareMat.uniforms.uRes.value.set(this.vw, this.vh);
    this.flareMat.uniforms.uStage.value.set(stageX, stageY, scale);
    this.glassMat.uniforms.uRes.value.set(this.vw, this.vh);
    this.glassMat.uniforms.uScale.value = scale;
  }

  async loadTextures() {
    const loader = new THREE.TextureLoader();
    const loadOne = (url) =>
      new Promise((resolve, reject) => {
        loader.load(
          url,
          (tex) => {
            tex.colorSpace = THREE.NoColorSpace;
            tex.minFilter = THREE.LinearFilter;
            tex.magFilter = THREE.LinearFilter;
            tex.wrapS = THREE.ClampToEdgeWrapping;
            tex.wrapT = THREE.ClampToEdgeWrapping;
            resolve(tex);
          },
          undefined,
          reject
        );
      });
    const [wallpaper, checker] = await Promise.all([
      loadOne('assets/wallpaper.png'),
      loadOne('assets/checkerboard.png'),
    ]);
    this.textures.wallpaper = wallpaper;
    this.textures.checker = checker;
  }

  setBackground(key) {
    this.currentBgKey = key === 'checker' ? 'checker' : 'wallpaper';
  }

  setElements(elements) {
    this.elements = elements;
  }

  blurTarget(srcRT, passes = 4, stepMult = 1.1) {
    let input = srcRT.texture;
    for (let i = 0; i < passes; i++) {
      const spread = (1.0 + i * stepMult) * this.scale;
      this.blurMat.uniforms.uTex.value = input;
      this.blurMat.uniforms.uDir.value.set(spread, 0);
      this.renderer.setRenderTarget(this.rtBlurA);
      this.renderer.render(this.blurScene, this.orthoCam);

      this.blurMat.uniforms.uTex.value = this.rtBlurA.texture;
      this.blurMat.uniforms.uDir.value.set(0, spread);
      this.renderer.setRenderTarget(this.rtBlurB);
      this.renderer.render(this.blurScene, this.orthoCam);
      input = this.rtBlurB.texture;
    }
    return this.rtBlurB.texture;
  }

  drawGlassItem(item, bgSharpTex, bgBlurTex) {
    const p = GLASS_PRESETS[item.preset] || GLASS_PRESETS['pill-clear'];
    const u = this.glassMat.uniforms;
    u.uBgSharp.value = bgSharpTex;
    u.uBgBlur.value = bgBlurTex;
    u.uBox.value.set(item.x + item.w * 0.5, item.y + item.h * 0.5, item.w * 0.5, item.h * 0.5);
    u.uRadius.value = item.r;
    u.uBevelW.value = p.bevelW;
    u.uRefractPx.value = p.refractPx;
    u.uChromatic.value = p.chromatic;
    u.uInnerRimDist.value = p.innerRimDist;
    u.uOuterRimStr.value = p.outerRimStr;
    u.uInnerRimStr.value = p.innerRimStr;
    u.uTroughDark.value = p.troughDark;
    u.uBlurMix.value = p.blurMix;
    u.uTintTop.value.set(p.tintTop[0], p.tintTop[1], p.tintTop[2], p.tintTop[3]);
    u.uTintBot.value.set(p.tintBot[0], p.tintBot[1], p.tintBot[2], p.tintBot[3]);
    u.uBlueBoost.value.set(p.blueBoost[0], p.blueBoost[1], p.blueBoost[2]);
    u.uShadowAlpha.value = p.shadowAlpha;
    u.uShadowSpread.value = p.shadowSpread;
    u.uTopGlow.value = p.topGlow;
    u.uBotGlow.value = p.botGlow;
    u.uCapGlow.value = p.capGlow;
    u.uDirectional.value = p.directional;
    u.uStyleMode.value = p.styleMode;

    this.renderer.render(this.glassScene, this.orthoCam);
  }

  stageRect(item) {
    return {
      x: this.stageX + item.x * this.scale,
      y: this.stageY + item.y * this.scale,
      w: item.w * this.scale,
      h: item.h * this.scale,
      r: item.r * this.scale,
    };
  }

  renderLayerList(items, targetRT, srcRT, srcBlurTex, afterHook) {
    this.passMat.uniforms.uTex.value = srcRT.texture;
    this.renderer.setRenderTarget(targetRT);
    this.renderer.render(this.passScene, this.orthoCam);

    this.renderer.autoClear = false;
    for (const el of items) {
      this.drawGlassItem(el, srcRT.texture, srcBlurTex);
    }
    if (afterHook) afterHook();
    this.renderer.autoClear = true;
  }

  render() {
    const bgTex = this.textures[this.currentBgKey] || this.textures.wallpaper;
    if (!bgTex) return;

    const l0 = this.elements.filter((e) => e.layer === 0);
    const l1 = this.elements.filter((e) => e.layer === 1);
    const l2 = this.elements.filter((e) => e.layer === 2);
    const l3 = this.elements.filter((e) => e.layer >= 3);

    // 1. Render cover-fitted background into rtBase + subtle background corner bubble
    this.bgMat.uniforms.uTex.value = bgTex;
    this.renderer.setRenderTarget(this.rtBase);
    this.renderer.render(this.bgScene, this.orthoCam);
    const baseBlurTex = this.blurTarget(this.rtBase, 3, 1.1);

    // 2. Layer 0 (Outer Shells + peeking corner bubble) + shell sun bloom
    this.passMat.uniforms.uTex.value = this.rtBase.texture;
    this.renderer.setRenderTarget(this.rtShell);
    this.renderer.render(this.passScene, this.orthoCam);
    this.renderer.autoClear = false;
    this.drawGlassItem({ preset: 'droplet', ...this.stageRect(BG_DROPLET) }, this.rtBase.texture, baseBlurTex);
    for (const el of l0) {
      this.drawGlassItem(el, this.rtBase.texture, baseBlurTex);
    }
    if (this.currentBgKey === 'wallpaper') {
      this.flareMat.uniforms.uMode.value = 0.0;
      this.renderer.render(this.flareScene, this.orthoCam);
    }
    this.renderer.autoClear = true;

    // Wider frosted blur so Compose & Feed cards blend sky/grass smoothly
    const shellBlurTex = this.blurTarget(this.rtShell, 6, 1.35);

    // 3. Layer 1
    this.renderLayerList(l1, this.rtLayer1, this.rtShell, shellBlurTex, () => {
      if (this.currentBgKey === 'wallpaper') {
        this.flareMat.uniforms.uMode.value = 2.0;
        this.renderer.render(this.flareScene, this.orthoCam);
      }
    });
    const layer1BlurTex = this.blurTarget(this.rtLayer1, 3, 1.1);

    // 4. Layer 2
    this.renderLayerList(l2, this.rtLayer2, this.rtLayer1, layer1BlurTex);
    const layer2BlurTex = this.blurTarget(this.rtLayer2, 2, 1.0);

    // 5. Layer 3 + Water Droplets + Rim Sparkles -> Screen
    this.passMat.uniforms.uTex.value = this.rtLayer2.texture;
    this.renderer.setRenderTarget(null);
    this.renderer.render(this.passScene, this.orthoCam);

    this.renderer.autoClear = false;
    for (const el of l3) {
      this.drawGlassItem(el, this.rtLayer2.texture, layer2BlurTex);
    }
    for (const drop of WATER_DROPLETS) {
      this.drawGlassItem({ preset: 'droplet', ...this.stageRect(drop) }, this.rtLayer2.texture, layer2BlurTex);
    }
    if (this.currentBgKey === 'wallpaper') {
      this.flareMat.uniforms.uMode.value = 1.0;
      this.renderer.render(this.flareScene, this.orthoCam);
    }
    this.renderer.autoClear = true;
  }
}
