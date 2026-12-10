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
    rgb = mix(rgb, vec3(.69, .88, .99), .30 * leftEdge + .19 * rightEdge);
    rgb = mix(rgb, vec3(.42, .70, .88), .29 * topEdge);
    rgb = mix(rgb, vec3(.03, .74, 1.0), .36 * lobe(p, vec2(617.0, 38.0), vec2(239.0, 55.0)));
    rgb = mix(rgb, vec3(.37, .77, .94), .40 * lobe(p, vec2(554.0, 100.0), vec2(191.0, 24.0)));

    float broadWidth = p.x < 926.0 ? 191.0 : 131.0;
    float broadLight = lobe(p, vec2(926.0, 36.0), vec2(broadWidth, 49.0));
    rgb = mix(rgb, white, .94 * broadLight);
    rgb = mix(rgb, vec3(.38, .73, .96), .38 * lobe(p, vec2(951.0, 75.0), vec2(112.0, 37.0)));
    rgb = mix(rgb, vec3(.67, .82, .96), .24 * lobe(p, vec2(1053.0, 39.0), vec2(110.0, 15.0)));
    if (!checker) rgb += vec3(.001, .023, .031) * lobe(p, vec2(1150.0, 38.0), vec2(215.0, 25.0));
    rgb = mix(rgb, vec3(.88, .87, 1.0), .60 * lobe(p, vec2(1478.0, 31.0), vec2(23.0, 26.0)));
    rgb = mix(rgb, vec3(.66, .86, .99), .32 * lobe(p, vec2(1466.0, 78.0), vec2(32.0, 49.0)));

    // A soft return from the two bright panes lights the surrounding clear frame.
    float centerX = band(p.x, 763.0, 391.0);
    float shelf = band(p.y, 263.0, 14.0) * (.36 + .36 * centerX);
    float seam = band(p.x, 1099.0, 23.0) * band(p.y, 329.0, 343.0);
    rgb = mix(rgb, vec3(.69, .850, .984), shelf + .40 * seam);
    rgb = mix(rgb, vec3(.68, .84, .72),
      .20 * band(p.x, 1101.0, 22.0) * band(p.y, 897.0, 115.0)
      + .23 * rightEdge * smoothstep(670.0, 844.0, p.y));
    return rgb;
  }

  vec3 frost(vec3 rgb, vec2 p, vec2 uv, int kind) {
    if (kind == glassComposer) {
      float falls = smoothstep(.66, .91, uv.x) * smoothstep(.17, .68, uv.y);
      float haze = .937 - .095 * falls;
      float light = lobe(p, vec2(925.0, 112.0), vec2(84.0, 70.0));
      vec3 pigment = mix(vec3(.949, .978, .993), vec3(.865, .932, .997), falls * .90);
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
      float aqua = band(p.y, 919.0, 68.0) * band(uv.x, .50, .62);
      color += vec3(.010, .017, .100) * aqua;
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
    rgb = mix(rgb, white, .20 * leftGlow + .24 * rightGlow + .24 * topLight * band(uv.x, .22, .58));
    rgb = mix(rgb, white, .20 * lobe(p, vec2(1137.0, 414.0), vec2(96.0, 123.0)));
    rgb -= vec3(.033, .019, .004) * lobe(p, vec2(1329.0, 662.0), vec2(141.0, 60.0));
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
          .42 * lobe(p, vec2(387.0, 431.0), vec2(38.0, 222.0)));
        rgb = mix(rgb, vec3(.53, .71, .40), .11 * band(p.y, 813.0, 61.0) * ground);
      }
      fragColor = vec4(rgb, 1.0);
      return;
    }

    vec2 halfSize = rect.zw * .5;
    vec2 centered = point - rect.xy - halfSize;
    vec2 uv = (point - rect.xy) / rect.zw;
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
    if (finish == glassFeature || finish == glassAudience || finish == glassPublish) shadowStrength = .07;
    float shadowWidth = large ? 4.5 : 2.6;
    float displacedShadow = distanceToRim(centered - vec2(0.0, large ? 2.2 : 1.5), halfSize, radius);
    float shadow = shadowStrength * gaussian(max(displacedShadow, 0.0) / shadowWidth);
    vec3 shade = vec3(.013, .16, .25);
    if (sdf > aa) {
      if (finish == glassSearch) {
        float spill = .22 * band(sdf, .52, 1.28);
        fragColor = vec4(vec3(.43, .73, .98), spill);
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
    float bowl = (finish == glassRail || finish == glassFrame) ? 3.0 : finish == glassSearch ? 1.3 : .3;
    vec2 source = point - normal * displacement + (uv - .5) * bowl;
    if (finish == glassRail && !checker) {
      source.y -= 2.0 * band(point.y, 491.0, 121.0);
      source.x -= 4.0 * lobe(point, vec2(230.0, 491.0), vec2(93.0, 87.0));
    }
    float blur = checker ? 0.0 : large ? 1.25 : .5;
    if (frosted) blur = checker ? 2.0 : mix(2.75, 1.6, smoothstep(795.0, 951.0, point.y));
    if (finish == glassProfile || finish == glassRightBottom) blur = checker ? .0 : 3.1;
    vec3 rgb = landscape(source, blur);
    if (finish == glassFeed && !checker) {
      vec2 grassFocus = vec2(753.0, 963.0);
      vec2 grainPoint = grassFocus + (source - grassFocus) * vec2(.655, .68);
      float visibleGrain = smoothstep(843.0, 930.0, point.y);
      vec3 bigGrain = landscape(grainPoint, 1.45) - landscape(grainPoint, 4.0);
      rgb = mix(rgb, landscape(source, 3.8) + bigGrain * .84, visibleGrain);
    }
    if (finish == glassFrame || finish == glassRightBottom || (finish >= glassSearch && finish <= glassFeatureImage) || finish == glassAudience || finish == glassPublish || finish == glassRightNext) {
      rgb = shell(rgb, source);
    }

    if (finish == glassRail) {
      float sky = 1.0 - smoothstep(.70, .99, uv.y);
      if (!checker) {
        float acrossRail = smoothstep(184.0, 292.0, point.x);
        vec2 streakShift = vec2(mix(18.0, 6.0, acrossRail), mix(-26.0, -17.0, acrossRail));
        vec3 streak = landscape(source + streakShift, 1.65);
        float diagonal = lobe(point, vec2(231.0, 403.0), vec2(117.0, 41.0));
        float mist = smoothstep(366.0, 470.0, point.y) * (1.0 - smoothstep(656.0, 709.0, point.y));
        float wisps = smoothstep(.12, .73, rgb.r);
        vec3 colored = mix(rgb * vec3(.48, .985, 1.02), vec3(.01, .60, .91), .34 * sky);
        colored += vec3(.0, .037, .043) * band(uv.y, .11, .22);
        float upperSky = lobe(point, vec2(176.0, 298.0), vec2(121.0, 98.0));
        colored = mix(colored, vec3(.017, .558, .906), .73 * upperSky);
        vec3 clearCloud = rgb * vec3(.93, .85, .65) + vec3(.029, .138, .332);
        clearCloud = mix(clearCloud, vec3(.34, .75, .938), .45 * lobe(point, vec2(184.0, 574.0), vec2(94.0, 35.0)));
        rgb = mix(mix(rgb, colored, sky), clearCloud, mist * (.41 + .59 * wisps));
        rgb = mix(rgb, streak * vec3(.85, .92, .79) + vec3(.02, .06, .197),
          diagonal * .91 * smoothstep(.085, .58, streak.r));
        rgb = mix(rgb, vec3(.76, .89, .97), .14 * lobe(point, vec2(348.0, 641.0), vec2(52.0, 94.0)));
        rgb = mix(rgb, vec3(.35, .755, .91), .35 * lobe(point, vec2(337.0, 569.0), vec2(69.0, 61.0)));
      }
      float canopy = .70 * band(uv.y, -.014, .088);
      float middle = lobe(uv, vec2(.58, .64), vec2(.76, .17));
      rgb = mix(rgb, vec3(.62, .77, .87), (.15 - .11 * smoothstep(.38, .77, rgb.r)) * middle);
      float sides = .24 * band(uv.x, .01, .13)
        + (.12 + .16 * smoothstep(.37, .70, uv.y)) * band(uv.x, .99, .118);
      rgb = mix(rgb, vec3(.84, .95, 1.0), canopy);
      rgb = mix(rgb, ice, sides + .19 * band(uv.y, .988, .045));
      rgb = mix(rgb, vec3(.80, .95, 1.0), .15 * lobe(uv, vec2(.46, .028), vec2(.36, .081)));
      rgb = mix(rgb, white, .33 * lobe(uv, vec2(.965, .026), vec2(.11, .041)));
      rgb = mix(rgb, vec3(.66, .84, .90), .18 * lobe(uv, vec2(.05, .79), vec2(.24, .13)));
    }
    if (finish == glassProfile || finish == glassRightBottom) {
      vec3 green = finish == glassProfile ? vec3(.46, .79, .75) : vec3(.49, .76, .65);
      rgb = mix(rgb, green, finish == glassProfile ? .33 : .32);
      rgb = mix(rgb, vec3(.93, .99, .93), .34 * lobe(uv, vec2(.03, .03), vec2(.25, .40)));
      rgb = mix(rgb, ice, .18 * band(uv.y, .97, .22) + .17 * band(uv.x, .99, .16));
    }
    if (finish == glassSearch) {
      if (!checker) {
        float deep = lobe(uv, vec2(.73, .49), vec2(.27, .35));
        vec3 blue = mix(vec3(.021, .416, .787), vec3(.016, .389, .773), deep);
        rgb = mix(rgb, blue, .89);
      }
      float northwest = lobe(uv, vec2(.016, -.07), vec2(.205, .68));
      float west = lobe(uv, vec2(.004, .52), vec2(.072, .46));
      float upperRight = lobe(uv, vec2(.96, .071), vec2(.115, .20));
      float southeast = lobe(uv, vec2(1.029, .86), vec2(.194, .36));
      rgb = mix(rgb, vec3(.81, .92, 1.0), .50 * northwest + .20 * west);
      rgb = mix(rgb, vec3(.68, .85, .98), .34 * upperRight);
      rgb = mix(rgb, vec3(.65, .84, .93), .59 * southeast);
      float upperLip = .145 * band(uv.y, .137, .16);
      float lowerLip = (.30 + .08 * band(uv.x, .73, .24)) * band(uv.y, .919, .110);
      rgb = mix(rgb, vec3(.55, .773, .973), upperLip + lowerLip);
      float scatter = lobe(uv, vec2(.13, .10), vec2(.34, .53));
      float wave = .5 + .5 * cos(point.x * .11 - point.y * .19);
      rgb += vec3(.018, .019, .012) * scatter * wave;
    }
    if (finish == glassSettings) {
      rgb = mix(rgb, vec3(.16, .49, .84), .51);
      rgb = mix(rgb, white, .40 * lobe(uv, vec2(.31, .03), vec2(.67, .32)));
      rgb = mix(rgb, ice, .25 * band(uv.y, .86, .22));
    }
    if (frosted) {
      rgb = frost(rgb, point, uv, finish);
    }
    if (finish == glassFeature) {
      vec3 glassBlue = mix(vec3(.76, .883, .960), vec3(.60, .829, .950), smoothstep(.25, .94, uv.y));
      rgb = mix(rgb, glassBlue, .83);
      rgb = mix(rgb, vec3(.95, .98, 1.0), .50 * band(uv.y, 0.0, .24));
      rgb = mix(rgb, white, .19 * band(uv.x, 1.0, .12) + .06 * band(uv.y, 1.0, .12));
      float cardSweep = band(uv.x - .47 * uv.y, .80, .025) * band(uv.y, .16, .174);
      rgb = mix(rgb, white, .52 * lobe(uv, vec2(.88, .13), vec2(.082, .16)) + .40 * cardSweep);
    }
    if (finish == glassFeatureImage) {
      rgb = mix(rgb, mix(vec3(.64, .83, .95), vec3(.87, .94, .985), 1.0 - uv.y), .87);
    }
    if (finish == glassSelection || finish == glassComposeButton) {
      bool bright = finish == glassComposeButton;
      vec3 upper = bright ? vec3(.23, .70, .94) : vec3(.10, .62, 1.0);
      vec3 lower = bright ? vec3(.00, .48, .79) : vec3(.00, .31, .87);
      rgb = mix(upper, lower, smoothstep(.13, .78, uv.y));
      rgb = mix(rgb, bright ? vec3(.00, .72, .95) : vec3(.24, .30, .97), .60 * smoothstep(.60, 1.1, uv.x));
      float sweep = .60 * band(uv.y + .31 * uv.x, .179, .175);
      rgb = mix(rgb, vec3(.87, .95, 1.0), sweep);
      rgb = mix(rgb, vec3(.00, .81, 1.0), .46 * band(uv.y, .96, .15));
      rgb = mix(rgb, white, .24 * lobe(uv, vec2(.91, .05), vec2(.045, .13)));
    }
    if (finish == glassNavBadge || finish == glassPublish) {
      float depth = smoothstep(.1, .8, uv.y);
      vec3 upper = finish == glassNavBadge ? vec3(.34, .68, .98) : vec3(.66, .85, 1.0);
      vec3 lower = finish == glassNavBadge ? vec3(.105, .50, .92) : vec3(.53, .71, .95);
      rgb = mix(upper, lower, depth);
    }
    if (finish == glassAudience) {
      rgb = mix(vec3(.95, .975, .995), vec3(.84, .90, .97), uv.y);
    }
    if (simple) {
      vec3 skin = mix(vec3(.83, .91, .958), vec3(.756, .875, .95), smoothstep(290.0, 605.0, point.y));
      rgb = mix(vec3(.96, .98, 1.0), skin, .82);
      rgb = mix(rgb, vec3(.44, .67, .90), .40 * band(inside, .37, .46));
    }
    if (finish == glassProfileAvatar || finish == glassRightNext) {
      rgb = mix(rgb, vec3(.74, .89, .86), finish == glassProfileAvatar ? .72 : .82);
      rgb = mix(rgb, white, .48 * lobe(uv, vec2(.28, .12), vec2(.62, .44)));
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
        reflectivity = .53 + top * (.49 * band(uv.x, .223, .27) - .34 * band(uv.x, .70, .18));
        reflectivity += .28 * bottom * band(uv.x, .78, .28);
        reflectivity += .28 * corner;
        reflectivity += .14 * abs(normal.x);
        rgb = mix(rgb, ice, .19 * top * band(uv.x, .92, .10) * band(inside, 1.63, 1.34));
        rgb = mix(rgb, vec3(.18, .48, .78), .23 * abs(normal.x) * band(inside, 1.55, .63));
        rgb = mix(rgb, ice, .49 * abs(normal.x) * band(inside, 2.56, .56));
        rgb = mix(rgb, ice, top * .77 * band(uv.x, .938, .094) * band(inside, 2.85, .93));
        rgb = mix(rgb, vec3(.74, .88, .98), top * .66 * band(uv.x, .034, .067) * band(inside, 2.64, 1.24));
      }
      if (frosted) {
        float ringTint = finish == glassFeed ? .38 : .55;
        float lowerFeed = finish == glassFeed ? bottom * smoothstep(960.0, 995.0, point.y) : 0.0;
        reflectivity = finish == glassFeed ? .58 + .15 * top - .46 * bottom : .75;
        rgb = mix(rgb, vec3(.65, .83, .95), ringTint * band(inside, 3.45, 1.8) * (1.0 - lowerFeed));
        rgb = mix(rgb, white, reflectivity * band(inside, 5.5, 1.04));
        rgb = mix(rgb, ice, .30 * band(inside, 8.0, 2.7) * (1.0 - lowerFeed));
        rgb = mix(rgb, vec3(.32, .62, .53), .18 * lowerFeed * band(inside, 2.7, 3.1));
        rgb = mix(rgb, white, (.63 + .08 * top - .41 * lowerFeed) * band(inside, 1.08, .85));
      } else {
        float rimDepth = large ? .94 : finish == glassSearch ? .71 : .65;
        float rimWidth = large ? .85 : finish == glassSearch ? .74 : .56;
        float veinDepth = finish == glassRail ? 6.90 : large ? 5.93 : 2.95;
        float outer = band(inside, rimDepth, rimWidth);
        float inner = band(inside, veinDepth, large ? .82 : .62);
        float lip = band(inside, large ? 8.0 : 4.5, large ? 2.2 : 1.2);
        vec3 rimColor = white;
        if (finish == glassSearch) {
          rimColor = mix(white, vec3(.81, .995, 1.0), bottom * (1.0 - .62 * band(uv.x, .77, .24)));
          rgb = mix(rgb, vec3(.15, .55, .80), bottom * .30 * band(inside, 1.43, .58));
          reflectivity += .155 * bottom - .045 * top * band(uv.x, .28, .14);
        }
        if (finish == glassFeature || finish == glassFeatureImage) reflectivity += .21 + .10 * top;
        if (finish == glassSelection || finish == glassComposeButton) reflectivity += .20 * top + .13 * bottom;
        rgb = mix(rgb, vec3(.11, .59, .86), darkLine * (large ? .18 : .11));
        rgb = mix(rgb, ice, inner * (large ? .66 : finish == glassSearch ? .14 : .26) * (reflectivity + .12));
        rgb = mix(rgb, white, lip * (large ? .15 : .09) * (reflectivity + .18));
        rgb = mix(rgb, rimColor, clamp(outer * reflectivity, 0.0, .99));
      }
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
