import * as THREE from './vendor/three/three.module.js';

const materials = {
  shell: { bevel: 8.5, bend: 13, milk: .12, blur: 1.7, finish: 2, opacity: 1 },
  nav: { bevel: 7.5, bend: 15, milk: .045, blur: 1.1, finish: 3, opacity: 1 },
  milk: { bevel: 5.8, bend: 9.5, milk: .76, blur: 8, finish: 4, opacity: 1 },
  side: { bevel: 6.7, bend: 10, milk: .60, blur: 7, finish: 4, opacity: 1 },
  feature: { bevel: 4.7, bend: 7, milk: .53, blur: 4, finish: 5, opacity: .57 },
  footer: { bevel: 5.7, bend: 12, milk: .12, blur: 1.8, finish: 3, opacity: 1 },
  button: { bevel: 3.5, bend: 8, milk: .18, blur: 1, finish: 1, opacity: .82 },
  search: { bevel: 4.7, bend: 13, milk: 0, blur: 0, finish: 0, opacity: 1 },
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
      color = color * .30
        + .175 * (sampleWallpaper(through + blur) + sampleWallpaper(through - blur)
                  + sampleWallpaper(through + blur.yx) + sampleWallpaper(through - blur.yx));
    }
    vec3 ice = mix(vec3(.92, .965, 1.), vec3(.76, .9, .98), p.y);
    color = mix(color, ice, milk);

    float light = .5 + .5 * dot(normal, normalize(vec2(-.69, -.72)));
    float outer = exp(-pow((depth - .74) / .62, 2.));
    float inner = exp(-pow((depth - 2.85) / .65, 2.));
    float trough = exp(-pow((depth - 1.85) / .43, 2.));
    color *= 1. - trough * (.12 + .10 * (1. - light));
    color = mix(color, vec3(.93, .98, 1.), outer * (.36 + .48 * light));
    color = mix(color, vec3(.79, .94, 1.), inner * (.25 + .19 * (1. - light)));

    if (finish < .5) {
      float topLeft = reflection(vec2(.02, -.07), vec2(.23, .55), p);
      float rightBottom = reflection(vec2(1., 1.13), vec2(.34, .51), p);
      color = mix(color, vec3(.11, .52, .8), .095 * (1. - checks));
      color = mix(color, vec3(.85, .96, 1.), .52 * topLeft + .48 * rightBottom);
      float bevelShine = edge * (.07 + .15 * topLeft + .19 * rightBottom);
      color = mix(color, vec3(.85, .98, 1.), bevelShine);
    } else {
      float topLight = reflection(vec2(.12, -.03), vec2(.94, .11), p);
      float edgeLight = edge * (.12 + .16 * light);
      color = mix(color, vec3(.87, .97, 1.), topLight * .29 + edgeLight);

      if (finish > 1.5 && finish < 2.5) {
        float crown = reflection(vec2(.50, 0.), vec2(.25, .087), p);
        float cornerGlow = reflection(vec2(.98, .015), vec2(.045, .074), p);
        color = mix(color, vec3(.88, .97, 1.), crown * .75 + cornerGlow * .44);
      } else if (finish > 2.5 && finish < 3.5) {
        float crown = reflection(vec2(.24, -.02), vec2(.98, .145), p);
        float bottom = reflection(vec2(.90, 1.), vec2(.5, .11), p);
        color = mix(color, vec3(.86, .98, 1.), crown * .53 + bottom * .24);
      } else if (finish > 3.5) {
        float sheen = reflection(vec2(.23, .25), vec2(.63, .58), p);
        float icyEdge = exp(-depth / (bevel * .63));
        color = mix(color, vec3(.98, .985, 1.), sheen * .22 + icyEdge * .39);
      }
    }

    gl_FragColor = vec4(color, opacity * coverage);
  }
`;

export function createGlass(scene) {
  const canvas = scene.querySelector('canvas');
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false });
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
