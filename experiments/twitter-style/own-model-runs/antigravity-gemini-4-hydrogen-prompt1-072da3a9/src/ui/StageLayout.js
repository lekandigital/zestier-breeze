import { ICONS } from "./icons.js";

export const NAV_ITEMS = [
  { id: "home", label: "Home", icon: ICONS.home, y: 122 },
  { id: "explore", label: "Search & Explore", icon: ICONS.search, y: 178 },
  { id: "notifications", label: "Notifications", icon: ICONS.notifications, y: 233 },
  { id: "messages", label: "Messages", icon: ICONS.messages, y: 289 },
  { id: "grok", label: "Grok", icon: ICONS.grok, y: 345 },
  { id: "bookmarks", label: "Bookmarks", icon: ICONS.bookmarks, y: 403 },
  { id: "lists", label: "Lists", icon: ICONS.lists, y: 458 },
  { id: "communities", label: "Communities", icon: ICONS.communities, y: 513 },
  { id: "x", label: "X Premium", icon: ICONS.xLogo, y: 568 },
  { id: "profile", label: "Profile", icon: ICONS.profile, y: 623 },
  { id: "more", label: "More options", icon: ICONS.moreCircle, y: 678 }
];

export const COMPOSER_TOOLS = [
  { id: "media", label: "Add Media", icon: ICONS.media, left: 502 },
  { id: "gif", label: "Add GIF", icon: ICONS.gifSquare, left: 552 },
  { id: "poll", label: "Create Poll", icon: ICONS.poll, left: 602 },
  { id: "emoji", label: "Insert Emoji", icon: ICONS.emoji, left: 652 },
  { id: "schedule", label: "Schedule Post", icon: ICONS.schedule, left: 702 },
  { id: "location", label: "Add Location", icon: ICONS.location, left: 750 }
];

export function renderStageDOM(stageEl) {
  const navButtonsHtml = NAV_ITEMS.map((item, idx) => `
    <button
      type="button"
      class="sidebar-nav-btn${idx === 0 ? " is-active" : ""}"
      data-nav-id="${item.id}"
      style="top:${item.y}px"
      aria-label="${item.label}"
      ${idx === 0 ? 'aria-current="page"' : ""}
    >${item.icon}</button>
  `).join("");

  const composerToolsHtml = COMPOSER_TOOLS.map((t) => `
    <button
      type="button"
      class="composer-tool-btn"
      data-tool="${t.id}"
      style="left:${t.left}px"
      aria-label="${t.label}"
      aria-expanded="false"
    >${t.icon}</button>
  `).join("");

  const rightMoreTops = [334, 435, 542, 646];
  const rightMoreHtml = rightMoreTops.map((top, idx) => `
    <button
      type="button"
      class="right-more-btn"
      data-right-more="${idx}"
      style="top:${top}px"
      aria-label="Trend item ${idx + 1} options"
      aria-expanded="false"
      aria-haspopup="menu"
    >${ICONS.dots}</button>
  `).join("");

  stageEl.innerHTML = `
    <!-- Three.js glass structural anchors -->
    <div id="outer-shell" class="gl-anchor" data-glass-id="outer-shell" data-glass-preset="outer-shell"></div>
    <div id="sidebar-card" class="gl-anchor" data-glass-id="sidebar-card" data-glass-preset="sidebar-card"></div>
    <div id="composer-card" class="gl-anchor" data-glass-id="composer-card" data-glass-preset="composer-card"></div>
    <div id="composer-inner" class="gl-anchor" data-glass-id="composer-inner" data-glass-preset="composer-inner"></div>
    <div id="right-tall-card" class="gl-anchor" data-glass-id="right-tall-card" data-glass-preset="right-tall-card"></div>
    <div id="right-tall-inner" class="gl-anchor" data-glass-id="right-tall-inner" data-glass-preset="right-tall-inner"></div>

    <!-- Left Sidebar -->
    <nav aria-label="Primary navigation">
      <button type="button" class="sidebar-logo-btn" id="brand-home-btn" aria-label="Twitter Home">${ICONS.twitterBird}</button>
      <div id="nav-active-pill" data-glass-id="nav-active-pill" data-glass-preset="nav-active-pill"></div>
      ${navButtonsHtml}
      <button
        type="button"
        id="compose-pill-btn"
        data-glass-id="compose-pill"
        data-glass-preset="compose-pill"
        aria-label="Compose new post"
      >${ICONS.quill}</button>
    </nav>

    <!-- Bottom-Left Profile Card -->
    <section id="profile-card" data-glass-id="profile-card" data-glass-preset="profile-card" aria-label="Account profile">
      <button
        type="button"
        id="profile-avatar-btn"
        data-glass-id="profile-avatar"
        data-glass-preset="profile-avatar-ring"
        aria-label="Profile avatar"
      ></button>
      <button
        type="button"
        id="profile-more-btn"
        aria-label="Account options"
        aria-expanded="false"
        aria-haspopup="menu"
      >${ICONS.dots}</button>
    </section>

    <!-- Top Search & Settings Bar -->
    <div id="search-pill" data-glass-id="search-pill" data-glass-preset="search-pill" role="search">
      <span class="search-icon-wrap">${ICONS.searchSmall}</span>
      <input
        id="search-input"
        type="search"
        autocomplete="off"
        spellcheck="false"
        aria-label="Search posts and topics"
      />
    </div>
    <button
      type="button"
      id="gear-btn"
      data-glass-id="gear-btn"
      data-glass-preset="gear-btn"
      aria-label="Background and appearance settings"
      aria-expanded="false"
      aria-haspopup="menu"
    >${ICONS.gear}</button>

    <!-- Inline Composer -->
    <section aria-label="Post composer">
      <textarea
        id="composer-textarea"
        aria-label="Compose a post"
      ></textarea>
      <div id="composer-attachments" class="composer-attachments"></div>
      ${composerToolsHtml}
      <button
        type="button"
        id="audience-pill-btn"
        data-glass-id="audience-pill"
        data-glass-preset="audience-pill"
        aria-label="Who can reply: Everyone"
        aria-expanded="false"
        aria-haspopup="menu"
      >
        <span>${ICONS.globe}</span>
        <span>${ICONS.chevronDown}</span>
      </button>
      <button
        type="button"
        id="post-submit-btn"
        data-glass-id="post-pill"
        data-glass-preset="post-pill"
        aria-label="Publish post"
      ></button>
    </section>

    <!-- Feed Container -->
    <main id="feed-card" data-glass-id="feed-card" data-glass-preset="feed-card" aria-label="Timeline feed">
      <div id="feed-scroll" class="feed-scroll"></div>
    </main>

    <!-- Right Rail -->
    <aside aria-label="Highlights and trends">
      <button
        type="button"
        id="right-inset-card"
        data-glass-id="right-inset-card"
        data-glass-preset="right-inset-card"
        aria-label="Featured highlight card"
        aria-expanded="false"
      ></button>
      <div id="right-inset-thumb" class="gl-anchor" data-glass-id="right-inset-thumb" data-glass-preset="right-inset-thumb"></div>
      <div class="right-divider" style="top:422px"></div>
      <div class="right-divider" style="top:530px"></div>
      <div class="right-divider" style="top:635px"></div>
      ${rightMoreHtml}
      <div id="right-extra-items" class="right-extra-items is-hidden"></div>
      <button
        type="button"
        id="down-arrow-btn"
        data-glass-id="down-arrow-btn"
        data-glass-preset="down-arrow-btn"
        aria-label="Show more highlights"
        aria-expanded="false"
      >${ICONS.chevronDown}</button>
      <div
        id="right-bottom-card"
        data-glass-id="right-bottom-card"
        data-glass-preset="right-bottom-card"
        tabindex="0"
        role="region"
        aria-label="Secondary showcase card"
      ></div>
    </aside>
  `;
}
