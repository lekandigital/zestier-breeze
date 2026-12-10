// Light effects drawn over the finished glass (stage px).
// FLARES:   [x, y, size, intensity]  sun glints sitting on a rim
// SPARKLES: [x, y, size, intensity]  tiny four-point stars
// ARCS:     the visible edge of two very large bubbles drifting off-screen
export const FLARES = [
  [935, 26, 13, 0.85],
  [1471, 27, 15, 1.0],
];

export const SPARKLES = [
  [324, 490, 4, 0.5],
  [97, 38, 4, 0.4],
  [1004, 23, 3, 0.35],
  [430, 23, 3, 0.35],
];

export const ARCS = [
  // a: [cx, cy, radius, intensity]  b: [ring width, angle from, angle to, inner fill]
  { a: [1660, -30, 260, 0.16], b: [5, 1.75, 2.75, 0.25] },
];
