import { ICONS } from './icons.js';

export function hydrateIcons() {
  document.querySelectorAll('[data-icon]').forEach((el) => {
    const key = el.dataset.icon;
    if (ICONS[key]) {
      el.innerHTML = ICONS[key];
    }
  });
}

export function initUI({ getState, onSetBackground, onSetRenderer, onLayoutChange }) {
  const searchForm = document.querySelector('form[role="search"]');
  const searchInput = document.getElementById('aero-search-input');
  const searchResults = document.getElementById('aero-search-results');
  const settingsBtn = document.getElementById('aero-settings-btn');
  const settingsMenu = document.getElementById('aero-settings-menu');
  const navButtons = Array.from(document.querySelectorAll('.aero-nav-item[data-nav-label]'));

  function syncMenuChips() {
    const state = getState();
    settingsMenu?.querySelectorAll('[data-set-bg]').forEach((btn) => {
      btn.classList.toggle('is-selected', btn.dataset.setBg === state.background);
    });
    settingsMenu?.querySelectorAll('[data-set-renderer]').forEach((btn) => {
      const selected = btn.dataset.setRenderer === state.renderer;
      btn.classList.toggle('is-selected', selected);
      if (btn.dataset.setRenderer === 'webgl' && !state.webglAvailable) {
        btn.disabled = true;
        btn.title = 'WebGL unavailable in this browser';
      }
    });
  }

  function updateSearchMatches(rawQuery, shouldShowResults) {
    const query = rawQuery.trim().toLowerCase();
    navButtons.forEach((btn) => btn.classList.remove('is-search-match'));

    if (!query) {
      if (searchResults) {
        searchResults.hidden = true;
        searchResults.innerHTML = '';
      }
      return;
    }

    const matches = navButtons.filter((btn) =>
      btn.dataset.navLabel.toLowerCase().includes(query)
    );
    matches.forEach((btn) => btn.classList.add('is-search-match'));

    if (!shouldShowResults || !searchResults) return;

    const summary = document.createElement('div');
    summary.className = 'aero-search-summary';
    summary.textContent = matches.length
      ? `Matches for “${rawQuery.trim()}” (${matches.length})`
      : `No navigation labels matched “${rawQuery.trim()}” (demo glass UI)`;

    searchResults.innerHTML = '';
    searchResults.appendChild(summary);

    if (matches.length) {
      const list = document.createElement('ul');
      list.className = 'aero-search-matches';
      matches.forEach((btn) => {
        const li = document.createElement('li');
        const pill = document.createElement('button');
        pill.type = 'button';
        pill.className = 'aero-search-match-btn';
        pill.textContent = btn.dataset.navLabel;
        pill.addEventListener('click', () => {
          activateNav(btn);
          searchResults.hidden = true;
        });
        li.appendChild(pill);
        list.appendChild(li);
      });
      searchResults.appendChild(list);
    }

    searchResults.hidden = false;
  }

  function activateNav(targetBtn) {
    navButtons.forEach((btn) => {
      const active = btn === targetBtn;
      btn.classList.toggle('is-active', active);
      if (active) {
        btn.dataset.glassPanel = 'nav-active';
        btn.dataset.glassOrder = '10';
        btn.setAttribute('aria-current', 'page');
      } else {
        delete btn.dataset.glassPanel;
        delete btn.dataset.glassOrder;
        btn.removeAttribute('aria-current');
      }
    });
    onLayoutChange?.();
  }

  navButtons.forEach((btn) => {
    btn.addEventListener('click', () => activateNav(btn));
  });

  if (searchForm && searchInput) {
    searchForm.addEventListener('submit', (event) => {
      event.preventDefault();
      const raw = searchInput.value;
      const trimmed = raw.trim();
      const url = new URL(window.location.href);
      if (trimmed) {
        url.searchParams.set('q', trimmed);
      } else {
        url.searchParams.delete('q');
      }
      window.history.replaceState(null, '', url.href);
      updateSearchMatches(raw, true);
    });

    searchInput.addEventListener('input', () => {
      if (!searchInput.value.trim()) {
        const url = new URL(window.location.href);
        url.searchParams.delete('q');
        window.history.replaceState(null, '', url.href);
        updateSearchMatches('', false);
      }
    });
  }

  if (settingsBtn && settingsMenu) {
    const toggleMenu = (forceOpen) => {
      const nextOpen = typeof forceOpen === 'boolean' ? forceOpen : settingsMenu.hidden;
      settingsMenu.hidden = !nextOpen;
      settingsBtn.setAttribute('aria-expanded', String(nextOpen));
      if (nextOpen) syncMenuChips();
    };

    settingsBtn.addEventListener('click', (event) => {
      event.stopPropagation();
      toggleMenu();
    });

    settingsMenu.addEventListener('click', (event) => {
      const bgBtn = event.target.closest('[data-set-bg]');
      if (bgBtn) {
        onSetBackground(bgBtn.dataset.setBg);
        syncMenuChips();
        return;
      }
      const rendererBtn = event.target.closest('[data-set-renderer]');
      if (rendererBtn && !rendererBtn.disabled) {
        onSetRenderer(rendererBtn.dataset.setRenderer);
        syncMenuChips();
      }
    });

    document.addEventListener('click', (event) => {
      if (!settingsMenu.hidden && !event.target.closest('.aero-settings-wrap')) {
        toggleMenu(false);
      }
      if (searchResults && !searchResults.hidden && !event.target.closest('.aero-search-wrap')) {
        searchResults.hidden = true;
      }
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        toggleMenu(false);
        if (searchResults) searchResults.hidden = true;
      }
    });
  }

  syncMenuChips();
  return { syncMenuChips };
}
