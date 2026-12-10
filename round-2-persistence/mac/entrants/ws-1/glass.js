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
    float leftEdge = band(p.x, 401.0, 37.0);
    float rightEdge = band(p.x, 1454.0, 35.0);
    float topEdge = band(p.y, 98.0, 48.0);
    if (!checker) {
      rgb = mix(rgb, vec3(.025, .39, .80), .39 * (1.0 - smoothstep(65.0, 450.0, p.y)));
    }
    rgb = mix(rgb, vec3(.47, .79, .96),
      .26 * leftEdge + .16 * rightEdge + .20 * topEdge);
    rgb = mix(rgb, vec3(.16, .72, .97), .33 * lobe(p, vec2(649.0, 24.0), vec2(258.0, 66.0)));
    rgb = mix(rgb, white, .96 * lobe(p, vec2(934.0, 32.0), vec2(169.0, 42.0)));
    rgb = mix(rgb, vec3(.91, .91, 1.0), .68 * lobe(p, vec2(1470.0, 37.0), vec2(37.0, 44.0)));
    return rgb;
  }

  vec3 frost(vec3 rgb, vec2 p, vec2 uv, int kind) {
    if (kind == 7) {
      float falls = smoothstep(.66, .92, uv.x) * smoothstep(.43, .96, uv.y);
      float haze = .91 - .13 * falls;
      float light = lobe(p, vec2(949.0, 122.0), vec2(105.0, 78.0));
      vec3 pigment = mix(vec3(.94, .965, .985), vec3(.89, .955, .997), falls);
      return mix(mix(rgb, pigment, haze), white, light * .64);
    }
    if (kind == 8) {
      float sky = 1.0 - smoothstep(460.0, 848.0, p.y);
      float grass = smoothstep(793.0, 994.0, p.y);
      float cool = lobe(uv, vec2(.85, .27), vec2(.28, .42)) * sky;
      float opacity = .90 - .15 * cool - .23 * grass;
      vec3 pigment = mix(vec3(.918, .963, .99), vec3(.965, .98, .994), sky);
      pigment = mix(pigment, vec3(.805, .929, .985), .35 * cool);
      pigment = mix(pigment, vec3(.875, .973, 1.0), grass);
      return mix(rgb, pigment, opacity);
    }
    float warmth = smoothstep(325.0, 735.0, p.y);
    float side = band(uv.x, 0.0, .23) + .72 * band(uv.x, 1.0, .12);
    float top = band(uv.y, 0.0, .19);
    float grass = smoothstep(730.0, 837.0, p.y);
    float opacity = .66 + .21 * warmth + .10 * min(side, 1.0) + .13 * top - .16 * grass;
    vec3 pigment = mix(vec3(.785, .896, .973), vec3(.884, .951, .982), warmth);
    pigment = mix(pigment, ice, grass * .36);
    return mix(rgb, pigment, opacity);
  }

  void main() {
    if (finish == 0) {
      fragColor = vec4(landscape(point, 0.0), 1.0);
      return;
    }

    vec2 halfSize = rect.zw * .5;
    vec2 centered = point - rect.xy - halfSize;
    vec2 uv = (point - rect.xy) / rect.zw;
    float sdf = distanceToRim(centered, halfSize, radius);
    float inside = -sdf;
    float aa = max(fwidth(sdf) * .65, .50);
    float coverage = 1.0 - smoothstep(-aa, aa, sdf);
    bool frosted = finish >= 7 && finish <= 9;
    bool simple = finish == 17;
    bool large = finish <= 4 || frosted;
    float shadowStrength = frosted ? .20 : large ? .20 : .24;
    float shadowWidth = large ? 4.5 : 2.6;
    float displacedShadow = distanceToRim(centered - vec2(0.0, large ? 2.2 : 1.5), halfSize, radius);
    float shadow = shadowStrength * gaussian(max(displacedShadow, 0.0) / shadowWidth);
    vec3 shade = vec3(.013, .16, .25);
    if (sdf > aa) {
      fragColor = vec4(shade, simple ? 0.0 : shadow);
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
    float bowl = (finish == 2 || finish == 1) ? 3.0 : finish == 5 ? 1.3 : .3;
    vec2 source = point - normal * displacement + (uv - .5) * bowl;
    if (finish == 2 && !checker) {
      source.y += 3.0 * (uv.y - .35);
      source.x -= 8.0 * sin(uv.y * 3.14);
    }
    float blur = checker ? 0.0 : large ? 1.25 : .5;
    if (frosted) blur = checker ? 2.0 : 3.6;
    if (finish == 3 || finish == 4) blur = checker ? .0 : 3.1;
    vec3 rgb = landscape(source, blur);
    if (finish == 1 || finish == 4 || (finish >= 5 && finish <= 11) || finish == 15 || finish == 16 || finish == 19) {
      rgb = shell(rgb, source);
    }

    if (finish == 2) {
      float sky = 1.0 - smoothstep(.70, .99, uv.y);
      if (!checker) {
        rgb = mix(rgb, rgb * vec3(.35, .97, 1.04), .61 * sky);
        rgb = mix(rgb, vec3(.015, .59, .86), .35 * sky);
      }
      float canopy = .62 * band(uv.y, -.008, .095);
      float sides = .22 * band(uv.x, .014, .12) + .15 * band(uv.x, .99, .12);
      rgb = mix(rgb, vec3(.84, .95, 1.0), canopy);
      rgb = mix(rgb, ice, sides + .25 * band(uv.y, .98, .065));
      rgb = mix(rgb, white, .26 * lobe(uv, vec2(.966, .043), vec2(.075, .055)));
    }
    if (finish == 3 || finish == 4) {
      rgb = mix(rgb, vec3(.51, .77, .73), finish == 3 ? .24 : .27);
      rgb = mix(rgb, vec3(.93, .99, .93), .45 * lobe(uv, vec2(.03, .08), vec2(.26, .58)));
      rgb = mix(rgb, ice, .16 * band(uv.y, .97, .15) + .09 * band(uv.x, .99, .10));
    }
    if (finish == 5) {
      if (!checker) {
        rgb = mix(rgb, vec3(.013, .409, .79), .39);
        rgb = mix(rgb, vec3(.02, .33, .75), .13 * band(uv.y, .51, .38));
      }
      float northwest = lobe(uv, vec2(.025, .085), vec2(.215, .64));
      float southeast = lobe(uv, vec2(.945, .962), vec2(.245, .55));
      rgb = mix(rgb, vec3(.78, .90, 1.0), .38 * northwest);
      rgb = mix(rgb, vec3(.69, .90, .99), .52 * southeast + .19 * band(uv.y, .93, .12));
      rgb = mix(rgb, vec3(.30, .65, .93), .13 * band(uv.y, .085, .12));
    }
    if (finish == 6) {
      rgb = mix(rgb, vec3(.16, .49, .84), .51);
      rgb = mix(rgb, white, .40 * lobe(uv, vec2(.31, .03), vec2(.67, .32)));
      rgb = mix(rgb, ice, .25 * band(uv.y, .86, .22));
    }
    if (frosted) {
      rgb = frost(rgb, point, uv, finish);
    }
    if (finish == 10) {
      rgb = mix(rgb, vec3(.58, .818, .925), .78);
      rgb = mix(rgb, vec3(.88, .95, .98), .39 * band(uv.y, 0.0, .27));
      rgb = mix(rgb, white, .48 * lobe(uv, vec2(.90, .13), vec2(.078, .15)));
    }
    if (finish == 11) {
      rgb = mix(rgb, mix(vec3(.63, .82, .93), vec3(.82, .90, .96), 1.0 - uv.y), .87);
    }
    if (finish == 12 || finish == 13) {
      bool bright = finish == 13;
      vec3 upper = bright ? vec3(.23, .70, .94) : vec3(.10, .62, 1.0);
      vec3 lower = bright ? vec3(.00, .48, .79) : vec3(.00, .31, .87);
      rgb = mix(upper, lower, smoothstep(.13, .78, uv.y));
      rgb = mix(rgb, bright ? vec3(.00, .72, .95) : vec3(.24, .30, .97), .60 * smoothstep(.60, 1.1, uv.x));
      float sweep = .55 * band(uv.y + .40 * uv.x, .175, .17);
      rgb = mix(rgb, vec3(.87, .95, 1.0), sweep);
      rgb = mix(rgb, vec3(.00, .81, 1.0), .46 * band(uv.y, .96, .15));
    }
    if (finish == 14 || finish == 16) {
      float depth = smoothstep(.1, .8, uv.y);
      vec3 upper = finish == 14 ? vec3(.34, .68, .98) : vec3(.66, .85, 1.0);
      vec3 lower = finish == 14 ? vec3(.105, .50, .92) : vec3(.53, .71, .95);
      rgb = mix(upper, lower, depth);
    }
    if (finish == 15) {
      rgb = mix(vec3(.95, .975, .995), vec3(.84, .90, .97), uv.y);
    }
    if (simple) {
      vec3 skin = mix(vec3(.85, .92, .965), vec3(.72, .86, .95), smoothstep(290.0, 605.0, point.y));
      rgb = mix(vec3(.96, .98, 1.0), skin, .82);
      rgb = mix(rgb, vec3(.44, .67, .90), .58 * band(inside, .48, .61));
    }
    if (finish == 18 || finish == 19) {
      rgb = mix(rgb, vec3(.74, .89, .86), finish == 18 ? .42 : .79);
      rgb = mix(rgb, white, .48 * lobe(uv, vec2(.28, .12), vec2(.62, .44)));
    }

    if (!simple) {
      float beam = dot(normal, vec2(-.31, -.57));
      float corner = abs(normal.x * normal.y) * 2.0;
      float reflectivity = .56 + .25 * beam + .20 * corner;
      float darkLine = band(inside, large ? 2.9 : 1.90, large ? 1.25 : .52);
      if (finish == 5) {
        float top = smoothstep(.22, .90, -normal.y);
        float bottom = smoothstep(.2, .9, normal.y);
        reflectivity = .67 + top * (.24 * band(uv.x, .27, .24) - .24 * band(uv.x, .72, .16));
        reflectivity += .21 * bottom * band(uv.x, .80, .23);
        reflectivity += .13 * corner;
      }
      if (frosted) {
        rgb = mix(rgb, vec3(.66, .84, .97), .43 * band(inside, 3.3, 2.2));
        rgb = mix(rgb, white, .91 * band(inside, 5.5, 1.6));
        rgb = mix(rgb, ice, .46 * band(inside, 8.2, 3.3));
        rgb = mix(rgb, white, (.78 + .15 * beam) * band(inside, .8, 1.12));
      } else {
        float outer = band(inside, .60, .52);
        float inner = band(inside, large ? 5.65 : 2.95, large ? .86 : .60);
        float lip = band(inside, large ? 7.3 : 4.5, large ? 2.2 : 1.4);
        rgb = mix(rgb, vec3(.11, .59, .86), darkLine * (large ? .25 : .24));
        rgb = mix(rgb, ice, inner * (large ? .48 : .27) * (reflectivity + .12));
        rgb = mix(rgb, white, lip * (large ? .13 : .08) * (reflectivity + .18));
        rgb = mix(rgb, white, clamp(outer * reflectivity, 0.0, .98));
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
