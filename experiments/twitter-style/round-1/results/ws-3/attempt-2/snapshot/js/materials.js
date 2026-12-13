// Glass presets for the WebGL renderer, keyed by the element's data-glass value.
// Distances are design pixels (the 1535 x 1024 layout); the renderer scales them.
// Colours are sRGB 0-255 with a 0-1 alpha.
//
//   kind      0 = rounded-rect pane (radius comes from CSS border-radius), 1 = bead
//   bevel     width of the curved rim that bends light (px)
//   refract   how far the bevel displaces the background (px); for beads, the
//             inversion factor of the image seen through the drop
//   inset     distance from the outer rim line to the inner rim line (px)
//   blur      0 sharp, 1 ~2.5px, 2 ~8px, 3 ~20px frost (fractions blend levels)
//   chroma    dispersion: R and B are displaced 1 +/- chroma times as far as G
//   overTop / overBot / range   body colour, a vertical gradient between the two
//             stops; range is [start, end] as fractions of the height, or in px
//             when given as {px: [a, b]}
//   hfade     [start, end, factor]: the body colour's alpha is scaled toward
//             factor between those fractions of the width
//   refractDir / refractPow   -1 = the bevel magnifies what lies inside it
//             (thick convex glass), +1 = it pulls in the world outside; the
//             displacement falls off as (1 - depth/bevel)^refractPow
//   band      how much of the body colour reaches the clear band between rims
//   sat       extra saturation of what is seen through the glass
//   rimO / rimI   brightness of the outer / inner rim line
//   spec      directional specular glints on the bevel (two lights: upper-left
//             key, lower-right fill)
//   fres      bevel reflection of the bright sky
//   gloss / glossCut   Aero "wet" highlight over the top part of a button
//   glow / glowCol      caustic light gathering above the bottom rim
//   edge      [side, top, bottom, width]: soft light just inside the rim on
//             the sides / top / bottom, fading over width px (sheenCol);
//             when null, sheen alone sets the top band
//   specPow   tightness of the glints; rimIFlat: inner rim strength on the
//             flat top and bottom edges (1 = same as on the rounded ends)
//   rimIFlatBot   the same for the flat bottom edge (defaults to rimIFlat)
//   rimTop    [left, right] brightness of the outer rim along the top edge
//   rimBot    extra brightness of the outer rim along the bottom edge
//             (scaled along the width by glowRamp, like the glow)
//   glowStart depth (px) where the caustic glow begins (default: the inner rim)
//   glowLen / glowRamp   how far the glow reaches (px, 0 = automatic) and its
//             strength at the left and right ends
//   pools     up to five soft pools of light inside the glass (directional
//             highlights): [x, y, radius x, radius y, strength], all as
//             fractions of the pane's box, in poolCol (default sheenCol)
//   lens      extra lens-like pull toward the centre within the bevel (px),
//             so lines that cross the rim bend, not just those along it
//   rimTint   0 = white rim lines, 1 = icy blue
//   shadow / shadowSize / halo / haloSize / dark   drop shadow, outer light
//             halo, and the thin dark line that hugs the outside of the rim

const BASE = {
  kind: 0,
  bevel: 12, refract: 8, inset: 5, blur: 0.5, chroma: 0.05,
  overTop: [255, 255, 255, 0.15], overBot: [255, 255, 255, 0.15], range: [0, 1],
  band: 0.6, sat: 0.08,
  rimO: 0.9, rimI: 0.75, spec: 0.8, fres: 0.35,
  gloss: 0, glossCut: 0.5, glow: 0.2, glowCol: [200, 230, 255], sheen: 0.35, sheenCol: [240, 250, 255], rimTint: 0.25,
  shadow: 0.15, shadowSize: 10, halo: 0.06, haloSize: 7, dark: 0.22,
  refractDir: -1, refractPow: 1.5, hfade: [0, 1, 1],
  edge: null, specPow: 40, rimIFlat: 1, rimIFlatBot: null, glowStart: null,
  pools: null, poolCol: null, lens: 0, rimTop: [1, 1], rimBot: 0, glowLen: 0, glowRamp: [1, 1],
  hoverOnly: false,
};

const PRESETS = {
  // Main window: clear glass. A cyan header band (strongest left of centre,
  // fading out around the search pill) gives way to a faint haze.
  frame: {
    bevel: 18, refract: 12, inset: 6, blur: 0.25, chroma: 0.05,
    overTop: [20, 175, 235, 0.5], overBot: [236, 247, 255, 0.2], range: { px: [64, 104] },
    hfade: [0.42, 0.72, 0.25],
    band: 0.55, sat: 0.12,
    rimO: 0.9, rimI: 0.75, rimIFlat: 0.45, spec: 0.85, fres: 0.3,
    glow: 0.18, glowCol: [200, 235, 255], edge: [0.14, 0.22, 0.1, 6], sheenCol: [160, 205, 242],
    shadow: 0.05, shadowSize: 12, halo: 0.12, haloSize: 12, dark: 0.07,
  },
  // Navigation column: sky-blue tinted glass with a white gloss across the top.
  sidebar: {
    bevel: 18, refract: 12, inset: 6, blur: 0.25, chroma: 0.05,
    overTop: [0, 148, 236, 0.4], overBot: [20, 160, 235, 0.12], range: [0.1, 0.4],
    band: 0.5, sat: 0.12,
    rimO: 1.0, rimI: 0.9, spec: 0.85, fres: 0.35,
    gloss: 0.55, glossCut: { px: 92 },
    glow: 0.2, edge: [0.3, 0.45, 0.12, 7], sheenCol: [200, 230, 250],
    shadow: 0.05, shadowSize: 12, halo: 0.12, haloSize: 12, dark: 0.07,
  },
  // Account card and the lower-right widget: nearly clear.
  clear: {
    bevel: 12, refract: 8, inset: 5, blur: 1.6,
    overTop: [205, 236, 250, 0.16], overBot: [205, 240, 232, 0.08],
    band: 0.5, sat: 0.1,
    rimO: 0.95, rimI: 0.85, spec: 0.8, fres: 0.3,
    glow: 0.35, glowCol: [190, 240, 200], sheen: 0.3,
    shadow: 0.12, shadowSize: 10, halo: 0.06, dark: 0.2,
  },
  // Composer: milky frosted glass.
  frost: {
    bevel: 10, refract: 6, inset: 6, blur: 3, chroma: 0.03,
    overTop: [233, 243, 253, 0.93], overBot: [228, 241, 251, 0.90], range: [0.2, 1],
    band: 0.55, sat: 0.15,
    rimO: 1.0, rimI: 0.95, spec: 0.6, fres: 0.25,
    glow: 0.25, glowCol: [245, 250, 255], sheen: 0.3,
    shadow: 0.10, shadowSize: 10, halo: 0.22, dark: 0.12,
  },
  // Timeline: the frost thins toward the bottom so the meadow shows through.
  'frost-feed': {
    bevel: 10, refract: 6, inset: 5, blur: 3, chroma: 0.03,
    overTop: [230, 241, 252, 0.9], overBot: [226, 242, 252, 0.7], range: [0.35, 1],
    band: 0.55, sat: 0.15,
    rimO: 1.0, rimI: 0.9, spec: 0.6, fres: 0.25,
    glow: 0.2, glowCol: [245, 250, 255], sheen: 0.3,
    shadow: 0.10, shadowSize: 10, halo: 0.22, dark: 0.12,
  },
  // Right column: lighter frost, wider double rim.
  'frost-soft': {
    bevel: 12, refract: 7, inset: 8, blur: 2.3, chroma: 0.04,
    overTop: [236, 246, 253, 0.78], overBot: [226, 243, 252, 0.64], range: [0, 0.6],
    band: 0.45, sat: 0.15,
    rimO: 1.0, rimI: 0.95, spec: 0.7, fres: 0.3,
    glow: 0.2, glowCol: [240, 250, 255], sheen: 0.35,
    shadow: 0.12, shadowSize: 10, halo: 0.2, dark: 0.15,
  },
  // Search pill: clear blue centre, thin double rim, strong bevel.
  pill: {
    bevel: 15, refract: 12, lens: 7, inset: 2.4, blur: 0.15, chroma: 0.08,
    overTop: [0, 80, 165, 0.42], overBot: [0, 84, 172, 0.38],
    band: 0.3, sat: 0.05,
    rimO: 1.05, rimI: 0.7, spec: 0.3, specPow: 22, fres: 0.12,
    rimTop: [1.05, 0.5], rimBot: 0.3, rimIFlat: 0.3, rimIFlatBot: 0.9,
    glow: 0.6, glowStart: 2.0, glowLen: 3.5, glowRamp: [0.25, 1.25], glowCol: [130, 186, 238],
    edge: [0.12, 0.14, 0.08, 7], sheenCol: [150, 200, 245], poolCol: [190, 225, 252], rimTint: 0.15,
    // light pooled in the upper left, in the lower right, and a glint just
    // under the top rim near the right end
    pools: [
      [0.065, 0.1, 0.1, 0.36, 0.55], [0.2, 0.35, 0.3, 0.9, 0.07],
      [0.94, 0.9, 0.13, 0.42, 0.36], [0.9, 0.045, 0.06, 0.045, 0.8],
      [0.965, 0.15, 0.015, 0.08, 0.5],
    ],
    shadow: 0.03, shadowSize: 4, halo: 0, dark: 0,
  },
  // Settings button: round clear glass.
  ring: {
    bevel: 9, refract: 5, inset: 3, blur: 0.6, chroma: 0.06,
    overTop: [175, 200, 235, 0.42], overBot: [190, 215, 240, 0.4],
    band: 0.3, sat: -0.1,
    rimO: 1.0, rimI: 0.85, spec: 1.0, fres: 0.4,
    glow: 0.3, glowCol: [175, 215, 250], sheen: 0.3,
    shadow: 0.12, shadowSize: 5, halo: 0, dark: 0.35,
  },
  // Active navigation row: deep blue Aero button.
  'nav-active': {
    bevel: 7, refract: 4, inset: 2, blur: 0.6, chroma: 0.03,
    overTop: [22, 105, 232, 0.96], overBot: [0, 82, 224, 0.97], range: [0.15, 0.6],
    band: 1, sat: 0.1,
    rimO: 1.0, rimI: 0.55, spec: 0.7, fres: 0.2,
    gloss: 0.25, glossCut: 0.45, glow: 0.75, glowCol: [25, 160, 248], sheen: 0.25, rimTint: 0.35,
    shadow: 0.25, shadowSize: 7, halo: 0, dark: 0.25,
  },
  // Other navigation rows only show glass while hovered.
  'nav-hover': {
    hoverOnly: true,
    bevel: 6, refract: 3, inset: 3, blur: 0.8,
    overTop: [255, 255, 255, 0.22], overBot: [255, 255, 255, 0.10],
    rimO: 0.6, rimI: 0.4, spec: 0.4, fres: 0.2, sheen: 0.2, glow: 0.2,
    shadow: 0, halo: 0, dark: 0.1,
  },
  // Post (feather) button: bright opaque Aero blue.
  'button-blue': {
    bevel: 8, refract: 3, inset: 2, blur: 0.5,
    overTop: [10, 180, 244, 1], overBot: [0, 116, 216, 1], range: [0.05, 0.8],
    band: 1, sat: 0,
    rimO: 0.95, rimI: 0.5, spec: 0.6, fres: 0.2,
    gloss: 0.14, glossCut: 0.42, glow: 0.55, glowCol: [20, 165, 242], sheen: 0.2, rimTint: 0.5,
    shadow: 0.28, shadowSize: 9, halo: 0, dark: 0.25,
  },
  // Composer "Post" button: pale blue gloss.
  'button-light': {
    bevel: 8, refract: 3, inset: 2, blur: 1.5,
    overTop: [205, 230, 252, 0.97], overBot: [130, 178, 250, 0.97], range: [0.05, 0.75],
    band: 1, sat: 0,
    rimO: 1.0, rimI: 0.45, spec: 0.5, fres: 0.2,
    gloss: 0.35, glossCut: 0.45, glow: 0.45, glowCol: [200, 226, 253], sheen: 0.2,
    shadow: 0.16, shadowSize: 7, halo: 0, dark: 0.18,
  },
  // Audience chip: milky white gloss.
  chip: {
    bevel: 8, refract: 3, inset: 2, blur: 2,
    overTop: [250, 252, 255, 0.94], overBot: [216, 231, 249, 0.94], range: [0, 0.7],
    band: 1, sat: 0,
    rimO: 1.0, rimI: 0.45, spec: 0.5, fres: 0.2,
    gloss: 0.3, glossCut: 0.5, glow: 0.5, glowCol: [240, 247, 255], sheen: 0.2,
    shadow: 0.12, shadowSize: 6, halo: 0, dark: 0.18,
  },
  // Right column feature card.
  card: {
    bevel: 9, refract: 6, inset: 3, blur: 1.8,
    overTop: [236, 249, 255, 0.72], overBot: [140, 206, 244, 0.38],
    band: 0.6, sat: 0.15,
    rimO: 1.0, rimI: 0.8, spec: 0.9, fres: 0.3,
    glow: 0.3, glowCol: [220, 242, 255], sheen: 0.4,
    shadow: 0.10, shadowSize: 8, halo: 0.15, dark: 0.12,
  },
  thumb: {
    bevel: 6, refract: 3, inset: 0, blur: 1.8,
    overTop: [236, 246, 253, 0.55], overBot: [170, 214, 243, 0.35],
    band: 1, sat: 0.1,
    rimO: 0.85, rimI: 0, spec: 0.5, fres: 0.2,
    glow: 0.2, sheen: 0.3,
    shadow: 0.06, shadowSize: 5, halo: 0, dark: 0.12,
  },
  avatar: {
    bevel: 8, refract: 4, inset: 0, blur: 1.5,
    overTop: [200, 226, 248, 0.45], overBot: [226, 241, 250, 0.42],
    band: 1, sat: 0.05,
    rimO: 0.35, rimI: 0, spec: 0.25, fres: 0.15, rimTint: 1,
    glow: 0.1, sheen: 0.15,
    shadow: 0, halo: 0, dark: 0.32,
  },
  'avatar-clear': {
    bevel: 9, refract: 5, inset: 0, blur: 0.8,
    overTop: [225, 245, 230, 0.42], overBot: [180, 225, 190, 0.05],
    band: 1, sat: 0.1,
    rimO: 0.85, rimI: 0, spec: 0.6, fres: 0.25,
    glow: 0.2, glowCol: [230, 250, 235], sheen: 0.3,
    shadow: 0.06, shadowSize: 4, halo: 0, dark: 0.2,
  },
  'chip-round': {
    bevel: 7, refract: 4, inset: 3, blur: 1.5,
    overTop: [245, 250, 250, 0.6], overBot: [195, 226, 214, 0.35],
    band: 0.6, sat: 0.1,
    rimO: 1.0, rimI: 0.6, spec: 0.6, fres: 0.25,
    glow: 0.3, glowCol: [240, 250, 248], sheen: 0.3,
    shadow: 0.1, shadowSize: 4, halo: 0, dark: 0.25,
  },
  // Water beads: the scene appears inverted inside, glints upper-right.
  bubble: {
    kind: 1, refract: 0.55, blur: 0.2,
    overTop: [255, 255, 255, 0], overBot: [255, 255, 255, 0],
    sat: 0.1, rimO: 0.8, spec: 1.0, gloss: 0.5, glow: 0.25, glowCol: [220, 240, 255],
    shadow: 0.12, shadowSize: 3, halo: 0, dark: 0,
  },
  // Blue glass bead on the navigation column.
  'bubble-blue': {
    kind: 1, refract: 0.3, blur: 0.5,
    overTop: [80, 150, 255, 0.88], overBot: [40, 110, 245, 0.92],
    sat: 0, rimO: 0.7, spec: 0.9, gloss: 0.85, glow: 0.35, glowCol: [90, 170, 255],
    shadow: 0.18, shadowSize: 3, halo: 0, dark: 0,
  },
};

export const MATERIALS = Object.fromEntries(
  Object.entries(PRESETS).map(([name, p]) => [name, { ...BASE, ...p }]),
);
