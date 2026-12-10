const solid = 'fill="currentColor" stroke="none"';

const artwork = {
  bird: `<path ${solid} d="M.7 19.3c3.4.2 6.4-.6 8.9-2.6-2.9-.2-5-1.9-5.8-4.1.9.1 1.8.1 2.6-.2-2.8-.7-4.6-2.8-4.7-5.1.9.5 1.9.7 2.8.7C2 6.6 1.4 4 2.4 3.3 4.9 6.2 7.9 7.5 11.8 8c-.3-2.9 2-5 4.7-5 1.6 0 3 .6 4 1.7 1.2-.2 2.3-.7 3.1-1.2-.3 1.1-1 2-2.1 2.7.9-.1 1.7-.4 2.4-.8-.3.9-1.3 1.9-2.4 2.5-.3 7.3-5.8 12.2-12.1 12.2-3.5 0-6.4-.2-8.7-.8Z"/>`,
  home: `<path ${solid} fill-rule="evenodd" d="M11 2.3a1.7 1.7 0 0 1 2 0l10.2 8.1a.8.8 0 0 1-.5 1.4h-2.3v8a2.3 2.3 0 0 1-2.3 2.3H5.9a2.3 2.3 0 0 1-2.3-2.3v-8H1.3a.8.8 0 0 1-.5-1.4L11 2.3Zm1 9.4a2.45 2.45 0 1 0 0 4.9 2.45 2.45 0 0 0 0-4.9Z"/>`,
  search: `<circle cx="10.6" cy="10.6" r="8.65" stroke-width="2.25"/><path d="m17 17 5.3 5.3" stroke-width="2.25"/>`,
  'search-pill': `<g stroke-width="2.42"><circle cx="10.6" cy="10.6" r="8.7"/><path d="m17 17 5.3 5.3"/></g>`,
  bell: `<path ${solid} d="M12 .7c4.8 0 8.2 3.6 8.3 8.1.1 4.3.7 6.3 2.3 8.8.5.8-.1 1.5-1 1.5H2.4c-.9 0-1.5-.7-1-1.5 1.6-2.5 2.2-4.5 2.3-8.8C3.8 4.3 7.2.7 12 .7Zm-4.4 19.7a4.5 4.5 0 0 0 8.8 0H7.6Z"/>`,
  mail: `<rect x="2.25" y="3.1" width="19.5" height="17.8" rx="2.35" stroke-width="2.2"/><path d="m2.7 6.65 9.3 6.4 9.3-6.4" stroke-width="2.2"/>`,
  compass: `<circle cx="12" cy="12" r="9.7" stroke-width="1.85"/><path d="m3.45 20.7 4.15-4.15m8.8-9 4.25-4.25" stroke-width="2"/><path ${solid} d="m17.8 6.8-2.2 6.7-2 .25-.6 2.35-6.8 1.1 2.15-6.4 2-.25.6-2.35 6.85-1.4Z"/>`,
  bookmark: `<path d="M5.5 1.6h13a1.1 1.1 0 0 1 1.1 1.1v19.7L12 17.25l-7.6 5.15V2.7a1.1 1.1 0 0 1 1.1-1.1Z" stroke-width="2.15"/>`,
  list: `<rect x="2.9" y="1.95" width="18.2" height="20.1" rx="2.8" stroke-width="2"/><path d="M7.4 8.25h9.2m-9.2 4h9.2m-9.2 4h9.2" stroke-width="1.65"/>`,
  people: `<circle cx="7" cy="6.2" r="2.45" stroke-width="2"/><circle cx="16.7" cy="6.2" r="2.45" stroke-width="2"/><path d="M5.35 19.7H1.7v-1.25a6.9 6.9 0 0 1 6.9-6.9h.85m.3 8.15v-1.25a6.25 6.25 0 0 1 12.5 0v1.25H9.75Z" stroke-width="2.2" stroke-linecap="butt" stroke-linejoin="miter"/>`,
  x: `<path ${solid} d="M1.2 1.45h5.9l6.25 8.1 6.55-8.1h2.6l-7.95 9.7 8.55 11.4h-5.9l-6.55-8.7-7.15 8.7H.9l8.55-10.3L1.2 1.45Zm3.95 1.5 12.95 18.05h1.8L6.85 2.95h-1.7Z"/>`,
  user: `<path ${solid} d="M12 1.1a5.05 5.05 0 1 1 0 10.1 5.05 5.05 0 0 1 0-10.1ZM3 21.35a9 9 0 0 1 18 0v.8a.9.9 0 0 1-.9.9H3.9a.9.9 0 0 1-.9-.9v-.8Z"/>`,
  'circle-dots': `<circle cx="12" cy="12" r="10.05" stroke-width="1.95"/><path ${solid} d="M6.8 10.75a1.25 1.25 0 1 0 0 2.5 1.25 1.25 0 0 0 0-2.5Zm5.2 0a1.25 1.25 0 1 0 0 2.5 1.25 1.25 0 0 0 0-2.5Zm5.2 0a1.25 1.25 0 1 0 0 2.5 1.25 1.25 0 0 0 0-2.5Z"/>`,
  feather: `<path ${solid} d="M1.1 22.7C3.7 12.2 8.5 2.1 23.2 1.1l-2.6 3.5C14.4 4.4 9 8.4 5.5 13.1 9.5 8.7 14 6.1 19 6.2l-2.15 3.2c-2.6.12-4.8.9-6.25 1.95l4.1.15-1.6 2.3c-4.4.08-6.55 1.35-8.9 3.45l-1.9 5.45H1.1Z"/>`,
  more: `<circle cx="4" cy="12" r="1.75" ${solid}/><circle cx="12" cy="12" r="1.75" ${solid}/><circle cx="20" cy="12" r="1.75" ${solid}/>`,
  'more-large': `<circle cx="4" cy="12" r="2.2" ${solid}/><circle cx="12" cy="12" r="2.2" ${solid}/><circle cx="20" cy="12" r="2.2" ${solid}/>`,
  settings: `<path d="M10.4 2.7h3.2l.65 2.2 1.8.75 2.05-1.1 2.25 2.25-1.1 2.05.75 1.8 2.2.65v3.2l-2.2.65-.75 1.8 1.1 2.05-2.25 2.25-2.05-1.1-1.8.75-.65 2.2h-3.2l-.65-2.2-1.8-.75-2.05 1.1-2.25-2.25 1.1-2.05-.75-1.8-2.2-.65v-3.2l2.2-.65.75-1.8-1.1-2.05L5.9 4.55l2.05 1.1 1.8-.75.65-2.2Z" transform="translate(1.1 .3) scale(.91)" stroke-width="2.2"/><circle cx="12" cy="12" r="2.65" ${solid}/>`,
  media: `<rect x="2.2" y="2.2" width="19.6" height="19.6" rx="1.7" stroke-width="1.95"/><circle cx="8.1" cy="8" r="2" ${solid}/><path d="m2.7 18.1 5.85-5.65 8.75 9m-5.6-5.7 5.15-5.1 4.75 4.65" stroke-width="1.9"/>`,
  gif: `<rect x="1.95" y="2.05" width="20.1" height="19.9" rx="1.6" stroke-width="1.95"/>`,
  poll: `<rect x="2" y="3.1" width="4.25" height="3.8" rx="1.1" stroke-width="1.85"/><rect x="2" y="10.1" width="4.25" height="3.8" rx="1.1" stroke-width="1.85"/><path d="M2 17.2h3.15a1.1 1.1 0 0 1 1.1 1.1v1.6a1.1 1.1 0 0 1-1.1 1.1H2v-3.8Zm8.1-12.2h11.7m-11.7 7h11.7m-11.7 7h11.7" stroke-width="1.85"/>`,
  smile: `<circle cx="12" cy="12" r="10.15" stroke-width="1.95"/><path d="M7.85 14.3a4.7 4.7 0 0 0 8.3 0" stroke-width="1.85"/><circle cx="8.7" cy="9.6" r="1.55" ${solid}/><circle cx="15.3" cy="9.6" r="1.55" ${solid}/>`,
  schedule: `<path d="M10.5 21.8H3.7a1.6 1.6 0 0 1-1.6-1.6V4.9a1.6 1.6 0 0 1 1.6-1.6h14.7A1.6 1.6 0 0 1 20 4.9v3.7M6.85 1.45v4.3m8.35-4.3v4.3" stroke-width="1.9"/><circle cx="16.2" cy="16.45" r="6.1" stroke-width="1.9"/><circle cx="16.2" cy="16.45" r="2.15" stroke-width="1.7"/>`,
  location: `<path d="M20.45 10.05c0 5-6.4 10.6-8.45 12.25-2.05-1.65-8.45-7.25-8.45-12.25a8.45 8.45 0 1 1 16.9 0Z" stroke-width="1.95"/><circle cx="12" cy="9.6" r="3.1" stroke-width="1.9"/>`,
  globe: `<circle cx="12" cy="12" r="9.85" stroke-width="1.95"/><ellipse cx="12" cy="12" rx="4.5" ry="9.85" stroke-width="1.75"/><path d="M2.2 12h19.6M4 7h16M4 17h16" stroke-width="1.7"/>`,
  chevron: `<path d="m4.3 8.3 7.7 7.5 7.7-7.5" stroke-width="2.5"/>`,
  reply: `<path d="M21.7 10.7c0 4.13-3.5 7.48-8.2 7.92l-3.45 4.1.05-4.27C5.2 17.6 2.3 14.55 2.3 10.7c0-4.47 4.34-8.1 9.7-8.1s9.7 3.63 9.7 8.1Z" stroke-width="1.85"/>`,
  repost: `<path d="m1.2 8.25 3.75-3.6 3.65 3.6m-3.65-3.3V17c0 1.55.9 2.3 2.35 2.3h4.2m11.3-3.55-3.75 3.6-3.65-3.6m3.65 3.3V7c0-1.55-.9-2.3-2.35-2.3h-4.2" stroke-width="1.8"/>`,
  heart: `<path d="M12 21.15S1.65 15.2 1.65 8.72a5.68 5.68 0 0 1 10.35-3 5.68 5.68 0 0 1 10.35 3C22.35 15.2 12 21.15 12 21.15Z" stroke-width="1.85"/>`,
  chart: `<path d="M4.5 21.65v-7.3m5 7.3V2.35m5 19.3v-4.4m5 4.4v-11.1" stroke-width="1.95"/>`,
  share: `<path d="M12 15.35V2.6m-5.3 5.15L12 2.6l5.3 5.15M2.65 15v4.45c0 1.05.85 1.9 1.9 1.9h14.9c1.05 0 1.9-.85 1.9-1.9V15" stroke-width="1.9"/>`,
};

export function icon(name, size = 24) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false" class="icon" xmlns="http://www.w3.org/2000/svg"><g stroke="currentColor">${artwork[name]}</g></svg>`;
}
