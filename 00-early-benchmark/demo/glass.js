import * as THREE from './vendor/three/three.module.js';

const materials = {
  shell: { bevel: 8.5, bend: 13, milk: .055, blur: 1.7, finish: 2, opacity: 1 },
  nav: { bevel: 7.5, bend: 15, milk: .02, blur: 2.6, finish: 3, opacity: 1 },
  composer: { bevel: 6.5, bend: 9.5, milk: .90, blur: 13, finish: 6, opacity: 1 },
  milk: { bevel: 6.3, bend: 9.5, milk: .85, blur: 13, finish: 4, opacity: 1 },
  side: { bevel: 6.7, bend: 10, milk: .75, blur: 16, finish: 4, opacity: 1 },
  feature: { bevel: 4.7, bend: 7, milk: .53, blur: 4, finish: 5, opacity: .57 },
  footer: { bevel: 5.7, bend: 12, milk: .12, blur: 1.8, finish: 3, opacity: 1 },
  button: { bevel: 3.5, bend: 8, milk: .18, blur: 1, finish: 1, opacity: .82 },
  search: { bevel: 5.3, bend: 13, milk: 0, blur: 0, finish: 0, opacity: 1 },
};

const vertexShader = /* glsl */ `
  varying vec2 paneUV;
  void main() {
    paneUV = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform sampler2D wallpaper;
  uniform vec2 stageSize;
  uniform vec2 coverSize;
  uniform vec2 origin;
  uniform vec2 size;
  uniform float radius;
  uniform float bevel;
  uniform float bend;
  uniform float milk;
  uniform float haze;
  uniform float finish;
  uniform float opacity;
  uniform float checks;
  varying vec2 paneUV;

  vec3 sampleWallpaper(vec2 point) {
    vec2 uv = (point - stageSize * .5) / coverSize + .5;
    return texture2D(wallpaper, vec2(uv.x, 1. - uv.y)).rgb;
  }

  float square(float value) { return value * value; }

  float reflection(vec2 at, vec2 spread, vec2 position) {
    vec2 delta = (position - at) / spread;
    return exp(-dot(delta, delta));
  }

  void main() {
    vec2 p = vec2(paneUV.x, 1. - paneUV.y);
    vec2 local = (p - .5) * size;
    vec2 corner = abs(local) - (size * .5 - vec2(radius));
    vec2 roundPart = max(corner, vec2(0.));
    float sd = length(roundPart) + min(max(corner.x, corner.y), 0.) - radius;
    float coverage = 1. - smoothstep(-.65, .15, sd);
    if (coverage <= 0.) discard;

    vec2 axis = corner.x > corner.y ? vec2(1., 0.) : vec2(0., 1.);
    vec2 normal = (length(roundPart) > .001 ? normalize(roundPart) : axis) * sign(local);
    float depth = max(-sd, 0.);
    float edge = exp(-depth / bevel);
    float displacement = bend * edge * smoothstep(.1, 2.7, depth);
    vec2 through = origin + p * size - normal * displacement;
    vec3 color = sampleWallpaper(through);

    if (haze > 0.) {
      vec2 blur = vec2(haze, 0.);
      vec2 diagonal = vec2(haze * .72);
      color = color * .24
        + .12 * (sampleWallpaper(through + blur) + sampleWallpaper(through - blur)
                 + sampleWallpaper(through + blur.yx) + sampleWallpaper(through - blur.yx))
        + .07 * (sampleWallpaper(through + diagonal) + sampleWallpaper(through - diagonal)
                 + sampleWallpaper(through + vec2(-diagonal.x, diagonal.y))
                 + sampleWallpaper(through + vec2(diagonal.x, -diagonal.y)));
    }
    vec3 ice = mix(vec3(.955, .971, .997), vec3(.84, .936, .966), p.y);
    float density = milk;
    if (finish > 3.5 && finish < 4.5) {
      density -= .17 * smoothstep(.54, 1., p.y);
      ice = mix(ice, vec3(.95, .985, .995), .15 * (1. - p.x));
    }
    if (finish > 5.5) {
      ice = mix(vec3(.965, .982, 1.), vec3(.895, .952, .993), p.y);
    }
    color = mix(color, ice, density);

    float light = .5 + .5 * dot(normal, normalize(vec2(-.69, -.72)));
    float outer = exp(-square((depth - .83) / .83));
    float inner = exp(-square((depth - 2.9) / .65));
    float trough = exp(-square((depth - 1.85) / .43));
    color *= 1. - trough * (.075 + .07 * (1. - light));
    color = mix(color, vec3(.93, .98, 1.), outer * (.51 + .40 * light));
    color = mix(color, vec3(.79, .94, 1.), inner * (.32 + .19 * (1. - light)));

    if (finish < .5) {
      float topLeft = reflection(vec2(.015, -.02), vec2(.26, .62), p);
      float rightBottom = reflection(vec2(1.05, 1.14), vec2(.47, .58), p);
      float lowerReflection = reflection(vec2(.48, 1.02), vec2(.78, .35), p);
      color = mix(color, vec3(.10, .63, .91), .23 * (1. - checks));
      color = mix(color, vec3(.80, .94, 1.), .58 * topLeft + .40 * rightBottom);
      float bevelShine = edge * (.075 + .14 * topLeft + .15 * rightBottom)
        + lowerReflection * .10;
      color = mix(color, vec3(.85, .98, 1.), bevelShine);
    } else {
      float topLight = reflection(vec2(.12, -.03), vec2(.94, .11), p);
      float edgeLight = edge * (.12 + .16 * light);
      color = mix(color, vec3(.87, .97, 1.), topLight * .13 + edgeLight);

      if (finish > 1.5 && finish < 2.5) {
        float crown = reflection(vec2(.50, 0.), vec2(.137, .049), p);
        float cornerGlow = reflection(vec2(.98, .015), vec2(.037, .062), p);
        float blueWash = reflection(vec2(.37, .032), vec2(.46, .10), p);
        color = mix(color, vec3(.035, .60, .87), blueWash * .44 * (1. - checks));
        color = mix(color, vec3(.90, .984, 1.), crown * .94 + cornerGlow * .37);
      } else if (finish > 2.5 && finish < 3.5) {
        float crown = reflection(vec2(.24, -.02), vec2(.98, .145), p);
        float bottom = reflection(vec2(.90, 1.), vec2(.5, .11), p);
        if (size.y > 160.) {
          float blueWash = reflection(vec2(.2, .39), vec2(.88, .54), p);
          color = mix(color, vec3(.01, .59, .85), blueWash * .26 * (1. - checks));
        }
        color = mix(color, vec3(.86, .98, 1.), crown * .56 + bottom * .24);
      } else if (finish > 3.5) {
        float sheen = reflection(vec2(.23, .25), vec2(.63, .58), p);
        float icyEdge = exp(-depth / (bevel * .63));
        float innerBevel = exp(-square((depth - 4.8) / 1.8));
        color = mix(color, vec3(.98, .985, 1.), sheen * .16 + icyEdge * .28 + innerBevel * .45);
        float shadowLine = exp(-square((depth - 2.8) / .9));
        color = mix(color, vec3(.44, .71, .91), shadowLine * (.22 + .14 * (1. - light)));
      }
    }

    gl_FragColor = vec4(color, opacity * coverage);
  }
`;

export function createGlass(scene) {
  const canvas = scene.querySelector('canvas');
  const context = canvas.getContext('webgl2', { alpha: true, antialias: false });
  if (!context) throw new Error('WebGL 2 is unavailable.');
  const renderer = new THREE.WebGLRenderer({ canvas, context, alpha: true, antialias: false });
  renderer.setClearColor(0x000000, 0);

  const world = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(0, 1, 0, -1, .1, 10);
  camera.position.z = 1;
  const geometry = new THREE.PlaneGeometry(1, 1);
  const stageSize = new THREE.Vector2();
  const coverSize = new THREE.Vector2();
  const textureLoader = new THREE.TextureLoader();
  const backgrounds = new Map();
  const panes = Array.from(scene.querySelectorAll('[data-glass]'), (element, order) => {
    const glass = materials[element.dataset.glass];
    const uniforms = {
      wallpaper: { value: null }, stageSize: { value: stageSize }, coverSize: { value: coverSize },
      origin: { value: new THREE.Vector2() }, size: { value: new THREE.Vector2() },
      radius: { value: 0 }, bevel: { value: glass.bevel }, bend: { value: glass.bend },
      milk: { value: glass.milk }, haze: { value: glass.blur },
      finish: { value: glass.finish }, opacity: { value: glass.opacity }, checks: { value: 0 },
    };
    const material = new THREE.ShaderMaterial({
      uniforms, vertexShader, fragmentShader, transparent: true, depthTest: false, depthWrite: false,
    });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.renderOrder = order;
    world.add(mesh);
    return { element, mesh, uniforms, glass };
  });

  let activeTexture;
  let activeBackground;
  let request = 0;
  let renderFrame;

  function draw() {
    if (!activeTexture) return;
    const rect = scene.getBoundingClientRect();
    stageSize.set(rect.width, rect.height);
    const ratio = Math.max(rect.width / activeTexture.image.width, rect.height / activeTexture.image.height);
    coverSize.set(activeTexture.image.width * ratio, activeTexture.image.height * ratio);
    const pixelRatio = Math.min(devicePixelRatio, 2, 4096 / Math.max(rect.width, rect.height));
    renderer.setPixelRatio(pixelRatio);
    renderer.setSize(rect.width, rect.height, false);
    camera.right = rect.width;
    camera.bottom = -rect.height;
    camera.updateProjectionMatrix();

    for (const { element, mesh, uniforms, glass } of panes) {
      const box = element.getBoundingClientRect();
      mesh.visible = box.width > 0 && box.height > 0;
      if (!mesh.visible) continue;
      const x = box.left - rect.left;
      const y = box.top - rect.top;
      const unit = parseFloat(getComputedStyle(element).borderTopLeftRadius);
      const scale = Math.max(.75, Math.min(1.33, rect.width / 1535));
      uniforms.wallpaper.value = activeTexture;
      uniforms.origin.value.set(x, y);
      uniforms.size.value.set(box.width, box.height);
      uniforms.radius.value = Math.min(unit, box.width / 2, box.height / 2);
      uniforms.bevel.value = glass.bevel * scale;
      uniforms.bend.value = glass.bend * scale;
      uniforms.haze.value = glass.blur * scale;
      uniforms.checks.value = Number(activeBackground === 'checkerboard');
      mesh.position.set(x + box.width / 2, -(y + box.height / 2), 0);
      mesh.scale.set(box.width, box.height, 1);
    }
    renderer.render(world, camera);
  }

  new ResizeObserver(() => {
    cancelAnimationFrame(renderFrame);
    renderFrame = requestAnimationFrame(draw);
  }).observe(scene);
  canvas.addEventListener('webglcontextrestored', draw);

  return {
    async paint(background) {
      const update = ++request;
      if (!backgrounds.has(background)) {
        const path = background === 'checkerboard' ? 'checkerboard.png' : 'aero-bg.png';
        backgrounds.set(background, textureLoader.loadAsync(`./assets/${path}`));
      }
      const texture = await backgrounds.get(background);
      if (update !== request) return;
      activeTexture = texture;
      activeBackground = background;
      draw();
    },
  };
}
