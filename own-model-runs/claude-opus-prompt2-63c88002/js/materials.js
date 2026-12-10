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
  bandK: 1, bandEnd: 0, bandSoft: 0.5, // rim band: body weight bandK for s < bandEnd (soft edge)
  lobe: [0, 0, 1, 0],  // haze lobe: u, v (element coords -1..1), radius (CSS px), amp
  lobe2: [0, 0, 1, 0],
  flare: 1,            // multiplier of the global flare light inside the frame
  light2: 0, light2Rim: 0, // multipliers of the corner light (under the corner bloom) on the body and the outer line
  outer: [255, 255, 255], outerAmp: 0.7, outerA: 0, outerB: 1.1, outerBx: 0, // width += outerBx * nx^2
  outerAng: [0, 0, 0, 0], outerFlare: 0, outerU: 0, outerUN: 0, // along-edge: + outerU*u + outerUN*u*ny
  inner: [255, 255, 255], innerAmp: 0.08, innerPos: 4.5, innerSigma: 1.5, innerPosX: 0, // pos += innerPosX * nx^2
  innerPosY: 0, line2PosY: 0,  // pos += innerPosY * ny, line2Pos += line2PosY * ny (ny = -1 on top): rings deeper on one side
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
  glowVert: 0,         // 1: glows measured straight along y from the top/bottom boundary (no medial-axis seam)
  detail: [0, 0, 0],   // per-channel gain of the background's band-pass (level detailL minus level 2): texture that survives the frost
  detailL: 1,
  spots: [0, 0, 0.2, 0, 0, 0, 0.2, 0, 0, 0, 0.2, 0, 0, 0, 0.2, 0],   // 4 x (u, v, radius / half-size, amp): specular spots
  spotCol: [255, 255, 255],
  dark: 0.06, darkStart: 0, darkW: 2,
  oglow: [255, 255, 255], oglowAmp: 0, oglowDecay: 6,
  blob1: [0, 0, 1, 0], blob2: [0, 0, 1, 0],  // u, v, radius (CSS px), amp (adds to outer intensity)
  innerBlob1: [0, 0, 1, 0], innerBlob2: [0, 0, 1, 0],  // the same for the inner line's intensity (four)
  innerBlob3: [0, 0, 1, 0], innerBlob4: [0, 0, 1, 0],
  innerBlobDepth: [0, 0, 0, 0],  // px each inner blob moves the inner line deeper, fading with the blob
  darkL: 0,            // extra dark-ring alpha on left-facing edges (x max(-nx, 0))
  gloss: [0, 0, 0, 1],   // amp, v start (−1 top .. 1 bottom), v end, softness
  glossCol: [255, 255, 255],
  shadow: [0, 0, 6, 0],  // amp, dy (px), blur (px), unused
  sheen: [0, 0, 0, 0],   // body: top add, bottom add (0..255), left add, right add
  tints: [],             // up to 8 x [u, v (-1..1), sigma x, sigma y (CSS px), r, g, b (signed, 0..255)]: colour blobs added
                         // inside the element after everything else, where the plane fit leaves a smooth residual
  // Linear body model (fitted): col = bg*(gain + gainU*u + gainV*v) + bias + biasU*u + biasV*v,
  // u, v = -1..1 across the element. Biases in 0..255.
  gainU: [0, 0, 0], gainV: [0, 0, 0], biasU: [0, 0, 0], biasV: [0, 0, 0],
});

export const MATERIALS = {
  // <fit:pill> fitted by tools/fit.py pill
  pill: { ...BASE,
    bevel: 11.5, refract: 14, flare: 0.975, lobe: [0.962, 1.775, 51, 0.3], outerAmp: 0.385, outerB: 0.847,
    outerBx: 0.475, outerAng: [0.634, 0.063, -0.409, -0.412], outerFlare: 2.65, outerU: -0.2, outerUN: 0.55,
    innerU: 0.5, innerUN: -0.537, glowU: 0.237, innerPosX: 1.719, line2Amp: 0.303, line2Pos: 1.525,
    line2Sigma: 0.5, line2Ang: [-0.084, 0.175, 0.125, 0], line2Flare: -2.1, innerAmp: -0.181, innerPos: 2.4,
    innerSigma: 0.9, innerAng: [-0.128, 0.25, -0.003, 0.15], innerFlare: 1.55, glowAmp: 0.48, glowOffset: 1.7,
    glowDecay: 7.45, glowPower: 0.5, glowShape: 0.9, glowRise: 1.95, glowFlare: -0.375, glow2Amp: -0.025,
    glow2Offset: 3.875, glow2Decay: 2.75, glow2Power: 1.8, glow2Shape: 1.35, glow2Flare: 1.475, glow2U: 0.315,
    dark: 0.11, darkStart: 0.6, darkW: 1.325, oglowDecay: 0.3, bias: [2.1, 13.8, 9.2],
    biasU: [-18.1, -31.8, -25.8], biasV: [-27, -25, -16.9], glow2: [255, 236, 250], glow: [196, 252, 255],
    line2: [32, 103, 170], inner: [245, 255, 255], outer: [231, 250, 255], haze: [234, 237, 255],
    gain: [1, 1, 1], oglow: [121, 76, 31], oglowAmp: 1, inset: [0.25, 0, -0.625, 0],
  },
  // <fit:orb> fitted by tools/fit_panels.py gear (with the corner light, no trimming)
  orb: { ...BASE,
    bevel: 15, refract: 10, flare: 0.95, hazeA: -0.05, hazeAx: -0.025, hazeAy: 0.125,
    lobe: [1.5, 0.775, 25.5, 0.3], outerAmp: 0.76, outerB: 0.575, outerBx: 0.1,
    outerAng: [0.35, -0.1, 0.025, -0.375], outerFlare: 2.95, outerU: -0.325, outerUN: 0.75, innerU: 0.925,
    innerUN: -0.925, glowU: 0.225, innerPosX: 2.5, line2Amp: 0.1, line2Pos: 2.15, line2Sigma: 0.3,
    line2Ang: [0.1, 1.375, -0.175, 0], line2Flare: -1.6, innerAmp: -0.2, innerPos: 2.9, innerSigma: 4,
    innerAng: [-0.025, 0.225, -0.175, 0.05], innerFlare: 0.8, glowAmp: 0.7, glowOffset: 2.1, glowDecay: 7.75,
    glowPower: 0.7, glowShape: 0.8, glowRise: 1.2, glowFlare: 0.1, glow2Amp: 1.5, glow2Offset: 8.75,
    glow2Decay: 16, glow2Power: 1.4, glow2Shape: 1.9, glow2Flare: 0.8, glow2U: -0.555, dark: 0.08,
    darkStart: 0.3, darkW: 1.55, oglowDecay: 0.3, bandK: 1.2, bandEnd: 1.75, bandSoft: 0.1, light2: 1,
    blur: 0, bias: [-18.2, 56.2, 163.2], biasU: [-86.4, -49.2, -16.2], biasV: [-14.5, 7.2, 14.9],
    glow2: [133, 171, 224], glow: [150, 198, 235], line2: [135, 197, 238], inner: [261, 256, 260],
    outer: [251, 268, 272], haze: [250, 175, 16], gain: [0.678, 0.309, 0.15], gainU: [0.039, -0.015, 0.001],
    gainV: [0.003, 0.033, 0.006], oglow: [109, 85, 46], oglowAmp: 1, inset: [0, 0, -0.25, 0],
  },
  // </fit:orb>
  // <fit:frame> fitted by tools/fit.py frame
  frame: { ...BASE,
    bevel: 40, refract: 15, flare: 1, lobe: [0, -1, 60, 0], lobe2: [0, 1, 60, 0], outerAmp: 0.38,
    outerB: 0.95, outerAng: [0.3, -0.1, -0.15, 0.5], outerFlare: 0.4, outerU: -0.1, outerUN: 0.1,
    innerU: -0.1, innerUN: -0.25, glowU: -0.25, innerPosX: 0.9, line2Amp: 0.15, line2Pos: 0.5,
    line2Sigma: 0.3, line2Ang: [-0.25, 0.45, 0, 0], line2Flare: 0.8, innerAmp: 0.2, innerPos: 2.9,
    innerSigma: 1.55, innerAng: [0.2, 0.15, -0.05, 0.15], innerFlare: -2.6, glowAmp: 1.02, glowOffset: 0,
    glowDecay: 54, glowShape: 0.5, glowRise: 0.3, glowFlare: 3.2, glow2Amp: 0.35, glow2Offset: 1.5,
    glow2Decay: 5, glow2Shape: 3, glow2Flare: 0.1, glow2U: -0.96, dark: 0.23, darkW: 1.5, oglowDecay: 0.6,
    bandK: 1, bandEnd: 5, bandSoft: 0.1, glowVert: 1, blur: 2, bias: [79.6, 80.3, 109.5],
    biasU: [-20.5, -30.1, -7.9], biasV: [67.6, 33.7, -37.6], glow2: [53, 149, 225], glow: [-4, 115, -4],
    line2: [36, 83, 122], inner: [191, 231, 267], outer: [246, 254, 266], haze: [0, 0, 0],
    gain: [0.679, 0.697, 0.585], gainU: [0.074, 0.12, 0.018], gainV: [-0.367, -0.151, 0.265],
    oglow: [182, 157, 138], oglowAmp: 1, inset: [0.25, -0.25, 0, 0.25],
  },
  // </fit:frame>

  // ---- starting points for the layout's surfaces; each is refined by tools/fit.py
  // <fit:account> fitted by tools/fit_panels.py account (DoF plate; sheen lobe top-left)
  account: { ...BASE,
    bevel: 40, refract: -15, flare: 0.5, hazeA: 0.25, hazeAx: -0.15, hazeAy: -0.05,
    lobe: [-0.75, -0.8, 56, 0.3], lobe2: [0.4, -1.2, 84, -0.15], outerAmp: 0.66, outerB: 1.25, outerBx: 0.6,
    outerAng: [-0.05, -0.25, -0.2, -0.25], outerU: 0.1, innerU: -0.225, innerUN: 0.725, glowU: 0.125,
    innerPosX: -0.15, line2Amp: 0.25, line2Pos: 3.1, line2Sigma: 1, line2Ang: [0.075, 0.225, 0.15, 0],
    innerAmp: 0.85, innerPos: 6.5, innerSigma: 0.65, innerAng: [0.475, -0.425, -0.225, -1.4], glowAmp: 0.32,
    glowOffset: 4.5, glowDecay: 15.75, glowShape: 3, glowRise: 0.3, glow2Amp: 0.525, glow2Offset: 1.75,
    glow2Decay: 5, glow2Shape: 0.5, glow2U: 0.21, dark: 0.11, darkW: 1.65, oglowDecay: 0.4, bandK: 0.45,
    bandEnd: 6.25, bandSoft: 0.1, glowVert: 1, blur: 1.75, bias: [8.8, 103.8, 6.4], biasU: [78.7, 50.3, 77.7],
    biasV: [-1.2, -3.5, 6.7], glow2: [219, 236, 254], glow: [115, 183, 123], line2: [190, 248, 225],
    inner: [185, 217, 193], outer: [238, 253, 248], haze: [255, 249, 262], gain: [0.15, 0.15, 0.334],
    gainU: [-0.091, -0.092, 0.032], gainV: [0.055, 0.047, 0.029], oglow: [85, 50, 116], oglowAmp: 1,
    inset: [0, -0.25, -0.25, 0],
  },
  // </fit:account>
  // <fit:composer> fitted by tools/fit.py composer
  composer: { ...BASE,
    bevel: 12, refract: 15, flare: 1.9, hazeAx: 0.1, hazeAy: 0.05, lobe: [0.4, -1, 78, -0.15],
    lobe2: [0, 0.4, 108, -0.05], outerBx: 0.8, outerAng: [0.15, -0.15, -0.2, -0.3], outerFlare: -1.8,
    outerUN: 0.05, innerU: -0.05, innerUN: 0.1, glowU: -0.1, line2Amp: 0.15, line2Pos: 2.1, line2Sigma: 1,
    line2Ang: [-0.05, 0, 0.1, 0], line2Flare: 1.2, innerAmp: 0.2, innerPos: 4.7, innerSigma: 0.7,
    innerAng: [0, -0.35, 0.1, 0], innerFlare: -1.1, glowAmp: 0.38, glowOffset: 2.7, glowDecay: 4.5,
    glowShape: 1.6, glowFlare: -3, glow2Amp: 0.25, glow2Decay: 5, glow2Shape: 3, glow2Flare: -0.6,
    glow2U: -0.09, dark: 0.05, darkStart: 0.6, darkW: 1.5, oglowDecay: 0.4, bandK: 0.7, bandEnd: 3.5,
    bandSoft: 0.75, glowVert: 1, blur: 2, bias: [228.9, 222.6, 218.4], biasU: [8, 9.4, 9.3],
    biasV: [-2.9, -6.1, -6.8], glow2: [45, 184, 256], glow: [260, 248, 250], line2: [246, 252, 258],
    inner: [14, 121, 221], outer: [245, 257, 262], haze: [-8, 140, 248], gain: [0.15, 0.15, 0.15],
    gainU: [0.006, -0.052, -0.04], gainV: [-0.033, 0.024, 0.024], oglow: [7, 0, 0], oglowAmp: 1,
    inset: [-0.25, 0.25, -0.5, -0.5],
  },
  // </fit:composer>
  // <fit:feed> fitted by tools/fit.py feed
  feed: { ...BASE,
    bevel: 38, refract: 15, flare: 3, hazeA: 0.5, hazeAx: 0.1, hazeAy: -0.1, lobe: [-0.2, -0.4, 144, -0.05],
    lobe2: [0.2, 1, 84, -0.1], outerAmp: 0.46, outerB: 1.7, outerBx: -0.6,
    outerAng: [-0.1, -0.05, 0.25, -0.25], outerFlare: -2.6, outerUN: -0.05, glowU: 0.05, innerPosX: 0.3,
    line2Amp: 0.25, line2Pos: 2.5, line2Sigma: 1.6, line2Ang: [0, -0.05, -0.25, 0], line2Flare: 2.6,
    innerAmp: 0.25, innerPos: 4.9, innerSigma: 1.55, innerAng: [0.25, -0.1, 0, -0.2], innerFlare: -2.8,
    glowAmp: 0.62, glowOffset: 0, glowDecay: 18, glowShape: 0.5, glowRise: 0.3, glow2Amp: 0.65,
    glow2Offset: 3.5, glow2Decay: 32, glow2Shape: 0.7, glow2Flare: -3.2, glow2U: -0.15, dark: 0.11,
    darkW: 2.7, oglowDecay: 1.8, bandK: 0.8, bandEnd: 5, bandSoft: 1.5, glowVert: 1, blur: 2,
    bias: [305.8, 257.2, 242.4], biasU: [18.8, 3.3, 1.6], biasV: [-82.6, -37.3, -6.2], glow2: [233, 252, 260],
    glow: [44, 144, 1], line2: [180, 217, 240], inner: [256, 252, 253], outer: [260, 253, 254],
    haze: [111, 188, 221], gain: [0.15, 0.15, 0.15], gainU: [0.072, 0.06, 0.043],
    gainV: [0.263, 0.094, -0.008], oglow: [33, 33, 42], oglowAmp: 1, inset: [0.25, 0, 0.25, -0.75],
  },
  // </fit:feed>
  // <fit:rightcol> fitted by tools/fit.py rightcol
  rightcol: { ...BASE,
    bevel: 40, refract: 15, flare: 3, hazeA: 0.45, hazeAx: 0.15, hazeAy: 0.1, lobe: [0, -1, 138, 0.2],
    lobe2: [0.4, 0.8, 66, 0.1], outerAmp: 0.78, outerBx: 0.4, outerAng: [-0.15, -0.2, 0, 1.2], outerFlare: 3,
    outerU: -0.05, outerUN: -0.1, innerUN: -0.05, glowU: 0.35, innerPosX: -0.9, line2Amp: 0.25, line2Pos: 7.7,
    line2Sigma: 0.3, line2Ang: [-0.45, 0.1, 0.4, 0], line2Flare: 3.2, innerAmp: 0.6, innerPos: 9.5,
    innerSigma: 0.55, innerAng: [0.05, 0.05, 0.15, 1.15], innerFlare: 3.2, glowAmp: 0.62, glowOffset: 0,
    glowDecay: 18, glowShape: 0.5, glowRise: 0.3, glowFlare: -2.6, glow2Amp: 0.2, glow2Offset: 4,
    glow2Decay: 5, glow2Shape: 3, glow2Flare: -1.6, glow2U: 0.24, dark: 0.14, darkW: 1.5, oglowDecay: 1,
    bandK: 0.6, bandEnd: 9, glowVert: 1, blur: 2, bias: [85.8, 158.8, 194.3], biasU: [-104, -68.4, -50.7],
    biasV: [6.3, -0.1, -30.4], glow2: [24, 153, 224], glow: [109, 177, 173], line2: [243, 253, 255],
    inner: [250, 255, 256], outer: [243, 253, 255], haze: [287, 259, 250], gain: [0.327, 0.237, 0.222],
    gainU: [0.255, 0.23, 0.2], gainV: [-0.016, 0.056, 0.144], oglow: [26, 29, 38], oglowAmp: 1,
    inset: [0, 0, -0.25, 0.25],
  },
  // </fit:rightcol>
  // <fit:card-thumb> fitted by tools/fit.py card-thumb
  'card-thumb': { ...BASE,
    bevel: 3, refract: 15, flare: 0.6, hazeA: 0.1, hazeAx: -0.05, hazeAy: -0.075,
    lobe: [0.1, -1.2, 48, 0.125], lobe2: [0.3, 0.9, 42, 0.05], outerAmp: 0.66, outerB: 1.25, outerBx: 0.2,
    outerAng: [-0.125, 0.125, 0.05, 0.025], outerFlare: 0.1, outerU: -0.05, outerUN: -0.025, innerU: -0.125,
    innerUN: 0.025, glowU: -0.1, line2Amp: 0.125, line2Pos: 1.2, line2Sigma: 0.3,
    line2Ang: [-0.025, -0.05, 0.125, 0], innerAmp: 0.3, innerPos: 2.9, innerSigma: 1.35,
    innerAng: [0.075, -0.1, -0.05, -0.025], glowAmp: 0.34, glowOffset: 1.4, glowDecay: 0.5, glowShape: 3,
    glowRise: 0.3, glow2Amp: 0.6, glow2Offset: 1.5, glow2Decay: 29, glow2Shape: 1.2, glow2U: -0.165,
    dark: 0.05, darkW: 2.1, oglowDecay: 0.2, bandK: 0.9, bandEnd: 3.5, bandSoft: 2.875, glowVert: 1, blur: 0,
    bias: [202, 213.4, 215.1], biasU: [-15.3, -6.4, -5.5], biasV: [-41.2, -22.5, -6.3],
    glow2: [221, 237, 249], glow: [192, 215, 230], line2: [99, 131, 191], inner: [215, 235, 249],
    outer: [243, 251, 255], haze: [46, 131, 212], gain: [0.15, 0.15, 0.15], gainU: [0.003, 0.002, 0.013],
    gainV: [0.001, 0.014, 0.001], oglow: [58, 25, 20], oglowAmp: 1, inset: [0, 0.625, -0.25, -0.25],
  },
  // </fit:card-thumb>
  // <fit:compose> fitted by tools/fit.py compose
  compose: { ...BASE,
    bevel: 40, refract: -11, flare: 0.5, hazeA: 0.05, hazeAx: 0.1, hazeAy: 0.1, lobe: [0, -0.6, 32, -0.125],
    lobe2: [0, 0.7, 35, 0.1], outerAmp: 0.3, outerB: 1.4, outerBx: -1, outerAng: [-0.2, -0.55, -0.15, -0.05],
    outerU: 0.025, outerUN: -0.1, innerU: -0.05, innerUN: -0.025, innerPosX: 0.3, line2Pos: 0.8,
    line2Sigma: 1.1, line2Ang: [0.075, -0.125, -0.05, 0], innerAmp: 0.3, innerPos: 1.9, innerSigma: 0.7,
    innerAng: [0.025, 0.2, -0.2, -0.3], glowAmp: 0.58, glowOffset: 4.1, glowDecay: 7.5, glow2Amp: 0.225,
    glow2Offset: 0.75, glow2Decay: 12, glow2Shape: 1.4, glow2U: -0.135, dark: 0.095, darkW: 2.25,
    oglowDecay: 1, bandK: 1.1, bandSoft: 0.625, glowVert: 1, blur: 2, bias: [-29.4, 108.5, 219],
    biasU: [-46.4, -15, -0.8], biasV: [-84.1, -68.1, -25.2], glow2: [257, 157, 208], glow: [12, 203, 240],
    line2: [206, 2, 209], inner: [85, 237, 257], outer: [189, 248, 254], haze: [260, 140, 229],
    gain: [0.15, 0.15, 0.15], gainU: [0.018, 0.074, -0.093], gainV: [0.394, -0.01, 0.011],
    oglow: [0, 21, 112], oglowAmp: 1, inset: [-1.375, -0.25, 2, -1.125],
  },
  // </fit:compose>
  // <fit:nav> fitted by tools/fit_panels.py sidebar --only inner,line2 (line2 = thin line ~7 px in; inner = side band)
  nav: { ...BASE,
    bevel: 5.5, refract: 8.5, flare: 0.5, lobe: [0, -1, 60, 0], lobe2: [0, 1, 60, 0], outerAmp: 0.72,
    outerB: 1.213, outerBx: 0.4, outerAng: [0.45, -0.062, 0.175, -0.338], outerU: -0.238, outerUN: 0.388,
    innerU: 0.175, innerUN: -0.144, glowU: -0.225, innerPosX: 2.5, line2Amp: 0.466, line2Pos: 6.875,
    line2Sigma: 0.362, line2Ang: [-0.081, -0.094, -0.069, 0], innerAmp: 0.159, innerPos: 6.162, innerSigma: 4,
    innerAng: [-0.15, 0.259, 0.15, 0.053], glowAmp: 0.86, glowOffset: 2.2, glowDecay: 60, glowShape: 0.5,
    glowRise: 2.025, glow2Amp: 0.875, glow2Offset: 20, glow2Decay: 57.5, glow2Shape: 1.4, glow2U: 0.105,
    dark: 0.23, darkW: 1.35, oglowDecay: 0.35, bandK: 0.525, bandEnd: 12.375, bandSoft: 2.875, glowVert: 1,
    blur: 1.5, bias: [24.8, 81.4, 85.9], biasU: [-4.6, -28.6, 48.2], biasV: [50.4, 28.3, -42.2],
    glow2: [157, 214, 243], glow: [43, 142, 77], line2: [252, 262, 255], inner: [273, 268, 261],
    outer: [234, 245, 249], haze: [0, 0, 0], gain: [0.601, 0.561, 0.65], gainU: [0.098, 0.163, -0.202],
    gainV: [0.027, 0.021, 0.254], oglow: [83, 62, 70], oglowAmp: 1, inset: [0.125, -0.375, -0.375, -0.125],
  },
  // </fit:nav>
  // <fit:button> fitted by tools/fit_panels.py home (geometry held to +-0.6 px; haze held physical)
  button: { ...BASE,
    bevel: 15, refract: 8, flare: 0.5, hazeA: 0.35, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0], outerB: 0.988,
    outerBx: 0.35, outerAng: [-0.287, -0.487, 0.025, 0.263], outerU: -0.038, outerUN: 0.025, innerU: 0.15,
    innerUN: 0.075, glowU: 0.112, innerPosX: -0.6, line2Amp: 0.1, line2Pos: 8, line2Sigma: 3,
    line2Ang: [2.175, 0.025, 0.125, 0], innerAmp: 0.263, innerPos: 2.65, innerSigma: 0.85,
    innerAng: [0.225, -0.512, -0.25, 0.2], glowAmp: 1.1, glowOffset: 2.6, glowDecay: 10.875, glow2Amp: 0.3,
    glow2Offset: 1.5, glow2Decay: 12.75, glow2Shape: 2.1, glow2U: -0.255, dark: 0.05, darkStart: 0.825,
    darkW: 1.725, oglowDecay: 0.3, bandK: 0.15, bandEnd: 1.625, bandSoft: 0.1, glowVert: 1, blur: 0,
    bias: [4.3, 95.6, 247.3], biasU: [1.6, -19.5, 1.7], biasV: [-18, -108.3, -31.2], glow2: [218, 230, 259],
    glow: [8, 148, 246], line2: [52, 98, 237], inner: [180, 235, 254], outer: [210, 248, 254],
    haze: [2, 51, 133], gain: [0.15, 0.15, 0.15], gainU: [0, 0.005, 0.001], gainV: [0, 0.004, 0.006],
    oglow: [105, 32, 10], oglowAmp: 1, inset: [-0.25, 0, 0, -0.25],
  },
  // </fit:button>
  // <fit:milky> starting point
  milky: { ...BASE, bevel: 8, refract: 4, flare: 0.2, blur: 2, gain: [0.18, 0.18, 0.18], bias: [187, 203, 213],
    outer: [255, 255, 255], outerAmp: 0.8, outerB: 1.2, inner: [255, 255, 255], innerAmp: 0.4, innerPos: 4, innerSigma: 0.8,
    dark: 0.05, darkW: 1.5 },
  // </fit:milky>
  // <fit:milky-light> starting point
  'milky-light': { ...BASE, bevel: 8, refract: 4, flare: 0.2, blur: 1, gain: [0.35, 0.35, 0.35], bias: [154, 159, 191],
    outer: [255, 255, 255], outerAmp: 0.85, outerB: 1.2, inner: [255, 255, 255], innerAmp: 0.5, innerPos: 8, innerSigma: 0.8,
    dark: 0.05, darkW: 1.5 },
  // </fit:milky-light>
  // <fit:card-clear> fitted by tools/fit.py card-clear
  'card-clear': { ...BASE,
    bevel: 40, refract: -15, flare: 0.6, hazeA: 0.125, hazeAx: 0.025, hazeAy: -0.175,
    lobe: [0.7, 0.2, 60, 0.1], lobe2: [0.2, 1, 51, 0.175], outerB: 0.8, outerBx: 0.2,
    outerAng: [0.2, -0.275, -0.1, 0.75], outerU: -0.075, innerU: -0.175, innerUN: -0.15, glowU: 0.375,
    innerPosX: 0.45, line2Pos: 0.8, line2Sigma: 0.6, line2Ang: [-0.15, 0.25, -0.125, 0], innerAmp: 0.45,
    innerPos: 1.9, innerSigma: 2.75, innerAng: [0.05, -0.125, -0.05, 0.15], glowAmp: 0.22, glowOffset: 2.9,
    glowDecay: 22.5, glowShape: 0.8, glow2Amp: 0.575, glow2Offset: 1, glow2Decay: 11, glow2Shape: 0.6,
    glow2U: 0.09, dark: 0.08, darkStart: 0.3, darkW: 1.8, oglowDecay: 0.2, bandK: 0.7, bandEnd: 4.25,
    bandSoft: 3, glowVert: 1, blur: 2, bias: [192.8, 211.3, 212.6], biasU: [-9.5, 0.2, -1.9],
    biasV: [-76.1, -41.4, -6.4], glow2: [232, 239, 253], glow: [256, 254, 261], line2: [189, 207, 228],
    inner: [241, 251, 254], outer: [245, 257, 258], haze: [17, 138, 226], gain: [0.217, 0.15, 0.15],
    gainU: [0.099, 0.029, 0.012], gainV: [0.205, 0.058, 0.001], oglow: [19, 8, 2], oglowAmp: 1,
    inset: [0.125, -0.5, 0, 0],
  },
  // </fit:card-clear>
  // <fit:card-grass> fitted by tools/fit.py card-grass
  'card-grass': { ...BASE,
    bevel: 6, refract: 15, flare: 0, lobe: [0, -1, 60, 0], lobe2: [0, 1, 60, 0], outerAmp: 0.62, outerB: 1.4,
    outerBx: 0.2, outerAng: [0, -0.15, 0.15, -0.25], outerFlare: -2.2, outerU: -0.1, outerUN: -0.05,
    innerU: -0.05, innerUN: 0, innerPosX: 0.6, line2Pos: 3.2, line2Sigma: 0.9,
    line2Ang: [-0.05, 0.15, -0.1, 0], line2Flare: 1.7, innerAmp: 0.35, innerSigma: 0.55,
    innerAng: [0.05, -0.05, 0.05, 0.3], innerFlare: -3.1, glowAmp: 0.3, glowOffset: 5.1, glowDecay: 22.5,
    glowShape: 1.2, glowFlare: -3.2, glow2Amp: 0, glow2Decay: 41, glow2Shape: 1.1, glow2Flare: 1,
    glow2U: 0.33, dark: 0.2, darkW: 0.9, oglowDecay: 0.6, bandK: 1, bandEnd: 4.5, bandSoft: 0.1, glowVert: 1,
    blur: 2, bias: [53.4, 116.6, 56.2], biasU: [14.5, 25.4, -2.1], biasV: [-10.3, 4.2, -1.1],
    glow2: [253, 237, 226], glow: [230, 264, 206], line2: [49, 137, -1], inner: [238, 261, 238],
    outer: [228, 257, 239], haze: [0, 0, 0], gain: [0.559, 0.287, 0.857], gainU: [-0.45, -0.271, -0.85],
    gainV: [0.097, -0.064, -0.122], oglow: [36, 28, 40], oglowAmp: 1, inset: [-0.25, 0, -0.25, -0.5],
  },
  // </fit:card-grass>
  // <fit:chip> fitted by tools/fit.py chip
  chip: { ...BASE,
    bevel: 9, refract: -15, flare: 0, hazeA: 0.5, hazeAx: -0.1, hazeAy: 0.1, lobe: [0.1, -1.5, 14, -0.075],
    lobe2: [0.2, -0.4, 35, 0.05], outerAmp: 0.78, outerB: 0.8, outerBx: -0.3,
    outerAng: [-0.425, 0.575, -0.025, 0.7], outerFlare: -1.4, outerU: -0.1, outerUN: 0.35, innerU: -0.15,
    innerUN: -0.05, glowU: 0.05, innerPosX: -1, line2Amp: 0.05, line2Pos: 3.9, line2Sigma: 2.9,
    line2Ang: [0.425, 0, 0.05, 0], innerAmp: 0.2, innerPos: 2.5, innerSigma: 3.7,
    innerAng: [0.05, 0, 0.15, -0.2], innerFlare: 0.15, glowAmp: 0.38, glowOffset: 1.9, glowDecay: 6,
    glowShape: 1.2, glowFlare: -1.9, glow2Amp: 0.375, glow2Offset: 1.75, glow2Decay: 3, glow2Shape: 1.3,
    glow2Flare: 0.85, glow2U: 0.15, dark: 0.035, darkStart: 0.3, darkW: 1.65, oglowDecay: 2.9, bandK: 1.2,
    bandEnd: 0.5, bandSoft: 0.625, glowVert: 1, blur: 1.875, bias: [256.1, 248.4, 251.3],
    biasU: [-26.2, -17.5, -9.8], biasV: [-32.3, -15.8, 6.1], glow2: [258, 257, 255], glow: [256, 253, 253],
    line2: [223, 236, 251], inner: [231, 241, 252], outer: [250, 254, 255], haze: [194, 208, 220],
    gain: [0.15, 0.15, 0.15], gainU: [-0.004, -0.001, 0.001], gainV: [-0.003, 0.005, 0.002], oglow: [0, 0, 0],
    oglowAmp: 1, inset: [-0.25, -0.5, -0.25, 0.25],
  },
  // </fit:chip>
  // <fit:post> fitted by tools/fit.py post
  post: { ...BASE,
    bevel: 4, refract: 15, flare: 0, hazeA: 0.1, hazeAx: 0.15, hazeAy: 0.1, lobe: [0.6, -1, 14, 0.1],
    lobe2: [-0.2, 1.6, 14, -0.3], outerAmp: 0.38, outerBx: -1, outerAng: [-0.35, -0.3, -0.2, -0.05],
    outerFlare: -2, outerUN: 0.05, innerU: -0.25, innerUN: 0.35, glowU: -0.05, innerPosX: 0, line2Pos: 1.2,
    line2Sigma: 1.7, line2Ang: [-0.15, 0.15, 0.15, 0], line2Flare: -1.1, innerAmp: 0.1, innerPos: 1.9,
    innerSigma: 0.7, innerAng: [-0.3, 0.1, -0.15, 0.15], innerFlare: 2.5, glowAmp: 0.38, glowDecay: 7.5,
    glowShape: 1.6, glowRise: 2.1, glowFlare: 2.2, glow2Amp: 0.15, glow2Offset: 1, glow2Decay: 6,
    glow2Shape: 3, glow2Flare: 0.3, glow2U: 0.21, dark: 0, darkW: 1.8, oglowDecay: 1.8, bandK: 0.5,
    bandEnd: 0.5, bandSoft: 1, glowVert: 1, blur: 0, bias: [132.8, 167.6, 217.1], biasU: [-19.6, -8.3, -1.2],
    biasV: [-52.6, -46, -3.5], glow2: [180, 215, 254], glow: [214, 234, 248], line2: [33, 90, 217],
    inner: [190, 225, 256], outer: [259, 260, 256], haze: [216, 229, 256], gain: [0.15, 0.15, 0.15],
    gainU: [-0.004, -0.017, 0.001], gainV: [-0.001, 0.023, 0.004], oglow: [0, 0, 0], oglowAmp: 1,
    inset: [1.75, 0, 0.25, -0.5],
  },
  // </fit:post>
  // <fit:avatar> fitted by tools/fit.py avatar
  avatar: { ...BASE,
    bevel: 12, refract: -15, flare: 0.5, hazeA: 0.45, hazeAx: 0.05, hazeAy: 0.05, lobe: [0.4, -0.2, 32, 0.2],
    lobe2: [-1, 1, 14, -0.5], outerAmp: 0.38, outerB: 0.95, outerBx: 0.2, outerAng: [0, 0.35, 0.15, 0],
    outerU: 0.1, outerUN: 0.05, innerU: -0.1, innerUN: 0.1, glowU: 0.65, innerPosX: 0.3, line2Amp: 0.1,
    line2Pos: 2.4, line2Sigma: 0.5, line2Ang: [-0.1, -0.35, -0.05, 0], innerAmp: 0.75, innerPos: 1.9,
    innerSigma: 0.75, innerAng: [0, 0.05, -0.15, -0.05], glowAmp: 1.5, glowOffset: 0.7, glowDecay: 0.5,
    glowPower: 0.5, glowShape: 0.8, glowRise: 0.3, glow2Amp: 0.2, glow2Offset: 0.5, glow2Decay: 1,
    glow2Power: 0.5, glow2Shape: 1.3, dark: 0, darkW: 1.2, oglowDecay: 0.6, bandK: 0.7, bandEnd: 2,
    bandSoft: 1.25, blur: 2, bias: [224, 217.7, 216.3], biasU: [2.8, 3.6, 1.1], biasV: [12.8, 6.1, 1.6],
    glow2: [230, 161, 241], glow: [124, 180, 232], line2: [168, 213, 237], inner: [229, 242, 252],
    outer: [208, 221, 247], haze: [203, 229, 245], gain: [0.15, 0.15, 0.15], gainU: [-0.04, -0.019, 0.001],
    gainV: [-0.01, 0.004, -0.002], oglow: [11, 9, 4], oglowAmp: 1, inset: [0.25, 0.5, -0.25, -0.5],
  },
  // </fit:avatar>
  // <fit:avatar-ring> fitted by tools/fit.py avatar-ring
  'avatar-ring': { ...BASE,
    bevel: 40, refract: -15, flare: 0.5, hazeA: 0.325, hazeAx: 0.075, hazeAy: -0.05,
    lobe: [0.5, -0.6, 35, 0.1], lobe2: [0.6, 1.3, 14, 0.55], outerAmp: 0.5, outerB: 0.95, outerBx: 0.6,
    outerAng: [-0.05, -0.125, -0.075, -0.05], outerUN: -0.05, innerU: 0.25, innerUN: 0.175, glowU: 0.05,
    innerPosX: -0.7, line2Amp: 0.3, line2Pos: 1.2, line2Sigma: 0.6, line2Ang: [-0.1, 0.025, 0.125, 0],
    innerAmp: 0.225, innerPos: 1.9, innerSigma: 0.5, innerAng: [0.225, 0.05, 0.2, 0.025], glowAmp: 0.46,
    glowDecay: 10.5, glowPower: 0.5, glowShape: 1.3, glowRise: 0.3, glow2Amp: 0.225, glow2Offset: 0.75,
    glow2Decay: 3, glow2Power: 3.4, glow2Shape: 0.8, glow2U: 0.015, dark: 0.11, darkW: 1.8, oglowDecay: 0.5,
    bandK: 1.15, bandEnd: 0.75, bandSoft: 0.25, blur: 2, bias: [185.5, 201.3, 159.5], biasU: [26.1, 20, 1.5],
    biasV: [-92.8, -49.6, -64.2], glow2: [239, 243, 245], glow: [160, 206, 154], line2: [114, 148, 135],
    inner: [88, 152, 98], outer: [241, 257, 237], haze: [13, 108, 92], gain: [0.15, 0.15, 0.15],
    gainU: [-0.009, -0.022, -0.001], gainV: [-0.002, -0.004, 0], oglow: [73, 57, 76], oglowAmp: 1,
    inset: [0.125, 0.375, 0, -0.125],
  },
  // </fit:avatar-ring>
  // <fit:orb-light> fitted by tools/fit.py orb-light
  'orb-light': { ...BASE,
    bevel: 26, refract: -7, flare: 0.5, hazeA: 0, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0], outerB: 0.8,
    outerBx: -0.2, outerAng: [0.15, 0.2, 0.2, 0], outerU: 0.1, outerUN: -0.15, innerU: 0.05, innerUN: 0.1,
    glowU: 0.95, innerPosX: -1, line2Pos: 0.5, line2Sigma: 3, line2Ang: [0, -0.05, 0.1, 0], innerAmp: 0.6,
    innerPos: 4.9, innerSigma: 3.1, innerAng: [-0.05, 0.05, 0.2, 0], glowOffset: 2.7, glowDecay: 1.5,
    glowPower: 0.5, glowShape: 2.2, glow2Amp: 0.65, glow2Offset: 4.5, glow2Decay: 3, glow2Power: 8,
    glow2Shape: 1.7, glow2U: 0.03, dark: 0.11, darkStart: 0.3, darkW: 1.8, oglowDecay: 0.6, bandK: 0.8,
    bandEnd: 0.5, blur: 0, bias: [219.4, 214.5, 234], biasU: [-15.6, -2.4, -8.8],
    biasV: [-52.8, -27.8, -36.9], glow2: [210, 231, 224], glow: [227, 234, 226], line2: [0, 78, 9],
    inner: [189, 222, 211], outer: [251, 255, 256], haze: [0, 0, 0], gain: [0.15, 0.15, 0.15],
    gainU: [0.027, -0.018, -0.017], gainV: [-0.027, -0.01, -0.025], oglow: [32, 22, 51], oglowAmp: 1,
    inset: [-0.25, -0.25, -0.25, 0.25],
  },
  // </fit:orb-light>
  // <fit:drop> fitted by tools/fit_panels.py b10 (unsolved colours at BASE)
  drop: { ...BASE,
    bevel: 16, refract: 7, flare: 0.5, hazeA: -0.1, hazeAx: 0.1, hazeAy: 0.025, lobe: [0.3, -0.4, 20, -0.05],
    lobe2: [0, 1, 20, 0],
    spots: [-0.425, -0.635, 0.083, 1.05, 0.33, -0.77, 0.145, 1.5, -0.44, 0.625, 0.1, 1.5, 0.415, 0.62, 0.088, 0.82],
    outerAmp: 0.24, outerB: 0.537, outerBx: -1, outerAng: [-0.444, 0.863, -0.5, -0.531], outerU: -0.556,
    outerUN: -0.613, innerU: 0.019, innerUN: -0.237, glowU: -0.219, innerPosX: -0.525, line2Pos: 3.25,
    line2Sigma: 1.125, line2Ang: [0.044, 0.312, 0.144, 0], innerAmp: 0.094, innerPos: 5.5, innerSigma: 1.675,
    innerAng: [-0.1, 0.069, -0.075, -0.075], glowAmp: 0.38, glowOffset: 3.75, glowDecay: 9, glowPower: 1.6,
    glowShape: 2.85, glow2Amp: 0.588, glow2Decay: 6, glow2Power: 3.35, glow2Shape: 3, glow2U: 0.776,
    dark: 0.354, darkW: 0.6, oglowDecay: 2.775, bandK: 1.2, bandEnd: 0.812, bandSoft: 0.1, blur: 0,
    glow2: [258, 256, 263], glow: [258, 261, 256], line2: [129, 257, 267], inner: [205, 259, 270],
    outer: [231, 256, 263], spotCol: [262, 247, 240], gain: [0.85, 0.995, 0.975], oglow: [32, 0, 0],
    oglowAmp: 1, inset: [0.219, -0.688, -0.219, 0],
  },
  // </fit:drop>
  // <fit:drop-b1> drop-b1: fitted by tools/fit_panels.py b1 --fresh
  'drop-b1': { ...BASE,
    bevel: 2, refract: -3, flare: 0.5, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0],
    spots: [-0.36, -0.54, 0.14, 0.58, 0.37, -0.7, 0.24, 1.3, -0.43, 0.72, 0.14, 0.85, 0.405, 0.6, 0.04, 0.43],
    outerAmp: 0.38, outerBx: 0.6, outerAng: [0.2, -0.15, -0.2, -0.05], outerU: -0.15, outerUN: -0.1,
    innerUN: 0.05, glowU: -0.1, innerPosX: 0.6, line2Pos: 0.5, line2Sigma: 1.3, line2Ang: [0, -0.1, 0.1, 0],
    innerAmp: 0.1, innerPos: 2.5, innerSigma: 0.7, innerAng: [-0.15, -0.05, -0.1, -0.25], glowAmp: 0.22,
    glowOffset: 1.1, glowDecay: 12, glowPower: 0.8, glowShape: 0.5, glowRise: 0.3, glow2Amp: 0.15,
    glow2Decay: 3, glow2Power: 2.8, glow2Shape: 0.8, glow2U: -0.75, dark: 0.02, darkW: 1.5, oglowDecay: 0.4,
    bandK: 0.5, bandEnd: 0.5, bandSoft: 0.75, blur: 0, bias: [-1.1, 69.9, 107], biasU: [18.5, 5.3, 1.9],
    biasV: [-7.9, 10.4, 5.9], glow2: [65, 207, 253], glow: [213, 198, 235], line2: [-2, 18, 16],
    inner: [220, 238, 255], outer: [120, 166, 204], haze: [0, 0, 0], spotCol: [252, 248, 253],
    gain: [0.3, 0.3, 0.3], gainU: [0.002, 0.002, 0.007], gainV: [0, -0.005, -0.001], oglow: [14, 9, 0],
    oglowAmp: 1, inset: [0, -0.25, 0, -0.25],
  },
  // </fit:drop-b1>
  // <fit:drop-b9> drop-b9: fitted by tools/fit_panels.py b9 --fresh
  'drop-b9': { ...BASE,
    bevel: 2, refract: -13, flare: 0.5, hazeA: 0, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0],
    spots: [-0.48, -0.9, 0.2, 1.14, 0.33, -0.94, 0.12, 0.34, -0.39, 0.76, 0.14, 0.93, 0.565, 0.72, 0.28, 0.27],
    outerAmp: 0.3, outerB: 0.65, outerBx: -0.2, outerAng: [0.5, -0.4, -0.65, -0.05], outerU: 0.05,
    outerUN: -1.3, innerU: 0.05, innerUN: -0.6, innerPosX: 0.6, line2Amp: 0.05, line2Pos: 0.5,
    line2Sigma: 1.7, line2Ang: [0.15, 0, 0, 0], innerAmp: -0.15, innerPos: 2.5, innerSigma: 0.9,
    innerAng: [-0.15, 0.3, -0.15, -0.35], glowAmp: 0.3, glowOffset: 1.1, glowDecay: 0.5, glowPower: 6.8,
    glowShape: 1.6, glowRise: 0.6, glow2Amp: 0.05, glow2Offset: 3, glow2Decay: 10, glow2Power: 3.6,
    glow2Shape: 0.7, glow2U: -0.09, dark: 0.05, darkW: 1.2, oglowDecay: 1.6, bandK: 0, bandSoft: 1.1,
    blur: 1.5, bias: [14.2, 97.7, 153.8], biasU: [-20.7, -1.7, 1.3], biasV: [53.2, 31, 11.9],
    glow2: [243, 196, 257], glow: [10, 66, 165], line2: [208, 151, 181], inner: [247, 259, 255],
    outer: [226, 258, 267], haze: [0, 0, 0], spotCol: [256, 265, 255], gain: [0.3, 0.3, 0.3],
    gainU: [0, -0.008, -0.002], gainV: [0.002, -0.007, 0], oglow: [31, 14, 1], oglowAmp: 1,
    inset: [-0.25, -1, 0, 0.5],
  },
  // </fit:drop-b9>
  // <fit:drop-bead> b3, the sidebar water bead: fitted by tools/fit_panels.py b3 (oglow >= 0; unsolved colours at BASE)
  'drop-bead': { ...BASE,
    bevel: 13.5, refract: -10.5, flare: 0.5, hazeA: 0.075, hazeAx: 0.4, hazeAy: 0.125,
    lobe: [1, 0.65, 8, -0.075], lobe2: [-0.35, 2.8, 41, 0.45],
    spots: [-0.39, -0.6, 0.075, 0.96, 0.31, -0.71, 0.22, 1.36, -0.45, 0.65, 0.125, 1.07, 0.395, 0.8, 0.085, 0.67],
    outerAmp: 0.66, outerB: 0.538, outerBx: 0.55, outerAng: [0.163, 1.238, 0.663, 0.037], outerU: -0.325,
    outerUN: -0.387, innerU: 0.088, innerUN: 0.4, glowU: -0.263, innerPosX: 0.375, line2Amp: 0, line2Pos: 1.3,
    line2Sigma: 0.5, line2Ang: [0.275, -0.275, -0.375, 0], innerAmp: 0.3, innerPos: 4.3, innerSigma: 1.75,
    innerAng: [-0.05, -0.05, -0.2, -0.05], glowAmp: 0.28, glowOffset: 12.1, glowDecay: 33, glowPower: 1,
    glowShape: 3, glow2Amp: 0.125, glow2Offset: 3.25, glow2Decay: 23.25, glow2Power: 2.2, glow2Shape: 0.5,
    glow2U: 0.585, dark: 0.38, darkW: 0.3, oglowDecay: 0.85, bandK: 1.2, bandEnd: 1.75, bandSoft: 0.225,
    blur: 2, bias: [77.1, 169.3, 182.3], biasU: [64.8, 70.8, 31.9], biasV: [78.3, 82, 44],
    glow2: [252, 158, 197], glow: [255, 213, 219], line2: [215, 256, 272], inner: [219, 257, 266],
    outer: [34, 146, 213], haze: [-17, 83, 187], spotCol: [258, 268, 257], gain: [0.3, 0.3, 0.3],
    gainU: [0.089, 0.004, -0.006], gainV: [-0.044, -0.018, -0.002], oglow: [0, 7, 20], oglowAmp: 1,
    inset: [-0.25, 0.812, 0.125, -1],
  },
  // </fit:drop-bead>
  // <fit:drop-grass> fitted by tools/fit.py drop-grass
  'drop-grass': { ...BASE,
    bevel: 14.5, refract: -1, flare: 0.5, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0], outerAmp: 0.36,
    outerB: 1.438, outerAng: [0.038, -0.1, 0.138, 0.075], outerU: 0.15, outerUN: 0.1, innerU: 0.088,
    innerUN: 0, glowU: -0.075, innerPosX: -1, line2Amp: 0, line2Pos: 1.6, line2Sigma: 0.65,
    line2Ang: [0.113, 0.375, 0.462, 0], innerAmp: 0.1, innerPos: 6.1, innerSigma: 2.9,
    innerAng: [0.1, 0.063, 0.062, -0.1], glowAmp: 0.34, glowOffset: 2.1, glowDecay: 24, glowPower: 1.4,
    glowShape: 3, glowRise: 1.275, glow2Amp: 0.913, glow2Offset: 2.375, glow2Decay: 6, glow2Power: 2.4,
    glow2Shape: 1.35, glow2U: 0.533, dark: 0.215, darkW: 2.175, oglowDecay: 1.05, bandK: 0.95, bandEnd: 0.25,
    bandSoft: 0.1, blur: 0.5, bias: [32.9, 111.2, 41.3], biasU: [-60.2, -85.9, -6.8],
    biasV: [47.3, -8.9, 40.7], glow2: [203, 220, 206], glow: [218, 254, 190], line2: [86, 156, 86],
    inner: [184, 251, -14], outer: [30, 83, 43], haze: [0, 0, 0], gain: [0.246, 0.15, 1.078],
    gainU: [0.178, 0.292, -0.148], gainV: [0.393, 0.292, 0.048], oglow: [49, 61, 101], oglowAmp: 1,
    inset: [0.5, -1.75, 1.438, 0.938],
  },
  // </fit:drop-grass>
  // <fit:drop-faint> fitted by tools/fit.py drop-faint
  'drop-faint': { ...BASE,
    bevel: 2, flare: 0.5, hazeAx: -0.05, hazeAy: 0.1, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0],
    outerAmp: 0.54, outerB: 0.8, outerBx: -0.2, outerAng: [0.25, 0.35, 0.425, 0.25], outerU: 0.325,
    outerUN: -0.125, innerU: 0, innerUN: -0.5, glowU: 0.05, innerPosX: -0.45, line2Pos: 0.7, line2Sigma: 1,
    line2Ang: [0.25, -0.05, 0, 0], innerAmp: -0.1, innerPos: 1.6, innerAng: [0.15, 0.075, 0.2, -0.25],
    glowAmp: 0.22, glowOffset: 0, glowDecay: 0.5, glowPower: 0.5, glowShape: 0.8, glow2Amp: 0.725,
    glow2Offset: 1.5, glow2Decay: 3, glow2Shape: 2.6, glow2U: -0.39, dark: 0, darkW: 1.5, oglowDecay: 1.2,
    bandK: 0.6, bandEnd: 0.5, bandSoft: 1, blur: 0, bias: [168, 195.7, 210], biasU: [-7.3, -4.2, -0.5],
    biasV: [33.2, 19.7, 5.5], glow2: [256, 256, 256], glow: [254, 232, 238], line2: [28, 146, 215],
    inner: [257, 256, 256], outer: [252, 260, 255], haze: [1, 121, 209], gain: [0.15, 0.15, 0.15],
    gainU: [-0.025, -0.001, -0.003], gainV: [-0.104, -0.023, -0.003], oglow: [13, 8, 2], oglowAmp: 1,
    inset: [-0.5, 0, 1.25, 0.25],
  },
  // </fit:drop-faint>
  // <fit:bokeh> fitted by tools/fit.py bokeh
  bokeh: { ...BASE,
    bevel: 40, refract: -3, flare: 0.5, hazeA: -0.05, hazeAx: -0.05, hazeAy: -0.1, lobe: [0, -1, 20, 0],
    lobe2: [0.4, 0.8, 20, 0.05], outerAmp: 0.3, outerB: 0.5, outerBx: -0.3,
    outerAng: [0.25, -0.05, -0.125, -0.25], outerU: 0.425, outerUN: -0.05, innerU: -0.1, innerUN: 0.05,
    glowU: -0.15, innerPosX: 1.35, line2Amp: 0.225, line2Pos: 1, line2Sigma: 1.4,
    line2Ang: [-0.025, -0.075, 0, 0], innerAmp: -0.025, innerPos: 3.4, innerSigma: 2.6,
    innerAng: [-0.05, 0.05, 0.05, 0.1], glowAmp: 0.22, glowOffset: 4.3, glowDecay: 6, glowPower: 1.2,
    glowShape: 1.3, glow2Amp: 0.275, glow2Offset: 1, glow2Decay: 3, glow2Power: 1, glow2Shape: 1.1,
    glow2U: -0.015, dark: 0.015, darkStart: 0.75, darkW: 0.9, oglowDecay: 3, bandK: 1.15, bandSoft: 0.375,
    blur: 1.25, bias: [79, 181.8, 197.4], biasU: [5, 1, -2.2], biasV: [-8.4, -3.6, -1.8],
    glow2: [57, 202, 249], glow: [224, 236, 232], line2: [189, 223, 235], inner: [207, 224, 232],
    outer: [171, 219, 237], haze: [255, 188, 211], gain: [0.341, 0.15, 0.15], gainU: [-0.011, -0.005, 0.001],
    gainV: [-0.038, 0, 0.001], oglow: [10, 4, 1], oglowAmp: 1, inset: [0.5, 0, 0.125, 0.5],
  },
  // </fit:bokeh>
  // <fit:bubble-blue> fitted by tools/fit.py bubble-blue
  'bubble-blue': { ...BASE,
    bevel: 23, refract: 15, flare: 0.5, hazeA: 0.5, hazeAx: 0.1, hazeAy: -0.1, lobe: [-0.4, -0.6, 14, 0.1],
    lobe2: [-1.2, 1, 20, -0.325], outerAmp: 0.58, outerB: 1.55, outerBx: -0.4, outerAng: [0, -0.075, -0.1, 0],
    innerUN: 0.15, glowU: -0.025, innerPosX: 0.05, line2Amp: 0.2, line2Pos: 1.2, line2Sigma: 0.4,
    line2Ang: [0.15, -0.2, -0.225, 0], innerAmp: -0.05, innerPos: 2.5, innerSigma: 1,
    innerAng: [0.1, -0.35, -0.25, 0.2], glowAmp: 1.06, glowOffset: 1.3, glowDecay: 14, glowPower: 0.5,
    glowShape: 1.5, glowRise: 0.75, glow2Amp: 1.275, glow2Offset: 0.5, glow2Decay: 9, glow2Power: 3.2,
    glow2Shape: 2.5, glow2U: -0.465, dark: 0.065, darkW: 1.05, oglowDecay: 0.9, bandK: 1.2, bandEnd: 0.5,
    bandSoft: 0.1, blur: 1, bias: [66.3, 175.6, 411.2], biasU: [20.8, 43, 135.2],
    biasV: [-106.5, -131.3, -224.5], glow2: [85, 173, 254], glow: [30, 134, 250], line2: [-7, 48, 203],
    inner: [168, 179, 210], outer: [104, 192, 250], haze: [5, 62, 13], gain: [0.15, 0.15, 0.15],
    gainU: [0, 0, 0], gainV: [0, 0, 0], oglow: [13, 0, 0], oglowAmp: 1, inset: [0.5, 0.375, -0.5, -0.25],
  },
  // </fit:bubble-blue>
  // <fit:bubble> starting point
  bubble: { ...BASE, shape: 2, bevel: 14, refract: 5, flare: 0, gain: [0.95, 0.95, 0.95], bias: [6, 8, 8],
    outer: [235, 248, 255], outerAmp: 0.6, outerB: 1.1, glow: [235, 248, 255], glowAmp: 0.4, glowDecay: 3, glowDir: 60,
    glow2: [255, 255, 255], glow2Amp: 0.5, glow2Offset: 2, glow2Decay: 2.5, glow2Dir: -125, dark: 0.04, darkW: 1 },
  // </fit:bubble>
};

// Texture that survives the frost, per channel: the reference's texture energy over the panel
// divided by the energy of the background's band-pass at level 0.75 (tools/texture.py). Kept out of
// the fit blocks: the fitter cannot see texture that is misregistered between reference and wallpaper.
export const TEXTURE = {
  feed: [0.376, 0.272, 0.247],
  'card-grass': [0.25, 0.205, 0.165],
  account: [0.135, 0.129, 0.155],
};
for (const [k, v] of Object.entries(TEXTURE)) MATERIALS[k] = { ...MATERIALS[k], detail: v, detailL: 0.75 };

// Drops, set by hand after the b10 fit: a clear soap bubble transmits everything (over the deep-blue
// sky the fit cannot tell the red gain, and 0.85 tints drops on light glass cyan); the faint drops
// over the right column are the same bubble with every light term dimmed.
MATERIALS.drop = { ...MATERIALS.drop, gain: [1, 1, 1] };
const dim = (m, k) => ({ ...m, glowAmp: m.glowAmp * k, glow2Amp: m.glow2Amp * k, outerAmp: m.outerAmp * k,
  innerAmp: m.innerAmp * k, dark: m.dark * k, oglowAmp: m.oglowAmp * k,
  spots: m.spots.map((v, i) => (i % 4 === 3 ? v * k : v)) });
MATERIALS['drop-faint'] = dim(MATERIALS.drop, 0.45);
// on the grass the same bubble reads softer inside (it is a lens) and its edge catches light, not shade
MATERIALS['drop-grass'] = { ...MATERIALS.drop, dark: 0, blur: 1, outerAmp: 0.55, innerAmp: 0.3 };
// Corner light (LIGHT.light2) on the surfaces under it: [body, outer line] multipliers (tools/fit_light2.py)
// Right card's specular glare (two spots and the streak between them; tools/fit_spots.py on the card's top-right)
MATERIALS['card-clear'] = { ...MATERIALS['card-clear'], spotCol: [255, 254, 255],
  spots: [0.7512, -0.8101, 0.1336, 1.0, 0.8998, -0.4637, 0.0606, 0.987, 0.8133, -0.6975, 0.105, 0.506, 0.9287, -0.3855, 0.0553, 0.425] };
// Avatars on rows 2-3: in the reference every avatar is its local feed body minus ~(21, 10, 3), and the feed is lighter
// behind row 1 than behind rows 2-3; the renderer builds the avatar from the wallpaper, so the row-1 fit is shifted by the
// measured difference (rows 2-3 minus render, mean over r < 26). bias and haze move together: the body moves by exactly d.
const shiftBody = (m, d) => ({ ...m, bias: m.bias.map((v, i) => v + d[i]), haze: m.haze.map((v, i) => v + d[i]) });
MATERIALS['avatar-2'] = shiftBody(MATERIALS.avatar, [-15, -6, -1]);
// The sidebar is the clear (navigation) glass: in the reference its clouds are crisp. Detail energy in a clean patch
// (x 120-285, y 180-590; difference-of-Gaussians bands 0-2 / 1-4 / 2-8 px) is 0.82 / 1.58 / 2.85 there, more than the
// raw wallpaper through the nav's gain (0.60 / 1.20 / 2.06), while the fitted blur level 1.5 left 0.14 / 0.45 / 1.37.
// The fit chose the blur on MAE, which is blind here (level 1.5 -> 0: 8.50 -> 8.65 over the sidebar, 7.11 -> 7.06 in the
// patch): the reference's clouds are only partly registered with this wallpaper. Kept out of the fit block.
// Registered check (iter 25): regressing each band on the wallpaper's same band (slope = transmitted detail), the
// reference's sidebar passes 0.25 / 0.45 of the mid / coarse band; bare areas pass 0.43 / 0.9, so ~0.58 / 0.5 through
// the glass. Level 0 renders 0.55 / 0.57, level 1.5 rendered 0.16 / 0.40.
MATERIALS.nav = { ...MATERIALS.nav, blur: 0 };
// The frame keeps its fitted level 2 (frosted). Level 1 was tried (iter 25) and the same registered check rejected it:
// coarse-band transmission under the pill 0.49 in the reference, 0.48 at level 2, 0.90 at level 1; right margin
// 0.29 / 0.33 / 0.51; left margin 0.14 / 0.23 / 0.34; column gap 0.04 / 0.16 / 0.44. The checkerboard shows faintly
// through the frame, as frosted glass; the clear pill and sidebar carry the bent grid.
// Frame tints (tools/fit_blobs.py --glass frame): the plane fit leaves smooth, non-planar residuals on the frame's
// visible pixels. First four (--k 4, iter-26 render): header too dark left of the flare, lifted beside the pill, the
// bottom edge below the column gap too dark: frame-visible MAE 8.83 -> 6.92 simulated. Next four (--k 4 --pad 2
// --weight-box 1034,34,1407,94,10 on the iter-27 render, the pill crop weighted like its 40%): the strip under the pill,
// the dark corner between the pill and the gear, the flare's faster fall left of the pill, the bottom right: frame
// pixels in the pill crop 6.75 -> 4.89, all frame pixels 8.00 -> 7.35 simulated. Centres on visible pixels only.
MATERIALS.frame = { ...MATERIALS.frame, tints: [
  [-0.8113, -0.9181, 160, 10, -25.1, -11.9, -10.1],
  [0.7314, -0.869, 80, 80, 10.9, -16.4, -12.7],
  [0.323, 0.9734, 40, 10, 36.8, 22.4, 32.1],
  [-0.539, -0.9672, 80, 10, -13.4, 15.9, 16.9],
  [0.4592, -0.869, 80, 10, 16.7, 11.8, -2.5],
  [0.8675, -0.9672, 20, 20, -6.4, -21.8, -14.5],
  [0.1416, -0.9181, 40, 20, -14.1, -10.8, -3.1],
  [0.7314, 0.9734, 80, 80, -22.6, -6.9, -13.7],
] };
// Pill rim details the angular terms cannot place (they reach the straight edges too), measured at 1x: the inner line
// flares to L 240-249 at both right-cap corners (render ~185), the top outer line dips at x 1254-1302 (L 132-166 vs
// 158-180) and peaks at x 1314-1338 (171-194 vs 150-156). Element-space intensity blobs, amplitudes by single-shot
// trials (pill crop 4.529 -> 4.458; top rim 8.91 -> 7.52, right corners 9.88 / 7.94 -> 9.12 / 7.13).
// The left cap (rays from its centre): the inner line shows on the upper-left arc at ~3.4 px (the model puts it at 2.6)
// and faintly on the lower-left at ~2.75 px; the dark ring outside the left cap is ~19 darker than the model's.
// Blobs 3-4 with depth offsets, darkL 0.15 (left cap 5.27 -> 5.04, its middle 5.72 -> 5.50).
MATERIALS.pill = { ...MATERIALS.pill,
  innerBlob1: [0.908, -0.857, 5, 0.6], innerBlob2: [0.948, 0.667, 5, 0.6],
  innerBlob3: [-0.914, -0.781, 6, 1.1], innerBlob4: [-0.928, 0.70, 4, 0.3], innerBlobDepth: [0, 0, 0.8, -0.3],
  darkL: 0.15, blob1: [0.62, -1, 16, 0.5], blob2: [0.33, -1, 24, -0.2] };
// The right column is frosted in the reference (flat, grain-like detail ~0.7 in every band, uncorrelated with the
// wallpaper); level 1.5 matches its coarse detail (0.79 vs 0.69-0.76; level 2 gave 0.47) and keeps the checkerboard
// visible as frosted glass (~17% transmission, was ~5%); MAE 5.64 -> 5.66. Registered check (iter 25): coarse-band
// transmission 0.07 in the reference, 0.08 at level 1.5, 0.03 at level 2.
MATERIALS.rightcol = { ...MATERIALS.rightcol, blur: 1.5 };
const LIGHT2 = { frame: [1, 0.712] };
for (const [k, v] of Object.entries(LIGHT2)) MATERIALS[k] = { ...MATERIALS[k], light2: v[0], light2Rim: v[1] };

// The reference's backdrop is the wallpaper with a depth of field: the foreground grass is out of focus, the sky
// is not. Measured as the blur that gives the wallpaper the reference's gradient energy in bare areas, by band:
// y<600 ~0, 600-800 ~0.8, 800-900 1.3, 900-960 1.4, 960-1024 1.8 px -> sigma = 0.0037 * max(0, y - 520) (wallpaper px).
export const LIGHT = {
  dof: { slope: 0.0037, y0: 520 },
  // Global flare ("sun") on the frame's top rim; lights every glass surface inside the frame.
  // Fitted (tools/fit.py frame): elliptical falloff exp(-|d/L|^gamma) plus one soft ray.
  flare: { x: 908.5, y: 15.0, amp: 0.85, lx: 200.0, ly: 75.0, gamma: 3.7 },
  flareColor: [231, 251, 255],
  ray: { angle: 70.0, width: 45.0, length: 130.0, amp: 0.225 },
  // Corner light: the corner bloom lights the frame's right bevel and the top rim beside it. Two elliptical
  // lobes exp(-r^gamma), clipped to the frame, positions relative to the frame's top-right corner (1485, 25);
  // fitted with the bloom by tools/fit_corner.py over the render without either (?debug=nocorner).
  light2: {
    lobes: [{ x: 1497.088, y: 76.75, lx: 40.15, ly: 36.25, amp: 1.356, gamma: 1.759 },
            { x: 1452.5, y: 21.25, lx: 28.125, ly: 10.75, amp: 1.5, gamma: 2.559 }],
    color: [145.4, 187.2, 235.1],
  },
};

// Dark theme (explicit ?theme=dark only): the same glass at night. The plate is graded darker (BG_GRADE_DARK); every
// material keeps its shape, rims and transmission, but the light it adds is dimmed, so milky bodies and haze become
// smoked glass, glows soften and the thin lines stay bright. Accent surfaces (the blue buttons, the chip, the bead)
// keep more of their colour. tools/css_glass.py builds the CSS fallback's dark rules from the same table.
export const BG_GRADE_DARK = { mul: [0.42, 0.48, 0.62], add: [0.0, 0.01, 0.05] };
const ACCENT = new Set(['button', 'compose', 'post', 'chip', 'avatar-ring', 'drop-bead']);
const scale = (v, k) => v.map((x) => x * k);
function darkGlass(name, m) {
  const kb = ACCENT.has(name) ? 0.7 : 0.3;
  return {
    ...m,
    bias: scale(m.bias, kb), biasU: scale(m.biasU, kb), biasV: scale(m.biasV, kb),
    haze: scale(m.haze, ACCENT.has(name) ? 0.7 : 0.35),
    glow: scale(m.glow, 0.6), glow2: scale(m.glow2, 0.6),
    line2: scale(m.line2, 0.8), inner: scale(m.inner, 0.9), outer: scale(m.outer, 0.95),
    oglow: scale(m.oglow, 0.5),
    tints: m.tints.map((t) => [...t.slice(0, 4), ...scale(t.slice(4), kb)]),
  };
}
export const MATERIALS_DARK = Object.fromEntries(Object.entries(MATERIALS).map(([k, m]) => [k, darkGlass(k, m)]));
export const LIGHT_DARK = {
  ...LIGHT,
  flare: { ...LIGHT.flare, amp: LIGHT.flare.amp * 0.55 },
  flareColor: [170, 205, 240],
  ray: { ...LIGHT.ray, amp: LIGHT.ray.amp * 0.55 },
  light2: { ...LIGHT.light2, lobes: LIGHT.light2.lobes.map((l) => ({ ...l, amp: l.amp * 0.6 })) },
};

// Pack a material into 63 vec4 slots for `uniform vec4 uM[63]` (see the shader).
export function packMaterial(m) {
  const c = (v) => [v[0] / 255, v[1] / 255, v[2] / 255];
  const s = [
    [0, m.shape, m.bevel, m.refract],                       // 0: (radius set per element), shape, B, A
    [m.ior, m.dispersion, m.blur, m.flare],                 // 1
    [...m.gain, m.sat],                                     // 2
    [...c(m.bias), Math.max(m.bandSoft, 0.05)],             // 3
    [...c(m.haze), m.hazeA],                                // 4
    [m.hazeAx, m.hazeAy, m.bandK, m.bandEnd],               // 5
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
    [...c(m.glossCol), m.light2],                           // 19  .w: corner light on the body
    m.shadow,                                               // 20
    [...c(m.oglow), m.darkStart],                           // 21
    m.sheen.map((v) => v / 255),                            // 22
    [m.glowDir, m.glow2Dir, m.glowFlare, m.glow2Flare],     // 23
    [...m.gainU, m.detail[0]],                              // 24  .w: detail (band-pass) gain R
    [...m.gainV, m.detail[1]],                              // 25  .w: detail gain G
    [...c(m.biasU), m.detail[2]],                           // 26  .w: detail gain B
    [...c(m.biasV), m.detailL],                             // 27  .w: detail level
    [...c(m.glow2), m.glow2Amp],                            // 28
    [m.glow2Offset, m.glow2Decay, m.glow2Power, m.glow2Shape], // 29
    m.lobe2,                                                // 30
    [m.glow2U, m.glowRise, m.glow2Rise, m.glowVert],        // 31
    [...c(m.line2), m.line2Amp],                            // 32
    [m.line2Pos, m.line2Sigma, m.line2Flare, m.glowU],      // 33
    m.line2Ang,                                             // 34
    [m.outerU, m.outerUN, m.innerU, m.innerUN],             // 35
    [...c(m.spotCol), m.light2Rim],                         // 36  .w: corner light on the outer line
    m.spots.slice(0, 4), m.spots.slice(4, 8), m.spots.slice(8, 12), m.spots.slice(12, 16),   // 37-40
    [m.innerPosY, m.line2PosY, m.darkL, 0],                 // 41
  ];
  for (let i = 0; i < 8; i++) {                             // 42-57: tints (position + sigmas, colour + flag)
    const t = m.tints[i];
    s.push(t ? [t[0], t[1], t[2], t[3]] : [0, 0, 1, 1], t ? [t[4] / 255, t[5] / 255, t[6] / 255, 1] : [0, 0, 0, 0]);
  }
  s.push(m.innerBlob1, m.innerBlob2, m.innerBlob3, m.innerBlob4);   // 58-61: inner-line intensity blobs
  s.push(m.innerBlobDepth);                                 // 62: their depth offsets (px)
  return s;
}
