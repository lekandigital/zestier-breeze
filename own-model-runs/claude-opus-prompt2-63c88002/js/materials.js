// Glass material presets: a small table of scalars per material. Nothing in here
// comes from reference pixels except fitted numbers (colours, amplitudes, widths).
// Units: lengths in CSS px, colours in 0..255 sRGB, amplitudes 0..1.
//
// Every glass surface shares one model (see js/glass-renderer.js):
//   body   = refract(background, bevel) * gain + bias, then haze, then flare light
//   rims   = outer line + soft inner line + bottom inner glow, each mixed toward its
//            colour with an intensity that varies with the rim normal's angle,
//            the flare light and up to two element-space blobs
//   outside= dark ring + soft glow + optional drop shadow

const D = (o) => o; // tiny helper so presets read as plain objects

export const BASE = D({
  shape: 0,            // 0 rounded rect / capsule (radius from CSS), 2 sphere (bubble)
  bevel: 10,           // B: bevel width (px)
  refract: 6,          // A: sample shift at the rim (px)
  ior: 1.5,
  dispersion: 0.03,
  blur: 0,             // 0 sharp, 1 = small blur level, 2 = large blur level
  gain: [1, 1, 1],
  bias: [0, 0, 0],
  sat: 1,              // saturation of the refracted background
  haze: [255, 255, 255], hazeA: 0, hazeAx: 0, hazeAy: 0,
  lobe: [0, 0, 1, 0],  // haze lobe: u, v, radius (element units), amp
  flare: 1,            // multiplier of the global flare light inside the frame
  outer: [255, 255, 255], outerAmp: 0.7, outerA: 0, outerB: 1.1,
  outerAng: [0, 0, 0, 0], outerFlare: 0,
  inner: [255, 255, 255], innerAmp: 0.08, innerPos: 4.5, innerSigma: 1.5,
  innerAng: [0, 0, 0, 0], innerFlare: 0,
  glow: [255, 255, 255], glowAmp: 0, glowOffset: 1.5, glowDecay: 4, glowPower: 2,
  dark: 0.06, darkW: 2,
  oglow: [255, 255, 255], oglowAmp: 0, oglowDecay: 6,
  blob1: [0, 0, 1, 0], blob2: [0, 0, 1, 0],  // u, v, width, amp (adds to outer intensity)
  gloss: [0, 0, 0, 1],   // amp, v start (−1 top .. 1 bottom), v end, softness
  glossCol: [255, 255, 255],
  shadow: [0, 0, 6, 0],  // amp, dy (px), blur (px), unused
  sheen: [0, 0, 0, 0],   // body: top add, bottom add (0..255), left add, right add
  // Linear body model (fitted): col = bg*(gain + gainU*u + gainV*v) + bias + biasU*u + biasV*v,
  // u, v = -1..1 across the element. Biases in 0..255.
  gainU: [0, 0, 0], gainV: [0, 0, 0], biasU: [0, 0, 0], biasV: [0, 0, 0],
});

export const MATERIALS = {
  // The search pill: clear blue centre, thin double rim, flare-lit left end.
  pill: { ...BASE,
    bevel: 12, refract: 9,
    bias: [8, 21, 13],
    outer: [228, 244, 255], outerAmp: 0.72, outerA: 0, outerB: 1.1,
    outerAng: [0.04, -0.02, 0.0, 0.0], outerFlare: 0.5,
    inner: [200, 232, 255], innerAmp: 0.1, innerPos: 4.5, innerSigma: 1.4,
    glow: [190, 230, 255], glowAmp: 0.45, glowOffset: 1.8, glowDecay: 3.5, glowPower: 2,
    dark: 0.08, darkW: 1.6,
  },
  // Round gear / chevron buttons: same glass as the pill.
  orb: { ...BASE,
    bevel: 9, refract: 7,
    bias: [8, 21, 13],
    outer: [228, 244, 255], outerAmp: 0.72, outerB: 1.1,
    inner: [200, 232, 255], innerAmp: 0.14, innerPos: 4.0, innerSigma: 1.3,
    glow: [190, 230, 255], glowAmp: 0.35, glowDecay: 3,
    dark: 0.08, darkW: 1.6,
  },
  // The big outer frame: clear glass; the flare light (LIGHT) does the rest.
  frame: { ...BASE,
    bevel: 10, refract: 8,
    bias: [26.9, 37.1, 15.9], biasU: [5.9, -18.4, -8.3],
    outer: [235, 248, 255], outerAmp: 0.65, outerB: 1.2,
    inner: [215, 238, 255], innerAmp: 0.18, innerPos: 4.5, innerSigma: 1.5,
    dark: 0.05, darkW: 2,
  },
};

export const LIGHT = {
  // Global flare ("sun") on the frame's top rim; lights every glass surface inside the frame.
  // Fitted (tools/fit.py frame): elliptical falloff exp(-|d/L|^gamma) plus one soft ray.
  flare: { x: 904, y: 16, amp: 0.85, lx: 190, ly: 75, gamma: 3.4 },
  flareColor: [231, 251, 255],
  ray: { angle: 67, width: 39, length: 135, amp: 0.2 },
};

// Dark theme (explicit ?theme=dark only). Filled in during the dark-theme phase.
export const MATERIALS_DARK = MATERIALS;
export const LIGHT_DARK = LIGHT;
export const BG_GRADE_DARK = { mul: [0.42, 0.48, 0.62], add: [0.0, 0.01, 0.05] };

// Pack a material into 24 vec4 slots for `uniform vec4 uM[24]` (see the shader).
export function packMaterial(m) {
  const c = (v) => [v[0] / 255, v[1] / 255, v[2] / 255];
  const s = [
    [0, m.shape, m.bevel, m.refract],                       // 0: (radius set per element), shape, B, A
    [m.ior, m.dispersion, m.blur, m.flare],                 // 1
    [...m.gain, m.sat],                                     // 2
    [...c(m.bias), 0],                                      // 3
    [...c(m.haze), m.hazeA],                                // 4
    [m.hazeAx, m.hazeAy, 0, 0],                             // 5
    m.lobe,                                                 // 6
    [...c(m.outer), m.outerAmp],                            // 7
    [m.outerA, m.outerB, m.outerFlare, 0],                  // 8
    m.outerAng,                                             // 9
    [...c(m.inner), m.innerAmp],                            // 10
    [m.innerPos, m.innerSigma, m.innerFlare, 0],            // 11
    m.innerAng,                                             // 12
    [...c(m.glow), m.glowAmp],                              // 13
    [m.glowOffset, m.glowDecay, m.glowPower, 0],            // 14
    [m.dark, m.darkW, m.oglowAmp, m.oglowDecay],            // 15
    m.blob1,                                                // 16
    m.blob2,                                                // 17
    m.gloss,                                                // 18
    [...c(m.glossCol), 0],                                  // 19
    m.shadow,                                               // 20
    [...c(m.oglow), 0],                                     // 21
    m.sheen.map((v) => v / 255),                            // 22
    [0, 0, 0, 0],                                           // 23 spare
    [...m.gainU, 0],                                        // 24
    [...m.gainV, 0],                                        // 25
    [...c(m.biasU), 0],                                     // 26
    [...c(m.biasV), 0],                                     // 27
  ];
  return s;
}
