const solid = 'fill="currentColor"';
const outline = 'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"';

const icons = {
  bird: `${solid}>
    <path d="M22.8 5.9c-.8.4-1.7.6-2.6.7 1-.6 1.6-1.5 1.9-2.5-.8.5-1.8.9-2.9 1.1A4.5 4.5 0 0 0 11.5 9c0 .4 0 .7.1 1C7.8 9.9 4.5 8.1 2.2 5.4c-1.2 2-.6 4.6 1.3 5.9-.7 0-1.3-.2-1.9-.5 0 2.1 1.5 3.9 3.5 4.3-.6.2-1.3.2-1.9.1.6 1.8 2.3 3 4.2 3.1a9.3 9.3 0 0 1-5.7 1.9c-.4 0-.7 0-1.1-.1a12.4 12.4 0 0 0 6.8 2c8.2 0 12.8-6.9 12.8-12.8v-.6c1-.7 1.9-1.6 2.6-2.8Z"/>`,
  home: `${solid}>
    <path fill-rule="evenodd" d="M10.1 2.4a3 3 0 0 1 3.8 0l9 7.3c.9.8.4 2.2-.8 2.2h-2.3v8.2c0 1.2-.9 2.1-2 2.1H6.2c-1.1 0-2-.9-2-2.1v-8.2H1.9c-1.2 0-1.7-1.4-.8-2.2l9-7.3ZM12 12a2.3 2.3 0 1 0 0 4.6 2.3 2.3 0 0 0 0-4.6Z"/>`,
  search: `${outline} stroke-width="2.2">
    <circle cx="10.4" cy="10.4" r="7.7"/>
    <path d="m16 16 5.4 5.4"/>`,
  bell: `${solid}>
    <path d="M6.2 20.2h11.6A3 3 0 0 1 15 23h-6a3 3 0 0 1-2.8-2.8ZM12 1.5c-4.2 0-7.2 3.3-7.2 7.4v3c0 2.7-.7 3.8-2.3 5.3-.7.7-.2 1.8.8 1.8h17.4c1 0 1.5-1.1.8-1.8-1.6-1.5-2.3-2.6-2.3-5.3v-3c0-4.1-3-7.4-7.2-7.4Z"/>`,
  mail: `${outline} stroke-width="2.2">
    <rect x="3" y="3.5" width="18" height="17" rx="2"/>
    <path d="m3.6 7 7.1 5.7c.8.6 1.8.6 2.6 0L20.4 7"/>`,
  compass: `${outline} stroke-width="2">
    <circle cx="12" cy="12" r="9.2"/>
    <path d="m4 21 3.1-4.8m9.8-8.4L20 3m-10 7 5.9-3-1.9 7-5.9 3 1.9-7Z"/>`,
  bookmark: `${outline} stroke-width="2.1">
    <path d="M5.5 3.3h13v17.8L12 16.4l-6.5 4.7V3.3Z"/>`,
  list: `${outline} stroke-width="1.9">
    <rect x="3.5" y="2.8" width="17" height="18.5" rx="2"/>
    <path d="M7.5 7.3h9m-9 4.7h9m-9 4.7h7"/>`,
  people: `${outline} stroke-width="1.9">
    <circle cx="8.2" cy="6.6" r="2.3"/>
    <circle cx="16.1" cy="6.6" r="2.3"/>
    <path d="M10.1 12.4C6 10.2 3 13.9 3 18.5h3.4m5.6 0c0-4.4 1.9-6.5 4.3-6.5 2.5 0 4.3 2.1 4.3 6.5H12Z"/>`,
  'x-mark': `${solid}>
    <path fill-rule="evenodd" d="M1.9 2h5.8l5.6 7.4L19.6 2h2.7l-7.7 9.1L22.8 22h-5.9l-6.2-8.2L3.8 22H1l8.4-9.9L1.9 2Zm3.6 1.7L17.8 20.3h1.6L7 3.7H5.5Z"/>`,
  person: `${solid}>
    <circle cx="12" cy="6.3" r="4.3"/>
    <path d="M12 12.2c4.4 0 8.1 3.3 8.1 7.9 0 .6-.4 1-1 1H4.9c-.6 0-1-.4-1-1 0-4.6 3.7-7.9 8.1-7.9Z"/>`,
  'more-circle': `${outline} stroke-width="1.8">
    <circle cx="12" cy="12" r="9.2"/>
    <g fill="currentColor" stroke="none">
      <circle cx="7.8" cy="12" r="1.05"/>
      <circle cx="12" cy="12" r="1.05"/>
      <circle cx="16.2" cy="12" r="1.05"/>
    </g>`,
  feather: `${solid}>
    <path d="M2 22.2c1-5.4 4-11 8.2-14.6 3.4-2.9 7.7-4.2 12.5-4-1.1 1.8-2.1 3.1-3.1 4.1-5.6.2-10.3 3-13.1 7.4 3.7-3.9 7.5-5.7 12.3-6-1.2 1.4-2.2 2.3-3.4 3-4.3.4-7.5 2.1-10 4.9 2.4-1.6 4.6-2.6 7.5-2.9-2.3 1.8-4.7 2.5-7.3 2.6-1.1 1.6-1.7 3.3-2.1 5.5H2Z"/>`,
  settings: `${outline} stroke-width="1.95">
    <path d="m10.2 2.7 3.7.1.5 2.2c.6.2 1.2.5 1.7.9l2.2-.7 2.5 2.6-.8 2.2c.3.5.5 1.1.7 1.7l2.1.7-.1 3.7-2.3.5c-.2.6-.5 1.2-.9 1.7l.7 2.1-2.6 2.4-2.1-.8c-.6.3-1.2.5-1.8.7l-.7 2.1-3.6-.1-.5-2.3c-.6-.2-1.2-.5-1.7-.9l-2.2.7L2.5 20l.8-2.1c-.3-.6-.5-1.2-.7-1.8l-2.1-.6.1-3.7 2.3-.5c.2-.6.5-1.2.9-1.7l-.7-2.2 2.6-2.5 2.1.8c.6-.3 1.2-.5 1.8-.7l.6-2.3Z" transform="translate(2.1 .25) scale(.84)"/>
    <circle cx="12" cy="12" r="2.7"/>`,
  image: `${outline} stroke-width="1.8">
    <rect x="2.8" y="2.8" width="18.4" height="18.4" rx="1.6"/>
    <circle cx="8.3" cy="8.3" r="1.15" fill="currentColor" stroke="none"/>
    <path d="m3 18 4.6-4.5 3.8 3.9m-1.7-1.7 5-5 6.2 6.2"/>`,
  square: `${outline} stroke-width="1.8">
    <rect x="2.6" y="2.6" width="18.8" height="18.8" rx="1.35"/>`,
  poll: `${outline} stroke-width="1.8">
    <circle cx="5" cy="6" r="2"/>
    <circle cx="5" cy="12" r="2"/>
    <circle cx="5" cy="18" r="2"/>
    <path d="M10 6h11m-11 6h11m-11 6h11"/>`,
  smile: `${outline} stroke-width="1.8">
    <circle cx="12" cy="12" r="9.6"/>
    <path d="M8.4 13.4a4 4 0 0 0 7.2 0"/>
    <g fill="currentColor" stroke="none">
      <circle cx="8.6" cy="9.7" r="1.05"/>
      <circle cx="15.4" cy="9.7" r="1.05"/>
    </g>`,
  calendar: `${outline} stroke-width="1.8">
    <path d="M20 10V4.9a1.5 1.5 0 0 0-1.5-1.5H3.9a1.5 1.5 0 0 0-1.5 1.5v14.5a1.5 1.5 0 0 0 1.5 1.5h5.7M6.7 2v3.4M16 2v3.4"/>
    <circle cx="16.6" cy="16.7" r="5.9"/>
    <path d="M16.6 13.8v3h2.2"/>`,
  pin: `${outline} stroke-width="1.9">
    <path d="M12 21.7c-2.7-2.8-8-8.4-8-12.1a8 8 0 0 1 16 0c0 3.7-5.3 9.3-8 12.1Z"/>
    <circle cx="12" cy="9.6" r="3"/>`,
  globe: `${outline} stroke-width="1.65">
    <circle cx="12" cy="12" r="9"/>
    <ellipse cx="12" cy="12" rx="4" ry="9"/>
    <path d="M4 8h16M4 16h16"/>`,
  chevron: `${outline} stroke-width="2">
    <path d="m6 9 6 6 6-6"/>`,
  comment: `${outline} stroke-width="1.8">
    <path d="M20.9 10.9c0 3.9-2.8 6.8-6.7 7.3l-3.4 3v-3C6 17.7 3 14.8 3 10.9 3 6.7 6.7 3.3 12 3.3s8.9 3.4 8.9 7.6Z"/>`,
  repost: `${outline} stroke-width="1.8">
    <path d="m1.6 8.6 3.3-3.3 3.3 3.3m-3.3-3.2V15a3.3 3.3 0 0 0 3.3 3.3h4.2m10-2.9-3.3 3.3-3.3-3.3m3.3 3.2V9A3.3 3.3 0 0 0 15.8 5.7h-4.2"/>`,
  heart: `${outline} stroke-width="1.8">
    <path d="M12 20.6S2.7 15 2.7 9.3a4.9 4.9 0 0 1 9.3-2.2 4.9 4.9 0 0 1 9.3 2.2c0 5.7-9.3 11.3-9.3 11.3Z"/>`,
  stats: `${outline} stroke-width="1.9">
    <path d="M5 20v-6m4.7 6V4m4.6 16V9m4.7 11v-8"/>`,
  share: `${outline} stroke-width="1.8">
    <path d="M12 15V3.8m-4.5 4.4L12 3.7l4.5 4.5M4 14.5v5a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-5"/>`,
  more: `${solid}>
    <circle cx="4" cy="12" r="2.1"/>
    <circle cx="12" cy="12" r="2.1"/>
    <circle cx="20" cy="12" r="2.1"/>`,
};

export function installIcons() {
  const sprite = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  sprite.setAttribute('aria-hidden', 'true');
  sprite.setAttribute('width', '0');
  sprite.setAttribute('height', '0');
  sprite.style.position = 'absolute';
  sprite.innerHTML = Object.entries(icons).map(([name, content]) =>
    `<symbol id="icon-${name}" viewBox="0 0 24 24" ${content}</symbol>`
  ).join('');
  document.body.prepend(sprite);
}
