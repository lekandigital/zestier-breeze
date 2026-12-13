// Keyboard search and the two popovers (search results, settings). Both popovers are
// CSS glass in every mode: anything drawn on the shared canvas would sit under all HTML.
export function initUI() {
  const form = document.querySelector('[data-bench="search-pill"]');
  const input = form && form.querySelector('input');
  const results = document.getElementById('search-results');
  const gear = document.querySelector('.gear');
  const settings = document.getElementById('settings');

  const closeResults = () => { if (results) results.hidden = true; };
  const closeSettings = () => {
    if (settings && !settings.hidden) { settings.hidden = true; gear && gear.setAttribute('aria-expanded', 'false'); }
  };

  if (form && input) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const q = input.value.trim();
      if (!results) return;
      const label = results.querySelector('[data-query]');
      if (label) label.textContent = q ? `“${q}”` : 'everything';
      results.hidden = false;
      input.setAttribute('aria-expanded', 'true');
    });
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (results && !results.hidden) { closeResults(); input.setAttribute('aria-expanded', 'false'); }
        else input.value = '';
      }
    });
    input.addEventListener('input', () => { if (!input.value) closeResults(); });
  }

  // "/" focuses the search field (ignored while typing in a field).
  document.addEventListener('keydown', (e) => {
    const t = e.target;
    const typing = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable);
    if (typing) return;
    if (e.key === '/' && input) { e.preventDefault(); input.focus(); }
    if (e.key === 'Escape') {
      const wasOpen = settings && !settings.hidden;
      closeSettings(); closeResults();
      if (wasOpen && gear) gear.focus();   // focus returns to the control that opened it
    }
  });

  if (gear && settings) {
    gear.addEventListener('click', () => {
      const open = settings.hidden;
      settings.hidden = !open;
      gear.setAttribute('aria-expanded', String(open));
      if (open) { const first = settings.querySelector('a, button'); first && first.focus(); }
    });
    // Mark the current choice in each settings group and keep links relative to this page.
    const q = new URLSearchParams(location.search);
    settings.querySelectorAll('a[data-set]').forEach((a) => {
      const [key, val] = a.dataset.set.split('=');
      const next = new URLSearchParams(location.search);
      if (val) next.set(key, val); else next.delete(key);
      const s = next.toString();
      a.href = location.pathname + (s ? `?${s}` : '');
      const cur = q.get(key) || '';
      if (cur === (val || '')) a.setAttribute('aria-current', 'true');
    });
  }

  document.addEventListener('pointerdown', (e) => {
    if (settings && !settings.hidden && !settings.contains(e.target) && !(gear && gear.contains(e.target))) closeSettings();
    if (results && !results.hidden && !results.contains(e.target) && !(form && form.contains(e.target))) closeResults();
  });
}
