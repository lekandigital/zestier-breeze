/**
 * Clean inline SVG icons authored to match the Aero glass reference mockup.
 */

const SVG_NS = 'http://www.w3.org/2000/svg';

function svg(viewBox, className, content) {
  return `<svg xmlns="${SVG_NS}" viewBox="${viewBox}" class="${className}" aria-hidden="true" focusable="false">${content}</svg>`;
}

export const ICONS = {
  bird: svg(
    '0 0 24 24',
    'icon icon-bird',
    `<path fill="currentColor" d="M22.46 5.92c-.77.34-1.6.57-2.46.68a4.3 4.3 0 0 0 1.88-2.37 8.56 8.56 0 0 1-2.72 1.04 4.28 4.28 0 0 0-7.3 3.9A12.14 12.14 0 0 1 3.04 4.7a4.28 4.28 0 0 0 1.32 5.71 4.25 4.25 0 0 1-1.94-.54v.05a4.28 4.28 0 0 0 3.43 4.2c-.36.1-.74.15-1.13.15-.27 0-.54-.03-.8-.08a4.28 4.28 0 0 0 4 2.97A8.6 8.6 0 0 1 2 19.04a12.13 12.13 0 0 0 6.56 1.92c7.88 0 12.19-6.53 12.19-12.19 0-.19 0-.37-.01-.56.84-.6 1.56-1.36 2.13-2.22l-.41-.07Z"/>`
  ),

  home: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<path fill="currentColor" d="M12 2.9 3.3 9.7c-.5.4-.8 1-.8 1.6v8.2c0 1.1.9 2 2 2h4.6c.6 0 1-.4 1-1v-4.9c0-.8.7-1.5 1.5-1.5h.8c.8 0 1.5.7 1.5 1.5v4.9c0 .6.4 1 1 1h4.6c1.1 0 2-.9 2-2v-8.2c0-.6-.3-1.2-.8-1.6L12 2.9Z"/>`
  ),

  search: svg(
    '0 0 24 24',
    'icon icon-nav icon-search',
    `<circle cx="10.1" cy="10.1" r="7.4" fill="none" stroke="currentColor" stroke-width="2.45"/>
     <path d="M15.5 15.5 21.3 21.3" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>`
  ),

  notifications: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<path fill="none" stroke="currentColor" stroke-width="1.95" stroke-linejoin="round" d="M18 15.4V10a6 6 0 1 0-12 0v5.4l-1.8 2.1c-.4.5 0 1.2.6 1.2h14.4c.6 0 1-.7.6-1.2L18 15.4Z"/>
     <path fill="none" stroke="currentColor" stroke-width="1.95" stroke-linecap="round" d="M9.8 18.9a2.3 2.3 0 0 0 4.4 0"/>`
  ),

  messages: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<rect x="3.2" y="5.2" width="17.6" height="13.6" rx="2.4" fill="none" stroke="currentColor" stroke-width="1.95"/>
     <path d="m4.2 6.8 6.8 5.1a1.7 1.7 0 0 0 2 0l6.8-5.1" fill="none" stroke="currentColor" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"/>`
  ),

  grok: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<circle cx="12" cy="12" r="8.2" fill="none" stroke="currentColor" stroke-width="1.95"/>
     <path d="m8.2 16.2 7.8-8.4" fill="none" stroke="currentColor" stroke-width="1.95" stroke-linecap="round"/>
     <path d="M13.5 16.5c2-.5 3.6-2.1 4-4.1" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>`
  ),

  bookmarks: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<path fill="none" stroke="currentColor" stroke-width="1.95" stroke-linejoin="round" d="M6.2 4.3A1.5 1.5 0 0 1 7.7 2.8h8.6a1.5 1.5 0 0 1 1.5 1.5v16.5l-5.8-4.1-5.8 4.1V4.3Z"/>`
  ),

  lists: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<rect x="4.5" y="3.4" width="15" height="17.2" rx="2.3" fill="none" stroke="currentColor" stroke-width="1.95"/>
     <path d="M8.3 8.2h7.4M8.3 12h7.4M8.3 15.8h4.8" fill="none" stroke="currentColor" stroke-width="1.95" stroke-linecap="round"/>`
  ),

  communities: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<circle cx="9.2" cy="8.2" r="2.9" fill="none" stroke="currentColor" stroke-width="1.85"/>
     <path d="M3.8 18.8c.4-2.9 2.6-4.7 5.4-4.7s5 1.8 5.4 4.7" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round"/>
     <circle cx="15.8" cy="8.9" r="2.3" fill="none" stroke="currentColor" stroke-width="1.75"/>
     <path d="M16.2 14.3c2 .3 3.7 1.8 4.1 4.3" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"/>`
  ),

  premium: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<path fill="currentColor" d="M17.8 4h2.9l-6.3 7.2 7.4 8.8h-5.8l-4.5-5.6L6.6 20H3.7l6.7-7.7L3.3 4h5.9l4.1 5.1L17.8 4Zm-1 14.3h1.6L8.4 5.6H6.7l10.1 12.7Z"/>`
  ),

  profile: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<circle cx="12" cy="7.9" r="3.4" fill="currentColor"/>
     <path fill="currentColor" d="M5.4 19.6c.4-3.7 3.1-5.8 6.6-5.8s6.2 2.1 6.6 5.8c0 .5-.4.9-.9.9H6.3c-.5 0-.9-.4-.9-.9Z"/>`
  ),

  more: svg(
    '0 0 24 24',
    'icon icon-nav',
    `<circle cx="12" cy="12" r="8.8" fill="none" stroke="currentColor" stroke-width="1.9"/>
     <circle cx="8.2" cy="12" r="1.1" fill="currentColor"/>
     <circle cx="12" cy="12" r="1.1" fill="currentColor"/>
     <circle cx="15.8" cy="12" r="1.1" fill="currentColor"/>`
  ),

  feather: svg(
    '0 0 24 24',
    'icon icon-feather',
    `<path fill="currentColor" d="M20.2 3.2c-5.8.6-10.6 4.1-12.7 9.1-.7 1.7-1 3.4-.9 5.1L4.2 20.3a.85.85 0 0 0 1.25 1.15l2.8-2.65c1.7-.15 3.3-.65 4.8-1.6 3.7-2.4 6.2-6.5 7.15-14Z"/>`
  ),

  settings: svg(
    '0 0 24 24',
    'icon icon-gear',
    `<circle cx="12" cy="12" r="3.3" fill="none" stroke="currentColor" stroke-width="1.85"/>
     <path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M19.4 13.5v-3l-2-.5a5.9 5.9 0 0 0-.6-1.4l1.1-1.8-2.1-2.1-1.8 1.1c-.4-.3-.9-.5-1.4-.6l-.5-2h-3l-.5 2c-.5.1-1 .3-1.4.6L5.4 4.7 3.3 6.8l1.1 1.8c-.3.4-.5.9-.6 1.4l-2 .5v3l2 .5c.1.5.3 1 .6 1.4l-1.1 1.8 2.1 2.1 1.8-1.1c.4.3.9.5 1.4.6l.5 2h3l.5-2c.5-.1 1-.3 1.4-.6l1.8 1.1 2.1-2.1-1.1-1.8c.3-.4.5-.9.6-1.4l2-.5Z"/>`
  ),

  media: svg(
    '0 0 24 24',
    'icon icon-composer',
    `<rect x="3.4" y="4.2" width="17.2" height="15.6" rx="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/>
     <circle cx="8.6" cy="9.2" r="1.4" fill="currentColor"/>
     <path d="m4.2 16.5 4.4-4.2 3.1 3 3.4-3.8 4.7 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>`
  ),

  gif: svg(
    '0 0 24 24',
    'icon icon-composer',
    `<rect x="3.5" y="4.2" width="17" height="15.6" rx="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/>`
  ),

  poll: svg(
    '0 0 24 24',
    'icon icon-composer',
    `<path d="M9.5 7.2h10M9.5 12h7.6M9.5 16.8h9.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
     <circle cx="5.6" cy="7.2" r="1.35" fill="currentColor"/>
     <circle cx="5.6" cy="12" r="1.35" fill="currentColor"/>
     <circle cx="5.6" cy="16.8" r="1.35" fill="currentColor"/>`
  ),

  emoji: svg(
    '0 0 24 24',
    'icon icon-composer',
    `<circle cx="12" cy="12" r="8.6" fill="none" stroke="currentColor" stroke-width="1.7"/>
     <circle cx="9.2" cy="10.2" r="1.15" fill="currentColor"/>
     <circle cx="14.8" cy="10.2" r="1.15" fill="currentColor"/>
     <path d="M8.6 14.3a4.1 4.1 0 0 0 6.8 0" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>`
  ),

  schedule: svg(
    '0 0 24 24',
    'icon icon-composer',
    `<rect x="3.6" y="5" width="15.2" height="14.6" rx="2.3" fill="none" stroke="currentColor" stroke-width="1.7"/>
     <path d="M7.5 3.2v3.2M14.9 3.2v3.2M3.8 9.6h14.8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
     <circle cx="16.4" cy="16.4" r="4.1" fill="#e9f2fc" stroke="currentColor" stroke-width="1.6"/>
     <path d="M16.4 14.4v2.1l1.4 1" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>`
  ),

  location: svg(
    '0 0 24 24',
    'icon icon-composer',
    `<path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="M12 20.6s6-5.7 6-10.4a6 6 0 1 0-12 0c0 4.7 6 10.4 6 10.4Z"/>
     <circle cx="12" cy="10.2" r="2.1" fill="none" stroke="currentColor" stroke-width="1.7"/>`
  ),

  globe: svg(
    '0 0 24 24',
    'icon icon-globe',
    `<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.65"/>
     <ellipse cx="12" cy="12" rx="3.9" ry="8.5" fill="none" stroke="currentColor" stroke-width="1.55"/>
     <path d="M4.2 9.4h15.6M4.2 14.6h15.6" fill="none" stroke="currentColor" stroke-width="1.5"/>`
  ),

  chevronDown: svg(
    '0 0 24 24',
    'icon icon-chevron',
    `<path d="m6.5 9.2 5.5 5.6 5.5-5.6" fill="none" stroke="currentColor" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"/>`
  ),

  dots: svg(
    '0 0 24 24',
    'icon icon-dots',
    `<circle cx="5.8" cy="12" r="1.55" fill="currentColor"/>
     <circle cx="12" cy="12" r="1.55" fill="currentColor"/>
     <circle cx="18.2" cy="12" r="1.55" fill="currentColor"/>`
  ),

  reply: svg(
    '0 0 24 24',
    'icon icon-action',
    `<path fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" d="M5.2 17.1A7.6 7.6 0 0 1 4.1 12c0-4.1 3.5-7.4 7.9-7.4s7.9 3.3 7.9 7.4-3.5 7.4-7.9 7.4c-1.3 0-2.6-.3-3.7-.8l-3.7 1.3.6-2.8Z"/>`
  ),

  repost: svg(
    '0 0 24 24',
    'icon icon-action',
    `<path fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" d="m4.5 9.4 2.8-3 2.8 3M7.3 6.6v8.5c0 1.4 1.1 2.4 2.5 2.4h3.5"/>
     <path fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" d="m19.5 14.6-2.8 3-2.8-3M16.7 17.4V8.9c0-1.4-1.1-2.4-2.5-2.4h-3.5"/>`
  ),

  heart: svg(
    '0 0 24 24',
    'icon icon-action',
    `<path fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" d="M12 19.6s-7.3-4.6-7.3-10.1a4.2 4.2 0 0 1 7.3-2.8 4.2 4.2 0 0 1 7.3 2.8c0 5.5-7.3 10.1-7.3 10.1Z"/>`
  ),

  stats: svg(
    '0 0 24 24',
    'icon icon-action',
    `<path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" d="M6.2 18.4v-5.2M10.1 18.4V6.2M14 18.4v-7.5M17.9 18.4v-3.6"/>`
  ),

  share: svg(
    '0 0 24 24',
    'icon icon-action',
    `<path fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" d="m8.2 8.2 3.8-3.8 3.8 3.8M12 4.6v9.8"/>
     <path fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" d="M5.2 13.6v4.1a1.9 1.9 0 0 0 1.9 1.9h9.8a1.9 1.9 0 0 0 1.9-1.9v-4.1"/>`
  ),
};
