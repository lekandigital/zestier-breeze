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
  inset: [0, 0, 0, 0], // sub-pixel shape nudge from the element box: left, top, right, bottom (CSS px)
  bevel: 10,           // B: bevel width (px)
  refract: 6,          // A: sample shift at the rim (px)
  ior: 1.5,
  dispersion: 0.03,
  blur: 0,             // 0 sharp, 1 = small blur level, 2 = large blur level
  gain: [1, 1, 1],
  bias: [0, 0, 0],
  sat: 1,              // saturation of the refracted background
  haze: [255, 255, 255], hazeA: 0, hazeAx: 0, hazeAy: 0,
  lobe: [0, 0, 1, 0],  // haze lobe: u, v (element coords -1..1), radius (CSS px), amp
  lobe2: [0, 0, 1, 0],
  flare: 1,            // multiplier of the global flare light inside the frame
  outer: [255, 255, 255], outerAmp: 0.7, outerA: 0, outerB: 1.1, outerBx: 0, // width += outerBx * nx^2
  outerAng: [0, 0, 0, 0], outerFlare: 0, outerU: 0, outerUN: 0, // along-edge: + outerU*u + outerUN*u*ny
  inner: [255, 255, 255], innerAmp: 0.08, innerPos: 4.5, innerSigma: 1.5, innerPosX: 0, // pos += innerPosX * nx^2
  innerAng: [0, 0, 0, 0], innerFlare: 0, innerU: 0, innerUN: 0,
  // second line (e.g. the dark gap between the outer and inner lines)
  line2: [0, 0, 0], line2Amp: 0, line2Pos: 2, line2Sigma: 0.7, line2Ang: [0, 0, 0, 0], line2Flare: 0,
  // glow: bottom inner glow by default (dir 90 = +y); profile rises over glowRise up to
  // glowOffset, then exp(-((s-off)/decay)^shape); weighted by max(n.dir,0)^power
  glow: [255, 255, 255], glowAmp: 0, glowOffset: 1.5, glowDecay: 4, glowPower: 2,
  glowShape: 1, glowRise: 0, glowDir: 90, glowFlare: 0, glowU: 0,
  // glow2: top sheen by default (dir -90); amplitude may follow the flare and u
  glow2: [255, 255, 255], glow2Amp: 0, glow2Offset: 0, glow2Decay: 8, glow2Power: 2,
  glow2Shape: 2, glow2Rise: 0, glow2Dir: -90, glow2Flare: 0, glow2U: 0,
  dark: 0.06, darkStart: 0, darkW: 2,
  oglow: [255, 255, 255], oglowAmp: 0, oglowDecay: 6,
  blob1: [0, 0, 1, 0], blob2: [0, 0, 1, 0],  // u, v, radius (CSS px), amp (adds to outer intensity)
  gloss: [0, 0, 0, 1],   // amp, v start (−1 top .. 1 bottom), v end, softness
  glossCol: [255, 255, 255],
  shadow: [0, 0, 6, 0],  // amp, dy (px), blur (px), unused
  sheen: [0, 0, 0, 0],   // body: top add, bottom add (0..255), left add, right add
  // Linear body model (fitted): col = bg*(gain + gainU*u + gainV*v) + bias + biasU*u + biasV*v,
  // u, v = -1..1 across the element. Biases in 0..255.
  gainU: [0, 0, 0], gainV: [0, 0, 0], biasU: [0, 0, 0], biasV: [0, 0, 0],
});

export const MATERIALS = {
  // <fit:pill> fitted by tools/fit.py pill
  pill: { ...BASE,
    refract: 15, flare: 0.95, lobe: [1, 1.375, 58.5, 0.3], outerAmp: 0.4, outerB: 0.95, outerBx: 0.3,
    outerAng: [0.525, 0.075, -0.35, -0.375], outerFlare: 2.95, outerU: -0.075, outerUN: 0.525, innerU: 0.425,
    innerUN: -0.525, glowU: 0.275, innerPosX: 2, line2Amp: 0.375, line2Pos: 1.45, line2Sigma: 0.3,
    line2Ang: [-0.15, 0.15, 0.2, 0], line2Flare: -1.6, innerAmp: -0.075, innerPos: 2.4, innerSigma: 0.9,
    innerAng: [-0.175, 0.2, 0.025, 0.15], innerFlare: 0.8, glowAmp: 0.34, glowOffset: 2.1, glowDecay: 7.9,
    glowPower: 0.5, glowShape: 1.2, glowRise: 2.1, glowFlare: 0.1, glow2Amp: 0.1, glow2Offset: 4.75,
    glow2Decay: 5.5, glow2Power: 1, glow2Shape: 0.9, glow2Flare: 0.8, glow2U: 0.12, dark: 0.095,
    darkStart: 0.3, darkW: 1.4, oglowDecay: 0.4, bias: [-1.3, 12.6, 8.8], biasU: [-18.5, -34, -27.1],
    biasV: [-6.7, -11.6, -10.9], glow2: [255, 246, 255], glow: [196, 251, 255], line2: [72, 136, 183],
    inner: [247, 255, 255], outer: [225, 247, 255], haze: [180, 206, 243], gain: [1, 1, 1],
    oglow: [80, 60, 36], oglowAmp: 1, inset: [0.25, 0, -0.75, 0],
  },
  // </fit:pill>
  // Round gear / chevron buttons: same glass as the pill.
  orb: { ...BASE,
    bevel: 9, refract: 7,
    bias: [8, 21, 13],
    outer: [228, 244, 255], outerAmp: 0.72, outerB: 1.1,
    inner: [200, 232, 255], innerAmp: 0.14, innerPos: 4.0, innerSigma: 1.3,
    glow: [190, 230, 255], glowAmp: 0.35, glowDecay: 3,
    dark: 0.08, darkW: 1.6,
  },
  // The big outer frame: clear glass with a cyan haze that fades out to the right and a top
  // sheen; the flare light (LIGHT) does the rest. Fitted over the header strip (tools/fit.py frame --haze).
  frame: { ...BASE,
    bevel: 10, refract: 8,
    bias: [-7.3, -0.3, 4.7],
    haze: [19, 130, 211], hazeA: 0.625, hazeAx: -1.038,
    glow2: [103, 190, 255], glow2Amp: 0.7, glow2U: -0.25,
    glow2Offset: 0.0, glow2Decay: 6.5, glow2Shape: 1.3, glow2Power: 2,
    outer: [235, 248, 255], outerAmp: 0.65, outerB: 1.2,
    inner: [215, 238, 255], innerAmp: 0.18, innerPos: 4.5, innerSigma: 1.5,
    dark: 0.05, darkW: 2,
  },

};

export const LIGHT = {
  // Global flare ("sun") on the frame's top rim; lights every glass surface inside the frame.
  // Fitted (tools/fit.py frame): elliptical falloff exp(-|d/L|^gamma) plus one soft ray.
  flare: { x: 908.5, y: 15.0, amp: 0.85, lx: 200.0, ly: 75.0, gamma: 3.7 },
  flareColor: [231, 251, 255],
  ray: { angle: 70.0, width: 45.0, length: 130.0, amp: 0.225 },
};

// Dark theme (explicit ?theme=dark only). Filled in during the dark-theme phase.
export const MATERIALS_DARK = MATERIALS;
export const LIGHT_DARK = LIGHT;
export const BG_GRADE_DARK = { mul: [0.42, 0.48, 0.62], add: [0.0, 0.01, 0.05] };

// Pack a material into 36 vec4 slots for `uniform vec4 uM[36]` (see the shader).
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
    [m.outerA, m.outerB, m.outerFlare, m.outerBx],          // 8
    m.outerAng,                                             // 9
    [...c(m.inner), m.innerAmp],                            // 10
    [m.innerPos, m.innerSigma, m.innerFlare, m.innerPosX],  // 11
    m.innerAng,                                             // 12
    [...c(m.glow), m.glowAmp],                              // 13
    [m.glowOffset, m.glowDecay, m.glowPower, m.glowShape],  // 14
    [m.dark, m.darkW, m.oglowAmp, m.oglowDecay],            // 15
    m.blob1,                                                // 16
    m.blob2,                                                // 17
    m.gloss,                                                // 18
    [...c(m.glossCol), 0],                                  // 19
    m.shadow,                                               // 20
    [...c(m.oglow), m.darkStart],                           // 21
    m.sheen.map((v) => v / 255),                            // 22
    [m.glowDir, m.glow2Dir, m.glowFlare, m.glow2Flare],     // 23
    [...m.gainU, 0],                                        // 24
    [...m.gainV, 0],                                        // 25
    [...c(m.biasU), 0],                                     // 26
    [...c(m.biasV), 0],                                     // 27
    [...c(m.glow2), m.glow2Amp],                            // 28
    [m.glow2Offset, m.glow2Decay, m.glow2Power, m.glow2Shape], // 29
    m.lobe2,                                                // 30
    [m.glow2U, m.glowRise, m.glow2Rise, 0],                 // 31
    [...c(m.line2), m.line2Amp],                            // 32
    [m.line2Pos, m.line2Sigma, m.line2Flare, m.glowU],      // 33
    m.line2Ang,                                             // 34
    [m.outerU, m.outerUN, m.innerU, m.innerUN],             // 35
  ];
  return s;
}
