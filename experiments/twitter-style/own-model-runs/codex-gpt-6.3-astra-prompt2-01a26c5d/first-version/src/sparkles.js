// Light blooms are elliptical, with the longer axes aligned to the reflective edge.
const bloom = (name, color) => {
  const stops = [1, .9, .65, .38, .18, .07, .02, 0].map((alpha, i) =>
    `<stop offset="${i / 7}" stop-color="${color}" stop-opacity="${alpha}"/>`).join('');
  return `<radialGradient id="aero-${name}">${stops}</radialGradient>`;
};

const light = (x, y, rx, ry, alpha, angle = 0, color = 'white') =>
  `<ellipse transform="translate(${x} ${y}) rotate(${angle})" rx="${rx}" ry="${ry}"
    fill="url(#aero-${color})" opacity="${alpha}"/>`;

function glint(x, y, radius, angle, strength = 1) {
  const inSky = y < 700;
  return `<g transform="translate(${x} ${y}) rotate(${angle}) scale(${radius})" opacity="${strength}">
    ${light(0, 0, 7, 7, inSky ? .18 : .34, 0, inSky ? 'rose' : 'warm')}
    ${light(0, 0, 6, .58, .15)}
    ${light(0, 0, 4.1, .56, .17, 87)}
    ${light(0, 0, 5, .75, .18, 43)}
    ${light(0, 0, 3.8, .72, .14, -49)}
    ${light(0, 0, 2.45, 2.35, .94, 0, inSky ? 'rose' : 'warm')}
    ${light(0, 0, 1.38, 1.36, 1)}
  </g>`;
}

function headerLights() {
  const rim = (x, y, w, h, strength) =>
    light(x, y, w * 1.75, h * 2.4, .27 * strength, 0, 'violet') +
    light(x, y, w, h, .73 * strength, 0, 'rose') +
    light(x, y, w * .34, h * .62, strength);

  return `
    ${rim(170, 27, 24, 5, .4)}
    ${rim(448.8, 25.8, 31, 8, 1)}
    ${rim(675, 25.8, 63, 11, .5)}
    ${rim(1007, 25.3, 26, 5, .68)}
    ${rim(1083.6, 25.4, 22, 7, 1)}
    ${light(353, 41, 19, 21, .59)}
    ${light(354, 41, 14, 6, .93, 56)}
    ${light(356, 47, 26, 3.8, .66, 83)}
    ${light(62, 50, 31, 6, .32, 39)}

    <g transform="translate(935 28)">
      ${light(0, -1, 31, 21, .6, 0, 'rose')}
      ${light(0, 0, 13, 10, .92)}
      ${light(0, 0, 39, 3.2, .26)}
      ${light(0, -4, 20, 3, .26, 91)}
      ${light(0, 0, 32, 4, .18, 44)}
      ${light(0, 0, 32, 4, .14, -36)}
      ${light(-7, 29, 63, 7, .42, 104)}
      ${light(-14, 71, 103, 16, .27, 104)}
      ${light(0, 1, 11, 12, 1)}
    </g>

    <g transform="translate(1471.7 31.3)">
      ${light(-12, 3, 82, 48, .22, 0, 'violet')}
      ${light(-29, -6.2, 76, 5, .5, 0, 'rose')}
      ${light(0, 0, 38, 39, .56, 0, 'violet')}
      ${light(-9, -9, 78, 5.5, .45, 47, 'rose')}
      ${light(8, -7, 86, 9.2, .36, -41, 'rose')}
      ${light(-4, 4, 36, 4, .3, -45)}
      ${light(1, -5, 48, 3.4, .12, 90)}
      ${light(6, 1, 44, 4.2, .19, 9)}
      ${light(0, 0, 23, 22, .89, 0, 'rose')}
      ${light(0, 0, 14, 14, 1)}
      ${light(0, 0, 10, 10, 1)}
    </g>`;
}

// Normalized droplet with a dark Fresnel band, reflected sky and two caustics.
// The same highlights sit on a clearer body over grass.
function droplet(id, body) {
  const sky = body === 'water';
  return `<g id="aero-${id}">
    <circle r="16" fill="url(#aero-${body})"/>
    ${light(1, -10.5, 16, 7, .57, 12, 'ice')}
    ${light(4.7, -11.1, 7, 5.5, .97, 30)}
    ${light(5, -10.7, 3.9, 3.1, 1, 33)}
    ${light(-6.5, -9.4, 4.6, 2.7, .82, -40)}
    ${light(-6.6, -9.5, 2.4, 1.85, 1, -40)}
    ${light(-3, 8.7, 21, 11, sky ? .51 : .18, 8, 'ice')}
    ${light(-6.8, 9.8, 5.6, 4.1, .65, 41)}
    ${light(-6.5, 10, 3.3, 2.4, 1, 37)}
    ${light(6.1, 9.6, 3.9, 2.2, .62, -47)}
    ${light(-1.6, 14.2, 9, 1.5, .73, 6, 'ice')}
    ${light(11.7, 1.8, 4.2, 1.5, .41, -74)}
    ${light(9.4, -5.5, 5, 1.6, .39, -60, 'ice')}
    ${light(4.3, -15.1, 4.2, 1.35, .88, 16)}
  </g>`;
}

const drops = [
  [19, 29.6, 7.75, .85],
  [279, 640, 15.4, .97], [323.4, 603.7, 8.3, .88],
  [1429.7, 140.5, 7.4, .79, 'mistDrop'], [1447.5, 165, 8.9, .86, 'mistDrop'],
  [1511.4, 217.3, 9.9, .99], [1510.8, 369.5, 17.2, .98],
  [1499.4, 448.6, 4.9, .64, 'mistDrop'],
  [142, 848.9, 14, .94, 'grassDrop'], [236, 863.4, 12.9, .99, 'grassDrop'],
  [1514, 865.5, 15.9, 1, 'grassDrop'],
];

const stars = [
  [1519.3, 36.1, .92, 21, .76], [1498.6, 282.8, 1.28, 18, .94],
  [1499.3, 321.4, 1, -21, .7], [326.5, 490.3, 2, -20],
  [213.5, 735, 3.3, 14, .85], [139, 813.8, 4.6, -4, .95],
  [51.6, 881.6, 2.8, 16, .77], [354.3, 894, 4, 58, .66],
  [298.5, 984.3, 5.9, 4, .86], [22.4, 1010.7, 3.3, 33, .74],
  [438.6, 1013.6, 2.6, 43, .63], [441.3, 953, 3.1, -12, .5],
  [568.1, 972.6, 3.1, -3, .42], [952.2, 941.8, 3, 52, .58],
  [958.9, 858.6, 3.5, 4, .78], [841.5, 984.9, 5.1, 16, .96],
  [834.2, 1000.4, 4.4, -38, .54], [1192.4, 847.6, 2.6, 2, .67],
  [1461.8, 621.9, 5, 0, .68],
];

export function makeSparkles(host) {
  host.setAttribute('aria-hidden', 'true');
  host.style.pointerEvents = 'none';
  host.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1535 1024"
      style="position:absolute;inset:0;display:block;width:100%;height:100%;pointer-events:none">
    <defs>
      ${bloom('white', '#ffffff')}${bloom('ice', '#e6faff')}
      ${bloom('warm', '#fff7e2')}${bloom('violet', '#c2b1fd')}${bloom('rose', '#fff1fd')}
      <radialGradient id="aero-water">
        <stop stop-color="#009ae2" stop-opacity=".29"/>
        <stop offset=".52" stop-color="#009af8" stop-opacity=".13"/>
        <stop offset=".8" stop-color="#55d4ff" stop-opacity=".36"/>
        <stop offset=".878" stop-color="#0f9cec" stop-opacity=".4"/>
        <stop offset=".94" stop-color="#0051a6" stop-opacity=".66"/>
        <stop offset=".985" stop-color="#0061b8" stop-opacity=".4"/>
        <stop offset="1" stop-color="#b5eaff" stop-opacity=".16"/>
      </radialGradient>
      <radialGradient id="aero-mist">
        <stop offset=".55" stop-color="#b8e7ff" stop-opacity="0"/>
        <stop offset=".86" stop-color="#def4ff" stop-opacity=".31"/>
        <stop offset="1" stop-color="#c1eeff" stop-opacity=".14"/>
      </radialGradient>
      <radialGradient id="aero-dew">
        <stop stop-color="#54a8b2" stop-opacity=".12"/>
        <stop offset=".68" stop-color="#b6e4fc" stop-opacity=".13"/>
        <stop offset=".84" stop-color="#bceaff" stop-opacity=".28"/>
        <stop offset=".94" stop-color="#183d56" stop-opacity=".23"/>
        <stop offset="1" stop-color="#c7eaff" stop-opacity=".35"/>
      </radialGradient>
      ${droplet('skyDrop', 'water')}${droplet('grassDrop', 'dew')}${droplet('mistDrop', 'mist')}
    </defs>
    ${headerLights()}
    ${light(1413, 199, 63, 8, .34, 44)}
    ${light(1406.5, 191.7, 33, 20, .86, 34)}
    ${light(1406.5, 191.7, 14, 10, 1, 34)}
    ${light(1427.6, 213, 19, 11, .64, 45)}
    ${light(1427.6, 213, 8, 5, .99, 45)}
    ${light(326.5, 490.3, 45, 1.5, .1, -20)}
    ${light(1462, 622, 44, 5, .37, -8)}
    ${light(1462, 69, 48, 19, .33, 82)}
    ${light(299, 705, 30, 30, .12, 0, 'warm')}
    <circle cx="299" cy="705" r="22.5" fill="#fff4d8" opacity=".1"/>
    ${stars.map(args => glint(...args)).join('')}
    ${drops.map(([x, y, r, opacity, kind = 'skyDrop']) =>
      `<use href="#aero-${kind}" transform="translate(${x} ${y}) scale(${r / 16})" opacity="${opacity}"/>`).join('')}
  </svg>`;
}
