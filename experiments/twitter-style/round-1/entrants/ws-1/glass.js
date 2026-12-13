const vertexSource = `#version 300 es
precision highp float;

uniform vec4 uRect;
uniform vec2 uViewport;
out vec2 vPosition;

void main() {
    const vec2 corners[4] = vec2[4](vec2(0.0, 0.0), vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(1.0, 1.0));
    float bleed = 14.0;
    vPosition = uRect.xy - bleed + corners[gl_VertexID] * (uRect.zw + 2.0 * bleed);
    vec2 clip = vPosition / uViewport * 2.0 - 1.0;
    gl_Position = vec4(clip.x, -clip.y, 0.0, 1.0);
}
`;

const fragmentSource = `#version 300 es
precision highp float;

uniform sampler2D uWallpaper;
uniform vec2 uWallpaperSize;
uniform vec2 uWallpaperOrigin;
uniform vec4 uRect;
uniform float uRadius;
uniform float uScale;
uniform int uStyle;
in vec2 vPosition;
out vec4 outColor;

const int PILL = 0;
const int CLEAR = 1;
const int FROST = 2;
const int FEED = 3;
const int SIDE = 4;
const int CYAN = 5;
const int PALE = 6;
const int BLUE = 7;
const int DEEP_BLUE = 8;
const int POWDER = 9;
const int THUMB = 10;
const int AUDIENCE = 11;
const int MINT = 12;

const vec3 ice = vec3(0.91, 0.97, 1.0);

float sq(float x) { return x * x; }
float bell(float x, float center, float width) { return exp(-sq((x - center) / width)); }

vec3 sampleWallpaper(vec2 position) {
    return texture(uWallpaper, (position - uWallpaperOrigin) / uWallpaperSize).rgb;
}

vec3 diffuseWallpaper(vec2 position, float radius) {
    vec2 d = vec2(radius) * uScale;
    return sampleWallpaper(position) * 0.29
        + (sampleWallpaper(position + vec2(d.x, 0.0)) + sampleWallpaper(position - vec2(d.x, 0.0))
        + sampleWallpaper(position + vec2(0.0, d.y)) + sampleWallpaper(position - vec2(0.0, d.y))) * 0.105
        + (sampleWallpaper(position + 0.72 * d) + sampleWallpaper(position - 0.72 * d)
        + sampleWallpaper(position + vec2(0.72, -0.72) * d) + sampleWallpaper(position + vec2(-0.72, 0.72) * d)) * 0.0725;
}

vec4 shadeSearchPill(vec2 uv, vec2 normal, float depth, float coverage) {
    float top = max(-normal.y, 0.0);
    float bottom = max(normal.y, 0.0);
    float left = max(-normal.x, 0.0);
    float right = max(normal.x, 0.0);
    float cap = abs(normal.x);

    // Let some reflected light spill onto the glass immediately around the lip.
    float lowerHalo = bottom * 0.34 * bell(depth, -0.48, 1.05);
    float upperHalo = top * 0.21 * bell(uv.x, 0.13, 0.30) * bell(depth, -0.50, 4.1);
    float shoulder = top * 0.25 * (0.25 + 0.75 * bell(uv.x, 0.11, 0.42)) * bell(depth, -0.23, 0.63);
    vec3 haloColor = vec3(0.38, 0.70, 0.89) * lowerHalo + vec3(0.51, 0.78, 0.97) * upperHalo
        + vec3(0.79, 0.90, 0.98) * shoulder;
    vec4 spill = vec4(haloColor, lowerHalo + upperHalo + shoulder) * (1.0 - coverage);
    if (coverage <= 0.0) return spill;

    // A monotonic profile stretches the wallpaper through the bevel.
    // Nearby samples soften stretched texels.
    float bend = 8.4 * (1.0 - smoothstep(0.0, 8.0, depth));
    vec2 refracted = vPosition + normal * bend * uScale;
    vec2 sampleStep = normal * (0.35 + 0.08 * bend) * uScale;
    vec3 scene = 0.62 * sampleWallpaper(refracted)
        + 0.19 * (sampleWallpaper(refracted + sampleStep) + sampleWallpaper(refracted - sampleStep));

    vec3 color = scene + vec3(0.018, 0.033, 0.020);
    color += vec3(0.016, 0.048, 0.033) * bell(uv.x, 0.32, 0.29);
    color -= vec3(0.004, 0.023, 0.023) * bell(uv.x, 0.79, 0.19);
    float leftWash = bell(uv.x, 0.015, 0.19) * (0.27 + 0.31 * exp(-max(uv.y, 0.0) * 2.65))
        + 0.13 * bell(uv.x, 0.035, 0.11) * bell(uv.y, 0.36, 0.46);
    leftWash *= 1.0 - 0.38 * smoothstep(0.28, 0.86, uv.y);
    leftWash += 0.09 * bell(uv.x, 0.017, 0.06) * bell(uv.y, 0.42, 0.65);
    float rightCatch = bell(uv.x, 0.936, 0.109);
    float upperWash = bell(uv.y, 0.115, 0.20) * (0.067 + 0.25 * bell(uv.x, 0.10, 0.26) + 0.12 * rightCatch);
    float lowerWash = smoothstep(0.59, 1.03, uv.y) * (0.09 + 0.13 * uv.x)
        + 0.42 * bell(uv.x, 0.98, 0.165) * pow(clamp(uv.y, 0.0, 1.0), 2.8)
        + 0.11 * bell(uv.x, 0.975, 0.14) * bell(uv.y, 0.79, 0.18);
    color = mix(color, vec3(0.67, 0.86, 1.0), leftWash);
    color = mix(color, vec3(0.72, 0.89, 1.0), upperWash);
    color = mix(color, vec3(0.68, 0.86, 0.96), lowerWash);

    float bevelDark = 0.16 * top * bell(depth, 1.52, 0.58);
    color = mix(color, vec3(0.07, 0.41, 0.75), bevelDark);
    float upperReturn = 0.18 * bell(uv.x, 0.050, 0.16) + 0.58 * rightCatch;
    float lowerReturn = 0.075 + 0.060 * bell(uv.x, 0.66, 0.26);
    float returnLight = (top * upperReturn + bottom * lowerReturn + 0.21 * cap)
        * bell(depth, 2.72 + 0.45 * top * rightCatch, 0.91 + 0.62 * top * rightCatch + 0.26 * bottom);
    float bevelWash = (0.047 * top + 0.095 * bottom + 0.097 * left + 0.095 * right)
        * bell(depth, 3.7, 4.8);
    bevelWash += 0.23 * right * bell(uv.y, 0.77, 0.15) * bell(depth, 3.9, 4.0);
    color = mix(color, ice, min(returnLight + bevelWash, 0.75));

    float upperRim = 0.42 + 0.54 * bell(uv.x, 0.10, 0.30) + 0.26 * bell(uv.x, 0.35, 0.25)
        - 0.21 * bell(uv.x, 0.70, 0.135) + 0.16 * rightCatch;
    float lowerRim = 0.48 + 0.30 * bell(uv.x, 0.75, 0.21) - 0.04 * bell(uv.x, 0.31, 0.12);
    float intensity = sq(top) * upperRim + sq(bottom) * lowerRim + sq(cap) * (0.53 + 0.16 * left);
    float rim = bell(depth, 0.55, 0.66) * intensity;
    color = mix(color, vec3(0.99, 0.998, 1.0), min(rim, 0.96));
    return vec4(clamp(color, 0.0, 1.0) * coverage, coverage) + spill;
}

void main() {
    vec2 halfSize = uRect.zw * 0.5;
    vec2 local = vPosition - uRect.xy - halfSize;
    vec2 bevel = abs(local) - halfSize + uRadius;
    vec2 outside = max(bevel, 0.0);
    float distance = length(outside) + min(max(bevel.x, bevel.y), 0.0) - uRadius;
    float coverage = 1.0 - smoothstep(-0.55, 0.55, distance / fwidth(vPosition.x));
    vec2 axis = bevel.x > bevel.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
    vec2 normal = sign(local) * (length(outside) > 0.0001 ? normalize(outside) : axis);
    float depth = -distance / uScale;
    vec2 uv = (vPosition - uRect.xy) / uRect.zw;
    if (uStyle == PILL) {
        outColor = shadeSearchPill(uv, normal, depth, coverage);
        return;
    }

    if (coverage <= 0.0) {
        float shadowDepth = distance / uScale;
        if (shadowDepth > 9.5) discard;
        float shadowStrength = mix(0.072, 0.105, float(uStyle == FROST || uStyle == CYAN));
        if (uStyle == THUMB || uStyle == AUDIENCE) shadowStrength *= 0.60;
        float shadow = shadowStrength * bell(shadowDepth, 0.32, 4.0) * (local.y < 0.0 ? 0.83 : 1.0);
        outColor = vec4(vec3(0.015, 0.16, 0.30) * shadow, shadow);
        return;
    }

    float top = max(-normal.y, 0.0);
    float bottom = max(normal.y, 0.0);
    float left = max(-normal.x, 0.0);
    float right = max(normal.x, 0.0);
    float frosted = float(uStyle == FROST || uStyle == FEED || uStyle == SIDE);
    float broadRim = max(frosted, 0.71 * float(uStyle == CLEAR || uStyle == CYAN));
    float saturated = float(uStyle == BLUE || uStyle == DEEP_BLUE || uStyle == POWDER);
    float shell = smoothstep(640.0, 800.0, uRect.z / uScale);
    float tall = smoothstep(160.0, 310.0, uRect.w / uScale);
    float portrait = (1.0 - shell) * tall * float(uStyle == CLEAR);
    float shortPanel = (1.0 - tall) * float(uStyle == CLEAR);

    // The shallow curvature of the face moves broad features. The lip bends them over a much shorter distance.
    vec2 faceShift = vec2(0.0);
    if (uStyle == FEED) {
        float rightBend = smoothstep(0.44, 0.93, uv.x);
        float upper = bell(uv.y, 0.24, 0.12) * rightBend;
        float middle = bell(uv.y, 0.51, 0.19) * rightBend;
        faceShift = vec2(34.0 * middle - 38.0 * upper, 30.0 * middle - 32.0 * upper);
        faceShift.y += 12.0 * bell(uv.y, 0.79, 0.11);
    } else if (uStyle == SIDE) {
        float upper = bell(uv.y, 0.048, 0.15);
        float middle = bell(uv.y, 0.43, 0.16);
        faceShift = vec2(-58.0 * upper + 22.0 * middle * (1.0 - 2.0 * uv.x), 17.0 * middle);
    } else if (uStyle == CLEAR) {
        float upperCurve = bell(uv.y, 0.35, 0.135);
        float cloudCenter = bell(uv.x, 0.44, 0.33);
        faceShift = vec2(23.0 * cloudCenter - 10.0 * bell(uv.x, 0.07, 0.17), -9.0 * cloudCenter);
        faceShift *= portrait * upperCurve;
    }
    float faceWeight = smoothstep(5.0, 58.0, depth);
    if (uStyle == SIDE) {
        float sideDistance = (halfSize.x - abs(local.x)) / uScale;
        faceShift.x *= mix(0.35, 1.0, smoothstep(0.0, 90.0, sideDistance));
        faceShift.y *= faceWeight;
    } else {
        faceShift *= faceWeight;
    }
    float bend = 15.0 * bell(depth, 2.8, 3.7) - 2.9 * bell(depth, 8.6, 2.4);
    vec2 refracted = vPosition + (faceShift + normal * bend) * uScale;
    vec3 sharp = sampleWallpaper(refracted);
    float feedGrass = float(uStyle == FEED) * smoothstep(0.72, 0.91, uv.y);
    float blur = mix(2.2, 9.5, frosted) + 5.8 * shortPanel + 1.5 * float(uStyle == SIDE) - 3.8 * feedGrass;
    vec3 soft = diffuseWallpaper(refracted, blur);
    vec3 scene = mix(soft, sharp, max(0.42 * feedGrass, 0.69 * bell(depth, 3.4, 4.0)));
    float foliage = smoothstep(0.035, 0.34, scene.g - scene.b);

    vec3 color = scene;
    float opacity = 1.0;
    float rimGain = 1.0;
    if (uStyle == CLEAR) {
        float edgeGlow = (left * 0.20 + right * 0.24) * bell(depth, 5.0, 17.0);
        edgeGlow *= mix(1.0, 0.36 + 0.45 * bell(uv.y, 0.04, 0.12), shell);
        float upperSky = shell * (0.37 * bell(uv.x, 0.16, 0.28) + 0.18 * bell(uv.x, 0.36, 0.25))
            * bell(uv.y, 0.0, 0.14);
        vec3 sky = vec3(0.075, 0.74, 0.97);
        vec3 tint = vec3(0.30, 0.71, 0.82);
        float haze = 0.045 + 0.08 * smoothstep(0.70, 1.0, uv.y);
        float gutterHaze = shell * (0.55 * bell(uv.y, 0.245, 0.107) * bell(uv.x, 0.47, 0.73)
            + 0.29 * bell(uv.x, 0.654, 0.056) * bell(uv.y, 0.36, 0.32));
        color = mix(color, tint, haze);
        color = mix(color, sky, upperSky);
        color = mix(color, vec3(0.73, 0.88, 0.98), gutterHaze);
        color = mix(color, ice, edgeGlow);
        color = mix(color, vec3(0.018, 0.36, 0.74), 0.25 * shell * bell(uv.x, 0.88, 0.12) * bell(uv.y, 0.034, 0.054));
        float railScatter = portrait * (0.32 * bell(uv.y, 0.31, 0.21)
            + 0.17 * bell(uv.y, 0.35, 0.13) * bell(uv.x, 0.44, 0.34) * smoothstep(0.05, 0.52, scene.r));
        color = mix(color, vec3(0.0, 0.56, 0.90), railScatter);
        float railMist = portrait * (0.12 * bell(uv.x, 0.98, 0.22) * bell(uv.y, 0.58, 0.26)
            + 0.16 * bell(uv.y, 0.97, 0.063));
        color = mix(color, vec3(0.66, 0.86, 0.69), railMist);
        color = mix(color, vec3(0.49, 0.73, 0.57), shortPanel * 0.39);
        color = mix(color, vec3(0.65, 0.79, 0.49), shell * 0.12 * foliage);

        float railGloss = portrait * (0.63 * bell(uv.y, 0.014, 0.064)
            + 0.13 * bell(uv.y, 0.0, 0.18) * bell(uv.x, 0.36, 0.76)
            + 0.22 * bell(uv.x, 0.94, 0.105) * bell(uv.y, 0.013, 0.062));
        float glossWidth = mix(0.164, 0.094, smoothstep(0.47, 0.53, uv.x));
        float wideGloss = shell * (0.935 * bell(uv.x, 0.497, glossWidth) * bell(uv.y, 0.011, 0.061)
            + 0.68 * bell(uv.x, 0.990, 0.062) * bell(uv.y, 0.009, 0.061));
        float shortGloss = shortPanel * (0.38 * bell(uv.x, 0.06, 0.26) * bell(uv.y, 0.03, 0.43)
            + 0.11 * bell(uv.x, 0.71, 0.67) * bell(uv.y, 1.01, 0.28));
        color = mix(color, vec3(0.84, 0.95, 0.987), railGloss);
        color = mix(color, vec3(0.98, 0.99, 1.0), clamp(wideGloss + shortGloss, 0.0, 0.98));
        color += vec3(-0.008, 0.035, 0.044) * portrait * bell(uv.y, 0.20, 0.33);
        color *= 1.0 - 0.035 * portrait * smoothstep(0.11, 0.23, uv.y);
        opacity = mix(0.95, 0.88, shortPanel);
    } else if (uStyle == FROST) {
        float clarity = 0.89 + 0.05 * bell(uv.x, 0.50, 0.48) - 0.043 * uv.x;
        vec3 powder = vec3(0.96, 0.979, 0.997) + vec3(0.023, 0.011, 0.004) * bell(uv.x, 0.02, 0.19);
        color = mix(color, powder, clarity);
        float windowLight = bell(uv.x + 0.055 * uv.y, 0.756, 0.17) * bell(uv.y, 0.02, 0.37);
        color = mix(color, vec3(1.0), 0.75 * windowLight);
    } else if (uStyle == FEED) {
        float horizon = smoothstep(0.68, 1.02, uv.y);
        float upperRight = 0.145 * bell(uv.x, 0.84, 0.25) * bell(uv.y, 0.15, 0.37);
        float lowerSky = smoothstep(0.29, 0.59, uv.y) * (1.0 - smoothstep(0.73, 0.91, uv.y));
        float clarity = 0.89 - upperRight - 0.155 * horizon - 0.044 * lowerSky;
        clarity += 0.041 * bell(uv.x, 0.32, 0.34) * bell(uv.y, 0.06, 0.19);
        clarity -= 0.155 * bell(uv.x, 0.05, 0.18) * bell(uv.y, 0.48, 0.16);
        vec3 skyMist = vec3(0.961, 0.975, 0.987) - vec3(0.051, 0.027, 0.009) * lowerSky;
        vec3 grassMist = vec3(0.796, 0.923, 0.992);
        vec3 powder = mix(skyMist, grassMist, horizon);
        color = mix(color, powder, clarity);
        color += vec3(0.014, 0.032, 0.041) * foliage * bell(uv.y, 0.88, 0.12);
    } else if (uStyle == SIDE) {
        float center = bell(uv.x, 0.60, 0.44) * bell(uv.y, 0.26, 0.49);
        float topLight = bell(uv.y, 0.035, 0.12) * (0.09 + 0.037 * bell(uv.x, 0.055, 0.18));
        float clarity = 0.773 - 0.18 * center - 0.15 * smoothstep(0.77, 1.03, uv.y);
        clarity += 0.085 * bell(uv.x, 0.047, 0.31) + topLight;
        float cloud = smoothstep(0.45, 0.96, color.r) * bell(uv.y, 0.56, 0.33);
        color = mix(color, vec3(0.52, 0.80, 0.94), 0.46 * cloud);
        color = mix(color, vec3(0.94, 0.966, 0.985), clarity);
        color += vec3(-0.050, -0.012, 0.093) * foliage * smoothstep(0.75, 0.93, uv.y);
    } else if (uStyle == CYAN) {
        float clarity = 0.70 + 0.25 * bell(uv.y, 0.06, 0.43) - 0.08 * uv.x;
        vec3 powder = mix(vec3(0.90, 0.965, 0.98), vec3(0.52, 0.82, 0.93), pow(clamp(uv.x, 0.0, 1.0), 2.8));
        color = mix(color, powder, clarity);
        color = mix(color, ice, 0.72 * bell(uv.x, 0.90, 0.25) * bell(uv.y, 0.04, 0.47));
        opacity = 0.85;
        rimGain = 0.84;
    } else if (uStyle == PALE) {
        color = mix(color, vec3(0.72, 0.865, 0.96), 0.38 + 0.11 * (1.0 - uv.y));
        opacity = 0.63;
    } else if (uStyle == BLUE || uStyle == DEEP_BLUE) {
        float deep = float(uStyle == DEEP_BLUE);
        vec3 shallowColor = mix(vec3(0.010, 0.72, 0.98), vec3(0.006, 0.52, 0.96), deep);
        vec3 deepColor = mix(vec3(0.005, 0.41, 0.83), vec3(0.024, 0.27, 0.88), deep);
        color = mix(shallowColor, deepColor, smoothstep(0.06, 0.82, uv.y));
        color = mix(color, scene, 0.08 * bell(depth, 4.0, 5.0));
        float sheen = 0.55 * (1.0 - smoothstep(0.02, 0.66, uv.y + 0.38 * uv.x));
        float orb = 1.0 - smoothstep(0.0, 100.0, uRect.z / uScale);
        rimGain = 0.88 - 0.32 * orb;
        color = mix(color, vec3(0.66, 0.89, 0.98), sheen);
        color = mix(color, vec3(0.01, 0.79, 0.97), bottom * 0.40 * bell(depth, 2.9, 4.2));
        color = mix(color, vec3(0.15, 0.50, 0.96), orb * (0.77 - 0.19 * top));
    } else if (uStyle == POWDER) {
        color = mix(vec3(0.72, 0.87, 0.99), vec3(0.49, 0.70, 0.96), smoothstep(0.04, 0.90, uv.y));
        color = mix(color, scene, 0.15);
        opacity = 0.85;
    } else if (uStyle == THUMB) {
        float milk = 0.89 - 0.10 * uv.y;
        color = mix(color, vec3(0.89, 0.949, 0.98), milk);
        opacity = 0.66;
        rimGain = 0.64;
    } else if (uStyle == AUDIENCE) {
        vec3 wash = mix(vec3(0.98, 0.99, 1.0), vec3(0.88, 0.93, 0.99), smoothstep(0.0, 0.78, uv.y));
        color = mix(color, wash, 0.98 - 0.04 * uv.y);
        opacity = 0.73;
        rimGain = 0.56;
    } else if (uStyle == MINT) {
        vec3 powder = mix(vec3(0.88, 0.95, 0.935), vec3(0.70, 0.85, 0.80), uv.y);
        color = mix(color, powder, 0.83);
        color = mix(color, vec3(0.96, 0.99, 0.97), 0.46 * bell(uv.x, 0.15, 0.46) * bell(uv.y, 0.09, 0.27));
        opacity = 0.89;
        rimGain = 0.66;
    }

    // The narrow air-facing highlight and return highlight follow the surface normal separately.
    float rimWidth = mix(0.58, 1.1, broadRim);
    float outerRim = bell(depth, 0.56, rimWidth);
    float innerDepth = 2.85 + 0.98 * broadRim;
    float frameDepth = 0.0;
    if (uStyle == FROST) {
        innerDepth = 5.55;
        frameDepth = 0.72;
    } else if (uStyle == FEED) {
        innerDepth = 5.15;
        frameDepth = 0.44;
    } else if (uStyle == SIDE) {
        innerDepth = 7.45;
        frameDepth = 0.63;
    } else if (uStyle == CLEAR) {
        innerDepth = 4.85 + 0.95 * portrait;
        frameDepth = 0.32 * portrait + 0.16 * shell;
    }
    float innerRim = bell(depth, innerDepth, mix(0.56, 1.04, broadRim));
    float glassFrame = frameDepth * (1.0 - smoothstep(innerDepth - 1.3, innerDepth + 1.4, depth));
    vec3 frameTint = mix(vec3(0.57, 0.79, 0.96), vec3(0.61, 0.79, 0.64), foliage);
    color = mix(color, mix(scene, frameTint, 0.72), glassFrame);
    float edgeDark = (0.24 * bell(depth, 1.53, 0.53)
        + 0.09 * bell(depth, 4.25, 1.01)) * (1.0 - 0.52 * frosted);
    vec3 edgeColor = mix(vec3(0.08, 0.35, 0.56), vec3(0.27, 0.54, 0.62), bottom);
    color = mix(color, edgeColor, edgeDark);

    float direction = 0.42 + 0.25 * top + 0.20 * bottom + 0.20 * left + 0.09 * right;
    direction = mix(direction, 0.79 + 0.12 * top, frosted);
    if (uStyle == SIDE) direction += 0.10 * left - 0.27 * bottom * foliage;
    if (uStyle == FROST) direction -= 0.085;
    if (uStyle == CLEAR) direction += 0.10 * left - 0.12 * bottom * foliage;
    float bevelGlow = (0.15 * top + 0.17 * bottom + 0.16 * left + 0.22 * right)
        * bell(depth, 3.6 + 0.80 * broadRim, 4.6 + 1.45 * broadRim);
    float firstRim = outerRim * direction * rimGain * (1.0 - 0.22 * saturated);
    float secondRim = innerRim * (0.16 + 0.24 * top + 0.09 * bottom
        + 0.19 * abs(normal.x) + 0.21 * broadRim + 0.24 * frameDepth) * rimGain;
    secondRim *= 1.0 + 0.16 * portrait * top - 0.16 * float(uStyle == THUMB || uStyle == AUDIENCE);
    color = mix(color, ice, clamp(bevelGlow * rimGain + secondRim, 0.0, 0.86));
    color = mix(color, vec3(0.96, 0.99, 1.0), clamp(firstRim, 0.0, 0.99));

    // Thin translucent materials still have reflective edges.
    float alpha = coverage * mix(opacity, 1.0, clamp(outerRim + innerRim * 0.36, 0.0, 1.0) * rimGain);
    outColor = vec4(clamp(color, 0.0, 1.0) * alpha, alpha);
}
`;

const styleIds = new Map([
    ['pill', 0], ['clear', 1], ['frost', 2], ['feed', 3], ['side', 4], ['cyan', 5],
    ['pale', 6], ['blue', 7], ['deep-blue', 8], ['powder', 9], ['thumb', 10], ['audience', 11], ['mint', 12],
]);
const typeTones = new Map([
    ['pill', 'pill'], ['panel', 'clear'], ['tile', 'cyan'], ['button', 'pale'],
    ['card', 'pale'], ['dock', 'clear'],
]);

function makeShader(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
        const error = gl.getShaderInfoLog(shader);
        gl.deleteShader(shader);
        throw new Error(`Glass shader compilation failed: ${error}`);
    }
    return shader;
}

function makeProgram(gl) {
    const vertex = makeShader(gl, gl.VERTEX_SHADER, vertexSource);
    const fragment = makeShader(gl, gl.FRAGMENT_SHADER, fragmentSource);
    const program = gl.createProgram();
    gl.attachShader(program, vertex);
    gl.attachShader(program, fragment);
    gl.linkProgram(program);
    gl.deleteShader(vertex);
    gl.deleteShader(fragment);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        const error = gl.getProgramInfoLog(program);
        gl.deleteProgram(program);
        throw new Error(`Glass shader linking failed: ${error}`);
    }
    return program;
}

function measureRadius(element, rect) {
    const [horizontal, vertical = horizontal] = getComputedStyle(element).borderTopLeftRadius.split(' ');
    const scaleX = rect.width / element.offsetWidth;
    const scaleY = rect.height / element.offsetHeight;
    const radiusX = parseFloat(horizontal) * (horizontal.endsWith('%') ? rect.width / 100 : scaleX);
    const radiusY = parseFloat(vertical) * (vertical.endsWith('%') ? rect.height / 100 : scaleY);
    return Math.min(radiusX, radiusY, rect.width / 2, rect.height / 2) || 0;
}

export async function createGlass(canvas, elements, image) {
    const gl = canvas.getContext('webgl2', {
        alpha: true,
        antialias: false,
        depth: false,
        stencil: false,
        premultipliedAlpha: true,
        preserveDrawingBuffer: true,
    });
    if (!gl) throw new Error('WebGL 2 is unavailable');

    const program = makeProgram(gl);
    const uniforms = Object.fromEntries([
        'uRect', 'uViewport', 'uWallpaper', 'uWallpaperSize', 'uWallpaperOrigin', 'uRadius', 'uScale', 'uStyle',
    ].map(name => [name, gl.getUniformLocation(program, name)]));
    const wallpaper = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, wallpaper);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.useProgram(program);
    gl.uniform1i(uniforms.uWallpaper, 0);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.clearColor(0, 0, 0, 0);

    function draw() {
        if (gl.isContextLost()) return;
        const bounds = canvas.getBoundingClientRect();
        const { width, height } = bounds;
        if (!width || !height) return;
        const pixelRatio = window.devicePixelRatio || 1;
        const pixelWidth = Math.round(width * pixelRatio);
        const pixelHeight = Math.round(height * pixelRatio);
        if (canvas.width !== pixelWidth) canvas.width = pixelWidth;
        if (canvas.height !== pixelHeight) canvas.height = pixelHeight;
        gl.viewport(0, 0, pixelWidth, pixelHeight);
        gl.clear(gl.COLOR_BUFFER_BIT);

        const cover = Math.max(width / image.naturalWidth, height / image.naturalHeight);
        const wallpaperWidth = image.naturalWidth * cover;
        const wallpaperHeight = image.naturalHeight * cover;
        gl.uniform2f(uniforms.uViewport, width, height);
        gl.uniform2f(uniforms.uWallpaperSize, wallpaperWidth, wallpaperHeight);
        gl.uniform2f(uniforms.uWallpaperOrigin, (width - wallpaperWidth) / 2, (height - wallpaperHeight) / 2);
        gl.uniform1f(uniforms.uScale, Math.max(0.76, Math.min(1.16, width / 1535)));

        for (const element of elements) {
            const rect = element.getBoundingClientRect();
            if (!rect.width || !rect.height) continue;
            if (rect.right <= bounds.left || rect.left >= bounds.right || rect.bottom <= bounds.top || rect.top >= bounds.bottom) continue;
            const tone = element.dataset.glassTone || typeTones.get(element.dataset.glass);
            gl.uniform1i(uniforms.uStyle, styleIds.get(tone) ?? 1);
            gl.uniform1f(uniforms.uRadius, measureRadius(element, rect));
            gl.uniform4f(uniforms.uRect, rect.x - bounds.x, rect.y - bounds.y, rect.width, rect.height);
            gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        }
    }

    function dispose() {
        gl.deleteProgram(program);
        gl.deleteTexture(wallpaper);
    }

    return { draw, dispose };
}
