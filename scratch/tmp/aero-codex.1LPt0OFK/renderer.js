(() => {
  const vertexSource = `
    attribute vec2 aCorner;
    uniform vec2 uViewport;
    uniform vec4 uDrawRect;
    varying vec2 vScreen;

    void main() {
      vScreen = uDrawRect.xy + aCorner * uDrawRect.zw;
      vec2 clip = vScreen / uViewport * 2.0 - 1.0;
      gl_Position = vec4(clip.x, -clip.y, 0.0, 1.0);
    }
  `;

  const fragmentSource = `
    precision highp float;

    uniform sampler2D uWallpaper;
    uniform vec2 uWallpaperScale;
    uniform vec2 uViewport;
    uniform vec4 uGlassRect;
    uniform vec4 uOptics;
    uniform float uRadius;
    uniform bool uIsGlass;
    varying vec2 vScreen;

    vec3 wallpaper(vec2 screen) {
      vec2 uv = (screen - uViewport * 0.5) * uWallpaperScale + 0.5;
      return texture2D(uWallpaper, uv).rgb;
    }

    vec3 frostedWallpaper(vec2 screen, float spread) {
      vec2 x = vec2(spread, 0.0);
      vec2 y = vec2(0.0, spread);
      return wallpaper(screen) * 0.20
        + (wallpaper(screen + x) + wallpaper(screen - x)
          + wallpaper(screen + y) + wallpaper(screen - y)) * 0.112
        + (wallpaper(screen + x + y) + wallpaper(screen + x - y)
          + wallpaper(screen - x + y) + wallpaper(screen - x - y)) * 0.088;
    }

    void main() {
      if (!uIsGlass) {
        gl_FragColor = vec4(wallpaper(vScreen), 1.0);
        return;
      }

      vec2 halfSize = uGlassRect.zw * 0.5;
      vec2 local = vScreen - uGlassRect.xy - halfSize;
      vec2 corner = abs(local) - (halfSize - uRadius);
      vec2 rounded = max(corner, 0.0);
      float curvedDistance = length(rounded);
      float depth = uRadius - curvedDistance - min(max(corner.x, corner.y), 0.0);
      float coverage = smoothstep(-0.6, 0.6, depth);
      if (coverage <= 0.0) discard;

      vec2 normal = vec2(0.0);
      if (curvedDistance > 0.0001) {
        normal = rounded / curvedDistance * sign(local);
      } else {
        normal = corner.x > corner.y ? vec2(sign(local.x), 0.0) : vec2(0.0, sign(local.y));
      }

      // Refraction peaks in the bevel and tapers to a nearly flat central face.
      float bevelWidth = min(uOptics.x, min(halfSize.x, halfSize.y));
      float bevel = smoothstep(-0.2, bevelWidth * 0.26, depth)
        * (1.0 - smoothstep(bevelWidth * 0.22, bevelWidth, depth));
      float curve = 0.86 + abs(normal.x) * 0.23;
      vec2 refracted = vScreen + normal * (uOptics.y * bevel * curve);
      vec3 color = uOptics.z > 0.0
        ? frostedWallpaper(refracted, uOptics.z + 0.6 * bevel)
        : wallpaper(refracted);

      if (uOptics.w * bevel > 0.03) {
        vec2 dispersion = normal * (uOptics.w * bevel);
        float red = wallpaper(refracted + dispersion).r;
        float blue = wallpaper(refracted - dispersion).b;
        color.rb = mix(color.rb, vec2(red, blue), 0.72);
      }

      gl_FragColor = vec4(color, coverage);
    }
  `;

  // Bevel width, refraction travel, frost spread and chromatic dispersion, in CSS pixels.
  const optics = {
    shell: [15, 16, 2.4, 0.25],
    nav: [16, 21, 2.8, 0.36],
    clear: [15, 17, 3.4, 0.31],
    milk: [12, 13, 6.5, 0],
    feature: [12, 17, 4, 0.25],
    pill: [11, 14, 0, 0.36],
    round: [8, 11, 1, 0.23],
    selected: [9, 10, 2, 0.17],
    primary: [10, 12, 1.8, 0.18],
    control: [6, 8, 2.8, 0],
    avatar: [6, 7, 2.7, 0],
  };

  function compileShader(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      const message = gl.getShaderInfoLog(shader);
      gl.deleteShader(shader);
      throw new Error(message || "Unable to compile the glass shader.");
    }
    return shader;
  }

  window.createGlassRenderer = function createGlassRenderer(canvas, image) {
    const gl = canvas.getContext("webgl", {
      alpha: false,
      antialias: false,
      depth: false,
      powerPreference: "low-power",
    });
    if (!gl || gl.isContextLost()) throw new Error("WebGL is unavailable.");

    const program = gl.createProgram();
    const corners = gl.createBuffer();
    const texture = gl.createTexture();
    const dispose = () => {
      gl.deleteProgram(program);
      gl.deleteBuffer(corners);
      gl.deleteTexture(texture);
    };

    let vertex;
    let fragment;
    try {
      vertex = compileShader(gl, gl.VERTEX_SHADER, vertexSource);
      fragment = compileShader(gl, gl.FRAGMENT_SHADER, fragmentSource);
      gl.attachShader(program, vertex);
      gl.attachShader(program, fragment);
      gl.linkProgram(program);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        throw new Error(gl.getProgramInfoLog(program) || "Unable to link the glass shader.");
      }

      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
      if (gl.getError() !== gl.NO_ERROR) throw new Error("Unable to upload the wallpaper texture.");
    } catch (error) {
      dispose();
      throw error;
    } finally {
      if (vertex) gl.deleteShader(vertex);
      if (fragment) gl.deleteShader(fragment);
    }

    gl.useProgram(program);
    const cornerAttribute = gl.getAttribLocation(program, "aCorner");
    const uniforms = {};
    for (const name of ["Viewport", "DrawRect", "GlassRect", "Radius", "Optics", "IsGlass", "Wallpaper", "WallpaperScale"]) {
      uniforms[name] = gl.getUniformLocation(program, `u${name}`);
    }

    gl.bindBuffer(gl.ARRAY_BUFFER, corners);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(cornerAttribute);
    gl.vertexAttribPointer(cornerAttribute, 2, gl.FLOAT, false, 0, 0);
    gl.uniform1i(uniforms.Wallpaper, 0);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    const [maxWidth, maxHeight] = gl.getParameter(gl.MAX_VIEWPORT_DIMS);

    function render(rects) {
      if (gl.isContextLost()) throw new Error("The WebGL context was lost.");
      const width = canvas.clientWidth;
      const height = canvas.clientHeight;
      if (!width || !height) return;

      const pixelRatio = Math.min(window.devicePixelRatio || 1, 2, maxWidth / width, maxHeight / height);
      const bufferWidth = Math.round(width * pixelRatio);
      const bufferHeight = Math.round(height * pixelRatio);
      if (canvas.width !== bufferWidth) canvas.width = bufferWidth;
      if (canvas.height !== bufferHeight) canvas.height = bufferHeight;

      gl.viewport(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight);
      gl.useProgram(program);
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.bindBuffer(gl.ARRAY_BUFFER, corners);
      gl.vertexAttribPointer(cornerAttribute, 2, gl.FLOAT, false, 0, 0);

      const scale = Math.max(width / image.naturalWidth, height / image.naturalHeight);
      gl.uniform2f(uniforms.Viewport, width, height);
      gl.uniform2f(uniforms.WallpaperScale, 1 / (image.naturalWidth * scale), 1 / (image.naturalHeight * scale));
      gl.uniform1i(uniforms.IsGlass, 0);
      gl.uniform4f(uniforms.DrawRect, 0, 0, width, height);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);

      gl.uniform1i(uniforms.IsGlass, 1);
      for (const rect of rects) {
        if (rect.width <= 0 || rect.height <= 0 || rect.x >= width || rect.y >= height
          || rect.x + rect.width <= 0 || rect.y + rect.height <= 0) continue;

        const radius = Math.min(rect.radius, rect.width / 2, rect.height / 2);
        gl.uniform4f(uniforms.DrawRect, rect.x - 1, rect.y - 1, rect.width + 2, rect.height + 2);
        gl.uniform4f(uniforms.GlassRect, rect.x, rect.y, rect.width, rect.height);
        gl.uniform1f(uniforms.Radius, radius);
        gl.uniform4fv(uniforms.Optics, optics[rect.type] || optics.clear);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
    }

    return { render, dispose };
  };
})();
