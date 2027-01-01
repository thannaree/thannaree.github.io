'use strict';
// Run before the stylesheet is rendered to prevent a flash of the wrong theme.
(() => {
  const key = 'thannaree-portfolio-theme';
  const root = document.documentElement;
  const preference = window.matchMedia('(prefers-color-scheme: dark)');
  const isTheme = value => value === 'light' || value === 'dark';
  let manual = null;
  try {
    const saved = localStorage.getItem(key);
    if (isTheme(saved)) manual = saved;
  } catch (_) { /* Storage may be unavailable; the toggle still works. */ }

  let button;
  const apply = theme => {
    root.dataset.theme = theme;
    if (button) {
      const dark = theme === 'dark';
      button.setAttribute('aria-pressed', String(dark));
      button.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
      button.querySelector('[data-theme-icon]').textContent = dark ? '☀︎' : '☾';
    }
  };
  const systemTheme = () => preference.matches ? 'dark' : 'light';
  const followPreference = () => apply(manual || systemTheme());

  followPreference();
  const onSystemChange = () => { if (!manual) followPreference(); };
  if (typeof preference.addEventListener === 'function') {
    preference.addEventListener('change', onSystemChange);
  } else if (typeof preference.addListener === 'function') {
    preference.addListener(onSystemChange);
  }

  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) {
      manual = isTheme(event.newValue) ? event.newValue : null;
      followPreference();
    }
  });

  document.addEventListener('DOMContentLoaded', () => {
    button = document.querySelector('.theme-toggle');
    if (!button) return;
    followPreference();
    button.hidden = false;
    button.addEventListener('click', () => {
      manual = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, manual); } catch (_) {}
      apply(manual);
    });
  });
})();
