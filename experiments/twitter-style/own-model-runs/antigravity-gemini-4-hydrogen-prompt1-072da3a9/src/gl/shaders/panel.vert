uniform vec4 uRect;      // x, y (top-left px), w, h in CSS pixels
uniform vec2 uViewport;  // viewport w, h in CSS pixels
uniform float uPad;      // extra pixel margin for outer drop shadow

varying vec2 vUv;
varying vec2 vLocalPx;
varying vec2 vScreenUv;

void main() {
  vUv = uv;
  vec2 rectSize = uRect.zw + vec2(uPad * 2.0);
  vec2 topLeft = uRect.xy - vec2(uPad);
  vec2 px = topLeft + vec2(uv.x, 1.0 - uv.y) * rectSize;

  vLocalPx = vec2(uv.x, 1.0 - uv.y) * rectSize;
  vScreenUv = vec2(px.x / uViewport.x, 1.0 - px.y / uViewport.y);

  vec2 ndc = vec2(
    (px.x / uViewport.x) * 2.0 - 1.0,
    1.0 - (px.y / uViewport.y) * 2.0
  );
  gl_Position = vec4(ndc, 0.0, 1.0);
}
