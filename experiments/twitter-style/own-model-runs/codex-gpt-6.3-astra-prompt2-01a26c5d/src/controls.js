// All glyphs use the unscaled stage's CSS pixels. Buttons can have larger hit
// areas, so a narrow icon never has to stretch to fill a glass capsule.
const dots = (x, y, gap, radius) => [-1, 0, 1].map(i =>
  `<circle cx="${x + i*gap}" cy="${y}" r="${radius}" fill="currentColor" stroke="none"/>`
).join('');

const rail = {
  bird: `<path transform="translate(-.32 -.4) scale(1.02)" fill="url(#aero-pearl)" stroke="none" d="
    M2.4 30.9C8.1 31.8 12.7 30.7 16.1 28.1
    C12.3 27.9 9.8 25.8 8.5 22.2Q10.5 22.9 12.6 22.2
    C8.1 21.2 5.8 18.5 5.5 13.9Q7.2 15 9.6 15
    C5.6 12.2 5.4 7.6 7.1 4.1C11.4 9.2 16.9 11.9 23.3 13.3
    C23 5.5 33.9 2.1 39.1 10.3Q42.3 10.5 44.4 9.2
    Q43.3 11.9 40.4 13.5Q42.4 14.5 45.1 13.5Q43.3 16.3 40.2 17.5
    C37.2 29.2 27.6 36.6 15 35.9Q8.1 35.8 2.4 30.9Z"/>`,
  home: `<path transform="translate(-.53 -.1) scale(1.02)" fill="url(#aero-pearl)" stroke="none" fill-rule="evenodd" d="
    M3.4 12.8 15.3 4Q16.5 3.1 17.8 4L29.6 12.8C30.7 13.7 30.1 15.2 28.8 15.2H25.8
    V26.3Q25.8 28.6 23.5 28.6H9.4Q7 28.6 7 26.3V15.2H4Q1.7 15 3.4 12.8Z
    M13.6 18.7a2.85 3.1 0 1 0 5.7 0a2.85 3.1 0 1 0-5.7 0Z"/>`,
  search: `<circle cx="14.9" cy="14.1" r="9.35"/><path d="m21.5 20.5 5.5 6.4"/>`,
  notifications: `<path fill="url(#aero-pearl)" stroke="none" d="
    M4.9 21.8C7.1 19.9 6.9 17.1 7.15 12.4C7.4 6.4 12 3.9 16.1 3.8
    C20.1 3.9 25 6.4 25.2 12.4C25.4 17.4 25.1 19.9 27.4 21.8Q29 24.1 26.6 24.1
    H5.9Q3.5 24 4.9 21.8ZM11.3 25Q16.1 26.6 20.9 25C20 30.5 12.4 30.5 11.3 25Z"/>`,
  messages: `<rect x="5.75" y="6.3" width="20.9" height="19.7" rx="2.4"/>
    <path d="m5.8 11 10.3 6.6L26.6 11"/>`,
  explore: `<circle cx="16.2" cy="16.25" r="10.7"/><path d="M7.1 25.8 26 7"/>
    <path fill="currentColor" stroke="none" d="M12.1 17.1Q12 15 15.3 15Q15.2 11.6 17 11.8L20.1 13.1L21.1 16.2L18.1 16.8L17.2 19.5L13 19.1Z"/>`,
  bookmarks: `<path d="M7.4 27.9V7.2Q7.4 5.4 9.2 5.4H22.7Q24.3 5.4 24.3 7.2V27.9L16 21.9Z"/>`,
  lists: `<rect x="5.9" y="4.8" width="20.1" height="22.1" rx="2.4"/>
    <path stroke-width="1.7" d="M11.2 11.1h9.3M11.3 15.8h9.3M11.3 20.2h9.3"/>`,
  communities: `<circle cx="10.25" cy="10" r="3.1"/><circle cx="20.7" cy="9.9" r="3.05"/>
    <path stroke-width="2.8" stroke-linecap="square" d="M9.6 24.6H5.2C5.9 18.6 7.5 16.1 12.4 16.3"/>
    <path stroke-width="3" stroke-linejoin="miter" d="M14.4 24.6C14.6 19.6 16.1 16.5 20.9 16.5C25.9 16.5 27.2 19.6 27.35 24.6Z"/>`,
  x: `<path fill="currentColor" stroke="none" fill-rule="evenodd" d="
    M4.2 4H12.6L17.8 11.1L24 4H27.9L19.8 13.4L28.7 26.7H20.7L14.5 18.3L7.9 26.7H3.9L12.7 15.9Z
    M9.1 6.4 22 24.5H24.1L11.1 6.4Z"/>`,
  profile: `<circle fill="#f9fcff" stroke="none" cx="16" cy="8.65" r="5.45"/>
    <path fill="url(#aero-pearl)" stroke="none" d="M6.4 25.7V23.4C6.4 18.9 10.3 15.5 16 15.5S25.7 19 25.7 23.4V25.7Q25.7 26.8 24.6 26.8H7.7Q6.4 26.8 6.4 25.7Z"/>`,
  more: `<circle cx="16.2" cy="15.95" r="11.2"/>` + dots(16.2, 15.65, 4.9, 1.4),
  compose: `<path transform="translate(-.32 -.55) scale(1.03)" fill="url(#aero-feather)" stroke="none" d="
    M2.5 28.3C5.6 14.2 12.6 3.6 30.2 3.3L26.8 7.9C16 7.1 7.5 15.5 4.2 28.3Z
    M6.9 21C10.3 15.4 16.8 8.4 25.6 9.5L22.2 13.4Q17.9 13.3 16.2 15Q19 14.9 20.7 16.2
    Q18.9 17.8 15.2 18.1Q10.2 18.3 6.9 21Z"/>`,
  account: dots(16, 15.7, 10.1, 2.78),
  settings: `<path stroke-width="2.1" d="M14.9 6.7Q15.5 5.8 16.2 6.6L18.3 9.1L21.7 8.9Q22.7 8.9 22.5 10.1L22.3 12.7L24.6 14.5Q25.1 15 24.4 15.8L22.2 17.6L22.5 20.3Q22.6 21.1 21.5 21L18.3 20.8L16.6 23.2Q15.6 24.2 14.5 23.1L12.8 20.9L9.9 21.1Q8.9 21.1 9 20.1L9.3 17.5L6.9 15.8Q6.1 15.1 6.8 14.3L9 12.7L8.7 10Q8.6 9 9.6 8.9L12.7 9Z"/>
    <circle cx="15.8" cy="15" r="1.65" stroke-width="1.65"/>`
};

const compose = {
  media: `<path d="M5.1 3.9H21.3Q22.65 3.9 22.65 5.25V21.65Q22.65 23 21.3 23H5.1Q3.75 23 3.75 21.65V5.25Q3.75 3.9 5.1 3.9Z"/>
    <circle fill="currentColor" stroke="none" cx="9.35" cy="9.6" r="2"/>
    <path d="M3.8 20.5 10.2 15 18.2 23M13 17.2 17.6 12.5 22.6 17.1"/>`,
  gif: `<path fill="url(#aero-gif)" d="M5.15 3.9H21.55Q23.05 3.9 23.05 5.4V21.5Q23.05 23 21.55 23H5.15Q3.65 23 3.65 21.5V5.4Q3.65 3.9 5.15 3.9Z"/>`,
  poll: `<g stroke-width="1.8" transform="translate(-.37 -.12)">
    <rect x="4.5" y="5.1" width="4.95" height="3.95" rx="1.3"/>
    <rect x="4.5" y="12.4" width="4.7" height="2.4" rx=".45"/>
    <rect x="4.5" y="18.5" width="4.75" height="3.8" rx=".6"/>
    <path d="M13.5 6.9H23.1M13.5 13.3H23.1M13.5 19.8H23.1"/></g>`,
  emoji: `<circle cx="12.65" cy="13.55" r="10.05"/>
    <circle cx="9.1" cy="11.2" r="1.45" fill="currentColor" stroke="none"/>
    <circle cx="16.1" cy="11.1" r="1.55" fill="currentColor" stroke="none"/>
    <path d="M9.3 16.2Q12.7 20.6 16.3 16.2"/>`,
  schedule: `<path d="M11.1 22.5H5.4Q4 22.5 4 21V6.6Q4 5 5.6 5H20.1Q22 5 22 6.7V11.8M7.75 3.25V6.6M18.1 3.3V6.8"/>
    <circle cx="17.8" cy="17.4" r="5.95"/><circle cx="17.8" cy="17.4" r="1.95" stroke-width="1.6"/>`,
  location: `<path d="M12.2 23.2C10 20.8 4.7 16.6 4.7 11.6C4.7 6.5 8.1 3.65 12.5 3.65C17.3 3.65 20.7 7.1 20.7 11.7C20.7 16.7 15.8 20.1 13.1 23.1Q12.6 23.7 12.2 23.2Z"/><circle cx="12.55" cy="11.55" r="2.93"/>`,
  audience: `<g stroke-width="1.38" transform="translate(-.25)"><circle cx="12.95" cy="13.75" r="7.55"/>
    <ellipse cx="12.95" cy="13.75" rx="2.75" ry="7.55"/>
    <path d="M6 11.1Q12.6 11.65 19.9 11.1M6 16.75Q12.95 16.1 19.9 16.75"/></g>
    <path d="m100.3 12.4 3.9 3.6 3.8-3.6" stroke-width="1.3"/>`
};

const timeline = {
  reply: `<path transform="translate(.05 -.38)" d="M12.6 21.5V18.2C7.9 17.8 5.15 15.3 5.15 11.4C5.15 7.45 8.4 4.45 13.4 4.45C18.4 4.45 21.95 7.4 21.95 11.5C21.95 14.6 20.2 16.6 17.5 18Z"/>`,
  repost: `<path transform="translate(-.15 -.1)" d="M2.25 8.6 5.65 5.45 8.85 8.7M5.65 5.6V16.5Q5.65 19.15 8.3 19.15H12.7M12 5.65H17.75Q20.45 5.65 20.45 8.25V19.15M17.35 16.4 20.45 19.3 23.85 16.25"/>`,
  like: `<path d="M13.3 20.2C8.9 17.3 4.4 13.9 4.5 9.6C4.6 5.05 9.7 3.4 13.2 7.35C16.45 3.25 21.9 5 22 9.6C22.1 13.6 17.3 18 13.3 20.2Z"/>`,
  analytics: `<path stroke-width="1.75" stroke-linecap="butt" d="M7.25 20.3V12.5M11.8 20.4V4.05M15.95 20.4V15.4M19.65 20.2V10.05"/>`,
  share: `<path d="M4.9 15.3V18.5Q4.9 20.25 6.5 20.25H18.9Q20.6 20.25 20.6 18.55V15.3M8.8 8.35 12.8 4.5 16.95 8.6M12.8 4.7V15.2"/>`,
  options: dots(12.92, 13.25, 7.25, 1.8),
  moreItems: `<path stroke-width="2.03" d="m7.45 10.55 5.8 5.45 5.7-5.5"/>`
};

function group(host, label, tag = 'div') {
  const container = document.createElement(tag);
  container.className = 'aero-control-group';
  if (tag === 'div') container.setAttribute('role', 'group');
  container.setAttribute('aria-label', label);
  host.append(container);
  return container;
}

function button(parent, kind, glyphs, action, label, x, y, width, height, offsetX = 0) {
  const element = document.createElement('button');
  element.type = 'button';
  element.className = `aero-control aero-${kind}`;
  element.dataset.action = action;
  element.setAttribute('aria-label', label);
  const size = glyphs === rail ? 32 : 26;
  const [w, h] = action === 'bird' ? [48, 40] : action === 'audience' ? [116, 26] : [size, size];
  const left = x - width / 2 + offsetX;
  const top = y - height / 2;
  element.style.cssText = `left:${left}px;top:${top}px;width:${width}px;height:${height}px`;
  element.innerHTML = `<svg aria-hidden="true" width="${w}" height="${h}" fill="none"
    stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"
    style="left:${x - left - w / 2}px;top:${y - top - h / 2}px">${glyphs[action]}</svg>`;
  parent.append(element);
  return element;
}

function separator(parent, side, y, intensity, shine) {
  const line = document.createElement('div');
  line.className = `aero-divider aero-${side}-divider`;
  line.setAttribute('aria-hidden', 'true');
  line.style.cssText = `top:${y}px;--depth:${intensity};--shine:${shine}`;
  parent.append(line);
}

export function makeControls(host) {
  host.insertAdjacentHTML('beforeend', `
    <svg width="0" height="0" aria-hidden="true" style="position:absolute">
      <defs>
        <linearGradient id="aero-pearl" x1="0" y1="0" x2="0" y2="1">
          <stop stop-color="#f6fafd"/><stop offset=".22" stop-color="#fff"/>
          <stop offset=".65" stop-color="#eaf1fb"/><stop offset="1" stop-color="#d1e0f4"/>
        </linearGradient>
        <linearGradient id="aero-feather" x1="0" y1="0" x2="0" y2="1">
          <stop stop-color="#fff"/><stop offset="1" stop-color="#eef2fd"/>
        </linearGradient>
        <linearGradient id="aero-gif" x1="0" y1="0" x2="0" y2="1">
          <stop stop-color="#fff"/><stop offset="1" stop-color="#f6f9fd"/>
        </linearGradient>
      </defs>
    </svg>`);

  const nav = group(host, 'Primary', 'nav');
  button(nav, 'rail', rail, 'bird', 'Twitter', 88, 76, 50, 44);
  button(nav, 'rail', rail, 'home', 'Home', 88, 146, 284, 48, 108)
    .setAttribute('aria-current', 'page');
  for (const [action, label, y] of [
    ['search', 'Search', 202], ['notifications', 'Notifications', 257],
    ['messages', 'Messages', 313], ['explore', 'Explore', 369],
    ['bookmarks', 'Bookmarks', 426], ['lists', 'Lists', 482],
    ['communities', 'Communities', 537], ['x', 'X', 593],
    ['profile', 'Profile', 648], ['more', 'More', 702]
  ]) {
    button(nav, 'rail', rail, action, label, 88, y, 46, 46);
  }
  button(nav, 'rail', rail, 'compose', 'Compose', 156, 769, 274, 58, 36);
  button(nav, 'rail', rail, 'account', 'Account options', 317, 937, 44, 44);
  const settings = button(host, 'rail', rail, 'settings', 'Settings', 1436, 64, 46, 44);
  settings.id = 'settings';

  const toolbar = group(host, 'Post tools');
  for (const [action, label, x] of [
    ['media', 'Add media', 519], ['gif', 'Choose GIF', 569],
    ['poll', 'Create poll', 619], ['emoji', 'Choose emoji', 670],
    ['schedule', 'Schedule post', 718], ['location', 'Add location', 768]
  ]) {
    button(toolbar, 'tool', compose, action, label, x, 214, 40, 40);
  }
  button(toolbar, 'tool', compose, 'audience', 'Choose audience', 906, 214, 136, 42, -4);

  const feed = group(host, 'Timeline');
  for (const [y, depth, shine] of [[408, .31, .10], [577, .14, .12], [790, .21, .06]]) {
    separator(feed, 'feed', y, depth, shine);
  }
  const actionRows = [380, 550.7, 763.6];
  [306, 438, 608, 819].forEach((top, i) => {
    const row = group(feed, `Post ${i + 1}`);
    button(row, 'post', timeline, 'options', 'Post options', 1054, top, 34, 34);
    if (i === actionRows.length) return;
    for (const [action, label, x] of [
      ['reply', 'Reply', 505], ['repost', 'Repost', 636],
      ['like', 'Like', 765], ['analytics', 'View analytics', i === 1 ? 895.5 : 898],
      ['share', 'Share', 1042]
    ]) {
      button(row, 'post', timeline, action, label, x, actionRows[i], 36, 36);
    }
  });

  const sidebar = group(host, 'Sidebar');
  for (const [y, depth, shine] of [
    [322, .12, .37], [422, .14, .37], [530, .12, .70],
    [635, .11, .29], [764, .07, .59]
  ]) {
    separator(sidebar, 'aside', y, depth, shine);
  }
  for (const y of [348, 450, 556, 661]) {
    button(sidebar, 'post', timeline, 'options', 'Item options', 1424, y, 32, 32);
  }
  button(sidebar, 'post', timeline, 'moreItems', 'Show more', 1421, 794, 38, 38);
}
