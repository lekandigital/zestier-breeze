// Light primitives drawn over the finished glass (stage px, see LIGHT_FS in glass-webgl.js).
//   glow  exp(-r/L)            core   gaussian, width w
//   ray   one-sided streak from (x, y) at angle a (deg), falloff L, half-width w
//   beam  soft widening shaft  arc    ring of radius L, width w, between angles a..a2
//   disc  inside of a big circle fading over w      spark  four-point star of size w
// Intensities were tuned against the mockup's sun glints.
export const LIGHT_TINT = [0.93, 0.97, 1.0];
export const LIGHTS = [
  // sun glint on the window's top rim, with a soft shaft falling down-left
  { mode: "glow", x: 935, y: 23, L: 10, I: 0.2279 },
  { mode: "ray", x: 935, y: 23, a: 0, L: 30, w: 1.6, I: 0.3474 },
  { mode: "ray", x: 935, y: 23, a: 180, L: 30, w: 1.6, I: 0.2377 },
  { mode: "beam", x: 935, y: 27, a: 105, L: 90, w: 18, I: 0.1084 },
  { mode: "core", x: 1005, y: 23, w: 2.5, I: 0.2083 },
  { mode: "ray", x: 1005, y: 23, a: 0, L: 14, w: 1.2, I: 0.3116 },
  { mode: "ray", x: 1005, y: 23, a: 180, L: 14, w: 1.2, I: 0.1218 },
  // corner glint on the window's top-right rim
  { mode: "core", x: 1471, y: 29, w: 6.5, I: 1.25 },
  { mode: "glow", x: 1471, y: 29, L: 13, I: 0.42 },
  { mode: "spark", x: 1519, y: 36, w: 2.2, I: 0.35 },
  { mode: "ray", x: 1472, y: 30, a: -140, L: 22, w: 1.6, I: 0.45 },
  { mode: "ray", x: 1472, y: 30, a: 40, L: 16, w: 1.6, I: 0.4 },
  { mode: "ray", x: 1472, y: 30, a: -55, L: 14, w: 1.4, I: 0.3 },
  { mode: "ray", x: 1472, y: 30, a: 125, L: 12, w: 1.4, I: 0.25 },
  { mode: "ray", x: 1466, y: 25.5, a: 180, L: 38, w: 1.5, I: 0.4 },
  { mode: "ray", x: 1483, y: 36, a: 90, L: 30, w: 1.6, I: 0.3 },
];
