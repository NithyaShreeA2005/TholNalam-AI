/* ============================================================
   TholNalam – theme.js
   Light / Dark mode toggle with persistence
   ============================================================ */

const ThemeManager = (() => {
  const STORAGE_KEY = 'tholnalam-theme';
  const ATTR = 'data-theme';

  function getStored()   { return localStorage.getItem(STORAGE_KEY); }
  function setStored(t)  { localStorage.setItem(STORAGE_KEY, t); }

  function getPreferred() {
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function apply(theme) {
    document.documentElement.setAttribute(ATTR, theme);
    setStored(theme);
    // Update all logo images
    document.querySelectorAll('.logo-dark').forEach(el => {
      el.style.display = theme === 'dark' ? 'none' : 'block';
    });
    document.querySelectorAll('.logo-light').forEach(el => {
      el.style.display = theme === 'dark' ? 'block' : 'none';
    });
  }

  function toggle() {
    const current = document.documentElement.getAttribute(ATTR) || 'light';
    apply(current === 'dark' ? 'light' : 'dark');
  }

  function init() {
    const theme = getStored() || getPreferred();
    apply(theme);
    document.querySelectorAll('.theme-toggle').forEach(btn => {
      btn.addEventListener('click', toggle);
      btn.setAttribute('aria-label', 'Toggle colour theme');
    });
    // Listen for OS preference changes
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', e => {
      if (!getStored()) apply(e.matches ? 'dark' : 'light');
    });
  }

  return { init, toggle, apply };
})();

window.ThemeManager = ThemeManager;
