import { BODY } from './body.js';
import { RIMS } from './rims.js';
import { BUBS } from './bubbles.js';

// Glass materials. Every glass surface on the page is drawn by the same shader
// (js/glass-webgl.js); these tables are its per-surface parameters.
// Distances are stage pixels (the 1535 x 1024 mockup), colours are 0..1 sRGB.
//
// What you see through a surface:
//   blur      backdrop blur: 0 sharp, 1 ~2px, 2 ~6px, 3 ~16px, 4 ~40px (fractional = mix)
//   bevel     width of the rounded edge; refraction + specular live inside it
//   refr      how far (px) the backdrop is pulled in at the very edge (the bend)
//   refrPow   falloff of that pull across the bevel
//   lens      whole-body magnification (cylindrical-lens look on pills)
//   chroma    colour dispersion of the refracted sample
// The body (from body.js):  colour = T * seen-through + light field(x, y)
//   T is the transmission, the light field is the scattered light in the glass.
// On top of the body:
//   edgeGlow  [top, bottom, width, sides]  light caught just inside the rim
//   rimO      outer rim line  [top, bottom, sides, width]
//   rimI      inner rim line  [top, bottom, sides, inset]; rimIW = its width
//   ring      darker seam either side of the rim lines (crisp etched look)
//   outline   [dark alpha, width, glow alpha, glow sigma] just outside the shape
//   spec      [intensity, shininess, light x, light y]  bevel specular
//   spots     up to 4 [x, y, radius, intensity] soft highlights (stage px)
// Surfaces without a body field can use the simple frost / fill gradients.

export const DEFAULTS = {
  blur: 0, bevel: 10, refr: 6, refrPow: 2, lens: 0, chroma: 0,
  tint: [1, 1, 1], sat: 1, bright: 1,
  frostTop: [1, 1, 1, 0], frostBot: [1, 1, 1, 0],
  fillTop: [0, 0, 0, 0], fillMid: [0, 0, 0, 0], fillBot: [0, 0, 0, 0], fillMidPos: 0.5,
  gloss: [0, 0.5, 1, 0], glossColor: [1, 1, 1],
  edgeGlow: [0, 0, 6, 0], edgeColor: [1, 1, 1],
  rimO: [0.85, 0.85, 0.85, 1], rimI: [0.6, 0.6, 0.6, 6], rimIW: 1, rimColor: [1, 1, 1],
  ring: 0, band: [0, 0, 0],
  outline: [0.1, 1, 0, 8], outlineColor: [0, 0.12, 0.35], glowColor: [0.8, 0.92, 1],
  spec: [0, 30, -0.4, -0.9],
  spots: [], spotColor: [1, 1, 1],
  shape: 0,
  T: [1, 1, 1], grid: null, rim: null,
};

export const MATERIALS = {
  // ---- outer frames ------------------------------------------------------
  sidebar: {
    blur: 0.6, bevel: 12, refr: 7, refrPow: 2.2,
    rimO: [0.72, 0.35, 0.72, 1.6], band: [0.35, 0.0, 0.5],
    rimI: [0.66, 0.33, 0.55, 6], rimIW: 1.5,
    outline: [0.2, 1, 0, 8],
    spec: [0.35, 24, 0.6, -0.8],
  },
  window: {
    blur: 1.0, bevel: 12, refr: 6, refrPow: 2.2,
    rimO: [0.62, 0.3, 0.2, 1.6], band: [0.17, 0.27, 0.05],
    rimI: [0.25, 0.05, 0.15, 5], rimIW: 1.5,
    outline: [0.12, 1, 0, 8],
    spec: [0.35, 24, 0.6, -0.8],
  },
  account: {
    blur: 3.0, bevel: 10, refr: 6, refrPow: 2,
    rimO: [0.95, 0.6, 0.38, 1.5], band: [0, 0, 0],
    rimI: [0.6, 0.4, 0.22, 5], rimIW: 1.5,
    outline: [0.15, 1, 0, 8], outlineColor: [0, 0.15, 0.05],
    spec: [0.35, 24, 0.6, -0.8],
  },

  // ---- panels inside the window -------------------------------------------
  compose: {
    blur: 2.5, bevel: 8, refr: 4,
    rimO: [0.4, 0.1, 0.58, 1.7], band: [0.45, 0.05, 0.33],
    rimI: [0.55, 0.15, 0.32, 6], rimIW: 1.4,
    outline: [0.06, 1, 0, 6],
    spec: [0.2, 24, 0.6, -0.8],
  },
  feed: {
    blur: 0.9, bevel: 8, refr: 4,
    rimO: [0.42, 0.1, 0.62, 1.7], band: [0.1, 0.06, 0.36],
    rimI: [0.05, 0.0, 0.35, 5], rimIW: 1.5,
    outline: [0.06, 1, 0, 6],
    spec: [0.2, 24, 0.6, -0.8],
  },
  trends: {
    blur: 1.3, bevel: 9, refr: 5,
    rimO: [0.96, 0.25, 0.82, 1.3], band: [0.64, 0.47, 0.52],
    rimI: [0.45, 0.4, 0.42, 8], rimIW: 1.5,
    outline: [0.05, 1, 0, 6],
    spec: [0.25, 24, 0.6, -0.8],
  },
  who: {
    blur: 1.6, bevel: 9, refr: 6,
    rimO: [0.62, 0.28, 0.72, 1.4], band: [0, 0.15, 0.15],
    rimI: [0.32, 0.3, 0.26, 4], rimIW: 1.4,
    outline: [0.1, 1, 0, 8], outlineColor: [0, 0.15, 0.05],
    spec: [0.3, 24, 0.6, -0.8],
  },

  // ---- controls -------------------------------------------------------------
  search: {
    blur: 0.6, bevel: 9, refr: 8, refrPow: 1.6, lens: 0.02, chroma: 0.12,
    rimO: [0.95, 0.75, 0.85, 1], rimI: [0.35, 0.3, 0.55, 3], rimIW: 1,
    ring: 0.18,
    outline: [0.22, 1, 0, 6],
    spec: [0.25, 20, -0.7, -0.7],
  },
  settings: {
    blur: 0.6, bevel: 8, refr: 7, refrPow: 1.6, chroma: 0.1,
    rimO: [0.9, 0.8, 0.85, 1], rimI: [0.55, 0.5, 0.55, 2.5], rimIW: 1,
    outline: [0.2, 1, 0, 6],
    spec: [0.25, 20, -0.7, -0.7],
  },
  navActive: {
    blur: 1, bevel: 8, refr: 4,
    rimO: [0.95, 0.8, 0.85, 1], rimI: [0.5, 0.4, 0.5, 2.5], rimIW: 1,
    outline: [0.3, 1, 0.15, 6],
    spec: [0.3, 20, 0.6, -0.8],
  },
  cta: {
    blur: 1, bevel: 9, refr: 4,
    rimO: [0.95, 0.85, 0.9, 1], rimI: [0.5, 0.45, 0.5, 2.5], rimIW: 1,
    outline: [0.3, 1, 0.15, 6], outlineColor: [0, 0.2, 0.5],
    spec: [0.3, 20, 0.6, -0.8],
  },
  audience: {
    blur: 2, bevel: 6, refr: 3,
    rimO: [0.9, 0.6, 0.8, 1], rimI: [0, 0, 0, 3],
    outline: [0.25, 1, 0, 5], outlineColor: [0.35, 0.55, 0.85],
  },
  composePost: {
    blur: 2, bevel: 7, refr: 3,
    rimO: [0.85, 0.7, 0.8, 1], rimI: [0.4, 0.3, 0.4, 2.5],
    outline: [0.3, 1, 0, 5], outlineColor: [0.3, 0.5, 0.85],
  },
  card: {
    blur: 2.5, bevel: 8, refr: 5,
    rimO: [0.55, 0.5, 0.55, 1.4], rimI: [0.18, 0.15, 0.05, 4], rimIW: 1.2,
    outline: [0.15, 1, 0, 5], outlineColor: [0.2, 0.45, 0.75],
    spec: [0.5, 24, 0.7, -0.7],
  },
  thumb: {
    blur: 2, bevel: 6, refr: 3,
    rimO: [0.25, 0.68, 0.65, 1.2], rimI: [0, 0, 0, 3],
    outline: [0.12, 1, 0, 5], outlineColor: [0.3, 0.5, 0.8],
  },
  showMore: {
    blur: 2, bevel: 7, refr: 3,
    rimO: [0.9, 0.7, 0.8, 1], rimI: [0, 0, 0, 3],
    outline: [0.3, 1.5, 0, 5], outlineColor: [0.3, 0.5, 0.8],
  },
  avatar: {
    blur: 2, bevel: 6, refr: 3,
    rimO: [0.62, 0.62, 0.62, 1.5], rimI: [0, 0, 0, 3], rimColor: [0.6, 0.77, 0.94],
    outline: [0.25, 1, 0, 5], outlineColor: [1, 1, 1],
  },
  acctAvatar: {
    blur: 2, bevel: 6, refr: 4,
    rimO: [0.9, 0.8, 0.85, 1.4], rimI: [0, 0, 0, 3],
    outline: [0.1, 1, 0, 5],
  },

  // ---- spheres ----------------------------------------------------------------
  bubble: {        // over the blue sky / the sidebar glass
    shape: 1, blur: 0.2, refr: 0.85,
    tint: [0.98, 1.0, 1.0],
    edgeGlow: [0.0, 0.3, 1.8, 0.45],
    rimO: [0.25, 0.85, 0.45, 1], rimColor: [0.88, 0.95, 1], outlineColor: [0.02, 0.36, 0.72],
    spec: [0.9, 0, 0.55, 0.22],
  },
  bubbleTiny: {    // a droplet too small for the fitted look below: the plain sphere shading
    shape: 1, blur: 0.2, refr: 0.85,
    tint: [0.98, 1.0, 1.0],
    edgeGlow: [0.0, 0.3, 1.8, 0.45],
    rimO: [0.25, 0.85, 0.45, 1], rimColor: [0.88, 0.95, 1], outlineColor: [0.02, 0.36, 0.72],
    spec: [0.9, 0, 0.55, 0.22],
  },
  bubbleGrass: {   // over the grass: milky film, no dark edge
    shape: 1, blur: 0.3, refr: 0.8,
    edgeGlow: [0.0, 0.3, 2.0, 0.6],
    rimO: [0.25, 0.0, 0, 1], rimColor: [0.9, 0.96, 0.92],
    spec: [0.85, 0, 0.6, 0.24],
  },
  bubbleFrost: {   // resting on the frosted trends panel: only the film and its glints show
    shape: 1, blur: 0.2, refr: 0.5,
    edgeGlow: [0.0, 0.35, 2.2, 0.3],
    rimO: [0.3, 0.0, 0, 1], rimColor: [1, 1, 1],
    spec: [0.8, 0, 0.35, 0.2],
  },
  orb: {           // solid blue ball: parametric look fitted to the mockup (see the orb() shader)
    shape: 2,
    orb: [0.3477, 0.6642, 0.9675, -0.8043, 0.1149, 0.5075, 0.9636, 0.2036, 0.7534, 0.0375, 0.5359, 1.5, 0.9229, 0.0399, 0.9976, 0.9349, 0.407, 0.7253, 0.9936, 0.8749, 0, 0.4248, 0.7861, 1],
  },
};

export function materialFor(name) {
  const m = MATERIALS[name] || {};
  const body = BODY[name];
  return { ...DEFAULTS, ...m, ...(body ? { T: body.T, grid: body } : {}), rim: RIMS[name] || null, bub: BUBS[name] || null };
}
