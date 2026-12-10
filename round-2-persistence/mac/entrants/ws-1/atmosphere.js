const svgNamespace = 'http://www.w3.org/2000/svg';

const bubbles = [
  [18.8, 29.4, 7.4, 'sky', 0.78],
  [278.8, 640.0, 14.8, 'sky', 0.93],
  [323.3, 603.8, 8.0, 'sky', 0.74],
  [141.4, 849.1, 13.3, 'grass', 0.76],
  [236.9, 862.8, 12.6, 'grass', 0.79],
  [1429.8, 140.3, 6.7, 'mist', 0.48],
  [1448.0, 165.1, 9.8, 'mist', 0.67],
  [1511.2, 217.3, 9.7, 'sky', 0.88],
  [1510.6, 369.4, 16.4, 'sky', 0.94],
  [1499.0, 448.2, 4.2, 'sky', 0.37],
  [1513.9, 865.8, 15.9, 'grass', 0.92],
];

// Position, halo radius, ray length, rotation and opacity at the design scale.
const glints = [
  [35, 49, 7, 8, -40, 0.67],
  [198, 30, 17, 22, 1, 0.23],
  [354, 49, 15, 23, -44, 0.77],
  [449, 26, 13, 24, -4, 0.88],
  [936, 31, 38, 63, 18, 1],
  [1006, 25, 9, 14, 0, 0.38],
  [1084, 25, 11, 19, 1, 0.90],
  [1472, 32, 34, 92, 43, 1],
  [1519, 35, 4, 4, 12, 0.66],
  [1404, 193, 16, 15, 27, 0.50],
  [1427, 214, 10, 12, 44, 0.40],
  [1498, 282, 5, 7, -33, 0.77],
  [1499, 321, 4, 3, 11, 0.44],
  [326.5, 490.1, 7, 14, 9, 0.90],
  [1468, 618, 15, 17, -25, 0.31],
  [212, 735, 8, 10, 20, 0.67],
  [336, 779, 10, 10, -48, 0.28],
  [140, 814, 13, 17, 27, 0.94],
  [389, 842, 17, 17, 49, 0.44],
  [1193, 845, 11, 15, 21, 0.46],
  [959, 858, 12, 12, 30, 0.63],
  [51, 879, 8, 9, -26, 0.72],
  [350, 894, 15, 19, -42, 0.64],
  [953, 936, 8, 9, 15, 0.37],
  [568, 936, 8, 8, 27, 0.38],
  [440, 948, 7, 9, 10, 0.54],
  [299, 983, 14, 22, 7, 0.87],
  [842, 984, 15, 26, 23, 0.89],
  [438, 1008, 6, 7, 29, 0.62],
  [1006, 1005, 7, 8, 3, 0.52],
  [23, 1012, 8, 12, 47, 0.50],
];

function drawBubble([x, y, radius, tint, opacity]) {
  return `<g transform="translate(${x} ${y}) scale(${radius})" opacity="${opacity}">
    <circle r=".96" fill="url(#atmosphere-${tint})" />
    <circle r=".94" fill="none" stroke="url(#atmosphere-bubble-rim)" stroke-width=".09" />
    <circle r=".86" fill="none" stroke="url(#atmosphere-bubble-inner)" stroke-width=".035" />
    <ellipse cx="0" cy="-.71" rx=".61" ry=".25" fill="url(#atmosphere-bubble-specular)" transform="rotate(23)" />
    <ellipse cx=".35" cy="-.74" rx=".19" ry=".10" fill="#fff" opacity=".73" transform="rotate(8)" />
    <ellipse cx="-.54" cy="-.53" rx=".09" ry=".10" fill="#fff" opacity=".48" />
    <path d="M-.71 .45Q-.36 .99 .26 .84" fill="none" stroke="#e4ffff" stroke-width=".035" opacity=".57" stroke-linecap="round" />
    <ellipse cx=".47" cy=".63" rx=".29" ry=".20" fill="url(#atmosphere-bubble-specular)" opacity=".55" />
  </g>`;
}

function drawGlint([x, y, radius, length, rotation, opacity]) {
  return `<g transform="translate(${x} ${y})" opacity="${opacity}">
    <circle r="${radius}" fill="url(#atmosphere-star-halo)" />
    <circle r="${radius * .34}" fill="url(#atmosphere-star-core)" />
    <g transform="rotate(${rotation})" fill="url(#atmosphere-star-ray)">
      <ellipse rx="${length}" ry="${Math.max(.75, radius * .13)}" />
      <ellipse rx="${length * .67}" ry="${Math.max(.55, radius * .09)}" transform="rotate(90)" />
      <ellipse rx="${length * .54}" ry="${radius * .045}" transform="rotate(44)" opacity=".63" />
      <ellipse rx="${length * .47}" ry="${radius * .06}" transform="rotate(136)" opacity=".53" />
    </g>
  </g>`;
}

export function installAtmosphere(stage) {
  const svg = document.createElementNS(svgNamespace, 'svg');
  svg.setAttribute('viewBox', '0 0 1535 1024');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  svg.classList.add('atmosphere');
  Object.assign(svg.style, {
    position: 'absolute',
    inset: '0',
    width: '100%',
    height: '100%',
    pointerEvents: 'none',
  });
  svg.innerHTML = `
    <defs>
      <radialGradient id="atmosphere-sky" cx="52%" cy="41%" r="59%">
        <stop offset=".26" stop-color="#22b6f6" stop-opacity=".10" />
        <stop offset=".73" stop-color="#7dd9ff" stop-opacity=".35" />
        <stop offset=".9" stop-color="#bcefff" stop-opacity=".58" />
        <stop offset="1" stop-color="#1478bc" stop-opacity=".66" />
      </radialGradient>
      <radialGradient id="atmosphere-grass" cx="53%" cy="40%" r="62%">
        <stop offset=".21" stop-color="#578739" stop-opacity=".14" />
        <stop offset=".69" stop-color="#d7f4bb" stop-opacity=".25" />
        <stop offset=".89" stop-color="#cdeab4" stop-opacity=".62" />
        <stop offset="1" stop-color="#38764d" stop-opacity=".54" />
      </radialGradient>
      <radialGradient id="atmosphere-mist" cx="50%" cy="40%" r="62%">
        <stop offset=".37" stop-color="#d9f5ff" stop-opacity="0" />
        <stop offset=".81" stop-color="#e1f9ff" stop-opacity=".37" />
        <stop offset="1" stop-color="#b5e6f9" stop-opacity=".45" />
      </radialGradient>
      <linearGradient id="atmosphere-bubble-rim" x1=".16" x2=".76" y1="0" y2="1">
        <stop stop-color="#125275" stop-opacity=".63" />
        <stop offset=".29" stop-color="#076da0" stop-opacity=".88" />
        <stop offset=".65" stop-color="#127fa7" stop-opacity=".58" />
        <stop offset=".87" stop-color="#a0e9f8" stop-opacity=".85" />
        <stop offset="1" stop-color="#8ed5ed" stop-opacity=".47" />
      </linearGradient>
      <linearGradient id="atmosphere-bubble-inner" x1=".8" x2=".24" y1="0" y2="1">
        <stop stop-color="#fff" stop-opacity=".95" />
        <stop offset=".37" stop-color="#fff" stop-opacity="0" />
        <stop offset=".74" stop-color="#fff" stop-opacity=".22" />
        <stop offset="1" stop-color="#f1ffff" stop-opacity=".91" />
      </linearGradient>
      <radialGradient id="atmosphere-bubble-specular">
        <stop stop-color="#fff" stop-opacity=".94" />
        <stop offset=".5" stop-color="#e2faff" stop-opacity=".65" />
        <stop offset="1" stop-color="#ddf6ff" stop-opacity="0" />
      </radialGradient>
      <radialGradient id="atmosphere-star-halo">
        <stop stop-color="#fff" stop-opacity=".76" />
        <stop offset=".18" stop-color="#fff" stop-opacity=".42" />
        <stop offset=".51" stop-color="#c8dcff" stop-opacity=".14" />
        <stop offset="1" stop-color="#dceaff" stop-opacity="0" />
      </radialGradient>
      <radialGradient id="atmosphere-star-core">
        <stop stop-color="#fff" />
        <stop offset=".27" stop-color="#fff" stop-opacity=".88" />
        <stop offset=".59" stop-color="#fafaff" stop-opacity=".23" />
        <stop offset="1" stop-color="#fff" stop-opacity="0" />
      </radialGradient>
      <radialGradient id="atmosphere-star-ray">
        <stop stop-color="#fff" stop-opacity=".95" />
        <stop offset=".10" stop-color="#fff" stop-opacity=".65" />
        <stop offset=".28" stop-color="#edf3ff" stop-opacity=".29" />
        <stop offset=".55" stop-color="#c4dcff" stop-opacity=".10" />
        <stop offset="1" stop-color="#a9d6ff" stop-opacity="0" />
      </radialGradient>
      <linearGradient id="atmosphere-left-arc" gradientUnits="userSpaceOnUse" x1="0" y1="491" x2="28" y2="612">
        <stop stop-color="#00c9ef" stop-opacity=".26" />
        <stop offset=".6" stop-color="#51f2ef" stop-opacity=".32" />
        <stop offset="1" stop-color="#a1fff3" stop-opacity="0" />
      </linearGradient>
      <linearGradient id="atmosphere-right-arc" gradientUnits="userSpaceOnUse" x1="1498" y1="97" x2="1520" y2="138">
        <stop stop-color="#9beeff" stop-opacity="0" />
        <stop offset=".63" stop-color="#7ee1f6" stop-opacity=".12" />
        <stop offset="1" stop-color="#8aecfa" stop-opacity=".23" />
      </linearGradient>
      <radialGradient id="atmosphere-ghost" cx=".33" cy=".34" r=".72">
        <stop stop-color="#c7fffb" stop-opacity=".24" />
        <stop offset="1" stop-color="#e8ffff" stop-opacity=".09" />
      </radialGradient>
      <filter id="atmosphere-ghost-blur">
        <feGaussianBlur stdDeviation="2" />
      </filter>
    </defs>
    <path d="M0 493C8 522 18 546 28 562V617H0Z" fill="url(#atmosphere-left-arc)" />
    <path d="M1485 100C1502 102 1520 97 1535 82V123C1520 136 1504 146 1485 157Z" fill="url(#atmosphere-right-arc)" />
    <path d="M296 681L311 683L322 695L324 709L313 723L299 728L283 722L275 708L277 694Z"
      fill="url(#atmosphere-ghost)" filter="url(#atmosphere-ghost-blur)" />
    ${bubbles.map(drawBubble).join('')}
    ${glints.map(drawGlint).join('')}
  `;
  stage.append(svg);
  return svg;
}
