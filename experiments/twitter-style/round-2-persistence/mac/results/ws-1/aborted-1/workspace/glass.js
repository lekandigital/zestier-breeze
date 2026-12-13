import * as THREE from './vendor/three-0.180.0/build/three.module.js'
import { vertex, backdrop, surface } from './glass-shaders.js'
import { drawOrnaments } from './ornaments.js'

const WIDTH = 1535
const HEIGHT = 1024
const params = new URLSearchParams(location.search)
const checker = params.get('bg') === 'checker'
const imagePath = checker ? 'assets/checkerboard.png' : 'assets/wallpaper.png'
const desktop = document.querySelector('#desktop')

// Each layer samples the complete image from the layer below it.
// Within a layer, panes only intersect at their outer shadows.
const profiles = {
  shell:          { id: 1, layer: 0, bevel: 25, roughness: 2.2, shadow: 0.10 },
  sidebar:        { id: 2, layer: 0, bevel: 21, roughness: 3.1, shadow: 0.13 },
  profile:        { id: 3, layer: 0, bevel: 16, roughness: 5.8, shadow: 0.16 },
  search:         { id: 4, layer: 1, bevel: 9, roughness: 2.4, shadow: 0.12 },
  gear:           { id: 5, layer: 1, bevel: 10, roughness: 2.0, shadow: 0.16 },
  composer:       { id: 6, layer: 1, bevel: 15, roughness: 6.0, shadow: 0.17 },
  feed:           { id: 7, layer: 1, bevel: 16, roughness: 7.0, shadow: 0.14 },
  trends:         { id: 8, layer: 1, bevel: 18, roughness: 5.0, shadow: 0.18 },
  tray:           { id: 9, layer: 1, bevel: 12, roughness: 4.5, shadow: 0.13 },
  selected:       { id: 10, layer: 1, bevel: 11, roughness: 2.0, shadow: 0.13 },
  compose:        { id: 11, layer: 1, bevel: 11, roughness: 2.0, shadow: 0.25 },
  badge:          { id: 12, layer: 1, bevel: 5, roughness: 1.5, shadow: 0.23 },
  preview:        { id: 13, layer: 2, bevel: 14, roughness: 4.5, shadow: 0.09 },
  previewTile:    { id: 14, layer: 3, bevel: 6, roughness: 2.2, shadow: 0.05 },
  globe:          { id: 15, layer: 2, bevel: 6, roughness: 2.0, shadow: 0.005 },
  submit:         { id: 16, layer: 2, bevel: 6, roughness: 2.0, shadow: 0.065 },
  avatar:         { id: 17, layer: 2, bevel: 3, roughness: 2.0, shadow: 0.00 },
  profileAvatar:  { id: 18, layer: 1, bevel: 6, roughness: 2.0, shadow: 0.17 },
  down:           { id: 19, layer: 2, bevel: 6, roughness: 2.0, shadow: 0.11 },
}
profiles['preview-tile'] = profiles.previewTile
profiles['profile-avatar'] = profiles.profileAvatar

function fitDesktop() {
  const scale = Math.min(innerWidth / WIDTH, innerHeight / HEIGHT)
  desktop.style.setProperty('--desktop-scale', scale)
}

function useFallback() {
  document.body.classList.remove('webgl-glass')
  document.body.classList.add('css-glass')
}

function createCanvas(id) {
  const canvas = document.createElement('canvas')
  canvas.id = id
  canvas.width = WIDTH
  canvas.height = HEIGHT
  canvas.setAttribute('aria-hidden', 'true')
  desktop.prepend(canvas)
  return canvas
}

function initializeOptics(picture) {
  const canvas = createCanvas('optics')
  const context = canvas.getContext('webgl2', { alpha: false, antialias: false })
  if (!context) return false

  const renderer = new THREE.WebGLRenderer({ canvas, context, alpha: false, antialias: false })
  renderer.setSize(WIDTH, HEIGHT, false)
  renderer.autoClear = false

  const wallpaper = new THREE.Texture(picture)
  wallpaper.needsUpdate = true
  wallpaper.minFilter = THREE.LinearFilter
  wallpaper.generateMipmaps = false

  const camera = new THREE.Camera()
  const quad = new THREE.PlaneGeometry(1, 1)
  const sceneFor = () => new THREE.Scene()
  const backgroundScene = sceneFor()
  const backgroundMaterial = new THREE.RawShaderMaterial({
    glslVersion: THREE.GLSL3,
    vertexShader: vertex,
    fragmentShader: backdrop,
    depthTest: false,
    depthWrite: false,
    uniforms: {
      uRect: { value: new THREE.Vector4(0, 0, WIDTH, HEIGHT) },
      uSource: { value: wallpaper },
      uGrade: { value: !checker },
    },
  })
  function addQuad(scene, material) {
    const mesh = new THREE.Mesh(quad, material)
    mesh.frustumCulled = false
    scene.add(mesh)
  }
  addQuad(backgroundScene, backgroundMaterial)

  const stages = Array.from({ length: 4 }, sceneFor)
  const desktopRect = desktop.getBoundingClientRect()
  const scale = desktopRect.width / WIDTH
  const padding = 12

  for (const pane of desktop.querySelectorAll('[data-glass]')) {
    const profile = profiles[pane.dataset.glass]
    if (!profile) continue
    const rect = pane.getBoundingClientRect()
    if (rect.width === 0 || rect.height === 0) continue
    const bounds = new THREE.Vector4(
      (rect.left - desktopRect.left) / scale,
      (rect.top - desktopRect.top) / scale,
      rect.width / scale,
      rect.height / scale,
    )
    const radius = parseFloat(getComputedStyle(pane).borderTopLeftRadius)
    const material = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3,
      vertexShader: vertex,
      fragmentShader: surface,
      transparent: true,
      depthTest: false,
      depthWrite: false,
      uniforms: {
        uRect: { value: new THREE.Vector4(bounds.x - padding, bounds.y - padding,
          bounds.z + padding * 2, bounds.w + padding * 2) },
        uBounds: { value: bounds },
        uRadius: { value: radius },
        uSource: { value: null },
        uKind: { value: profile.id },
        uBevel: { value: profile.bevel },
        uRoughness: { value: profile.roughness },
        uShadow: { value: profile.shadow },
        uChecker: { value: checker },
      },
    })
    addQuad(stages[profile.layer], material)
  }

  const targets = Array.from({ length: 2 }, () => new THREE.WebGLRenderTarget(WIDTH, HEIGHT, {
    depthBuffer: false,
    stencilBuffer: false,
    minFilter: THREE.LinearFilter,
    magFilter: THREE.LinearFilter,
  }))

  renderer.setRenderTarget(targets[0])
  renderer.render(backgroundScene, camera)
  backgroundMaterial.uniforms.uGrade.value = false

  stages.forEach((stage, index) => {
    const input = targets[index % 2]
    const output = index === stages.length - 1 ? null : targets[(index + 1) % 2]
    backgroundMaterial.uniforms.uSource.value = input.texture
    renderer.setRenderTarget(output)
    renderer.render(backgroundScene, camera)
    for (const mesh of stage.children) mesh.material.uniforms.uSource.value = input.texture
    renderer.render(stage, camera)
  })

  canvas.addEventListener('webglcontextlost', useFallback)
  document.body.classList.remove('css-glass')
  document.body.classList.add('webgl-glass')
  return true
}

async function start() {
  document.documentElement.dataset.background = checker ? 'checker' : 'wallpaper'
  fitDesktop()
  addEventListener('resize', fitDesktop)
  useFallback()
  const picture = new Image()
  picture.src = imagePath
  await picture.decode()
  if (!checker) drawOrnaments(createCanvas('ornaments'))

  if (params.get('glass') !== 'css') {
    try {
      initializeOptics(picture)
    } catch (error) {
      console.warn('Glass renderer unavailable.', error)
      useFallback()
    }
  }
  window.benchReady = true
}

start()
