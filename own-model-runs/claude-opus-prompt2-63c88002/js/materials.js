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
  glowVert: 0,         // 1: glows measured straight along y from the top/bottom boundary (no medial-axis seam)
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

  // ---- starting points for the layout's surfaces; each is refined by tools/fit.py
  // <fit:account> fitted by tools/fit.py account
  account: { ...BASE,
    bevel: 40, refract: 15, flare: 0.5, lobe: [0, -1, 60, 0], lobe2: [0, 1, 60, 0], outerAmp: 0.58,
    outerB: 1.4, outerBx: 0.6, outerAng: [-0.05, -0.15, -0.15, -0.25], outerU: 0.1, outerUN: 0.05,
    innerU: -0.125, innerUN: 0.375, glowU: 0.425, innerPosX: 0.15, line2Amp: 0.45, line2Pos: 3.5,
    line2Sigma: 1, line2Ang: [0.025, 0.275, 0.2, 0], innerAmp: 0.45, innerPos: 6.5, innerSigma: 0.65,
    innerAng: [0.225, 0.075, 0.025, -0.8], glowOffset: 2.5, glowDecay: 36.75, glowShape: 0.5, glowRise: 0.3,
    glow2Amp: 0.775, glow2Offset: 0.75, glow2Decay: 5, glow2Shape: 0.6, glow2U: 0.15, dark: 0.11, darkW: 1.65,
    oglowDecay: 0.8, bandK: 0.35, bandEnd: 5.75, bandSoft: 0.1, glowVert: 1, blur: 1.75,
    bias: [59.5, 133, 71.2], biasU: [8.2, 20.6, -10.2], biasV: [9.9, 18.9, -7.3], glow2: [214, 240, 248],
    glow: [229, 248, 254], line2: [139, 207, 163], inner: [237, 252, 255], outer: [244, 255, 255],
    haze: [0, 0, 0], gain: [0.379, 0.173, 0.15], gainU: [-0.421, -0.225, -0.322],
    gainV: [-0.458, -0.195, 0.1], oglow: [29, 14, 39], oglowAmp: 1, inset: [-0.125, -0.375, -0.375, 0],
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
    biasV: [-2.9, -6.1, -6.8], glow2: [45, 184, 255], glow: [255, 248, 250], line2: [246, 252, 255],
    inner: [14, 121, 221], outer: [245, 255, 255], haze: [0, 140, 248], gain: [0.15, 0.15, 0.15],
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
    bias: [305.8, 257.2, 242.4], biasU: [18.8, 3.3, 1.6], biasV: [-82.6, -37.3, -6.2], glow2: [233, 252, 255],
    glow: [44, 144, 1], line2: [180, 217, 240], inner: [255, 252, 253], outer: [255, 253, 254],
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
    inner: [250, 255, 255], outer: [243, 253, 255], haze: [255, 255, 250], gain: [0.327, 0.237, 0.222],
    gainU: [0.255, 0.23, 0.2], gainV: [-0.016, 0.056, 0.144], oglow: [26, 29, 38], oglowAmp: 1,
    inset: [0, 0, -0.25, 0.25],
  },
  // </fit:rightcol>
  // <fit:card-thumb> fitted by tools/fit.py card-thumb
  'card-thumb': { ...BASE,
    bevel: 27, refract: -15, flare: 0.6, hazeA: -0.025, lobe: [-0.2, -0.9, 57, 0.05],
    lobe2: [0.1, 0.9, 66, 0.05], outerAmp: 0.82, outerB: 1.25, outerBx: -0.2,
    outerAng: [0, -0.1, 0.025, -0.025], outerU: -0.05, outerUN: -0.05, innerUN: -0.125, glowU: 0.125,
    innerPosX: 0.45, line2Pos: 1.6, line2Ang: [0.025, 0.15, -0.125, 0], innerAmp: 0.175, innerPos: 1,
    innerSigma: 1.5, innerAng: [0.05, 0.2, -0.275, -0.025], glowAmp: 0.06, glowOffset: 2.9, glowDecay: 3,
    glowPower: 0.7, glowShape: 0.5, glowRise: 1.65, glow2Amp: 0.1, glow2Decay: 2, glow2Power: 8,
    glow2Shape: 3, glow2U: 0.06, dark: 0.08, darkStart: 0.9, darkW: 1.2, oglowDecay: 3, blur: 0.125,
    bias: [186.2, 202.9, 211.2], biasU: [-8.4, -4.1, -6.3], biasV: [-27.8, -15.9, -7.2],
    glow2: [149, 88, 158], glow: [95, 199, 247], line2: [0, 101, 183], inner: [205, 236, 251],
    outer: [242, 250, 254], haze: [19, 122, 215], gain: [0.15, 0.15, 0.15], gainU: [-0.013, 0.012, 0.023],
    gainV: [0.01, 0.021, 0.015], oglow: [0, 0, 0], oglowAmp: 1, inset: [0, 0.25, -0.5, -0.375],
  },
  // </fit:card-thumb>
  // <fit:compose> fitted by tools/fit.py compose
  compose: { ...BASE,
    bevel: 34, refract: 15, flare: 0.5, hazeA: 0.1, hazeAx: 0.1, hazeAy: -0.05, lobe: [0.3, -2.4, 50, -0.55],
    lobe2: [-0.1, 0.1, 11, 0.225], outerAmp: 0.26, outerB: 1.4, outerBx: -0.6,
    outerAng: [-0.375, -0.525, -0.1, -0.275], outerUN: -0.05, innerUN: -0.075, glowU: 0.075, innerPosX: 0.45,
    line2Pos: 1.2, line2Sigma: 1.1, line2Ang: [0.075, -0.1, -0.05, 0], innerAmp: 0.35, innerPos: 1.9,
    innerSigma: 0.7, innerAng: [-0.125, 0.15, -0.15, 0], glowAmp: 1.02, glowOffset: 3.9, glowDecay: 9.75,
    glowPower: 0.5, glow2Amp: 0.3, glow2Offset: 0.75, glow2Decay: 13.5, glow2Power: 1, glow2Shape: 1,
    glow2U: -0.195, dark: 0.095, darkW: 2.25, oglowDecay: 1, blur: 2, bias: [-27, 83.9, 217.7],
    biasU: [-18.6, -10.7, -0.3], biasV: [-42.1, -52.9, -23], glow2: [255, 161, 228], glow: [4, 153, 224],
    line2: [118, 18, 218], inner: [88, 241, 255], outer: [201, 255, 255], haze: [185, 194, 246],
    gain: [0.15, 0.264, 0.15], gainU: [-0.13, 0.007, -0.114], gainV: [0.328, -0.119, -0.065],
    oglow: [0, 20, 114], oglowAmp: 1, inset: [-0.25, -0.25, 2, -1.125],
  },
  // </fit:compose>
  // <fit:nav> fitted by tools/fit.py nav
  nav: { ...BASE,
    bevel: 6, refract: 10, flare: 0.5, lobe: [0, -1, 60, 0], lobe2: [0, 1, 60, 0], outerAmp: 0.62,
    outerB: 1.55, outerBx: 0.6, outerAng: [0.2, -0.05, 0.1, -0.2], outerUN: 0.15, innerU: 0.15,
    innerUN: -0.05, glowU: -0.25, innerPosX: 2.5, line2Amp: 0, line2Pos: 0.5, line2Sigma: 1.6,
    line2Ang: [0.45, 0.2, 0.2, 0], innerAmp: 0.2, innerPos: 6.5, innerSigma: 4,
    innerAng: [-0.1, 0.25, 0.15, 0.05], glowAmp: 0.86, glowOffset: 1.9, glowDecay: 54, glowShape: 0.5,
    glowRise: 1.5, glow2Amp: 0.65, glow2Offset: 11.5, glow2Decay: 59, glow2Shape: 1.9, glow2U: 0.12,
    dark: 0.14, darkW: 1.2, oglowDecay: 1.2, bandK: 0, bandEnd: 12.5, bandSoft: 3, glowVert: 1, blur: 1.75,
    bias: [21.5, 72.6, 75.4], biasU: [-7.9, -33.2, 35], biasV: [35.3, 13.5, -37.2], glow2: [216, 254, 255],
    glow: [64, 154, 86], line2: [44, 116, 188], inner: [251, 255, 255], outer: [240, 251, 252],
    haze: [0, 0, 0], gain: [0.635, 0.605, 0.69], gainU: [0.142, 0.193, -0.145], gainV: [0.033, 0.055, 0.209],
    oglow: [0, 0, 17], oglowAmp: 1, inset: [0, -0.5, -0.75, -0.5],
  },
  // </fit:nav>
  // <fit:button> fitted by tools/fit.py button
  button: { ...BASE,
    bevel: 16, refract: 15, flare: 0.5, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0], outerAmp: 0.62,
    outerB: 0.8, outerBx: -0.1, outerAng: [0.15, -0.35, 0, 0.05], innerU: 0.175, innerUN: -0.1, glowU: 0.05,
    innerPosX: 0.75, line2Amp: 0.05, line2Pos: 2.4, line2Sigma: 0.6, line2Ang: [1.125, -0.3, -0.25, 0],
    innerAmp: 0.3, innerPos: 3.1, innerSigma: 0.7, innerAng: [-0.05, -0.25, -0.05, 0], glowAmp: 0.7,
    glowOffset: 2.7, glowDecay: 9.75, glowPower: 0.9, glowShape: 1.1, glow2Amp: 0.425, glow2Offset: 3.25,
    glow2Decay: 12, glow2Power: 0.5, glow2Shape: 1.7, glow2U: -0.27, dark: 0.065, darkStart: 0.75, darkW: 1.5,
    oglowDecay: 0.4, blur: 1, bias: [2.9, 74.7, 196.9], biasU: [5.5, -13.7, 0.3], biasV: [3.1, -57.5, -18],
    glow2: [180, 218, 255], glow: [3, 194, 255], line2: [235, 252, 231], inner: [179, 243, 255],
    outer: [243, 255, 255], haze: [0, 0, 0], gain: [0.179, 0.15, 0.15], gainU: [0.009, 0.022, 0.005],
    gainV: [0, 0.02, 0.013], oglow: [81, 25, 11], oglowAmp: 1, inset: [-0.25, 0, -0.25, -0.25],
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
    biasV: [-76.1, -41.4, -6.4], glow2: [232, 239, 253], glow: [255, 254, 255], line2: [189, 207, 228],
    inner: [241, 251, 254], outer: [245, 255, 255], haze: [17, 138, 226], gain: [0.217, 0.15, 0.15],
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
    glow2: [253, 237, 226], glow: [230, 255, 206], line2: [49, 137, 0], inner: [238, 255, 238],
    outer: [228, 255, 239], haze: [0, 0, 0], gain: [0.559, 0.287, 0.857], gainU: [-0.45, -0.271, -0.85],
    gainV: [0.097, -0.064, -0.122], oglow: [36, 28, 40], oglowAmp: 1, inset: [-0.25, 0, -0.25, -0.5],
  },
  // </fit:card-grass>
  // <fit:chip> fitted by tools/fit.py chip
  chip: { ...BASE,
    bevel: 40, refract: 15, flare: 0.45, hazeA: 0.1, hazeAx: -0.1, hazeAy: 0.05, lobe: [0, -1, 20, 0],
    lobe2: [0.4, 1.7, 74, 0.05], outerAmp: 0.46, outerB: 0.8, outerAng: [-0.25, 0.7, -0.05, 0.15],
    outerFlare: -0.75, outerU: 0.15, outerUN: 0.1, innerU: -0.05, innerUN: -0.025, glowU: -0.1, innerPosX: -1,
    line2Amp: 0.2, line2Pos: 1.8, line2Sigma: 0.8, line2Ang: [0.25, 0.05, 0.075, 0], line2Flare: -1.6,
    innerAmp: 0.125, innerPos: 1, innerSigma: 2.5, innerAng: [0.15, 0, 0.2, -0.05], innerFlare: 1,
    glowAmp: 0.86, glowOffset: 2.3, glowDecay: 3.75, glowPower: 1, glowShape: 0.9, glowFlare: -2.1,
    glow2Amp: 1.025, glow2Decay: 3, glow2Shape: 0.6, glow2Flare: -0.4, glow2U: 0.075, dark: 0.05,
    darkStart: 0.3, darkW: 1.65, oglowDecay: 3, blur: 2, bias: [255, 250.2, 253.9],
    biasU: [-32.9, -28.6, -25.7], biasV: [0, 8.8, 16.4], glow2: [255, 255, 255], glow: [233, 241, 251],
    line2: [197, 219, 247], inner: [255, 255, 252], outer: [252, 255, 255], haze: [5, 16, 13],
    gain: [0.15, 0.15, 0.15], gainU: [-0.002, -0.002, 0], gainV: [-0.01, -0.009, 0], oglow: [0, 0, 1],
    oglowAmp: 1, inset: [-0.25, -0.5, -0.25, 0.25],
  },
  // </fit:chip>
  // <fit:post> fitted by tools/fit.py post
  post: { ...BASE,
    bevel: 2, refract: 15, flare: 0.8, hazeA: 0.35, hazeAx: 0.05, hazeAy: 0.05, lobe: [0, -1.4, 20, 0.05],
    lobe2: [0, 2, 20, 0.6], outerAmp: 0.3, outerB: 1.25, outerBx: -0.4, outerAng: [0.1, -0.3, -0.25, -0.15],
    outerFlare: -1.5, outerUN: 0.05, innerU: -0.1, innerUN: -0.05, innerPosX: 0.3, line2Amp: 0.3,
    line2Pos: 0.5, line2Sigma: 0.5, line2Ang: [-0.1, 0, 0.7, 0], line2Flare: 0, innerAmp: 0.15, innerPos: 1.3,
    innerSigma: 0.7, innerAng: [0.05, -0.1, 0.05, 0.1], innerFlare: -1, glowAmp: 0.78, glowDecay: 6,
    glowPower: 1.2, glowRise: 0.9, glowFlare: 1, glow2Amp: 0.35, glow2Decay: 6, glow2Power: 1.2,
    glow2Shape: 0.7, glow2Flare: 2.4, glow2U: -0.18, dark: 0, darkW: 1.5, oglowDecay: 1.4, blur: 0,
    bias: [175.2, 201.4, 244.3], biasU: [4.3, 4.7, 5.8], biasV: [-45.7, -45.6, 1.5], glow2: [233, 243, 255],
    glow: [181, 217, 255], line2: [128, 170, 235], inner: [226, 242, 254], outer: [255, 255, 255],
    haze: [79, 135, 201], gain: [0.15, 0.15, 0.15], gainU: [-0.003, 0.001, 0.003], gainV: [0, -0.001, -0.004],
    oglow: [0, 0, 0], oglowAmp: 1, inset: [1.5, -0.5, -0.25, -0.5],
  },
  // </fit:post>
  // <fit:avatar> fitted by tools/fit.py avatar
  avatar: { ...BASE,
    bevel: 6, refract: -15, flare: 0.5, hazeA: 0.4, hazeAx: 0.15, hazeAy: 0.05, lobe: [0.2, -0.2, 20, 0.15],
    lobe2: [-1, 1, 14, -0.65], outerAmp: 0.38, outerB: 1.25, outerBx: 0.2, outerAng: [0, 0, -0.1, 0],
    outerUN: -0.05, innerU: -0.1, innerUN: 0.05, glowU: -0.9, innerPosX: -0.6, line2Pos: 2.4, line2Sigma: 0.9,
    line2Ang: [-0.05, -0.8, 0.05, 0], innerAmp: 0.9, innerPos: 1.9, innerSigma: 0.7,
    innerAng: [-0.15, 0.05, 0.95, 0.05], glowAmp: 1.34, glowOffset: 1.1, glowDecay: 0.5, glowShape: 1.7,
    glow2Amp: 1.25, glow2Decay: 3, glow2Power: 0.8, glow2Shape: 3, glow2U: -0.45, dark: 0, darkW: 1.2,
    oglowDecay: 0.2, blur: 2, bias: [216.6, 213.4, 213.5], biasU: [2.5, 1.6, -0.3], biasV: [9.3, 5.3, 1.3],
    glow2: [248, 255, 255], glow: [253, 255, 255], line2: [194, 222, 244], inner: [218, 239, 252],
    outer: [88, 142, 223], haze: [203, 230, 247], gain: [0.15, 0.15, 0.15], gainU: [-0.039, -0.015, 0.002],
    gainV: [-0.013, -0.003, -0.002], oglow: [0, 0, 2], oglowAmp: 1, inset: [0.25, 0.25, 0, -0.5],
  },
  // </fit:avatar>
  // <fit:avatar-ring> fitted by tools/fit.py avatar-ring
  'avatar-ring': { ...BASE,
    bevel: 12, refract: 15, flare: 0.5, hazeA: 0.3, hazeAx: 0.1, lobe: [0.4, -0.8, 26, 0.2],
    lobe2: [-0.2, 0.8, 8, 0.35], outerAmp: 0.62, outerB: 0.95, outerBx: 0.2,
    outerAng: [-0.1, -0.25, -0.1, -0.25], outerUN: 0.15, innerU: 0.3, innerUN: 0.1, glowU: 0.1,
    innerPosX: -0.6, line2Amp: 0.1, line2Pos: 2.8, line2Sigma: 1.5, line2Ang: [-0.15, 0.05, 0.1, 0],
    innerAmp: 0.2, innerPos: 1.3, innerSigma: 0.5, innerAng: [0, -0.1, 0.2, 0.15], glowAmp: 0.22,
    glowDecay: 13.5, glowPower: 0.5, glowShape: 1.5, glowRise: 0.9, glow2Amp: 1.2, glow2Offset: 0.5,
    glow2Decay: 3, glow2Power: 2.4, glow2Shape: 0.7, glow2U: -0.6, dark: 0.11, darkStart: 0.3, darkW: 1.8,
    oglowDecay: 0.6, blur: 2, bias: [128.1, 164.4, 139.6], biasU: [1.1, 0.9, -5.3],
    biasV: [-69.9, -37.3, -54.5], glow2: [180, 205, 182], glow: [188, 229, 170], line2: [144, 186, 150],
    inner: [100, 159, 105], outer: [242, 255, 246], haze: [102, 166, 122], gain: [0.15, 0.15, 0.15],
    gainU: [-0.002, -0.004, -0.001], gainV: [0.002, 0.003, -0.002], oglow: [53, 41, 57], oglowAmp: 1,
    inset: [0.25, 0.25, 0, -0.25],
  },
  // </fit:avatar-ring>
  // <fit:orb-light> fitted by tools/fit.py orb-light
  'orb-light': { ...BASE,
    bevel: 40, refract: -8, flare: 0.5, hazeA: 0.175, lobe: [0, -1, 20, 0], lobe2: [0, 1, 20, 0],
    outerAmp: 0.34, outerB: 0.8, outerBx: -0.2, outerAng: [0.05, 0.65, 0.45, 0.05], outerU: 0.3,
    outerUN: -0.15, innerU: -0.025, innerUN: 0.25, glowU: 0.425, innerPosX: 0.75, line2Amp: 0.025,
    line2Pos: 1.8, line2Sigma: 3, line2Ang: [0, -0.05, 0.1, 0], innerAmp: 0.35, innerPos: 4.3,
    innerSigma: 1.4, innerAng: [0, 0.05, 0.025, 0], glowOffset: 1.7, glowDecay: 24, glowPower: 0.5,
    glowShape: 3, glowRise: 0.45, glow2Amp: 1, glow2Offset: 1.5, glow2Decay: 10.5, glow2Power: 8,
    glow2Shape: 2.2, glow2U: 0.375, dark: 0.095, darkStart: 0.3, darkW: 1.95, oglowDecay: 0.6, blur: 0.375,
    bias: [246.9, 250.4, 264.1], biasU: [-11.1, -5.1, -3.8], biasV: [-43.9, -23, -29.7],
    glow2: [235, 243, 239], glow: [244, 255, 248], line2: [12, 126, 87], inner: [170, 215, 203],
    outer: [255, 255, 252], haze: [52, 53, 56], gain: [0.15, 0.15, 0.15], gainU: [0.051, 0.013, -0.003],
    gainV: [-0.02, -0.014, -0.013], oglow: [25, 15, 40], oglowAmp: 1, inset: [-0.25, -0.25, -0.25, 0.25],
  },
  // </fit:orb-light>
  // <fit:drop> starting point
  drop: { ...BASE, shape: 2, bevel: 14, refract: 5, flare: 0, gain: [0.95, 0.97, 1], bias: [8, 10, 12],
    outer: [20, 70, 140], outerAmp: 0.5, outerB: 1.2, inner: [255, 255, 255], innerAmp: 0.3, innerPos: 2.5, innerSigma: 1,
    innerAng: [0.2, 0.2, 0, 0], haze: [255, 255, 255], lobe: [0.35, -0.45, 2.5, 0.9], dark: 0.1, darkW: 1 },
  // </fit:drop>
  // <fit:drop-grass> starting point
  'drop-grass': { ...BASE, shape: 2, bevel: 14, refract: 5, flare: 0, gain: [0.95, 0.97, 0.95], bias: [10, 14, 8],
    outer: [20, 60, 20], outerAmp: 0.5, outerB: 1.2, inner: [235, 255, 225], innerAmp: 0.3, innerPos: 2.5, innerSigma: 1,
    innerAng: [-0.2, 0.2, 0, 0], haze: [255, 255, 255], lobe: [0.35, -0.45, 2.5, 0.9], dark: 0.1, darkW: 1 },
  // </fit:drop-grass>
  // <fit:drop-faint> starting point
  'drop-faint': { ...BASE, shape: 2, bevel: 10, refract: 2, flare: 0, gain: [0.97, 0.98, 1], bias: [4, 4, 4],
    outer: [150, 190, 230], outerAmp: 0.2, outerB: 1.2, haze: [255, 255, 255], lobe: [0.3, -0.4, 2.0, 0.4], dark: 0.03, darkW: 1 },
  // </fit:drop-faint>
  // <fit:bokeh> starting point
  bokeh: { ...BASE, shape: 2, bevel: 6, refract: 0, flare: 0, gain: [0.94, 0.95, 0.96], bias: [14, 12, 10],
    outerAmp: 0.05, outerB: 2, innerAmp: 0, dark: 0, darkW: 1 },
  // </fit:bokeh>
  // <fit:bubble-blue> starting point
  'bubble-blue': { ...BASE, shape: 2, bevel: 14, refract: 6, flare: 0, gain: [0.35, 0.45, 0.6], bias: [20, 80, 190],
    outer: [190, 225, 255], outerAmp: 0.6, outerB: 1.1, glow2: [235, 245, 255], glow2Amp: 0.5, glow2Offset: 2, glow2Decay: 4,
    dark: 0.05, darkW: 1 },
  // </fit:bubble-blue>
  // <fit:bubble> starting point
  bubble: { ...BASE, shape: 2, bevel: 14, refract: 5, flare: 0, gain: [0.95, 0.95, 0.95], bias: [6, 8, 8],
    outer: [235, 248, 255], outerAmp: 0.6, outerB: 1.1, glow: [235, 248, 255], glowAmp: 0.4, glowDecay: 3, glowDir: 60,
    glow2: [255, 255, 255], glow2Amp: 0.5, glow2Offset: 2, glow2Decay: 2.5, glow2Dir: -125, dark: 0.04, darkW: 1 },
  // </fit:bubble>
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
    [m.glow2U, m.glowRise, m.glow2Rise, m.glowVert],        // 31
    [...c(m.line2), m.line2Amp],                            // 32
    [m.line2Pos, m.line2Sigma, m.line2Flare, m.glowU],      // 33
    m.line2Ang,                                             // 34
    [m.outerU, m.outerUN, m.innerU, m.innerUN],             // 35
  ];
  return s;
}
