(() => {
  // Material ID, then bevel width, maximum displacement, and diffusion in CSS pixels.
  const materials = {
    shell:   [0, 15, 18, 2.7],
    nav:     [1, 14, 21, 2.4],
    pill:    [2, 9.5, 15, 0],
    clear:   [3, 5.5, 8, 1],
    compose: [4, 8, 12, 13],
    feed:    [5, 9, 13, 9],
    sidebar: [6, 10, 14, 9.5],
    card:    [7, 8, 12, 5],
    green:   [8, 12, 16, 10.5],
    bubble:  [10, 4.5, 7, 0],
    active:  [11, 7.5, 11, 0],
    action:  [12, 8, 12, 0],
    blue:    [13, 5.5, 8, 2],
    profile: [14, 10, 15, 9.5],
  };

  const vertexSource = `
    attribute vec2 a_quad;
    uniform vec2 u_view;
    uniform vec4 u_rect;
    varying vec2 v_local;
    varying vec2 v_position;

    void main() {
      v_local = a_quad;
      v_position = u_rect.xy + a_quad * u_rect.zw;
      vec2 clip = v_position / u_view * 2.0 - 1.0;
      gl_Position = vec4(clip.x, -clip.y, 0.0, 1.0);
    }
  `;

  const fragmentSource = `
    precision highp float;

    uniform sampler2D u_wallpaper;
    uniform vec4 u_cover;
    uniform vec4 u_rect;
    uniform vec4 u_material;
    uniform float u_radius;
    uniform float u_pixel;
    uniform float u_opacity;
    varying vec2 v_local;
    varying vec2 v_position;

    vec3 wallpaper(vec2 position) {
      return texture2D(u_wallpaper, (position - u_cover.xy) / u_cover.zw).rgb;
    }

    vec3 diffuseWallpaper(vec2 position, float radius) {
      if (radius < 0.9) return wallpaper(position);

      vec2 axis = vec2(radius, 0.0);
      vec3 center = wallpaper(position);
      vec3 crossSamples = wallpaper(position + axis) + wallpaper(position - axis) +
        wallpaper(position + axis.yx) + wallpaper(position - axis.yx);
      if (radius < 4.0) return center * 0.44 + crossSamples * 0.14;

      vec2 corner = axis * 0.71;
      return center * 0.28 + crossSamples * 0.12 +
        (wallpaper(position + corner.xx) + wallpaper(position - corner.xx) +
         wallpaper(position + vec2(corner.x, -corner.x)) +
         wallpaper(position - vec2(corner.x, -corner.x))) * 0.06;
    }

    float bell(float value) {
      return exp(-value * value);
    }

    float reflection(vec2 center, vec2 spread) {
      vec2 distance = (v_local - center) / spread;
      return exp(-dot(distance, distance));
    }

    vec3 finishGlass(vec3 color, vec2 normal, float depth, float bevel) {
      float kind = u_material.x;
      float x = v_local.x;
      float y = v_local.y;
      vec3 ice = vec3(0.86, 0.95, 1.0);
      float rim = exp(-depth / max(1.0, bevel * 0.34));
      float illumination = max(0.0, dot(normal, vec2(-0.55, -0.83)));

      if (kind < 0.5) {
        float overhead = exp(-y * 12.0) * (0.035 + 0.82 * bell((x - 0.50) / 0.15));
        float crown = bell((x - 0.51) / 0.145) * exp(-y * 22.0);
        float blueBand = bell((y - 0.073) / 0.036) * bell((x - 0.29) / 0.38);
        float cornerLight = bell((x - 0.997) / 0.022) * exp(-y * 6.0);
        float sides = bell(x / 0.13) + bell((x - 1.0) / 0.13);
        float blueRim = exp(-y * 37.0) * bell((x - 0.26) / 0.30);
        float headerShade = bell((x - 0.85) / 0.15) * bell((y - 0.012) / 0.016);
        float belowSearch = bell((x - 0.68) / 0.097) * bell((y - 0.065) / 0.020);
        color = mix(color, vec3(0.12, 0.67, 0.93), 0.12 * (1.0 - y));
        color = mix(color, vec3(0.32, 0.79, 0.96), blueBand * 0.40);
        color = mix(color, ice, overhead + rim * (0.04 + 0.13 * illumination));
        color = mix(color, vec3(0.97, 0.99, 1.0), crown * 0.49 + cornerLight * 0.37 + sides * 0.05);
        color = mix(color, vec3(0.03, 0.70, 1.0), 0.79 * blueRim);
        color = mix(color, vec3(0.0, 0.29, 0.67), 0.43 * headerShade);
        color = mix(color, vec3(0.25, 0.60, 0.83), 0.13 * belowSearch);
        color += vec3(0.24, 0.12, 0.035) * reflection(vec2(0.36, 0.023), vec2(0.12, 0.023));
        color -= vec3(0.22, 0.13, 0.06) * reflection(vec2(0.585, 0.061), vec2(0.09, 0.024));
        color += vec3(-0.088, -0.036, 0.05) * reflection(vec2(0.73, 0.013), vec2(0.18, 0.006));
      } else if (kind < 1.5) {
        float topLight = bell(y / 0.085) * (0.36 + 0.49 * bell((x - 0.49) / 0.58));
        float interiorShade = bell((y - 0.30) / 0.16) * (1.0 - rim) * 0.43;
        float reflectedEdge = rim * (0.12 + 0.18 * illumination);
        float topGroove = bell((depth - 3.8) / 2.1) * max(0.0, -normal.y);
        float leftEdge = exp(-x * 17.0) * bell((y - 0.43) / 0.54);
        float rightEdge = exp(-(1.0 - x) * 16.0) * bell((y - 0.55) / 0.43);
        float skyBounce = bell((y - 0.48) / 0.092) * (0.64 + 0.36 * x);
        float lowerBounce = bell((y - 0.99) / 0.065) + bell((x - 1.0) / 0.20) * y * y;
        float bevelGlare = bell((x - 0.965) / 0.043) * bell((y - 0.52) / 0.37);
        color = mix(color, vec3(0.0, 0.49, 0.84), interiorShade);
        color = mix(color, vec3(0.73, 0.91, 0.98), (topLight + reflectedEdge) * (1.0 - 0.69 * topGroove));
        color = mix(color, vec3(0.65, 0.93, 1.0), 0.56 * leftEdge + 0.48 * rightEdge + 0.19 * skyBounce);
        color = mix(color, vec3(0.67, 0.91, 0.99), 0.32 * bevelGlare);
        color = mix(color, vec3(0.59, 0.88, 0.87), 0.11 * y * y);
        color = mix(color, vec3(0.59, 0.94, 0.83), 0.19 * lowerBounce);
        // The broad side reflections put cyan light on the glass face as well as the bevel.
        float leftGlow = reflection(vec2(0.00, 0.67), vec2(0.16, 0.32));
        float rightGlow = reflection(vec2(1.00, 0.72), vec2(0.24, 0.31));
        float skyGlare = reflection(vec2(0.46, 0.60), vec2(0.37, 0.105));
        float upperGlare = reflection(vec2(0.06, 0.20), vec2(0.38, 0.10));
        float grassShade = reflection(vec2(0.25, 0.80), vec2(0.37, 0.08));
        color += vec3(0.24, 0.07, 0.0) * leftGlow + vec3(0.23, 0.08, 0.04) * rightGlow;
        color += vec3(0.16, 0.06, 0.0) * skyGlare + vec3(0.15, 0.085, 0.0) * upperGlare;
        color -= vec3(0.053, 0.015, 0.0) + vec3(0.0, 0.014, 0.095) * grassShade;
        color += vec3(-0.06, 0.063, 0.075) * reflection(vec2(0.61, 0.102), vec2(0.53, 0.05));
        color += vec3(0.20, 0.13, 0.18) * reflection(vec2(0.34, 0.985), vec2(0.17, 0.038));
        color -= vec3(0.069, 0.046, 0.025) * reflection(vec2(0.34, 0.037), vec2(0.34, 0.034));
      } else if (kind < 2.5) {
        // Broad reflections wash across the shoulder beneath the CSS rim.
        float left = bell((x + 0.035) / 0.235);
        float right = bell((x - 1.018) / 0.105);
        float upper = exp(-y * 5.7) * (0.14 + 0.28 * left);
        float lower = pow(y, 4.5) * (0.18 + 0.18 * bell((x - 0.73) / 0.32) + 0.18 * right);
        lower += 0.15 * bell((y - 0.915) / 0.068) * bell((x - 0.38) / 0.51) +
          0.075 * bell((y - 0.85) / 0.12) * bell((x - 0.88) / 0.22);
        float shoulders = 0.34 * left * bell((y - 0.17) / 0.53) +
          0.08 * bell((x - 0.19) / 0.27) * bell((y - 0.30) / 0.40) +
          0.36 * right * bell((y - 0.80) / 0.29);
        float upperGlint = 0.32 * bell((x - 0.892) / 0.103) *
          bell((depth - 1.25) / 1.15) * max(-normal.y, 0.0);
        float lowerGlint = 0.18 * bell((x - 0.56) / 0.52) *
          bell((depth - 1.98) / 1.12) * max(normal.y, 0.0);
        float capGlint = bell((x - 0.96) / 0.025) * abs(normal.y) *
          (0.14 * bell((depth - 0.55) / 0.95) + 0.66 * bell((depth - 3.25) / 1.12));
        float capGlow = 0.07 * bell((x - 0.91) / 0.12) * bell((y - 0.05) / 0.22);
        float chroma = max(max(color.r, color.g), color.b) - min(min(color.r, color.g), color.b);
        float sky = smoothstep(0.1, 0.48, chroma);
        float blueSky = sky * bell((x - 0.39) / 0.49);
        float blueShade = sky * 0.19 * bell((x - 0.76) / 0.25) * bell((y - 0.54) / 0.48);
        float blueBevel = bell((x - 0.35) / 0.36) * bell((depth - 2.3) / 1.25) * max(-normal.y, 0.0);
        float blueBounce = bell((x - 0.09) / 0.24) * bell((y - 0.72) / 0.31);
        float warmCap = bell((x - 0.97) / 0.14) * bell((y - 0.50) / 0.44);
        color = mix(color, vec3(0.02, 0.56, 0.94), 0.065 + 0.19 * blueSky);
        color = mix(color, vec3(0.01, 0.25, 0.57), blueShade);
        color = mix(color, vec3(0.71, 0.88, 1.0), upper + shoulders + capGlow);
        color = mix(color, vec3(0.64, 0.86, 0.94), lower);
        color = mix(color, vec3(0.04, 0.53, 0.92), 0.47 * blueBevel * sky);
        color = mix(color, vec3(0.18, 0.64, 0.90), 0.20 * blueBounce * sky);
        color = mix(color, vec3(0.37, 0.66, 0.91), 0.20 * warmCap * sky);
        color = mix(color, ice, upperGlint + lowerGlint + capGlint + rim * (0.035 + 0.07 * illumination * left));
        color += vec3(-0.004, 0.007, 0.019) * sky;
        color += vec3(0.063, 0.023, 0.020) * reflection(vec2(0.015, 0.70), vec2(0.063, 0.29)) * sky;
      } else if (kind < 3.5) {
        float light = 0.23 + 0.10 * (1.0 - y) + rim * 0.17;
        color = mix(color, vec3(0.72, 0.86, 0.97), light);
      } else if (kind < 4.5) {
        float light = 0.93 + 0.04 * (1.0 - y) + rim * 0.02;
        color = mix(color, vec3(0.94, 0.965, 0.995), light);
        color = mix(color, vec3(1.0, 0.99, 1.0), 0.44 * bell((x - 0.06) / 0.29));
        color = mix(color, vec3(0.75, 0.86, 0.96), 0.39 * bell((x - 1.07) / 0.15) * y);
        color += vec3(0.10, 0.061, 0.015) * reflection(vec2(0.76, 0.0), vec2(0.17, 0.37));
        color -= vec3(0.056, 0.022, 0.004) * reflection(vec2(0.85, 0.81), vec2(0.25, 0.34));
      } else if (kind < 5.5) {
        float sideLight = 0.08 * bell((x - 0.14) / 0.49);
        float groundGlare = 0.17 * smoothstep(0.65, 0.87, y) * (1.0 - 0.91 * smoothstep(0.86, 1.0, y));
        float haze = 0.88 - y * 0.28 + sideLight + groundGlare + rim * 0.02;
        haze *= 1.0 - 0.68 * bell(depth / 2.7) * max(0.0, normal.y);
        vec3 mist = mix(vec3(0.96, 0.975, 0.995), vec3(0.81, 0.93, 0.96), y * y);
        color = mix(color, mist, haze);
        float grassHaze = bell((y - 0.83) / 0.09);
        float reflectedSky = bell((y - 0.20) / 0.20) * bell((x - 0.86) / 0.17);
        float leftSheen = bell(x / 0.12) * bell((y - 0.35) / 0.34);
        color = mix(color, vec3(0.75, 0.91, 0.96), 0.40 * grassHaze);
        color = mix(color, vec3(0.64, 0.84, 0.96), 0.40 * reflectedSky);
        color = mix(color, vec3(0.96, 0.97, 0.99), 0.65 * leftSheen);
        float leftLight = reflection(vec2(0.0, 0.30), vec2(0.15, 0.43));
        float rightLight = reflection(vec2(1.0, 0.40), vec2(0.15, 0.31));
        float grassGlow = reflection(vec2(0.46, 0.80), vec2(0.37, 0.10));
        float shadedCorners = (bell(x / 0.21) + bell((1.0 - x) / 0.19)) * bell((1.0 - y) / 0.10);
        color += vec3(0.105, 0.008, -0.01) * leftLight + vec3(0.067, 0.025, 0.006) * rightLight;
        color += vec3(0.061, 0.018, 0.002) * grassGlow;
        color -= vec3(0.063, 0.029, 0.095) * shadedCorners + vec3(0.0, 0.007, 0.005);
        color -= vec3(0.011, 0.006, 0.022) * bell((y - 0.87) / 0.067);
        color += vec3(0.016, 0.010, 0.040) * reflection(vec2(0.60, 0.93), vec2(0.27, 0.045));
        color += vec3(0.0, 0.004, 0.027) * bell((y - 0.79) / 0.078);
      } else if (kind < 6.5) {
        float sideLight = 0.11 * bell((x - 0.13) / 0.44);
        float groundGlare = 0.08 * smoothstep(0.70, 1.0, y);
        float haze = 0.77 - 0.12 * y + sideLight + groundGlare + rim * 0.04;
        float clearBevel = 1.0 - smoothstep(1.0, 8.0, depth);
        haze *= 1.0 - clearBevel * (0.55 * max(normal.y, 0.0) + 0.33 * abs(normal.x));
        haze *= 1.0 - 0.64 * (1.0 - smoothstep(6.5, 9.0, depth)) * max(-normal.y, 0.0);
        vec3 mist = mix(vec3(0.87, 0.94, 0.99), vec3(0.83, 0.95, 0.97), y);
        color = mix(color, mist, haze);
        float blueReflection = bell((x - 0.60) / 0.39) * bell((y - 0.33) / 0.12);
        float edgeSheen = bell(x / 0.16) * bell((y - 0.55) / 0.41) +
          bell((x - 1.0) / 0.14) * bell((y - 0.58) / 0.32);
        color = mix(color, vec3(0.59, 0.80, 0.94), 0.42 * blueReflection);
        color = mix(color, vec3(0.93, 0.96, 0.98), 0.48 * edgeSheen);
        color = mix(color, vec3(0.60, 0.79, 0.69), 0.24 * smoothstep(0.87, 1.0, y));
        float capShade = reflection(vec2(0.67, 0.09), vec2(0.33, 0.26));
        float bottomLight = reflection(vec2(0.0, 0.88), vec2(0.18, 0.29));
        color += vec3(0.019, 0.005, 0.007) + vec3(0.050, 0.021, 0.015) * bottomLight;
        color -= vec3(0.080, 0.040, 0.020) * capShade;
      } else if (kind < 7.5) {
        float sheen = 0.49 + 0.20 * (1.0 - y) + rim * 0.14;
        color = mix(color, vec3(0.68, 0.89, 0.98), sheen);
        color = mix(color, ice, 0.17 * bell((x - 0.04) / 0.68) * (1.0 - y));
        color = mix(color, vec3(0.78, 0.94, 0.98), 0.48 * bell((y - 0.30) / 0.57));
      } else if (kind < 8.5) {
        float topLight = 0.22 * bell(y / 0.44);
        color = mix(color, vec3(0.43, 0.73, 0.45), 0.21 + topLight);
        color = mix(color, ice, rim * (0.10 + 0.19 * illumination));
        float darkReflection = bell((x - 0.63) / 0.43) * bell((y - 0.37) / 0.45);
        float baseLight = bell((y - 0.98) / 0.20);
        color = mix(color, vec3(0.28, 0.49, 0.21), 0.37 * darkReflection);
        color = mix(color, vec3(0.71, 0.88, 0.65), 0.28 * baseLight);
        float endLight = (bell(x / 0.15) + bell((1.0 - x) / 0.15)) * bell(y / 0.36);
        float leftBase = reflection(vec2(0.0, 1.0), vec2(0.25, 0.30));
        color += vec3(0.16, 0.060, 0.21) * endLight + vec3(0.16, 0.10, 0.13) * leftBase;
        color -= vec3(0.024, 0.015, 0.014);
      } else if (kind < 10.5) {
        float shine = bell((x - 0.31) / 0.23) * bell((y - 0.24) / 0.17);
        color = mix(color, vec3(0.27, 0.79, 0.94), 0.11 + 0.13 * rim);
        color = mix(color, ice, 0.29 * shine + rim * (0.10 + 0.21 * illumination));
      } else if (kind < 11.5) {
        float bright = exp(-y * 3.7) * (0.45 + 0.30 * bell((x - 0.28) / 0.55));
        vec3 cobalt = mix(vec3(0.012, 0.31, 0.88), vec3(0.13, 0.75, 1.0), bright);
        cobalt = mix(cobalt, vec3(0.01, 0.68, 0.97), 0.25 * smoothstep(0.70, 0.99, y));
        color = mix(color, cobalt, 0.88);
        color = mix(color, vec3(0.63, 0.83, 1.0), rim * (0.11 + 0.18 * illumination));
      } else if (kind < 12.5) {
        float bright = exp(-y * 4.3) * (0.56 + 0.25 * bell((x - 0.24) / 0.64));
        vec3 cyan = mix(vec3(0.0, 0.50, 0.91), vec3(0.0, 0.85, 1.0), bright);
        cyan = mix(cyan, vec3(0.0, 0.61, 0.92), 0.33 * smoothstep(0.73, 0.99, y));
        color = mix(color, cyan, 0.91);
        color = mix(color, vec3(0.63, 0.91, 1.0), rim * (0.13 + 0.19 * illumination));
      } else if (kind < 13.5) {
        vec3 blue = mix(vec3(0.70, 0.86, 1.0), vec3(0.43, 0.68, 0.95), sqrt(y));
        color = mix(color, blue, 0.88);
        color = mix(color, ice, rim * (0.07 + 0.16 * illumination));
      } else {
        float shadedCenter = bell((x - 0.63) / 0.52) * bell((y - 0.45) / 0.66);
        float frost = 0.20 + 0.19 * bell((x - 0.91) / 0.26) * (1.0 - y);
        color = mix(color, vec3(0.23, 0.51, 0.29), 0.24 * shadedCenter);
        color = mix(color, vec3(0.46, 0.72, 0.48), frost);
        color = mix(color, vec3(0.90, 0.97, 0.88), rim * (0.13 + 0.18 * illumination));
        float shoulderLight = reflection(vec2(0.19, 0.09), vec2(0.14, 0.27)) +
          reflection(vec2(0.97, 0.0), vec2(0.13, 0.35));
        color += vec3(0.20, 0.074, 0.27) * shoulderLight;
        color += vec3(0.015, 0.048, 0.014) * reflection(vec2(0.43, 0.77), vec2(0.29, 0.28));
        color -= vec3(0.085, 0.042, 0.026) * reflection(vec2(0.68, 0.69), vec2(0.13, 0.20));
      }

      return color;
    }

    void main() {
      // The rounded rectangle's signed distance supplies both the outline and
      // the surface normal of the bevel. The flat face has essentially no tilt.
      vec2 centered = (v_local - 0.5) * u_rect.zw;
      vec2 q = abs(centered) - u_rect.zw * 0.5 + u_radius;
      vec2 corner = max(q, 0.0);
      float cornerLength = length(corner);
      float distanceToEdge = cornerLength + min(max(q.x, q.y), 0.0) - u_radius;
      float antialias = u_pixel * 0.6;
      if (distanceToEdge > antialias) discard;

      vec2 side = q.x > q.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
      vec2 normal = cornerLength > 0.0 ? corner / cornerLength : side;
      normal *= step(0.0, centered) * 2.0 - 1.0;

      float depth = max(-distanceToEdge, 0.0);
      float bevel = u_material.y;
      float shoulder = 1.0 - clamp(depth / bevel, 0.0, 1.0);
      float bend = u_material.z * shoulder * shoulder * (1.0 + 0.20 * normal.x);
      vec2 refraction = normal * bend;

      if (abs(u_material.x - 1.0) < 0.5) {
        // The tall pane bends the diagonal sky streak more than the broad clouds below it.
        float streak = bell((v_local.x - 0.75) / 0.26) * bell((v_local.y - 0.47) / 0.095);
        float shear = bell((v_local.x - 0.42) / 0.24) * bell((v_local.y - 0.44) / 0.095);
        float cloud = reflection(vec2(0.64, 0.59), vec2(0.21, 0.083));
        refraction += vec2(0.012, -0.025) * u_rect.zw * streak;
        refraction.x += 0.029 * u_rect.z * shear;
        refraction -= vec2(0.010, 0.004) * u_rect.zw * cloud;
      }

      if (abs(u_material.x - 2.0) < 0.5) {
        // Curve the long shoulders toward each cap and ease into its radial bend.
        float span = (v_local.x - 0.5) * 2.0;
        refraction.x += bend * 0.58 * span * (0.73 + 0.27 * abs(span)) *
          (1.0 - 0.60 * abs(normal.x));
        refraction.y *= mix(0.80, 1.08, span * span);
      }

      float diffusion = u_material.w * mix(0.28, 1.0, smoothstep(0.0, bevel, depth));
      if (abs(u_material.x - 5.0) < 0.5) {
        diffusion *= mix(1.0, 0.33, smoothstep(0.73, 0.93, v_local.y));
        refraction.y += u_rect.w * 0.035 * smoothstep(0.67, 0.88, v_local.y) * (1.0 - v_local.y * 0.56);
      } else if (abs(u_material.x - 8.0) < 0.5) {
        // The low pane gently magnifies the nearer blades inside its bevel.
        refraction += (vec2(0.17, 0.99) - v_local) * u_rect.zw * 0.24 * smoothstep(0.0, 18.0, depth);
      }
      vec3 color = diffuseWallpaper(v_position + refraction, diffusion);
      float coverage = u_opacity * (1.0 - smoothstep(-antialias, antialias, distanceToEdge));
      gl_FragColor = vec4(finishGlass(color, normal, depth, bevel), coverage);
    }
  `;

  function compile(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (gl.getShaderParameter(shader, gl.COMPILE_STATUS)) return shader;

    const error = gl.getShaderInfoLog(shader);
    gl.deleteShader(shader);
    throw new Error(error || "Couldn't compile the glass shader.");
  }

  function createProgram(gl) {
    const vertex = compile(gl, gl.VERTEX_SHADER, vertexSource);
    const program = gl.createProgram();
    let fragment;
    try {
      fragment = compile(gl, gl.FRAGMENT_SHADER, fragmentSource);
      gl.attachShader(program, vertex);
      gl.attachShader(program, fragment);
      gl.linkProgram(program);
      if (gl.getProgramParameter(program, gl.LINK_STATUS)) return program;
      throw new Error(gl.getProgramInfoLog(program) || "Couldn't link the glass shader.");
    } catch (error) {
      gl.deleteProgram(program);
      throw error;
    } finally {
      gl.deleteShader(vertex);
      if (fragment) gl.deleteShader(fragment);
    }
  }

  function roundedRadius(style, width, height) {
    const [x, y = x] = style.borderTopLeftRadius.split(" ");
    const toPixels = (value, size) => (
      (Number.parseFloat(value) || 0) * (value.endsWith("%") ? size / 100 : 1)
    );
    return Math.min(toPixels(x, width), toPixels(y, height), width / 2, height / 2);
  }

  window.createGlassRenderer = async function createGlassRenderer(canvas, backgroundUrl) {
    const gl = canvas.getContext("webgl", {
      alpha: true,
      antialias: false,
      depth: false,
      stencil: false,
      premultipliedAlpha: true,
    });
    if (!gl) throw new Error("WebGL is unavailable.");

    const program = createProgram(gl);
    const quad = gl.createBuffer();
    const wallpaper = gl.createTexture();
    const names = ["view", "rect", "wallpaper", "cover", "material", "radius", "pixel", "opacity"];
    const uniforms = Object.fromEntries(names.map((name) => (
      [name, gl.getUniformLocation(program, `u_${name}`)]
    )));
    const position = gl.getAttribLocation(program, "a_quad");
    const maxSize = gl.getParameter(gl.MAX_RENDERBUFFER_SIZE);

    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    gl.bindTexture(gl.TEXTURE_2D, wallpaper);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);

    let imageWidth = 0;
    let imageHeight = 0;
    let textureRequest = 0;
    let disposed = false;

    async function setBackground(url) {
      const request = ++textureRequest;
      const image = new Image();
      image.src = url;
      await image.decode();
      if (disposed || request !== textureRequest) return;

      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, wallpaper);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
      if (gl.getError() !== gl.NO_ERROR) throw new Error("Couldn't load the wallpaper texture.");
      imageWidth = image.naturalWidth;
      imageHeight = image.naturalHeight;
    }

    function render(surfaces) {
      if (disposed || gl.isContextLost()) return;

      const view = canvas.getBoundingClientRect();
      const { width, height } = view;
      if (!width || !height) return;

      const ratio = Math.min(window.devicePixelRatio || 1, 2, maxSize / width, maxSize / height);
      const pixelWidth = Math.max(1, Math.round(width * ratio));
      const pixelHeight = Math.max(1, Math.round(height * ratio));
      if (canvas.width !== pixelWidth) canvas.width = pixelWidth;
      if (canvas.height !== pixelHeight) canvas.height = pixelHeight;

      gl.viewport(0, 0, pixelWidth, pixelHeight);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.useProgram(program);
      gl.bindBuffer(gl.ARRAY_BUFFER, quad);
      gl.enableVertexAttribArray(position);
      gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, wallpaper);
      gl.uniform1i(uniforms.wallpaper, 0);
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

      const cover = Math.max(width / imageWidth, height / imageHeight);
      const coverWidth = imageWidth * cover;
      const coverHeight = imageHeight * cover;
      gl.uniform2f(uniforms.view, width, height);
      gl.uniform4f(uniforms.cover, (width - coverWidth) / 2, (height - coverHeight) / 2, coverWidth, coverHeight);
      gl.uniform1f(uniforms.pixel, 1 / ratio);

      const layoutScale = Math.max(0.72, Math.min(1.2, width / 1535));
      for (const surface of surfaces) {
        const rect = surface.getBoundingClientRect();
        if (!rect.width || !rect.height) continue;
        if (rect.right <= view.left || rect.left >= view.right ||
            rect.bottom <= view.top || rect.top >= view.bottom) continue;

        const style = getComputedStyle(surface);
        if (style.visibility !== "visible") continue;

        const material = materials[surface.dataset.glass] || materials.clear;
        const [kind, bevel, bend, diffusion] = material;
        const scale = kind === 2 ? Math.min(1.25, rect.height / 42) : layoutScale;
        const adjustedBevel = Math.min(bevel * scale, Math.min(rect.width, rect.height) * 0.40);
        gl.uniform4f(uniforms.rect, rect.left - view.left, rect.top - view.top, rect.width, rect.height);
        gl.uniform4f(uniforms.material, kind, adjustedBevel, bend * scale, diffusion * scale);
        gl.uniform1f(uniforms.radius, roundedRadius(style, rect.width, rect.height));
        gl.uniform1f(uniforms.opacity, Number(style.opacity));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
    }

    render.setBackground = setBackground;
    render.dispose = () => {
      disposed = true;
      gl.deleteTexture(wallpaper);
      gl.deleteBuffer(quad);
      gl.deleteProgram(program);
    };

    try {
      await setBackground(backgroundUrl);
      return render;
    } catch (error) {
      render.dispose();
      throw error;
    }
  };
})();
