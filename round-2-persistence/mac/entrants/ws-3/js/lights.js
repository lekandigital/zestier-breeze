// Light primitives drawn over the finished glass, screen-blended (stage px; see LIGHT_FS in glass-webgl.js).
//   glow  exp(-r/L)            core   gaussian, width w
//   ray   one-sided streak from (x, y) at angle a (deg), falloff L, half-width w
//   beam  soft widening shaft  arc    ring of radius L, width w, between angles a..a2
//   disc  inside of a big circle fading over w      spark  four-point star of size w
// I is the RGB intensity. Positions follow the sun glints and sparkles of the mockup;
// intensities were fitted to it (see NOTES.md).
export const LIGHT_TINT = [1, 1, 1];
export const LIGHTS = [
  { mode: "core", x: 935, y: 30, w: 3.5, I: [0.8, 0.8, 0.8] },
  { mode: "core", x: 935, y: 30, w: 8, I: [0.3, 0.3, 0.3] },
  { mode: "glow", x: 935, y: 25, L: 6, I: [0.3, 0.3, 0.3] },
  { mode: "glow", x: 933, y: 42, L: 24, a2: 26, I: [0.4, 0.4, 0.4] },
  { mode: "ray", x: 935, y: 26, a: 0, L: 28, w: 1.4, I: [0.3, 0.3, 0.3] },
  { mode: "ray", x: 935, y: 26, a: 180, L: 28, w: 1.4, I: [0.3, 0.3, 0.3] },
  { mode: "beam", x: 935, y: 30, a: 103.5, L: 60, w: 3, I: [0.5, 0.5, 0.5] },
  { mode: "beam", x: 935, y: 30, a: 103.5, L: 40, w: 9, I: [0.2, 0.2, 0.2] },
  { mode: "core", x: 1005, y: 25, w: 1.8, I: [0.55, 0.55, 0.55] },
  { mode: "ray", x: 1005, y: 25, a: 0, L: 10, w: 1.0, I: [0.35, 0.35, 0.35] },
  { mode: "ray", x: 1005, y: 25, a: 180, L: 10, w: 1.0, I: [0.35, 0.35, 0.35] },
  { mode: "core", x: 1083, y: 24, w: 1.6, I: [0.75, 0.75, 0.75] },
  { mode: "ray", x: 1083, y: 24, a: 0, L: 8, w: 1.0, I: [0.3, 0.3, 0.3] },
  { mode: "ray", x: 1083, y: 24, a: 180, L: 8, w: 1.0, I: [0.3, 0.3, 0.3] },
  { mode: "core", x: 1470, y: 29, w: 5.5, I: [0.75, 0.75, 0.75] },
  { mode: "core", x: 1470, y: 29, w: 10, I: [0.3, 0.3, 0.3] },
  { mode: "glow", x: 1470, y: 29, L: 14, I: [0.3, 0.18, 0.114] },
  { mode: "glow", x: 1470, y: 29, L: 32, I: [0.12, 0.072, 0.046] },
  { mode: "ray", x: 1470, y: 29, a: -136, L: 28, w: 1.5, I: [0.42, 0.252, 0.16] },
  { mode: "ray", x: 1470, y: 29, a: -45, L: 32, w: 1.5, I: [0.4, 0.24, 0.152] },
  { mode: "ray", x: 1470, y: 29, a: 12, L: 34, w: 1.5, I: [0.35, 0.21, 0.133] },
  { mode: "ray", x: 1470, y: 29, a: 180, L: 18, w: 1.5, I: [0.25, 0.15, 0.095] },
  { mode: "ray", x: 1470, y: 29, a: 90, L: 18, w: 1.5, I: [0.2, 0.12, 0.076] },
  { mode: "ray", x: 1470, y: 29, a: 125, L: 14, w: 1.5, I: [0.2, 0.12, 0.076] },
  { mode: "ray", x: 1470, y: 29, a: -90, L: 12, w: 1.5, I: [0.18, 0.108, 0.068] },
  { mode: "ray", x: 1470, y: 29, a: 45, L: 14, w: 1.5, I: [0.2, 0.12, 0.076] },
  { mode: "spark", x: 1519, y: 36, w: 2.2, I: [0.48, 0.54, 0.6] },
  { mode: "glow", x: 300, y: 983, L: 6, I: [1.242, 1.242, 1.242] },
  { mode: "glow", x: 358, y: 891, L: 6, I: [0.787, 0.787, 0.787] },
  { mode: "glow", x: 50, y: 880, L: 6, I: [0.666, 0.666, 0.666] },
  { mode: "spark", x: 1192, y: 846, w: 2.5, I: [0.587, 0.587, 0.587] },
  { mode: "spark", x: 841, y: 984, w: 3, I: [0.278, 0.278, 0.278] },
  { mode: "glow", x: 841, y: 984, L: 6, I: [0.751, 0.751, 0.751] },
  { mode: "glow", x: 959, y: 858, L: 2.5, I: [0.754, 0.754, 0.754] },
  { mode: "glow", x: 959, y: 858, L: 6, I: [0.354, 0.354, 0.354] },
  { mode: "glow", x: 951, y: 941, L: 2.5, I: [0.413, 0.413, 0.413] },
  { mode: "glow", x: 951, y: 941, L: 6, I: [0.227, 0.227, 0.227] },
  { mode: "glow", x: 441, y: 952, L: 2.5, I: [0.72, 0.72, 0.72] },
];
