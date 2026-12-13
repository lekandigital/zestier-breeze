// The icon relief is built from a soft inner mask. Both the bevel and the
// inset face have a vertical light ramp, with the light strongest above.
(() => {
  const skip = `M4 0H11.6Q15.53 0 15.53 4V20.5C15.53 24.01 19 25.74 21.8 23.67
    L48.6 4.5C51.4 2.5 54.85 4.3 54.85 7.8V54.6C54.85 58.1 51.4 59.9 48.6 57.9
    L21.8 38.73C19 36.66 15.53 38.39 15.53 41.9V58.4Q15.53 62.4 11.6 62.4H4Q0 62.4 0 58.4V4Q0 0 4 0Z`;
  const loop = `M0 17C0 11.1 4.7 6.6 10.4 6.6H37.9Q41.3 6.6 41.62 3.35C42 -.15 44.95 -1.24 47.4 .7
    L58 8.4C60.5 10.1 60.5 13.2 58 14.9L47.1 22.8C44.95 24.45 42 23.5 41.62 20.1Q41.3 16.8 37.9 16.8
    H14.3Q10.4 16.8 10.4 20.7V28.1Q10.4 30.3 8.6 31.5L6.2 33.1C3.6 35 0 33.2 0 30Z`;
  const items = {
    pause: {
      w: 75.35,
      h: 93.5,
      shape:
        '<rect x=".025" width="25.95" height="93.5" rx="3.9"/><rect x="49.35" width="26" height="93.5" rx="3.9"/>',
      edge: '0:a6ffff 4:79ffff 20:5cffff 40:44ffff 50:3bf8ff 74:35e0f9 100:2dcde6',
      face: '0:52ffff 10:46f9fc 20:3cf2f9 27:3be0f3 37:2db6eb 48:2694d7 58:2388c6 80:1f7bb4 100:16669e',
    },
    play: {
      w: 75.35,
      h: 93.5,
      shape: '<path d="M8 9C8 1 14 -2 21 2L71 40Q80 46.75 71 53.5L21 91.5C14 95.5 8 92.5 8 84.5Z"/>',
    },
    previous: {
      w: 54.85,
      h: 62.4,
      shape: `<path d="${skip}"/>`,
      edge: '0:a0ffff 10:82ffff 30:61ffff 50:4cfbfe 80:3ce5f2 100:32cee6',
      face: '0:5cffff 15:48fafe 30:35e8f6 40:2fd6ed 50:2abbe6 65:25a4d9 90:1e86c2 100:1c78b5',
    },
    next: {
      w: 54.85,
      h: 62.4,
      shape: `<path transform="translate(54.96 0) scale(-1.004 1)" d="${skip}"/>`,
      edge: '0:caffff 10:96ffff 30:78ffff 50:66edff 65:5adbf4 100:47a9cb',
      face: '0:68fcfd 15:58e3fc 25:4ec8f1 36:44a6e7 49:398cbe 70:3474a1 100:2b557b',
    },
    shuffle: {
      w: 70.3,
      h: 62.4,
      shape: `<path d="M0 7.85Q0 5.9 2 5.9
        C15.4 6.1 23.7 12.3 29.6 20.65Q31.15 22.06 32.7 20.65
        C38.5 12.3 44.75 9 52.2 6.9C54.3 6.2 55.5 5.1 55.65 2.1
        Q55.7 -1.35 58 .65L69.4 9.5Q71.28 10.8 69.4 12.1L58.1 20.8
        Q55.5 22.7 55.5 19.35C55.4 16.9 53 15.9 51 17.1
        C45.5 19.8 41.1 24 37.9 29.3Q36.7 31.2 37.9 33.1
        C41.1 38.4 45.5 42.6 51 45.3C53 46.5 55.4 45.5 55.5 43.05
        Q55.5 39.7 58.1 41.6L69.4 50.3Q71.28 51.6 69.4 52.9L58 61.75
        Q55.7 63.75 55.65 60.3C55.5 57.3 54.3 56.2 52.2 55.5
        C44.75 53.4 38.5 50.1 32.7 41.75Q31.15 40.34 29.6 41.75
        C23.7 50.1 15.4 56.2 2 56.45Q0 56.45 0 54.55V49Q0 47 2 47
        C12.95 46.9 19.4 40.9 24.4 33.1Q25.8 31.2 24.4 29.3
        C19.4 21.5 12.95 15.5 2 15.4Q0 15.4 0 13.4Z"/>`,
      edge: '0:ffffff 18:efffff 32:b0f8ff 48:86ebf4 73:76dcf1 100:69c9df',
      face: '0:88fbff 18:65e9f5 32:71ddf2 43:58a5d7 58:4d89b8 100:265482',
    },
    repeat: {
      w: 62.4,
      h: 63.4,
      shape: `<path d="${loop}"/>
        <path d="M62.4 46.4C62.4 52.3 57.7 56.8 52 56.8H24.5Q21.1 56.8 20.78 60.05C20.4 63.55 17.45 64.64 15 62.7
        L4.4 55C1.9 53.3 1.9 50.2 4.4 48.5L15.3 40.6C17.45 38.95 20.4 39.9 20.78 43.3Q21.1 46.6 24.5 46.6
        H48.1Q52 46.6 52 42.7V35.3Q52 33.1 53.8 31.9L56.2 30.3C58.8 28.4 62.4 30.2 62.4 33.4Z"/>`,
      edge: '0:daffff 12:affdff 18:99f0ff 30:8bdcf9 52:6eafce 72:659fb7 100:537e98',
      face: '0:7fa5c4 15:5386a7 35:365161 60:334c55 100:273a43',
    },
    mic: {
      w: 93.4,
      h: 93.5,
      shape: `<path d="M8.22 47.9C-2.8 36.95 -2.89 19.10 8.03 8.12S36.88 -2.81 47.92 8.2Z
        M14.5 52L51.85 14.52Q57.7 24 54.6 36L35.9 54.6Q24 58.15 14.5 52Z
        M40.1 59.9L59.45 40.45L87.05 73.8L87.4 82.4L93.4 88.4L88.3 93.5L82.3 87.5L73.7 87.85Z"/>`,
      edge: '0:ffffff 31:ffffff 46:b4fbfd 68:9cf2fa 100:8eeaf8',
      face: '0:f7ffff 15:b9ffff 30:84f6ff 46:61e4f5 70:58d5ec 100:45bedd',
    },
  };
  // A tiny, deterministic alpha tile gives the cyan glass a fine glint.
  // Build each texture once, offscreen, without a running render loop.
  function frostTile(white, dark) {
    const scratch = document.createElement('canvas');
    scratch.width = scratch.height = 64;
    const ctx = scratch.getContext('2d');
    const pixels = ctx.createImageData(64, 64);
    let seed = 175;
    for (let i = 0; i < pixels.data.length; i += 4) {
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
      const v = seed / 4294967296;
      const a = v * white + (1 - v) * dark;
      pixels.data[i] = pixels.data[i + 1] = pixels.data[i + 2] = (255 * v * white) / a;
      pixels.data[i + 3] = a * 255;
    }
    ctx.putImageData(pixels, 0, 0);
    return { image: scratch.toDataURL(), white, dark };
  }
  const cyan = frostTile(0.08, 0.021);
  const muted = frostTile(0.052, 0.052);
  const pearl = frostTile(0.116, 0.004);
  // Build small alpha maps from the same vector paths as the foreground.
  // A CPU backing store avoids SVG filter artifacts on Vulkan compositors.
  const masks = new Map();
  function relief(name, curve) {
    if (masks.has(name)) return masks.get(name);
    const { w, h, shape } = items[name];
    const pad = 14,
      width = Math.ceil(w) + 2 * pad,
      height = Math.ceil(h) + 2 * pad;
    const context = () => {
      const el = document.createElement('canvas');
      el.width = width * 2;
      el.height = height * 2;
      return el.getContext('2d', { willReadFrequently: true });
    };
    const ink = context(),
      soft = context();
    ink.scale(2, 2);
    ink.translate(pad, pad);
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.innerHTML = shape;
    for (const item of svg.children) {
      ink.save();
      const transform = item.transform.baseVal.consolidate();
      if (transform) ink.transform(...Array.from('abcdef', (k) => transform.matrix[k]));
      if (item.localName === 'rect') {
        ink.beginPath();
        ink.roundRect(
          item.x.baseVal.value,
          0,
          item.width.baseVal.value,
          item.height.baseVal.value,
          item.rx.baseVal.value,
        );
        ink.fill();
      } else ink.fill(new Path2D(item.getAttribute('d')));
      ink.restore();
    }
    soft.filter = 'blur(7.25px)';
    soft.drawImage(ink.canvas, 0, 0);
    const shadow = soft.canvas.toDataURL();
    const blurred = soft.getImageData(0, 0, width * 2, height * 2);
    const stops = curve.split(' ').map(Number);
    for (let i = 3; i < blurred.data.length; i += 4) {
      const value = (blurred.data[i] * (stops.length - 1)) / 255;
      const index = Math.min(Math.floor(value), stops.length - 2);
      const alpha = stops[index] + (value - index) * (stops[index + 1] - stops[index]);
      blurred.data[i] = alpha * 255;
    }
    soft.putImageData(blurred, 0, 0);
    const result = {
      bounds: `x="-${pad}" y="-${pad}" width="${width}" height="${height}"`,
      shadow,
      inner: soft.canvas.toDataURL(),
    };
    masks.set(name, result);
    return result;
  }
  let serial = 0;
  window.glyph = (name) => {
    const { w, h, shape, edge = items.pause.edge, face = items.pause.face } = items[name];
    // SVG viewports snap to whole pixels. Preserve fractional ink origins.
    const [dx, dy] = {
      pause: [0.5, 0.25],
      previous: [-0.25, -0.2],
      next: [-0.05, -0.2],
      shuffle: [0.25, -0.2],
      repeat: [0.35, 0.3],
      mic: [-0.25, -0.15],
    }[name] || [0, 0];
    const id = 'ic' + ++serial;
    // Set the bevel falloff independently for narrow and broad silhouettes.
    const innerCurve =
      {
        previous: '0 0 0 0 0 .15 .33 .63 1',
        next: '0 0 0 0 0 .22 .44 .70 1',
        mic: '0 0 0 0 0 .19 .42 .73 1',
      }[name] || '0 0 1';
    const { image, white, dark } =
      name === 'mic' ? pearl : name === 'repeat' || name === 'next' ? muted : cyan;
    const grad = (
      kind,
      ramp,
    ) => `<linearGradient id="${id}${kind}" gradientUnits="userSpaceOnUse" x2="0" y2="${h}">
      ${ramp
        .split(' ')
        .map((value) => {
          const [offset, color] = value.split(':');
          // Compensate for the mean contribution of the speckles.
          const rgb = color
            .match(/../g)
            .map((hex) => Math.round((parseInt(hex, 16) - white * 127.5) / (1 - (white + dark) * 0.5)));
          return `<stop offset="${offset}%" stop-color="rgb(${rgb})"/>`;
        })
        .join('')}</linearGradient>`;
    const { bounds, shadow, inner } = relief(name, innerCurve);
    return `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="${-dx} ${-dy} ${w} ${h}" preserveAspectRatio="none" aria-hidden="true" style="display:block;overflow:visible">
      <defs>
        ${grad('rim', edge)}${grad('face', face)}
        <g id="${id}shape">${shape}</g>
        <mask id="${id}in" style="mask-type:alpha" maskUnits="userSpaceOnUse" ${bounds}>
          <image href="${inner}" ${bounds}/>
        </mask>
        <pattern id="${id}grain" width="64" height="64" patternUnits="userSpaceOnUse" patternTransform="translate(${name === 'next' ? dx + w : -dx} ${-dy})">
          <image href="${image}" width="64" height="64" style="image-rendering:pixelated"/>
        </pattern>
      </defs>
      <image href="${shadow}" ${bounds} opacity=".8"/>
      <g>
        <use href="#${id}shape" fill="url(#${id}rim)"/>
        <use href="#${id}shape" fill="url(#${id}face)" mask="url(#${id}in)"/>
        <use href="#${id}shape" fill="url(#${id}grain)"/>
      </g>
    </svg>`;
  };
})();
