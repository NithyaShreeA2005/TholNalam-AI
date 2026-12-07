/* ============================================================
   TholNalam – theme.js
   Light / Dark mode toggle with persistence

   Logo file semantics (actual pixel content):
     logo-dark.png  = dark navy wordmark  → visible on WHITE/light navbar
     logo-light.png = white wordmark      → visible on DARK navbar

   So in LIGHT mode  → show logo-dark,  hide logo-light
      in DARK  mode  → show logo-light, hide logo-dark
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

    // logo-dark.png  has dark navy text  → show on light backgrounds
    // logo-light.png has white text      → show on dark backgrounds
    document.querySelectorAll('.logo-dark').forEach(el => {
      el.style.display  = (theme === 'dark') ? 'none'  : 'block';
      el.style.opacity  = '1';
    });
    document.querySelectorAll('.logo-light').forEach(el => {
      el.style.display  = (theme === 'dark') ? 'block' : 'none';
      el.style.opacity  = '1';
    });
    // Footer always uses white logo (logo-light)
    document.querySelectorAll('.logo-light-footer').forEach(el => {
      el.style.display = 'block';
      el.style.opacity = '1';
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
