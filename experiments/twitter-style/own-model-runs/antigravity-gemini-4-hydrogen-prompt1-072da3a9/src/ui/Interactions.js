import { ICONS } from "./icons.js";
import { NAV_ITEMS } from "./StageLayout.js";

const EMOJIS = ["✨", "🫧", "💧", "🌊", "🌿", "☁️", "🦋", "💎", "🌈", "🔥", "💙", "🫶", "🚀", "🎧", "📸", "🌸", "⚡", "🪩"];
const AUDIENCES = ["Everyone", "Accounts you follow", "Only accounts you mention"];
const GIF_TAGS = ["Frutiger Aero", "Water Ripple", "Sky Clouds", "Crystal Prism"];
const LOCATIONS = ["San Francisco, CA", "Aero Meadow", "Tokyo, JP", "London, UK"];

function makeInitialPosts() {
  return [
    {
      id: "slot-0",
      isInitialSlot: true,
      slotClass: "feed-post-slot-0",
      text: "",
      searchable: "aero glass meadow sky clarity",
      liked: false,
      reposted: false,
      likes: 0,
      reposts: 0,
      views: 142,
      replies: [],
      replyOpen: false,
      pinned: false
    },
    {
      id: "slot-1",
      isInitialSlot: true,
      slotClass: "feed-post-slot-1",
      text: "",
      searchable: "water droplets refraction light optics",
      liked: false,
      reposted: false,
      likes: 0,
      reposts: 0,
      views: 289,
      replies: [],
      replyOpen: false,
      pinned: false
    },
    {
      id: "slot-2",
      isInitialSlot: true,
      slotClass: "feed-post-slot-2",
      text: "",
      searchable: "translucent crystal design desktop interface",
      liked: false,
      reposted: false,
      likes: 0,
      reposts: 0,
      views: 514,
      replies: [],
      replyOpen: false,
      pinned: false
    },
    {
      id: "slot-3",
      isInitialSlot: true,
      isPartialSlot: true,
      slotClass: "feed-post-slot-3",
      text: "",
      searchable: "meadow horizon breeze",
      liked: false,
      reposted: false,
      likes: 0,
      reposts: 0,
      views: 96,
      replies: [],
      replyOpen: false,
      pinned: false
    }
  ];
}

export class AeroInteractions {
  constructor(stageEl, engine, bgManager) {
    this.stageEl = stageEl;
    this.engine = engine;
    this.bgManager = bgManager;

    this.posts = makeInitialPosts();
    this.activeNavId = "home";
    this.audience = "Everyone";
    this.searchQuery = "";
    this.searchSubmitted = false;
    this.rightExpanded = false;
    this.spotlightOpen = false;
    this.draftExtras = {
      mediaUrl: null,
      mediaName: null,
      gif: null,
      poll: null,
      schedule: null,
      location: null
    };
    this.openPopover = null; // { kind, anchorEl, ... }
    this.composeModalOpen = false;

    this.popoverLayer = document.createElement("div");
    this.popoverLayer.id = "popover-layer";
    document.body.appendChild(this.popoverLayer);

    this.fileInput = document.getElementById("bg-file-input");
    this.mediaInput = document.createElement("input");
    this.mediaInput.type = "file";
    this.mediaInput.accept = "image/*";
    this.mediaInput.hidden = true;
    document.body.appendChild(this.mediaInput);

    this.bindStageEvents();
    this.renderFeed();
    this.renderAttachments();
    this.syncAdaptiveContrast();
  }

  syncAdaptiveContrast() {
    // Keep white search text on dark/blue backgrounds, switch to dark ink on very bright backgrounds
    const brightTop = this.bgManager.topRightLuma > 0.68;
    const brightAll = this.bgManager.meanLuma > 0.78;
    document.documentElement.style.setProperty("--search-ink", brightTop ? "#0f2947" : "#ffffff");
    document.documentElement.style.setProperty(
      "--search-shadow",
      brightTop ? "0 1px 1px rgba(255,255,255,0.4)" : "0 1px 2px rgba(6,22,46,0.45)"
    );
    document.documentElement.style.setProperty("--nav-ink", brightAll ? "#1f4f88" : "#ffffff");
    document.documentElement.style.setProperty(
      "--nav-shadow",
      brightAll ? "drop-shadow(0 1px 1px rgba(255,255,255,0.65))" : "drop-shadow(0 1px 3px rgba(4,28,70,0.35))"
    );
  }

  bindStageEvents() {
    // Glass hover / press / focus micro-motion on [data-glass-id] interactive controls
    this.stageEl.addEventListener("pointerover", (e) => {
      const target = e.target.closest("[data-glass-id]");
      if (target) this.engine.setInteractionState(target.getAttribute("data-glass-id"), { hover: true });
    });
    this.stageEl.addEventListener("pointerout", (e) => {
      const target = e.target.closest("[data-glass-id]");
      if (target) this.engine.setInteractionState(target.getAttribute("data-glass-id"), { hover: false, press: false });
    });
    this.stageEl.addEventListener("pointerdown", (e) => {
      const target = e.target.closest("[data-glass-id]");
      if (target) this.engine.setInteractionState(target.getAttribute("data-glass-id"), { press: true });
    });
    window.addEventListener("pointerup", () => {
      for (const id of this.engine.panels.keys()) this.engine.setInteractionState(id, { press: false });
      for (const id of this.engine.pills.keys()) this.engine.setInteractionState(id, { press: false });
    });

    // Search input
    const searchInput = document.getElementById("search-input");
    searchInput.addEventListener("focus", () => this.engine.setInteractionState("search-pill", { focus: true }));
    searchInput.addEventListener("blur", () => this.engine.setInteractionState("search-pill", { focus: false }));
    searchInput.addEventListener("input", () => {
      this.searchQuery = searchInput.value;
      if (!this.searchQuery.trim()) {
        this.searchSubmitted = false;
        this.renderFeed();
      }
    });
    searchInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        this.searchQuery = searchInput.value.trim();
        this.searchSubmitted = true;
        this.renderFeed();
        this.togglePopover("search-results", document.getElementById("search-pill"), { forceOpen: true });
      } else if (e.key === "Escape") {
        e.preventDefault();
        searchInput.value = "";
        this.searchQuery = "";
        this.searchSubmitted = false;
        this.closePopover();
        this.renderFeed();
        searchInput.blur();
      }
    });

    // Sidebar navigation + bird home + compose pill + bottom-left more
    document.getElementById("brand-home-btn").addEventListener("click", () => this.selectNav("home"));
    this.stageEl.querySelectorAll(".sidebar-nav-btn").forEach((btn) => {
      btn.addEventListener("click", () => this.selectNav(btn.getAttribute("data-nav-id")));
    });
    document.getElementById("compose-pill-btn").addEventListener("click", () => this.openComposeModal());
    document.getElementById("profile-more-btn").addEventListener("click", (e) => {
      this.togglePopover("profile-menu", e.currentTarget);
    });
    document.getElementById("profile-avatar-btn").addEventListener("click", () => {
      this.selectNav("profile");
    });

    // Inline composer
    const composerTA = document.getElementById("composer-textarea");
    composerTA.addEventListener("focus", () => this.engine.setInteractionState("composer-inner", { focus: true }));
    composerTA.addEventListener("blur", () => this.engine.setInteractionState("composer-inner", { focus: false }));

    this.stageEl.querySelectorAll(".composer-tool-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tool = btn.getAttribute("data-tool");
        if (tool === "media") {
          this.togglePopover("tool-media", btn);
        } else if (tool === "gif") {
          this.togglePopover("tool-gif", btn);
        } else if (tool === "poll") {
          this.togglePopover("tool-poll", btn);
        } else if (tool === "emoji") {
          this.togglePopover("tool-emoji", btn);
        } else if (tool === "schedule") {
          this.togglePopover("tool-schedule", btn);
        } else if (tool === "location") {
          this.togglePopover("tool-location", btn);
        }
      });
    });

    document.getElementById("audience-pill-btn").addEventListener("click", (e) => {
      this.togglePopover("audience", e.currentTarget);
    });

    document.getElementById("post-submit-btn").addEventListener("click", () => {
      this.submitComposerPost(composerTA);
    });

    this.mediaInput.addEventListener("change", () => {
      const f = this.mediaInput.files && this.mediaInput.files[0];
      if (!f) return;
      const url = URL.createObjectURL(f);
      this.draftExtras.mediaUrl = url;
      this.draftExtras.mediaName = f.name;
      this.renderAttachments();
      this.closePopover();
    });

    // Gear settings & background input
    document.getElementById("gear-btn").addEventListener("click", (e) => {
      this.togglePopover("gear", e.currentTarget);
    });
    this.fileInput.addEventListener("change", async () => {
      const f = this.fileInput.files && this.fileInput.files[0];
      if (f) {
        await window.setAeroBackground(f);
        this.closePopover();
      }
      this.fileInput.value = "";
    });

    // Right rail controls
    this.stageEl.querySelectorAll(".right-more-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-right-more"));
        this.togglePopover("right-more", btn, { index: idx });
      });
    });
    document.getElementById("right-inset-card").addEventListener("click", (e) => {
      this.spotlightOpen = !this.spotlightOpen;
      e.currentTarget.setAttribute("aria-expanded", String(this.spotlightOpen));
      if (this.spotlightOpen) {
        this.togglePopover("spotlight", e.currentTarget, { forceOpen: true });
      } else {
        this.closePopover();
      }
    });
    document.getElementById("down-arrow-btn").addEventListener("click", (e) => {
      this.rightExpanded = !this.rightExpanded;
      e.currentTarget.classList.toggle("is-expanded", this.rightExpanded);
      e.currentTarget.setAttribute("aria-expanded", String(this.rightExpanded));
      const extraEl = document.getElementById("right-extra-items");
      extraEl.classList.toggle("is-hidden", !this.rightExpanded);
      if (this.rightExpanded) {
        extraEl.innerHTML = `
          <button type="button" class="right-extra-chip" data-extra-topic="Optics">Live WebGL2 Refraction</button>
          <button type="button" class="right-extra-chip" data-extra-topic="Aero">Frutiger Glass Showcase</button>
        `;
        extraEl.querySelectorAll("[data-extra-topic]").forEach((chip) => {
          chip.addEventListener("click", () => {
            const searchInputEl = document.getElementById("search-input");
            searchInputEl.value = chip.getAttribute("data-extra-topic");
            this.searchQuery = searchInputEl.value;
            this.searchSubmitted = true;
            this.renderFeed();
          });
        });
      } else {
        extraEl.innerHTML = "";
      }
    });

    // Global drag & drop background
    window.addEventListener("dragover", (e) => {
      e.preventDefault();
    });
    window.addEventListener("drop", async (e) => {
      e.preventDefault();
      const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (file && (file.type.startsWith("image/") || file.type.startsWith("video/"))) {
        await window.setAeroBackground(file);
      }
    });

    // Global outside click & Escape dismissal
    document.addEventListener("pointerdown", (e) => {
      if (this.openPopover && !e.target.closest(".aero-popover") && !e.target.closest("[aria-expanded='true']")) {
        this.closePopover();
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (this.composeModalOpen) {
          this.closeComposeModal();
        } else if (this.openPopover) {
          this.closePopover();
        }
      }
    });
  }

  selectNav(navId) {
    const item = NAV_ITEMS.find((n) => n.id === navId);
    if (!item) return;
    this.activeNavId = navId;
    const pillEl = document.getElementById("nav-active-pill");
    pillEl.style.top = `${item.y}px`;
    this.stageEl.querySelectorAll(".sidebar-nav-btn").forEach((btn) => {
      const match = btn.getAttribute("data-nav-id") === navId;
      btn.classList.toggle("is-active", match);
      if (match) {
        btn.setAttribute("aria-current", "page");
      } else {
        btn.removeAttribute("aria-current");
      }
    });
    this.engine.syncFromDOM(false);
  }

  submitComposerPost(textareaEl) {
    const text = textareaEl.value.trim();
    const hasExtras = Boolean(
      this.draftExtras.mediaUrl ||
      this.draftExtras.gif ||
      this.draftExtras.poll ||
      this.draftExtras.schedule ||
      this.draftExtras.location
    );
    if (!text && !hasExtras) {
      const btn = document.getElementById("post-submit-btn");
      btn.classList.remove("pulse");
      void btn.offsetWidth;
      btn.classList.add("pulse");
      textareaEl.focus();
      return false;
    }

    const newPost = {
      id: `post-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      isInitialSlot: false,
      text,
      searchable: `${text} ${this.draftExtras.gif || ""} ${this.draftExtras.location || ""}`.toLowerCase(),
      audience: this.audience,
      mediaUrl: this.draftExtras.mediaUrl,
      gif: this.draftExtras.gif,
      poll: this.draftExtras.poll ? { ...this.draftExtras.poll, voted: null } : null,
      schedule: this.draftExtras.schedule,
      location: this.draftExtras.location,
      liked: false,
      reposted: false,
      likes: 0,
      reposts: 0,
      views: 1,
      replies: [],
      replyOpen: false,
      pinned: false
    };
    this.posts.unshift(newPost);
    textareaEl.value = "";
    this.draftExtras = { mediaUrl: null, mediaName: null, gif: null, poll: null, schedule: null, location: null };
    this.renderAttachments();
    this.closePopover();
    this.renderFeed();
    return true;
  }

  renderAttachments() {
    const box = document.getElementById("composer-attachments");
    const chips = [];
    if (this.draftExtras.mediaName) chips.push(["media", `📷 ${this.draftExtras.mediaName}`]);
    if (this.draftExtras.gif) chips.push(["gif", `GIF: ${this.draftExtras.gif}`]);
    if (this.draftExtras.poll) chips.push(["poll", `📊 Poll (${this.draftExtras.poll.options.length})`]);
    if (this.draftExtras.schedule) chips.push(["schedule", `🕒 ${this.draftExtras.schedule}`]);
    if (this.draftExtras.location) chips.push(["location", `📍 ${this.draftExtras.location}`]);

    box.innerHTML = chips.map(([key, txt]) => `
      <span class="attach-chip">
        <span>${this.escapeHtml(txt)}</span>
        <button type="button" data-clear-attach="${key}" aria-label="Remove ${key}">×</button>
      </span>
    `).join("");

    box.querySelectorAll("[data-clear-attach]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const k = btn.getAttribute("data-clear-attach");
        if (k === "media") {
          this.draftExtras.mediaUrl = null;
          this.draftExtras.mediaName = null;
        } else {
          this.draftExtras[k] = null;
        }
        this.renderAttachments();
      });
    });
  }

  renderFeed() {
    const scrollEl = document.getElementById("feed-scroll");
    const q = this.searchSubmitted && this.searchQuery ? this.searchQuery.toLowerCase() : "";

    scrollEl.innerHTML = this.posts.map((p, index) => {
      const matchClass = q
        ? (p.searchable.includes(q) || p.text.toLowerCase().includes(q) ? " is-search-match" : " is-search-dim")
        : "";

      if (p.isPartialSlot) {
        return `
          <article class="feed-post ${p.slotClass}${matchClass}" data-post-id="${p.id}">
            <button type="button" class="post-more-btn" data-post-action="more" aria-label="Post options" aria-expanded="false" aria-haspopup="menu">${ICONS.dots}</button>
          </article>
        `;
      }

      const cls = p.isInitialSlot ? p.slotClass : "feed-post-dynamic";
      const avatarAttr = `data-glass-id="avatar-${p.id}" data-glass-preset="avatar-ring"`;

      const dynamicContent = p.isInitialSlot ? "" : `
        ${p.text ? `<div class="post-body-text">${this.escapeHtml(p.text)}</div>` : ""}
        ${p.mediaUrl ? `<img class="post-media-preview" src="${p.mediaUrl}" alt="Attached post media" />` : ""}
        ${p.poll ? `
          <div class="post-poll-box">
            ${p.poll.options.map((opt, oi) => `
              <button type="button" class="post-poll-opt${p.poll.voted === oi ? " is-voted" : ""}" data-poll-vote="${oi}">
                ${this.escapeHtml(opt)}${p.poll.voted === oi ? " ✓" : ""}
              </button>
            `).join("")}
          </div>
        ` : ""}
        <div class="post-dynamic-meta">
          ${p.gif ? `<span class="attach-chip">GIF: ${this.escapeHtml(p.gif)}</span>` : ""}
          ${p.schedule ? `<span class="attach-chip">🕒 ${this.escapeHtml(p.schedule)}</span>` : ""}
          ${p.location ? `<span class="attach-chip">📍 ${this.escapeHtml(p.location)}</span>` : ""}
          ${p.audience && p.audience !== "Everyone" ? `<span class="attach-chip">🌐 ${this.escapeHtml(p.audience)}</span>` : ""}
          ${p.pinned ? `<span class="attach-chip">📌 Pinned</span>` : ""}
        </div>
      `;

      const replyDrawer = p.replyOpen ? `
        <div class="post-reply-drawer">
          ${p.replies.length ? `
            <div class="reply-list">
              ${p.replies.map((r) => `<div class="reply-item">${this.escapeHtml(r)}</div>`).join("")}
            </div>
          ` : ""}
          <form class="reply-form" data-reply-form="${p.id}">
            <input type="text" class="reply-input" placeholder="Write a reply..." aria-label="Reply text" />
            <button type="submit" class="reply-submit">Reply</button>
          </form>
        </div>
      ` : "";

      const countOrEmpty = (n) => (n > 0 ? `<span class="action-count">${n}</span>` : "");

      return `
        <article class="feed-post ${cls}${matchClass}" data-post-id="${p.id}">
          <div class="post-avatar" ${avatarAttr}></div>
          <button type="button" class="post-more-btn" data-post-action="more" aria-label="Post options" aria-expanded="false" aria-haspopup="menu">${ICONS.dots}</button>
          ${dynamicContent}
          ${replyDrawer}
          <div class="post-actions-row">
            <button type="button" class="post-action-btn act-reply" data-post-action="reply" aria-label="Reply to post" aria-expanded="${p.replyOpen}">${ICONS.reply}${countOrEmpty(p.replies.length)}</button>
            <button type="button" class="post-action-btn act-repost${p.reposted ? " is-reposted" : ""}" data-post-action="repost" aria-label="Repost" aria-pressed="${p.reposted}">${ICONS.repost}${countOrEmpty(p.reposts)}</button>
            <button type="button" class="post-action-btn act-like${p.liked ? " is-liked" : ""}" data-post-action="like" aria-label="Like post" aria-pressed="${p.liked}">${ICONS.like}${countOrEmpty(p.likes)}</button>
            <button type="button" class="post-action-btn act-views" data-post-action="views" aria-label="View post analytics" aria-expanded="false">${ICONS.analytics}</button>
            <button type="button" class="post-action-btn act-share" data-post-action="share" aria-label="Share post" aria-expanded="false">${ICONS.share}</button>
          </div>
        </article>
      `;
    }).join("");

    scrollEl.querySelectorAll("[data-post-action]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const postEl = btn.closest(".feed-post");
        const postId = postEl.getAttribute("data-post-id");
        const action = btn.getAttribute("data-post-action");
        this.handlePostAction(postId, action, btn);
      });
    });

    scrollEl.querySelectorAll("[data-poll-vote]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const postEl = btn.closest(".feed-post");
        const post = this.posts.find((x) => x.id === postEl.getAttribute("data-post-id"));
        if (post && post.poll) {
          post.poll.voted = Number(btn.getAttribute("data-poll-vote"));
          this.renderFeed();
        }
      });
    });

    scrollEl.querySelectorAll("[data-reply-form]").forEach((form) => {
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const postId = form.getAttribute("data-reply-form");
        const input = form.querySelector(".reply-input");
        const val = input.value.trim();
        if (!val) return;
        const post = this.posts.find((x) => x.id === postId);
        if (post) {
          post.replies.push(val);
          this.renderFeed();
        }
      });
    });

    this.engine.syncFromDOM(false);
  }

  handlePostAction(postId, action, btnEl) {
    const post = this.posts.find((p) => p.id === postId);
    if (!post) return;

    if (action === "like") {
      post.liked = !post.liked;
      post.likes += post.liked ? 1 : -1;
      this.renderFeed();
      return;
    }
    if (action === "repost") {
      post.reposted = !post.reposted;
      post.reposts += post.reposted ? 1 : -1;
      this.renderFeed();
      return;
    }
    if (action === "reply") {
      post.replyOpen = !post.replyOpen;
      this.renderFeed();
      const input = this.stageEl.querySelector(`[data-reply-form="${postId}"] .reply-input`);
      if (input) input.focus();
      return;
    }
    if (action === "views") {
      this.togglePopover("post-views", btnEl, { post });
      return;
    }
    if (action === "share") {
      this.togglePopover("post-share", btnEl, { post });
      return;
    }
    if (action === "more") {
      this.togglePopover("post-more", btnEl, { post });
    }
  }

  togglePopover(kind, anchorEl, payload = {}) {
    if (this.openPopover && this.openPopover.kind === kind && this.openPopover.anchorEl === anchorEl && !payload.forceOpen) {
      this.closePopover();
      return;
    }
    this.closePopover();

    anchorEl.setAttribute("aria-expanded", "true");
    const pop = document.createElement("div");
    pop.className = "aero-popover";
    pop.setAttribute("data-glass-id", "active-popover");
    pop.setAttribute("data-glass-preset", "popover-glass");
    pop.setAttribute("role", "dialog");

    this.fillPopoverContent(pop, kind, payload);
    this.popoverLayer.appendChild(pop);

    // Position smartly inside viewport near anchor
    const ar = anchorEl.getBoundingClientRect();
    const pr = pop.getBoundingClientRect();
    let left = Math.min(window.innerWidth - pr.width - 12, Math.max(12, ar.left));
    let top = ar.bottom + 8;
    if (top + pr.height > window.innerHeight - 12) {
      top = Math.max(12, ar.top - pr.height - 8);
    }
    pop.style.left = `${Math.round(left)}px`;
    pop.style.top = `${Math.round(top)}px`;

    this.openPopover = { kind, anchorEl, pop };
    this.engine.syncFromDOM(false);
  }

  closePopover() {
    if (!this.openPopover) return;
    if (this.openPopover.anchorEl) {
      this.openPopover.anchorEl.setAttribute("aria-expanded", "false");
    }
    this.openPopover.pop.remove();
    this.openPopover = null;
    this.engine.syncFromDOM(false);
  }

  fillPopoverContent(pop, kind, payload) {
    if (kind === "gear") {
      const presets = [
        ["meadow", "Aero Meadow (Default)"],
        ["white", "Pure White"],
        ["black", "Pure Black"],
        ["colorful", "Colorful Spectrum"],
        ["video", "Live Video"]
      ];
      pop.innerHTML = `
        <div class="aero-popover-title">Aero Background</div>
        <div class="aero-menu-list">
          ${presets.map(([k, label]) => `
            <button type="button" class="aero-menu-item${this.bgManager.presetMode === k ? " is-selected" : ""}" data-bg-preset="${k}">
              <span>${label}</span>
              ${this.bgManager.presetMode === k ? "<span>●</span>" : ""}
            </button>
          `).join("")}
          <button type="button" class="aero-menu-item" data-bg-upload="1">Upload Image / Video...</button>
        </div>
      `;
      pop.querySelectorAll("[data-bg-preset]").forEach((b) => {
        b.addEventListener("click", async () => {
          await this.bgManager.setPreset(b.getAttribute("data-bg-preset"));
          this.syncAdaptiveContrast();
          this.closePopover();
        });
      });
      pop.querySelector("[data-bg-upload]").addEventListener("click", () => {
        this.fileInput.click();
      });
      return;
    }

    if (kind === "audience") {
      pop.innerHTML = `
        <div class="aero-popover-title">Who can reply</div>
        <div class="aero-menu-list">
          ${AUDIENCES.map((a) => `
            <button type="button" class="aero-menu-item${this.audience === a ? " is-selected" : ""}" data-audience="${a}">
              <span>${a}</span>
              ${this.audience === a ? "<span>✓</span>" : ""}
            </button>
          `).join("")}
        </div>
      `;
      pop.querySelectorAll("[data-audience]").forEach((b) => {
        b.addEventListener("click", () => {
          this.audience = b.getAttribute("data-audience");
          document.getElementById("audience-pill-btn").setAttribute("aria-label", `Who can reply: ${this.audience}`);
          this.closePopover();
        });
      });
      return;
    }

    if (kind === "tool-emoji") {
      pop.innerHTML = `
        <div class="aero-popover-title">Insert Emoji</div>
        <div class="emoji-grid">
          ${EMOJIS.map((em) => `<button type="button" class="emoji-btn" data-emoji="${em}">${em}</button>`).join("")}
        </div>
      `;
      pop.querySelectorAll("[data-emoji]").forEach((b) => {
        b.addEventListener("click", () => {
          const ta = document.getElementById("composer-textarea");
          ta.value += b.getAttribute("data-emoji");
          ta.focus();
          this.closePopover();
        });
      });
      return;
    }

    if (kind === "tool-media") {
      pop.innerHTML = `
        <div class="aero-popover-title">Attach Media</div>
        <div class="aero-menu-list">
          <button type="button" class="aero-menu-item" data-pick-media="file">Choose Local Image...</button>
          <button type="button" class="aero-menu-item" data-pick-media="sample">Attach Sample Glass Orb</button>
        </div>
      `;
      pop.querySelector('[data-pick-media="file"]').addEventListener("click", () => this.mediaInput.click());
      pop.querySelector('[data-pick-media="sample"]').addEventListener("click", () => {
        const c = document.createElement("canvas");
        c.width = 320;
        c.height = 180;
        const ctx = c.getContext("2d");
        const g = ctx.createLinearGradient(0, 0, 320, 180);
        g.addColorStop(0, "#1da1f2");
        g.addColorStop(1, "#43e97b");
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 320, 180);
        this.draftExtras.mediaUrl = c.toDataURL("image/png");
        this.draftExtras.mediaName = "aero-prism.png";
        this.renderAttachments();
        this.closePopover();
      });
      return;
    }

    if (kind === "tool-gif") {
      pop.innerHTML = `
        <div class="aero-popover-title">Select GIF</div>
        <div class="aero-menu-list">
          ${GIF_TAGS.map((g) => `<button type="button" class="aero-menu-item" data-gif="${g}">${g}</button>`).join("")}
        </div>
      `;
      pop.querySelectorAll("[data-gif]").forEach((b) => {
        b.addEventListener("click", () => {
          this.draftExtras.gif = b.getAttribute("data-gif");
          this.renderAttachments();
          this.closePopover();
        });
      });
      return;
    }

    if (kind === "tool-poll") {
      pop.innerHTML = `
        <div class="aero-popover-title">Create Poll</div>
        <div class="poll-builder">
          <input type="text" class="aero-field" id="poll-opt-1" placeholder="Choice 1" value="Real-time WebGL" />
          <input type="text" class="aero-field" id="poll-opt-2" placeholder="Choice 2" value="Cycles Optics" />
          <button type="button" class="aero-primary-btn" id="poll-apply-btn">Attach Poll</button>
        </div>
      `;
      pop.querySelector("#poll-apply-btn").addEventListener("click", () => {
        const o1 = pop.querySelector("#poll-opt-1").value.trim() || "Choice 1";
        const o2 = pop.querySelector("#poll-opt-2").value.trim() || "Choice 2";
        this.draftExtras.poll = { options: [o1, o2] };
        this.renderAttachments();
        this.closePopover();
      });
      return;
    }

    if (kind === "tool-schedule") {
      pop.innerHTML = `
        <div class="aero-popover-title">Schedule Post</div>
        <div class="schedule-box">
          <input type="datetime-local" class="aero-field" id="schedule-dt" value="2026-12-20T10:00" />
          <button type="button" class="aero-primary-btn" id="schedule-apply-btn">Confirm Time</button>
        </div>
      `;
      pop.querySelector("#schedule-apply-btn").addEventListener("click", () => {
        const dt = pop.querySelector("#schedule-dt").value || "2026-12-20 10:00";
        this.draftExtras.schedule = dt.replace("T", " ");
        this.renderAttachments();
        this.closePopover();
      });
      return;
    }

    if (kind === "tool-location") {
      pop.innerHTML = `
        <div class="aero-popover-title">Location</div>
        <div class="aero-menu-list">
          ${LOCATIONS.map((loc) => `<button type="button" class="aero-menu-item" data-loc="${loc}">${loc}</button>`).join("")}
        </div>
      `;
      pop.querySelectorAll("[data-loc]").forEach((b) => {
        b.addEventListener("click", () => {
          this.draftExtras.location = b.getAttribute("data-loc");
          this.renderAttachments();
          this.closePopover();
        });
      });
      return;
    }

    if (kind === "search-results") {
      const q = this.searchQuery.toLowerCase();
      const matches = this.posts.filter((p) => p.text.toLowerCase().includes(q) || p.searchable.includes(q));
      pop.innerHTML = `
        <div class="aero-popover-title">Search: "${this.escapeHtml(this.searchQuery)}"</div>
        <div style="font-size:13px; margin-bottom:8px;">Found ${matches.length} matching item(s) in timeline.</div>
        <button type="button" class="aero-menu-item" id="clear-search-btn">Clear search</button>
      `;
      pop.querySelector("#clear-search-btn").addEventListener("click", () => {
        const si = document.getElementById("search-input");
        si.value = "";
        this.searchQuery = "";
        this.searchSubmitted = false;
        this.renderFeed();
        this.closePopover();
      });
      return;
    }

    if (kind === "profile-menu") {
      pop.innerHTML = `
        <div class="aero-popover-title">Account Options</div>
        <div class="aero-menu-list">
          <button type="button" class="aero-menu-item" data-prof-act="profile">View Profile</button>
          <button type="button" class="aero-menu-item" data-prof-act="bg">Appearance & Backgrounds</button>
          <button type="button" class="aero-menu-item" data-prof-act="close">Close Menu</button>
        </div>
      `;
      pop.querySelector('[data-prof-act="profile"]').addEventListener("click", () => {
        this.selectNav("profile");
        this.closePopover();
      });
      pop.querySelector('[data-prof-act="bg"]').addEventListener("click", () => {
        this.togglePopover("gear", document.getElementById("gear-btn"), { forceOpen: true });
      });
      pop.querySelector('[data-prof-act="close"]').addEventListener("click", () => this.closePopover());
      return;
    }

    if (kind === "post-views") {
      const p = payload.post;
      pop.innerHTML = `
        <div class="aero-popover-title">Post Analytics</div>
        <div style="font-size:13px; line-height:1.5;">
          <div>Impressions: <strong>${p.views}</strong></div>
          <div>Engagements: <strong>${p.likes + p.reposts + p.replies.length}</strong></div>
        </div>
      `;
      return;
    }

    if (kind === "post-share") {
      pop.innerHTML = `
        <div class="aero-popover-title">Share Post</div>
        <div class="aero-menu-list">
          <button type="button" class="aero-menu-item" data-share-act="copy">Copy link</button>
          <button type="button" class="aero-menu-item" data-share-act="bookmark">Bookmark</button>
        </div>
      `;
      pop.querySelectorAll("[data-share-act]").forEach((b) => {
        b.addEventListener("click", () => {
          b.textContent = b.getAttribute("data-share-act") === "copy" ? "Link copied ✓" : "Bookmarked ✓";
          setTimeout(() => this.closePopover(), 220);
        });
      });
      return;
    }

    if (kind === "post-more") {
      const p = payload.post;
      pop.innerHTML = `
        <div class="aero-popover-title">Post Options</div>
        <div class="aero-menu-list">
          <button type="button" class="aero-menu-item" data-pm="pin">${p.pinned ? "Unpin post" : "Pin post"}</button>
          <button type="button" class="aero-menu-item" data-pm="mute">Mute conversation</button>
          <button type="button" class="aero-menu-item" data-pm="hide">Hide post</button>
        </div>
      `;
      pop.querySelector('[data-pm="pin"]').addEventListener("click", () => {
        p.pinned = !p.pinned;
        this.renderFeed();
        this.closePopover();
      });
      pop.querySelector('[data-pm="mute"]').addEventListener("click", () => this.closePopover());
      pop.querySelector('[data-pm="hide"]').addEventListener("click", () => {
        this.posts = this.posts.filter((x) => x.id !== p.id);
        this.renderFeed();
        this.closePopover();
      });
      return;
    }

    if (kind === "right-more") {
      pop.innerHTML = `
        <div class="aero-popover-title">Item ${payload.index + 1} Options</div>
        <div class="aero-menu-list">
          <button type="button" class="aero-menu-item" data-rm="less">Not interested</button>
          <button type="button" class="aero-menu-item" data-rm="show">Show less often</button>
          <button type="button" class="aero-menu-item" data-rm="settings">Content settings</button>
        </div>
      `;
      pop.querySelectorAll("[data-rm]").forEach((b) => {
        b.addEventListener("click", () => this.closePopover());
      });
      return;
    }

    if (kind === "spotlight") {
      pop.innerHTML = `
        <div class="aero-popover-title">Featured Aero Spotlight</div>
        <div class="right-spotlight-card">
          Real-time WebGL2 refractive crystal prism with Blender OPTIX optical normals and 5-level dual-Kawase frost.
        </div>
      `;
    }
  }

  openComposeModal() {
    if (this.composeModalOpen) return;
    this.composeModalOpen = true;
    const backdrop = document.createElement("div");
    backdrop.className = "aero-modal-backdrop";
    backdrop.innerHTML = `
      <div class="aero-modal" data-glass-id="modal-glass" data-glass-preset="popover-glass" role="dialog" aria-modal="true" aria-label="Compose new post">
        <div class="aero-modal-head">
          <span class="aero-popover-title" style="margin:0">New Post</span>
          <button type="button" class="aero-modal-close" aria-label="Close compose dialog">×</button>
        </div>
        <textarea class="aero-modal-textarea" id="modal-composer-textarea" placeholder="What's happening?" aria-label="Modal post text"></textarea>
        <div class="aero-modal-foot">
          <span style="font-size:12px; color:#21456e;">Audience: ${this.escapeHtml(this.audience)}</span>
          <button type="button" class="aero-primary-btn" id="modal-post-btn">Post</button>
        </div>
      </div>
    `;
    this.popoverLayer.appendChild(backdrop);
    this.modalBackdrop = backdrop;

    backdrop.querySelector(".aero-modal-close").addEventListener("click", () => this.closeComposeModal());
    backdrop.addEventListener("pointerdown", (e) => {
      if (e.target === backdrop) this.closeComposeModal();
    });
    const ta = backdrop.querySelector("#modal-composer-textarea");
    backdrop.querySelector("#modal-post-btn").addEventListener("click", () => {
      if (this.submitComposerPost(ta)) {
        this.closeComposeModal();
      }
    });
    this.engine.syncFromDOM(false);
    ta.focus();
  }

  closeComposeModal() {
    if (!this.composeModalOpen) return;
    this.composeModalOpen = false;
    if (this.modalBackdrop) {
      this.modalBackdrop.remove();
      this.modalBackdrop = null;
    }
    this.engine.syncFromDOM(false);
  }

  escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
}
