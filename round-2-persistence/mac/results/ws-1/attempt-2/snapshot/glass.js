import {
  Camera, GLSL3, Mesh, NoColorSpace, PlaneGeometry, RawShaderMaterial, Scene,
  Texture, LinearFilter, LinearMipmapLinearFilter, Vector4, WebGLRenderer
} from "./vendor/three-0.180.0/build/three.module.js";

const width = 1535;
const height = 1024;
const materials = {
  frame: 1,
  rail: 2,
  profile: 3,
  rightBottom: 4,
  search: 5,
  settings: 6,
  composer: 7,
  feed: 8,
  right: 9,
  feature: 10,
  featureImage: 11,
  selection: 12,
  composeButton: 13,
  navBadge: 14,
  audience: 15,
  publish: 16,
  postAvatar: 17,
  profileAvatar: 18,
  rightNext: 19
};

const vertexShader = /* glsl */`
  precision highp float;
  in vec3 position;
  uniform vec4 rect;
  uniform float padding;
  out vec2 point;
  void main() {
    point = rect.xy + rect.zw * .5 + position.xy * vec2(1.0, -1.0) * (rect.zw + 2.0 * padding);
    gl_Position = vec4(point.x / 1535.0 * 2.0 - 1.0, 1.0 - point.y / 512.0, 0.0, 1.0);
  }
`;

const fragmentShader = /* glsl */`
  precision highp float;
  uniform sampler2D wallpaper;
  uniform vec4 rect;
  uniform float radius;
  uniform int finish;
  uniform bool checker;
  in vec2 point;
  out vec4 fragColor;

  const int glassBackdrop = 0;
  ${Object.entries(materials).map(([name, index]) => {
    const label = name[0].toUpperCase() + name.slice(1);
    return `const int glass${label} = ${index};`;
  }).join("\n  ")}

  const vec2 fieldSize = vec2(1535.0, 1024.0);
  const vec3 ice = vec3(.89, .964, 1.0);
  const vec3 white = vec3(.985, .996, 1.0);

  float gaussian(float x) { return exp(-x*x); }
  float band(float x, float center, float spread) {
    return gaussian((x - center) / spread);
  }
  float lobe(vec2 p, vec2 center, vec2 spread) {
    vec2 g = (p - center) / spread;
    return exp(-dot(g, g));
  }
  float distanceToRim(vec2 p, vec2 halfSize, float r) {
    vec2 q = abs(p) - halfSize + r;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
  }

  vec3 landscape(vec2 p, float blur) {
    vec2 uv = clamp(p / fieldSize, vec2(0.0004), vec2(0.9996));
    vec3 rgb = textureLod(wallpaper, vec2(uv.x, 1.0 - uv.y), blur).rgb;
    if (checker) return rgb;

    float deepSky = 1.0 - smoothstep(0.0, 390.0, p.y);
    float horizon = band(p.y, 718.0, 126.0);
    float margins = .5 + .5 * pow(abs(uv.x - .5) * 2.0, 1.2);
    rgb *= vec3(1.0, 1.0 - .115 * deepSky * margins, 1.0 - .15 * deepSky * margins);
    rgb = mix(rgb, rgb * vec3(1.0, 1.035, .982), horizon);
    return rgb;
  }

  vec3 shell(vec3 rgb, vec2 p) {
    float leftEdge = band(p.x, 397.0, 44.0);
    float rightEdge = band(p.x, 1480.0, 25.0);
    float topEdge = band(p.y, 101.0, 14.0);
    if (!checker) {
      float sky = 1.0 - smoothstep(110.0, 545.0, p.y);
      rgb = mix(rgb, vec3(.011, .445, .858), .45 * sky);
    }
    float leftReturn = .20 + .22 * band(p.y, 418.0, 170.0);
    float rightReturn = .19 - .12 * band(p.y, 245.0, 109.0);
    rgb = mix(rgb, vec3(.69, .88, .99), leftReturn * leftEdge + rightReturn * rightEdge);
    rgb = mix(rgb, vec3(.42, .70, .88), .29 * topEdge);
    rgb = mix(rgb, vec3(.03, .74, 1.0), .36 * lobe(p, vec2(617.0, 38.0), vec2(239.0, 55.0)));
    rgb = mix(rgb, vec3(.37, .77, .94), .40 * lobe(p, vec2(554.0, 100.0), vec2(191.0, 24.0)));

    float broadWidth = p.x < 926.0 ? 191.0 : 131.0;
    float broadLight = lobe(p, vec2(926.0, 36.0), vec2(broadWidth, 49.0));
    rgb = mix(rgb, white, .94 * broadLight);
    rgb = mix(rgb, vec3(.38, .73, .96), .38 * lobe(p, vec2(951.0, 75.0), vec2(112.0, 37.0)));
    rgb = mix(rgb, vec3(.67, .82, .96), .24 * lobe(p, vec2(1053.0, 39.0), vec2(110.0, 15.0)));
    if (!checker) {
      // The upper reflection sweeps left from its sharp center as it spreads down the glass.
      float sweep = band(p.x + .66 * (p.y - 64.0), 902.0, 110.0) * band(p.y, 72.0, 30.0);
      rgb += vec3(.127, .072, .018) * sweep;
      rgb += vec3(.100, .066, .026) * lobe(p, vec2(448.0, 32.0), vec2(83.0, 14.0));
      rgb += vec3(-.054, .028, .053) * lobe(p, vec2(631.0, 37.0), vec2(124.0, 16.0));
      rgb -= vec3(.049, .018, .019) * lobe(p, vec2(658.0, 60.0), vec2(109.0, 20.0));
      rgb += vec3(.109, .044, .020) * lobe(p, vec2(1035.0, 31.0), vec2(49.0, 17.0));
      rgb += vec3(-.042, -.022, .014) * lobe(p, vec2(1121.0, 38.0), vec2(54.0, 9.0));
      rgb -= vec3(.008, .044, .024) * lobe(p, vec2(1304.0, 39.0), vec2(151.0, 13.0));

      // Reflected light from the header is interrupted by the separation between the pill and the panes.
      rgb -= vec3(.098, .041, .024) * lobe(p, vec2(1080.0, 89.0), vec2(42.0, 19.0));
      rgb += vec3(.048, .051, .018) * lobe(p, vec2(1182.0, 92.0), vec2(70.0, 18.0));
      rgb += vec3(.064, .018, .000) * lobe(p, vec2(1395.0, 86.0), vec2(31.0, 18.0));
      rgb += vec3(-.152, -.046, .062) * lobe(p, vec2(1478.0, 250.0), vec2(31.0, 96.0));
      rgb += vec3(.065, .082, .039) * lobe(p, vec2(1476.0, 440.0), vec2(15.0, 123.0));
    }
    rgb = mix(rgb, vec3(.88, .87, 1.0), .60 * lobe(p, vec2(1478.0, 31.0), vec2(23.0, 26.0)));
    rgb = mix(rgb, vec3(.66, .86, .99), .32 * lobe(p, vec2(1466.0, 78.0), vec2(32.0, 49.0)));

    // A soft return from the two bright panes lights the surrounding clear frame.
    float centerX = band(p.x, 763.0, 391.0);
    float shelf = band(p.y, 263.0, 14.0) * (.36 + .36 * centerX);
    float seam = band(p.x, 1099.0, 23.0) * band(p.y, 329.0, 343.0);
    float reflectedShelf = band(p.y, 267.0, 6.2) * smoothstep(390.0, 452.0, p.x)
      * (1.0 - smoothstep(1050.0, 1109.0, p.x));
    rgb = mix(rgb, vec3(.69, .850, .984), shelf + .40 * seam);
    rgb = mix(rgb, ice, .20 * reflectedShelf + .47 * lobe(p, vec2(394.0, 445.0), vec2(19.0, 162.0)));
    rgb = mix(rgb, vec3(.68, .84, .72),
      .20 * band(p.x, 1101.0, 22.0) * band(p.y, 897.0, 115.0)
      + .23 * rightEdge * smoothstep(670.0, 844.0, p.y));
    return rgb;
  }

  float reflectedArc(vec2 p, vec2 center, vec2 radius) {
    vec2 relative = (p - center) / radius;
    return band(length(relative), 1.0, .050) * smoothstep(.05, .55, 1.0 - relative.y);
  }

  float frostNoise(vec2 p) {
    vec2 cell = floor(p);
    vec2 blend = fract(p);
    blend = blend * blend * (3.0 - 2.0 * blend);
    vec4 seed = dot(cell, vec2(127.1, 311.7)) + vec4(0.0, 127.1, 311.7, 438.8);
    vec4 noise = fract(sin(seed) * 43758.5453);
    return mix(mix(noise.x, noise.y, blend.x), mix(noise.z, noise.w, blend.x), blend.y);
  }

  float frostReflection(vec2 p, vec2 center, vec2 extent, vec2 reflection, vec2 magnification) {
    vec2 samplePoint = reflection + (p - center) * magnification;
    float cloud = landscape(samplePoint, 2.2).r - landscape(samplePoint, 5.5).r;
    return cloud * lobe(p, center, extent);
  }

  vec3 frost(vec3 rgb, vec2 p, vec2 uv, int kind) {
    if (kind == glassComposer) {
      float falls = smoothstep(.66, .96, uv.x) * smoothstep(.27, .93, uv.y);
      float haze = .937 - .095 * falls;
      float light = lobe(p, vec2(925.0, 112.0), vec2(84.0, 70.0));
      vec3 pigment = mix(vec3(.940, .964, .990), vec3(.865, .932, .997), falls * .90);
      pigment -= vec3(.019, .011, .005) * lobe(p, vec2(457.0, 231.0), vec2(91.0, 39.0));
      return mix(mix(rgb, pigment, haze), white, light * .74);
    }
    if (kind == glassFeed) {
      float throughSky = smoothstep(395.0, 720.0, p.y);
      float grass = smoothstep(778.0, 994.0, p.y);
      float cool = lobe(uv, vec2(.84, .29), vec2(.27, .31)) * (1.0 - throughSky);
      float lowerBlue = lobe(uv, vec2(.84, .63), vec2(.26, .27));
      float opacity = .92 - .14 * cool - .257 * grass - .034 * smoothstep(968.0, 997.0, p.y);
      vec3 pigment = mix(vec3(.974, .982, .995), vec3(.887, .937, .974), throughSky);
      pigment = mix(pigment, vec3(.812, .933, .989), .27 * cool + .11 * lowerBlue);
      pigment = mix(pigment, vec3(.875, .982, 1.0), grass);
      vec3 color = mix(rgb, pigment, opacity);
      float leftVapor = lobe(p, vec2(426.0, 675.0), vec2(47.0, 261.0));
      float highVapor = lobe(p, vec2(581.0, 353.0), vec2(150.0, 79.0));
      float fold = band(p.x - 1060.0 + .35 * (p.y - 453.0), 0.0, 22.0) * band(p.y, 453.0, 191.0);
      color = mix(color, white, .12 * leftVapor + .11 * highVapor + .29 * fold);
      color -= vec3(.049, .025, .008) * lobe(p, vec2(459.0, 504.0), vec2(149.0, 88.0));
      color -= vec3(.033, .019, .006) * lobe(p, vec2(945.0, 697.0), vec2(151.0, 75.0));
      if (!checker) {
        // Light grazing the inner face brings a second, softer image of the sky into the pane.
        float wisps = .48 * frostReflection(p, vec2(1002.0, 319.0), vec2(71.0, 46.0), vec2(1215.0, 438.0), vec2(.80, .58));
        wisps += .168 * frostReflection(p, vec2(1010.0, 430.0), vec2(65.0, 47.0), vec2(478.0, 350.0), vec2(-.66, 1.2));
        wisps += .282 * frostReflection(p, vec2(1040.0, 500.0), vec2(81.0, 58.0), vec2(829.0, 572.0), vec2(1.0, .80));
        wisps += .190 * frostReflection(p, vec2(970.0, 630.0), vec2(153.0, 62.0), vec2(354.0, 575.0), vec2(-.80, 1.12));
        wisps += .165 * frostReflection(p, vec2(447.0, 678.0), vec2(82.0, 156.0), vec2(838.0, 389.0), vec2(-.76, .89));
        color += wisps * vec3(1.0, .40, .12);
        color -= vec3(.040, .021, .009) * lobe(p, vec2(947.0, 465.0), vec2(111.0, 130.0));
        color -= vec3(.011, .010, .027) * lobe(p, vec2(827.0, 827.0), vec2(246.0, 55.0));
        float lowerCorners = smoothstep(918.0, 1000.0, p.y) * (band(uv.x, 0.0, .20) + band(uv.x, 1.0, .19));
        color -= vec3(.063, .040, .070) * lowerCorners;
      }
      float aqua = band(p.y, 932.0, 65.0) * band(uv.x, .50, .49);
      color += vec3(.016, .017, .128) * aqua;
      return color;
    }
    float warmth = smoothstep(360.0, 722.0, p.y);
    float leftGlow = band(uv.x, .09, .24);
    float rightGlow = band(uv.x, .95, .092) * smoothstep(242.0, 360.0, p.y);
    float top = band(uv.y, 0.0, .12);
    float grass = smoothstep(729.0, 838.0, p.y);
    float topLight = 1.0 - smoothstep(175.0, 359.0, p.y);
    float insetShade = band(p.y, 238.0, 64.0) * (band(p.x, 1118.0, 35.0) + band(p.x, 1455.0, 31.0));
    float opacity = .77 + .11 * warmth + .07 * leftGlow + .09 * top - .22 * grass - .13 * insetShade;
    vec3 pigment = mix(vec3(.797, .910, .980), vec3(.885, .938, .975), warmth);
    pigment = mix(pigment, ice, grass * .21);
    rgb = mix(rgb, pigment, opacity);
    rgb = mix(rgb, white, .25 * leftGlow + .19 * rightGlow + .20 * topLight * band(uv.x, .22, .58));
    rgb = mix(rgb, white, .29 * lobe(p, vec2(1137.0, 414.0), vec2(130.0, 142.0)));
    float cardReturn = band(p.y, 313.0, 9.4) * band(p.x, 1285.0, 155.0);
    rgb = mix(rgb, vec3(.442, .750, .946), .28 * cardReturn);
    rgb -= vec3(.105, .052, .008) * lobe(p, vec2(1460.0, 225.0), vec2(52.0, 104.0));
    rgb -= vec3(.060, .041, .004) * lobe(p, vec2(1108.0, 229.0), vec2(35.0, 66.0));
    rgb -= vec3(.033, .019, .004) * lobe(p, vec2(1329.0, 662.0), vec2(141.0, 60.0));
    if (!checker) {
      float wisps = .158 * frostReflection(p, vec2(1410.0, 533.0), vec2(96.0, 74.0), vec2(1322.0, 641.0), vec2(-.66, .75));
      wisps += .149 * frostReflection(p, vec2(1381.0, 642.0), vec2(95.0, 103.0), vec2(1273.0, 461.0), vec2(1.0, 1.2));
      rgb += wisps * vec3(1.0, .43, .14);
      rgb += vec3(-.013, -.002, .064) * lobe(p, vec2(1310.0, 809.0), vec2(132.0, 44.0));
      rgb -= vec3(.037, .027, .054) * lobe(p, vec2(1465.0, 775.0), vec2(46.0, 84.0));
    }
    return rgb;
  }

  void main() {
    if (finish == glassBackdrop) {
      vec2 p = point;
      float ground = smoothstep(645.0, 795.0, p.y);
      if (!checker) p.y -= 2.2 * ground;
      vec3 rgb = landscape(p, checker ? 0.0 : .27 + 1.02 * ground);
      if (!checker) {
        float leftSky = lobe(p, vec2(5.0, 470.0), vec2(88.0, 200.0));
        float rightSky = lobe(p, vec2(1535.0, 550.0), vec2(88.0, 180.0));
        rgb = mix(rgb, vec3(.63, .86, .99), .17 * leftSky);
        rgb = mix(rgb, rgb * vec3(.88, .952, .973), .65 * rightSky);
        rgb += vec3(.0, .005, .063) * band(p.x, 1190.0, 290.0) * band(p.y, 0.0, 22.0);
        rgb = mix(rgb, vec3(.56, .82, .97),
          .54 * lobe(p, vec2(378.0, 438.0), vec2(44.0, 170.0)));
        rgb = mix(rgb, vec3(.53, .71, .40), .11 * band(p.y, 813.0, 61.0) * ground);
      }
      fragColor = vec4(rgb, 1.0);
      return;
    }

    vec2 halfSize = rect.zw * .5;
    vec2 centered = point - rect.xy - halfSize;
    vec2 uv = (point - rect.xy) / rect.zw;
    if (finish == glassSearch) {
      centered.x += .27;
      halfSize.x += .53;
    }
    float sdf = distanceToRim(centered, halfSize, radius);
    if (finish == glassSearch) sdf -= .22;
    float inside = -sdf;
    float aa = max(fwidth(sdf) * .65, .50);
    float coverage = 1.0 - smoothstep(-aa, aa, sdf);
    bool frosted = finish >= glassComposer && finish <= glassRight;
    bool simple = finish == glassPostAvatar;
    bool large = finish <= glassRightBottom || frosted;
    float shadowStrength = frosted ? .10 : large ? .105 : .07;
    if (finish == glassSearch || finish == glassSettings || finish == glassFeatureImage) shadowStrength = .015;
    if (finish == glassAudience || finish == glassPublish) shadowStrength = .07;
    if (finish == glassFeature) shadowStrength = .105;
    float shadowWidth = large ? 4.5 : 2.6;
    if (finish == glassFeature) shadowWidth = 4.2;
    float displacedShadow = distanceToRim(centered - vec2(0.0, large ? 2.2 : 1.5), halfSize, radius);
    float shadow = shadowStrength * gaussian(max(displacedShadow, 0.0) / shadowWidth);
    if (finish == glassRail) {
      float verticalEdge = smoothstep(.44, .50, abs(centered.x) / rect.z);
      shadow += .29 * band(sdf, .61, .82) * verticalEdge;
    }
    vec3 shade = vec3(.013, .16, .25);
    if (finish == glassFeature) shade = vec3(.11, .45, .77);
    if (sdf > aa) {
      if (finish == glassSearch) {
        float spill = .12 * band(sdf, .47, .94);
        fragColor = vec4(vec3(.36, .66, .95), spill);
      } else {
        fragColor = vec4(shade, simple ? 0.0 : shadow);
      }
      return;
    }

    vec2 normal = normalize(vec2(
      distanceToRim(centered + vec2(.25, 0.0), halfSize, radius) -
      distanceToRim(centered - vec2(.25, 0.0), halfSize, radius),
      distanceToRim(centered + vec2(0.0, .25), halfSize, radius) -
      distanceToRim(centered - vec2(0.0, .25), halfSize, radius)
    ) + vec2(0.00001));

    // The slope of a rounded bevel peaks over a few pixels, then meets a flat face.
    float bevelWidth = large ? 11.0 : 5.7;
    float slope = band(inside, bevelWidth * .30, bevelWidth * .37);
    float displacement = (large ? 12.0 : 8.6) * slope;
    if (finish == glassSearch) {
      // Bring the pill's bevel in smoothly from its outer silhouette.
      float entrance = smoothstep(0.0, 1.65, inside);
      float release = 1.0 - smoothstep(1.75, 6.7, inside);
      displacement = 8.8 * entrance * release;
    }
    float bowl = (finish == glassRail || finish == glassFrame) ? 3.0 : finish == glassSearch ? 1.3 : .3;
    vec2 source = point - normal * displacement + (uv - .5) * bowl;
    if (finish == glassRail && !checker) {
      source.y -= 2.0 * band(point.y, 491.0, 121.0);
      source.x -= 4.0 * lobe(point, vec2(230.0, 491.0), vec2(93.0, 87.0));
    }
    if (!checker && (finish == glassProfile || finish == glassRightBottom)) {
      vec2 focus = finish == glassProfile ? vec2(187.0, 954.0) : vec2(1310.0, 911.0);
      vec2 stretch = finish == glassProfile ? vec2(.68, .68) : vec2(.71, .63);
      vec2 field = source - rect.xy - rect.zw * .5;
      field.x += .13 * field.y;
      source = focus + field * stretch;
    }
    float blur = checker ? 0.0 : large ? 1.25 : .5;
    if (frosted) blur = checker ? 2.0 : mix(2.75, 1.6, smoothstep(795.0, 951.0, point.y));
    if (finish == glassProfile || finish == glassRightBottom) blur = checker ? .0 : 2.45;
    vec3 rgb = landscape(source, blur);
    if (!checker && (finish == glassProfile || finish == glassRightBottom)) {
      rgb = mix(rgb, landscape(source, 5.3), .38);
    }
    if (finish == glassFeed && !checker) {
      vec2 grassFocus = vec2(790.0, 932.0);
      vec2 grainPoint = grassFocus + (source - vec2(748.0, 944.0)) * vec2(.59, .48);
      float visibleGrain = smoothstep(824.0, 932.0, point.y);
      vec3 blades = landscape(grainPoint, 1.35) - landscape(grainPoint, 4.3);
      rgb = mix(rgb, landscape(source, 3.8) + blades * .96, visibleGrain);
    }
    if (finish == glassFrame || finish == glassRightBottom || (finish >= glassSearch && finish <= glassFeatureImage) || finish == glassAudience || finish == glassPublish || finish == glassRightNext) {
      rgb = shell(rgb, source);
    }
    vec3 transmitted = rgb;
    if (finish == glassFrame || finish == glassRightBottom) {
      float arc = reflectedArc(point, vec2(1450.0, 1001.0), vec2(83.0, 54.0));
      float sweep = lobe(point, vec2(1431.0, 966.0), vec2(161.0, 37.0));
      rgb = mix(rgb, vec3(.83, .91, .74), .24 * arc * sweep);
    }

    if (finish == glassRail) {
      float sky = 1.0 - smoothstep(.70, .99, uv.y);
      if (!checker) {
        // The broad face bends the fine cloud streak as a continuous diagonal.
        float streakCenter = 389.0 + .43 * (point.x - 216.0);
        float streakShift = clamp(-27.0 + .16 * (point.x - 232.0), -38.0, -12.0);
        vec2 streakPoint = source + vec2(0.0, streakShift + .23 * (point.y - streakCenter));
        vec3 streak = landscape(streakPoint, 1.4);
        float diagonal = band(point.y, streakCenter, 15.0) * band(point.x, 244.0, 95.0)
          * (.20 + .80 * smoothstep(164.0, 199.0, point.x));
        float mist = smoothstep(366.0, 470.0, point.y) * (1.0 - smoothstep(656.0, 709.0, point.y));
        float wisps = smoothstep(.12, .73, rgb.r);
        vec3 colored = mix(rgb * vec3(.48, .985, 1.02), vec3(.01, .60, .91), .34 * sky);
        colored += vec3(.0, .037, .043) * band(uv.y, .11, .22);
        float upperSky = lobe(point, vec2(176.0, 298.0), vec2(121.0, 98.0));
        colored = mix(colored, vec3(.017, .558, .906), .73 * upperSky);
        vec3 clearCloud = rgb * vec3(.93, .85, .65) + vec3(.029, .138, .332);
        clearCloud = mix(clearCloud, vec3(.34, .75, .938), .45 * lobe(point, vec2(184.0, 574.0), vec2(94.0, 35.0)));
        rgb = mix(mix(rgb, colored, sky), clearCloud, mist * (.41 + .59 * wisps));
        rgb = mix(rgb, streak * vec3(.96, .95, .80) + vec3(.062, .076, .207),
          diagonal * smoothstep(.056, .42, streak.r));
        rgb = mix(rgb, vec3(.76, .89, .97), .14 * lobe(point, vec2(348.0, 641.0), vec2(52.0, 94.0)));
        rgb = mix(rgb, vec3(.35, .755, .91), .35 * lobe(point, vec2(337.0, 569.0), vec2(69.0, 61.0)));
        rgb += vec3(.064, .031, .007) * lobe(point, vec2(137.0, 445.0), vec2(66.0, 119.0));
        rgb += vec3(.079, .045, .010) * lobe(point, vec2(341.0, 459.0), vec2(59.0, 108.0));
        rgb -= vec3(.025, .024, .023) * lobe(point, vec2(279.0, 221.0), vec2(127.0, 103.0));
        rgb -= vec3(.103, .080, .067) * lobe(point, vec2(176.0, 638.0), vec2(109.0, 79.0));
        rgb -= vec3(.015, .051, .069) * lobe(point, vec2(205.0, 714.0), vec2(171.0, 33.0));
        rgb -= vec3(.073, .037, .006) * lobe(point, vec2(149.0, 802.0), vec2(174.0, 47.0));
      }
      float canopy = (.66 + .16 * band(uv.x, .71, .24) - .055 * band(uv.x, .06, .17)) * band(uv.y, -.014, .088);
      float middle = lobe(uv, vec2(.58, .64), vec2(.76, .17));
      rgb = mix(rgb, vec3(.62, .77, .87), (.15 - .11 * smoothstep(.38, .77, rgb.r)) * middle);
      float sides = .24 * band(uv.x, .01, .13)
        + (.12 + .16 * smoothstep(.37, .70, uv.y)) * band(uv.x, .99, .118);
      rgb = mix(rgb, vec3(.84, .95, 1.0), canopy);
      rgb = mix(rgb, ice, sides + .19 * band(uv.y, .988, .045));
      rgb = mix(rgb, vec3(.68, .84, .96), .14 * band(uv.x, .972, .037) + .13 * band(uv.x, .031, .045));
      rgb = mix(rgb, vec3(.80, .95, 1.0), .15 * lobe(uv, vec2(.46, .028), vec2(.36, .081)));
      rgb = mix(rgb, white, .33 * lobe(uv, vec2(.965, .026), vec2(.11, .041)));
      rgb = mix(rgb, vec3(.66, .84, .90), .18 * lobe(uv, vec2(.05, .79), vec2(.24, .13)));
      if (!checker) rgb -= vec3(.058, .004, .0) * lobe(uv, vec2(.69, .112), vec2(.39, .034));
    }
    if (finish == glassProfile || finish == glassRightBottom) {
      bool profile = finish == glassProfile;
      vec3 green = profile ? vec3(.37, .73, .54) : vec3(.41, .70, .50);
      rgb = mix(rgb, green, profile ? .39 : .33);
      float upperLeft = lobe(uv, vec2(.04, .02), profile ? vec2(.34, .48) : vec2(.25, .43));
      float lowerLeft = lobe(uv, vec2(.03, .93), vec2(.41, .44));
      rgb = mix(rgb, vec3(.93, .99, .93), .37 * upperLeft + (profile ? .14 : .23) * lowerLeft);
      rgb = mix(rgb, ice, .13 * band(uv.y, .97, .22) + .15 * band(uv.x, .99, .12));
      rgb = mix(rgb, vec3(.79, .87, .76), .22 * band(uv.y, .077, .24));
    }
    if (finish == glassSearch) {
      if (!checker) {
        float deep = lobe(uv, vec2(.73, .49), vec2(.27, .35));
        vec3 blue = mix(vec3(.036, .417, .791), vec3(.014, .391, .763), deep);
        rgb = mix(rgb, blue, .87);
      }
      float northwest = lobe(uv, vec2(.016, -.07), vec2(.205, .68))
        * (1.0 - .18 * smoothstep(.42, .83, uv.y));
      float grazing = lobe(uv, vec2(.072, .153), vec2(.15, .126));
      float west = lobe(uv, vec2(.004, .46), vec2(.072, .43));
      float upperRight = lobe(uv, vec2(.96, .071), vec2(.115, .20));
      float southeast = lobe(uv, vec2(1.018, .90), vec2(.177, .36));
      float southeastShoulder = lobe(uv, vec2(.995, .68), vec2(.107, .31));
      // Light grazes the upper left and reflects back from the lower right.
      rgb = mix(rgb, vec3(.81, .92, 1.0), .50 * northwest + .155 * west + .145 * grazing);
      rgb = mix(rgb, vec3(.68, .85, .98), .34 * upperRight);
      rgb = mix(rgb, vec3(.64, .83, .925), .535 * southeast + .12 * southeastShoulder);
      float upperLip = .125 * band(uv.y, .150, .142);
      float lowerLip = (.24 + .14 * band(uv.x, .73, .29)) * band(uv.y, .939, .088);
      float lowerVapor = .132 * lobe(uv, vec2(.64, .790), vec2(.44, .084));
      rgb = mix(rgb, vec3(.55, .78, .994), upperLip + lowerLip + lowerVapor);
      float scatter = lobe(uv, vec2(.13, .10), vec2(.34, .53));
      float wave = .5 + .5 * cos(point.x * .11 - point.y * .19);
      rgb += vec3(.018, .019, .012) * scatter * wave;
    }
    if (finish == glassSettings) {
      rgb = mix(rgb, vec3(.29, .55, .83), .54);
      rgb = mix(rgb, white, .45 * lobe(uv, vec2(.31, .03), vec2(.67, .32)));
      rgb = mix(rgb, ice, .26 * band(uv.y, .86, .22));
    }
    if (frosted) {
      rgb = frost(rgb, point, uv, finish);
    }
    if (finish == glassFeature) {
      vec3 glassBlue = mix(vec3(.76, .883, .960), vec3(.60, .829, .950), smoothstep(.25, .94, uv.y));
      glassBlue += vec3(.088, .038, .008) * lobe(uv, vec2(.13, .31), vec2(.46, .58));
      glassBlue += vec3(.083, .048, .026) * band(uv.y, .94, .22);
      glassBlue -= vec3(.065, .010, .0) * lobe(uv, vec2(.96, .45), vec2(.22, .34));
      glassBlue += vec3(.026, .022, .007) * lobe(uv, vec2(.45, .27), vec2(.8, .42));
      rgb = mix(rgb, glassBlue, .83);
      rgb = mix(rgb, vec3(.95, .98, 1.0), .39 * band(uv.y, 0.0, .25));
      rgb = mix(rgb, white, .23 * lobe(uv, vec2(1.0, .94), vec2(.13, .29)));
      float cardSweep = band(uv.x - .47 * uv.y, .802, .019) * band(uv.y, .18, .168);
      rgb = mix(rgb, white, .66 * lobe(uv, vec2(.88, .125), vec2(.056, .118)) + .34 * cardSweep);
    }
    if (finish == glassFeatureImage) {
      vec3 iceFace = mix(vec3(.665, .835, .946), vec3(.847, .922, .969), 1.0 - uv.y);
      iceFace += vec3(.048, .025, .009) * lobe(uv, vec2(.16, .40), vec2(.67, .57));
      rgb = mix(rgb, iceFace, .90);
    }
    if (!checker && (frosted || finish == glassFeature || finish == glassFeatureImage)) {
      float grain = frostNoise(point * .52) - .5 + .19 * (frostNoise(point) - .5);
      rgb += grain * vec3(.012, .008, .004);
    }
    if (finish == glassSelection || finish == glassComposeButton) {
      bool bright = finish == glassComposeButton;
      vec3 upper = bright ? vec3(.035, .680, .939) : vec3(.03, .60, .94);
      vec3 lower = bright ? vec3(.00, .455, .852) : vec3(.00, .333, .880);
      rgb = mix(upper, lower, smoothstep(.19, .78, uv.y));
      float colorSweep = bright ? .34 * band(uv.y, .19, .30) : .58;
      vec3 tip = bright ? vec3(.00, .729, .958) : vec3(.213, .290, .928);
      rgb = mix(rgb, tip, colorSweep * smoothstep(.53, 1.03, uv.x));
      float slope = bright ? .31 : .35;
      float breadth = bright ? .242 : .191;
      float sweep = .51 * band(uv.y + slope * uv.x, .10, breadth) * (1.0 - .39 * uv.x);
      rgb = mix(rgb, vec3(.81, .93, 1.0), sweep);
      rgb = mix(rgb, vec3(.00, .84, 1.0), .55 * band(uv.y, .942, .168));
      rgb = mix(rgb, white, .29 * lobe(uv, vec2(.92, .042), vec2(.045, .116)));
    }
    if (finish == glassNavBadge || finish == glassPublish) {
      float depth = smoothstep(.05, .77, uv.y);
      vec3 upper = finish == glassNavBadge ? vec3(.34, .68, .98) : vec3(.66, .85, 1.0);
      vec3 lower = finish == glassNavBadge ? vec3(.109, .501, .977) : vec3(.525, .709, .974);
      rgb = mix(upper, lower, depth);
      rgb = mix(rgb, ice, .15 * band(uv.y, .133, .11));
    }
    if (finish == glassAudience) {
      rgb = mix(vec3(.968, .985, 1.0), vec3(.824, .894, .979), smoothstep(.09, .82, uv.y));
    }
    if (simple) {
      float row = smoothstep(300.0, 560.0, point.y);
      vec3 fill = mix(vec3(.843, .918, .974), vec3(.803, .901, .958), row);
      rgb = fill + vec3(.033, .016, .0) * (uv.y - .5);
      rgb = mix(rgb, vec3(.568, .744, .912), .54 * (1.0 - smoothstep(.43, 1.03, inside)));
    }
    if (finish == glassProfileAvatar) {
      vec3 greenGlass = mix(vec3(.558, .735, .586), vec3(.402, .649, .452), uv.y);
      rgb = mix(landscape(source, checker ? .4 : 3.5), greenGlass, .88);
      rgb = mix(rgb, white, .28 * lobe(uv, vec2(.29, .03), vec2(.65, .29)));
    }
    if (finish == glassRightNext) {
      rgb = mix(rgb, vec3(.80, .895, .869), .88);
      rgb = mix(rgb, white, .60 * lobe(uv, vec2(.28, .04), vec2(.60, .42)));
    }

    if (!simple) {
      float beam = dot(normal, vec2(-.31, -.57));
      float corner = abs(normal.x * normal.y) * 2.0;
      float reflectivity = .56 + .25 * beam + .20 * corner;
      if (large && !frosted) reflectivity = .72 + .16 * beam + .16 * corner + .128 * normal.x;
      float darkLine = band(inside, large ? 2.9 : 1.90, large ? 1.25 : .52);
      float top = smoothstep(.22, .90, -normal.y);
      float bottom = smoothstep(.2, .9, normal.y);
      if (finish == glassSearch) {
        float left = max(-normal.x, 0.0);
        float right = max(normal.x, 0.0);
        // Keep the rim and the internal reflection separate at both caps.
        float bevelPeaks = band(uv.x, .028, .108) + band(uv.x, .976, .099);
        float horizontalSweep = .52 * band(uv.x, .25, .30) - .37 * band(uv.x, .70, .18);
        horizontalSweep += -.084 * band(uv.x, .48, .13) + .13 * band(uv.x, .652, .057)
          + .18 * band(uv.x, .831, .031) - .14 * band(uv.x, .934, .053);
        reflectivity = .53 + top * horizontalSweep;
        float lowerSweep = .26 * band(uv.x, .73, .28)
          + .062 * band(uv.x, .265, .12) - .088 * band(uv.x, .443, .082);
        reflectivity += bottom * lowerSweep;
        reflectivity += .19 * corner + .20 * left + .08 * right - .13 * right * band(uv.y, .266, .124);
        float seam = top * (1.0 - .78 * min(bevelPeaks, 1.0)) * band(inside, 2.75, .65);
        if (!checker) {
          float coldSpill = top * band(inside, 2.65, .85) * band(uv.x, .24, .234);
          rgb = mix(rgb, vec3(.036, .454, .852), .72 * seam);
          rgb = mix(rgb, vec3(.455, .73, .992), .27 * coldSpill);
        }
        float blueSkirt = top * band(uv.x, .843, .122) * band(inside, 2.52, 1.14);
        rgb = mix(rgb, vec3(.56, .76, .95), .22 * blueSkirt);
        float shoulder = top * band(uv.x, .102, .093) * band(inside, 1.52, .73);
        rgb = mix(rgb, vec3(.69, .864, .970), .31 * shoulder);
        rgb = mix(rgb, ice, .19 * top * band(uv.x, .92, .10) * band(inside, 1.63, 1.34));
        rgb = mix(rgb, vec3(.11, .415, .726), (.30 * left + .38 * right) * band(inside, 1.73, .79));
        float lowerCorner = corner * bottom;
        rgb = mix(rgb, ice, (.27 * left + .22 * right + .55 * lowerCorner) * band(inside, 3.24, .68));
        float lowerVein = bottom * band(inside, 2.69, .68);
        rgb = mix(rgb, vec3(.48, .764, .928), (.285 + .068 * band(uv.x, .76, .28)) * lowerVein);
        rgb = mix(rgb, ice, top * .81 * band(uv.x, .954, .097) * band(inside, 3.09, .87));
        rgb = mix(rgb, vec3(.79, .91, 1.0), top * .79 * band(uv.x, .021, .073) * band(inside, 3.18, .90));
        float upperCap = top * band(uv.x, .968, .064) * band(inside, 4.33, .83);
        rgb = mix(rgb, ice, .34 * upperCap);
        float capScatter = right * band(uv.y, .48, .153) * band(inside, 3.91, 1.12);
        rgb = mix(rgb, vec3(.39, .67, .890), .19 * capScatter);
      }
      if (frosted) {
        bool wideBevel = finish == glassRight;
        bool timeline = finish == glassFeed;
        float separation = wideBevel
          ? 8.55 + .66 * max(normal.x, 0.0) + .36 * top
          : timeline ? mix(5.76, 4.12, top) : 5.65;
        float lowerFeed = timeline ? bottom * smoothstep(960.0, 995.0, point.y) : 0.0;
        float shoulder = (1.0 - smoothstep(separation - .75, separation + 1.15, inside));
        float clarity = wideBevel
          ? .62 + .24 * top + .18 * bottom
          : timeline ? .33 - .03 * top : .46 + .055 * top - .19 * bottom;
        clarity += .15 * lowerFeed;
        vec3 bevelColor = mix(transmitted, ice, wideBevel ? .26 : .25);
        bevelColor = mix(bevelColor, vec3(.58, .72, .72), wideBevel ? .47 * bottom : 0.0);
        bevelColor += vec3(.07, .065, .15) * lowerFeed;
        rgb = mix(rgb, bevelColor, shoulder * clarity);
        float innerShine = wideBevel ? .67 : timeline ? .45 : .51;
        innerShine *= (1.0 - .65 * lowerFeed);
        rgb = mix(rgb, white, innerShine * band(inside, separation + .50, .87));
        rgb = mix(rgb, ice, .17 * band(inside, separation + 2.6, 1.8) * (1.0 - lowerFeed));
        float outerShine = wideBevel ? .95 - .58 * bottom : .70 - .60 * lowerFeed;
        float outerDepth = wideBevel ? 1.49 + .56 * max(normal.x, 0.0) : 1.15 + .53 * normal.x;
        float outerWidth = wideBevel ? .62 + .20 * bottom : 1.0 - .15 * abs(normal.x);
        rgb = mix(rgb, white, (outerShine + .08 * corner) * band(inside, outerDepth, outerWidth));
      } else {
        float rimDepth = large ? .94 : finish == glassSearch ? mix(.72, .58, abs(normal.x)) : .65;
        float rimWidth = large ? .85 : finish == glassSearch ? mix(.68, .58, abs(normal.x)) : .56;
        if (finish == glassSearch) {
          rimDepth += top * (.18 * band(uv.x, .642, .082) + .39 * band(uv.x, .927, .088));
          rimWidth += top * (.20 * band(uv.x, .641, .072) + .13 * band(uv.x, .922, .073));
        }
        float veinDepth = large ? 5.93 : 2.95;
        if (finish == glassFrame) {
          rimDepth += .18 * top + .23 * max(normal.x, 0.0);
          veinDepth += .57 * top;
          rgb = mix(rgb, vec3(.01, .29, .58), .46 * top * band(inside, 5.36, .94));
        }
        if (finish == glassRail) {
          rimDepth += .23 * top + .46 * max(normal.x, 0.0) - .14 * max(-normal.x, 0.0) - .22 * bottom;
          rimWidth = .79;
          veinDepth = 6.64 + .77 * top + .25 * bottom + .28 * max(normal.x, 0.0) - .28 * max(-normal.x, 0.0);
          reflectivity += .11 * abs(normal.x);
          rgb = mix(rgb, vec3(.025, .34, .65), top * .57 * band(inside, 4.44, 2.18));
          rgb = mix(rgb, vec3(.60, .81, .80), bottom * .42 * band(inside, 3.63, .87));
        }
        if (finish == glassProfile) {
          rimDepth += .65 * top - .26 * bottom;
          rimWidth = .67;
          veinDepth = 6.48;
          reflectivity += .14 * top;
        }
        if (finish == glassRightBottom) {
          rimDepth += 1.50 * bottom - .23 * top;
          rimWidth = .74;
          veinDepth += .67 * bottom - 1.47 * top;
          reflectivity -= .15 * bottom;
        }
        if (finish == glassFeature) {
          rimDepth += .62 * top;
          rimWidth += .28 * top;
        }
        float outer = band(inside, rimDepth, rimWidth);
        float inner = band(inside, veinDepth, large ? .82 : .62);
        float lip = band(inside, large ? 8.0 : 4.5, large ? 2.2 : 1.2);
        vec3 rimColor = white;
        if (finish == glassSearch) {
          rimColor = mix(white, vec3(.76, .947, 1.0), bottom * (1.0 - .72 * band(uv.x, .77, .24)));
          rgb = mix(rgb, vec3(.13, .47, .69), bottom * .37 * band(inside, 1.60, .55));
          float returnLight = bottom * band(uv.x, .113, .125) * band(inside, 1.55, .53);
          rgb = mix(rgb, vec3(.58, .80, .985), .139 * returnLight);
          reflectivity += (.205 - .074 * band(uv.x, .87, .18)) * bottom - .043 * top * band(uv.x, .28, .14);
        }
        if (finish == glassFeature) {
          reflectivity = .59 + .19 * corner + .09 * bottom;
          rgb = mix(rgb, ice, (.12 + .22 * corner + .16 * bottom) * band(inside, 3.0, 3.2));
        }
        if (finish == glassFeatureImage) reflectivity = .55 + .11 * corner + .20 * max(0.0, -normal.x);
        if (finish == glassSelection || finish == glassComposeButton) reflectivity += .20 * top + .13 * bottom;
        rgb = mix(rgb, vec3(.11, .59, .86), darkLine * (large ? .18 : .11));
        rgb = mix(rgb, ice, inner * (large ? .66 : finish == glassSearch ? .055 : .26) * (reflectivity + .12));
        rgb = mix(rgb, white, lip * (large ? .15 : .09) * (reflectivity + .18));
        rgb = mix(rgb, rimColor, clamp(outer * reflectivity, 0.0, .99));
      }
    }
    if (finish == glassSearch) {
      float rimSpill = max(normal.y, 0.0) * band(sdf, .40, .62);
      float topGlint = max(-normal.y, 0.0) * band(sdf, .30, .70);
      vec3 reflectedSky = mix(vec3(.37, .68, .78), vec3(.65, .68, .73), smoothstep(.28, .44, uv.x));
      shade = mix(shade, reflectedSky, rimSpill);
      shade = mix(shade, vec3(.41, .72, .97), topGlint);
      shadow = max(shadow, .15 * rimSpill + .21 * topGlint);
    }
    float alpha = coverage + shadow * (1.0 - coverage);
    rgb = mix(shade, rgb, coverage / max(alpha, .001));
    fragColor = vec4(rgb, alpha);
  }
`;

export function mountGlass(stage, canvas, image, checker) {
  const context = canvas.getContext("webgl2", { alpha: false, antialias: false });
  if (!context) return null;

  const renderer = new WebGLRenderer({ canvas, context });
  renderer.setSize(width, height, false);
  let shaderFailed = false;
  renderer.debug.onShaderError = () => { shaderFailed = true; };

  const texture = new Texture(image);
  texture.colorSpace = NoColorSpace;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.magFilter = LinearFilter;
  texture.needsUpdate = true;

  const scene = new Scene();
  const camera = new Camera();
  // The vertex shader places a shared quad directly in design coordinates.
  const geometry = new PlaneGeometry(1, 1);
  const paneMeshes = [];

  function addPane(finish, rect, radius, order, padding) {
    const mesh = new Mesh(geometry, new RawShaderMaterial({
      uniforms: {
        wallpaper: { value: texture },
        rect: { value: rect },
        radius: { value: radius },
        finish: { value: finish },
        checker: { value: checker },
        padding: { value: padding }
      },
      glslVersion: GLSL3,
      vertexShader,
      fragmentShader,
      transparent: finish !== 0,
      depthTest: false,
      depthWrite: false
    }));
    mesh.renderOrder = order;
    mesh.frustumCulled = false;
    scene.add(mesh);
    return mesh;
  }

  addPane(0, new Vector4(0, 0, width, height), 0, 0, 0);

  for (const [name, finish] of Object.entries(materials)) {
    for (const element of stage.querySelectorAll(`[data-surface="${name}"]`)) {
      const mesh = addPane(finish, new Vector4(), 0, finish, 15);
      paneMeshes.push({ element, mesh });
    }
  }

  function draw() {
    const stageBox = stage.getBoundingClientRect();
    const scale = stageBox.width / width;
    for (const { element, mesh } of paneMeshes) {
      const style = getComputedStyle(element);
      mesh.visible = style.visibility === "visible" && style.display !== "none";
      if (!mesh.visible) continue;

      const box = element.getBoundingClientRect();
      const paneWidth = box.width / scale;
      const paneHeight = box.height / scale;
      const radiusText = style.borderTopLeftRadius;
      mesh.material.uniforms.rect.value.set(
        (box.left - stageBox.left) / scale,
        (box.top - stageBox.top) / scale,
        paneWidth,
        paneHeight
      );
      mesh.material.uniforms.radius.value = radiusText.endsWith("%")
        ? parseFloat(radiusText) / 100 * Math.min(paneWidth, paneHeight)
        : parseFloat(radiusText);
    }
    renderer.render(scene, camera);
    if (shaderFailed) throw new Error("Glass shader failed to compile.");
  }

  return { draw };
}
