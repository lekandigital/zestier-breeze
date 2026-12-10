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

void main() {
    vec2 halfSize = uRect.zw * 0.5;
    vec2 local = vPosition - uRect.xy - halfSize;
    vec2 bevel = abs(local) - halfSize + uRadius;
    vec2 outside = max(bevel, 0.0);
    float distance = length(outside) + min(max(bevel.x, bevel.y), 0.0) - uRadius;
    float coverage = 1.0 - smoothstep(-0.55, 0.55, distance / fwidth(vPosition.x));
    if (coverage <= 0.0) {
        float shadowDepth = distance / uScale;
        if (shadowDepth > 9.5) discard;
        if (uStyle == PILL) {
            float lowerHalo = bell(shadowDepth, 0.0, 3.9) * (local.y > 0.0 ? 0.18 : 0.065);
            outColor = vec4(vec3(0.23, 0.61, 0.91) * lowerHalo, lowerHalo);
            return;
        }
        float shadowStrength = mix(0.085, 0.135, float(uStyle == FROST || uStyle == CYAN));
        if (uStyle == THUMB || uStyle == AUDIENCE) shadowStrength *= 0.66;
        float shadow = shadowStrength * bell(shadowDepth, 0.32, 4.4);
        outColor = vec4(vec3(0.015, 0.16, 0.30) * shadow, shadow);
        return;
    }

    vec2 axis = bevel.x > bevel.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
    vec2 normal = sign(local) * (length(outside) > 0.0001 ? normalize(outside) : axis);
    float depth = -distance / uScale;
    vec2 uv = (vPosition - uRect.xy) / uRect.zw;
    float top = max(-normal.y, 0.0);
    float bottom = max(normal.y, 0.0);
    float left = max(-normal.x, 0.0);
    float right = max(normal.x, 0.0);
    float pill = float(uStyle == PILL);
    float frosted = float(uStyle == FROST || uStyle == FEED || uStyle == SIDE);
    float broadRim = max(frosted, 0.71 * float(uStyle == CLEAR || uStyle == CYAN));
    float saturated = float(uStyle == BLUE || uStyle == DEEP_BLUE || uStyle == POWDER);

    // Vary the slope through the bevel so a straight background line bends on its way through the lip.
    float bend = 15.0 * bell(depth, 2.8, 3.7) - 2.9 * bell(depth, 8.6, 2.4);
    vec2 refracted = vPosition + normal * bend * uScale;
    vec3 sharp = sampleWallpaper(refracted);
    float smallClear = float(uStyle == CLEAR) * (1.0 - smoothstep(160.0, 310.0, uRect.w / uScale));
    float blur = mix(2.2, 9.5, frosted) + 3.8 * smallClear + 3.0 * float(uStyle == SIDE);
    vec3 soft = diffuseWallpaper(refracted, blur);
    vec3 scene = mix(soft, sharp, max(0.78 * pill, 0.69 * bell(depth, 3.4, 4.0)));

    vec3 color = scene;
    float opacity = 1.0;
    float rimGain = 1.0;
    if (uStyle == PILL) {
        float upperLeft = bell(uv.x, 0.045, 0.26) * exp(-max(uv.y, 0.0) * 1.9);
        float lowerRight = bell(uv.x, 0.96, 0.20) * pow(clamp(uv.y, 0.0, 1.0), 2.2);
        float lowerShelf = smoothstep(0.66, 1.0, uv.y) * mix(0.09, 0.18, uv.x);
        float sideSky = bell(uv.x, 0.10, 0.42);
        color += vec3(0.013, 0.032, 0.019) + vec3(0.005, 0.047, 0.044) * sideSky;
        color = mix(color, vec3(0.65, 0.86, 1.0), upperLeft * 0.57);
        color = mix(color, vec3(0.70, 0.89, 0.97), lowerRight * 0.49 + lowerShelf);
    } else if (uStyle == CLEAR) {
        float width = uRect.z / uScale;
        float height = uRect.w / uScale;
        float shell = smoothstep(640.0, 800.0, width);
        float tall = smoothstep(160.0, 310.0, height);
        float portrait = (1.0 - shell) * tall;
        float shortPanel = 1.0 - tall;
        float edgeGlow = (left * 0.20 + right * 0.24) * bell(depth, 5.0, 17.0);
        float upperSky = shell * (0.25 * bell(uv.x, 0.17, 0.26) + 0.16 * bell(uv.x, 0.35, 0.20))
            * bell(uv.y, 0.0, 0.14);
        vec3 sky = vec3(0.09, 0.71, 0.99);
        vec3 tint = vec3(0.30, 0.71, 0.82);
        float haze = 0.045 + 0.08 * smoothstep(0.70, 1.0, uv.y);
        float gutterHaze = shell * (0.37 * bell(uv.y, 0.246, 0.105) * bell(uv.x, 0.47, 0.73)
            + 0.27 * bell(uv.x, 0.653, 0.070) * bell(uv.y, 0.292, 0.19));
        color = mix(color, tint, haze);
        color = mix(color, sky, upperSky);
        color = mix(color, vec3(0.64, 0.85, 0.98), gutterHaze);
        color = mix(color, ice, edgeGlow);
        color = mix(color, vec3(0.018, 0.36, 0.74), 0.25 * shell * bell(uv.x, 0.88, 0.12) * bell(uv.y, 0.034, 0.054));
        color = mix(color, vec3(0.0, 0.61, 0.93), 0.19 * portrait * bell(uv.y, 0.23, 0.27));
        color = mix(color, vec3(0.45, 0.70, 0.56), shortPanel * 0.35);

        float railGloss = portrait * (0.59 * bell(uv.y, 0.010, 0.068)
            + 0.14 * bell(uv.y, 0.0, 0.18) * bell(uv.x, 0.36, 0.76)
            + 0.20 * bell(uv.x, 0.96, 0.09) * bell(uv.y, 0.0, 0.056));
        float glossWidth = mix(0.173, 0.108, smoothstep(0.48, 0.53, uv.x));
        float wideGloss = shell * (0.985 * bell(uv.x, 0.501, glossWidth) * bell(uv.y, 0.018, 0.066)
            + 0.58 * bell(uv.x, 0.985, 0.037) * bell(uv.y, 0.008, 0.052));
        float shortGloss = shortPanel * (0.33 * bell(uv.x, 0.06, 0.26) * bell(uv.y, 0.03, 0.43)
            + 0.11 * bell(uv.x, 0.71, 0.67) * bell(uv.y, 1.01, 0.28));
        color = mix(color, vec3(0.82, 0.96, 1.0), railGloss);
        color = mix(color, vec3(0.98, 0.99, 1.0), clamp(wideGloss + shortGloss, 0.0, 0.98));
        color += vec3(-0.008, 0.035, 0.044) * portrait * bell(uv.y, 0.20, 0.33);
        color *= 1.0 - 0.035 * portrait * smoothstep(0.11, 0.23, uv.y);
        opacity = mix(0.95, 0.88, shortPanel);
    } else if (uStyle == FROST) {
        float clarity = 0.89 + 0.05 * bell(uv.x, 0.50, 0.48) - 0.043 * uv.x;
        vec3 powder = vec3(0.96, 0.979, 0.997);
        color = mix(color, powder, clarity);
        color = mix(color, vec3(1.0), 0.46 * bell(uv.x, 0.77, 0.22) * bell(uv.y, 0.05, 0.31));
    } else if (uStyle == FEED) {
        float horizon = smoothstep(0.70, 1.015, uv.y);
        float upperRight = 0.16 * bell(uv.x, 0.84, 0.22) * bell(uv.y, 0.15, 0.36);
        float clarity = 0.88 - upperRight - horizon * 0.15;
        clarity += 0.06 * bell(uv.x, 0.32, 0.34) * bell(uv.y, 0.06, 0.19);
        clarity -= 0.16 * bell(uv.x, 0.05, 0.18) * bell(uv.y, 0.48, 0.16);
        float topMist = bell(uv.x, 0.13, 0.30) * bell(uv.y, 0.05, 0.26);
        vec3 powder = mix(vec3(0.95, 0.973, 0.989) + topMist * vec3(0.004, -0.004, 0.004),
            vec3(0.74, 0.87, 0.95), horizon);
        color = mix(color, powder, clarity);
    } else if (uStyle == SIDE) {
        float center = bell(uv.x, 0.60, 0.44) * bell(uv.y, 0.26, 0.49);
        float clarity = 0.79 - 0.19 * center - 0.16 * smoothstep(0.77, 1.03, uv.y);
        clarity += 0.115 * bell(uv.x, 0.04, 0.28) + 0.16 * bell(uv.y, 0.04, 0.11);
        float cloud = smoothstep(0.45, 0.96, color.r) * bell(uv.y, 0.56, 0.33);
        color = mix(color, vec3(0.54, 0.80, 0.945), 0.39 * cloud);
        color = mix(color, vec3(0.94, 0.969, 0.989), clarity);
    } else if (uStyle == CYAN) {
        float clarity = 0.70 + 0.25 * bell(uv.y, 0.06, 0.43) - 0.08 * uv.x;
        vec3 powder = mix(vec3(0.90, 0.965, 0.98), vec3(0.52, 0.82, 0.93), pow(clamp(uv.x, 0.0, 1.0), 2.8));
        color = mix(color, powder, clarity);
        color = mix(color, ice, 0.70 * bell(uv.x, 0.88, 0.26) * bell(uv.y, 0.03, 0.44));
        opacity = 0.82;
    } else if (uStyle == PALE) {
        color = mix(color, vec3(0.72, 0.865, 0.96), 0.38 + 0.11 * (1.0 - uv.y));
        opacity = 0.63;
    } else if (uStyle == BLUE || uStyle == DEEP_BLUE) {
        float deep = float(uStyle == DEEP_BLUE);
        vec3 shallowColor = mix(vec3(0.012, 0.68, 0.97), vec3(0.006, 0.50, 0.98), deep);
        vec3 deepColor = mix(vec3(0.014, 0.35, 0.75), vec3(0.008, 0.24, 0.84), deep);
        color = mix(shallowColor, deepColor, smoothstep(0.06, 0.82, uv.y));
        color = mix(color, scene, 0.18 * bell(depth, 4.0, 5.0));
        float sheen = 0.52 * (1.0 - smoothstep(0.02, 0.63, uv.y + 0.32 * uv.x));
        float orb = 1.0 - smoothstep(0.0, 100.0, uRect.z / uScale);
        rimGain -= 0.32 * orb;
        color = mix(color, vec3(0.66, 0.89, 0.98), sheen);
        color = mix(color, vec3(0.01, 0.79, 0.93), bottom * 0.38 * bell(depth, 2.7, 3.2));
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
        rimGain = 0.70;
    }

    // The narrow air-facing highlight and return highlight follow the surface normal separately.
    float rimWidth = mix(0.58, 1.1, broadRim);
    float outerRim = bell(depth, 0.56, rimWidth);
    float innerDepth = 2.85 + 0.98 * broadRim;
    float frameDepth = 0.0;
    if (uStyle == FROST) {
        innerDepth = 5.55;
        frameDepth = 0.79;
    } else if (uStyle == FEED) {
        frameDepth = 0.25;
    } else if (uStyle == SIDE) {
        innerDepth = 9.45;
        frameDepth = 0.86;
    }
    float innerRim = bell(depth, innerDepth, mix(0.56, 1.04, broadRim));
    float glassFrame = frameDepth * (1.0 - smoothstep(innerDepth - 1.3, innerDepth + 1.4, depth));
    color = mix(color, mix(scene, vec3(0.47, 0.74, 0.94), 0.74), glassFrame);
    float edgeDark = (0.24 * bell(depth, 1.53, 0.53)
        + 0.09 * bell(depth, 4.25, 1.01)) * (1.0 - 0.52 * frosted);
    vec3 edgeColor = mix(vec3(0.08, 0.35, 0.56), vec3(0.27, 0.54, 0.62), bottom);
    color = mix(color, edgeColor, edgeDark);

    float direction = 0.42 + 0.25 * top + 0.20 * bottom + 0.20 * left + 0.09 * right;
    if (uStyle == PILL) {
        float topLight = 0.34 * bell(uv.x, 0.16, 0.31)
            + 0.14 * bell(uv.x, 0.97, 0.042) - 0.23 * bell(uv.x, 0.92, 0.057)
            - 0.25 * bell(uv.x, 0.69, 0.20);
        float bottomLight = 0.085 + 0.22 * bell(uv.x, 0.67, 0.21) - 0.15 * bell(uv.x, 0.22, 0.28);
        direction += top * topLight + bottom * bottomLight;
    }
    direction = mix(direction, 0.79 + 0.12 * top, frosted);
    float bevelGlow = (0.15 * top + 0.17 * bottom + 0.16 * left + 0.22 * right)
        * bell(depth, 3.6 + 0.80 * broadRim, 4.6 + 1.45 * broadRim);
    float firstRim = outerRim * direction * rimGain * (1.0 - 0.22 * saturated);
    float secondRim = innerRim * (0.16 + 0.24 * top + 0.09 * bottom
        + 0.19 * abs(normal.x) + 0.21 * broadRim + 0.24 * frameDepth) * rimGain;
    color = mix(color, ice, clamp(bevelGlow * rimGain + secondRim, 0.0, 0.86));
    color = mix(color, vec3(0.96, 0.99, 1.0), clamp(firstRim, 0.0, 0.99));

    // Thin translucent materials still have reflective edges.
    float alpha = coverage * mix(opacity, 1.0, clamp(outerRim + innerRim * 0.36, 0.0, 1.0) * rimGain);
    outColor = vec4(clamp(color, 0.0, 1.0) * alpha, alpha);
}
`;

const styleIds = new Map([
    ['pill', 0], ['clear', 1], ['frost', 2], ['feed', 3], ['side', 4], ['cyan', 5],
    ['pale', 6], ['blue', 7], ['deep-blue', 8], ['powder', 9], ['thumb', 10], ['audience', 11],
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
