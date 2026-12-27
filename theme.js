// Light and dark. Pages follow the visitor's device until they press the button, and the choice then carries over to every page.
// Loaded in the <head> of every page, so that the right colours are there from the start. The button goes into each [data-theme-slot].
{
  const KEY = 'future-climate-theme', root = document.documentElement, device = matchMedia('(prefers-color-scheme:dark)');
  const saved = () => { try { return localStorage.getItem(KEY); } catch { return null; } };   // storage can be blocked
  let choice = saved();
  const now = () => choice === 'light' || choice === 'dark' ? choice : device.matches ? 'dark' : 'light';
  const other = () => now() === 'dark' ? 'light' : 'dark';
  const ICON = { dark: '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/>', light: '<circle cx="12" cy="12" r="4.5"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/>' };
  const show = () => {
    root.dataset.theme = now();
    for (const b of document.querySelectorAll('.theme-button')) {
      b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[other()]}</svg><span>${other() === 'dark' ? 'Dark' : 'Light'} mode</span>`;
      b.setAttribute('aria-label', `Switch to ${other()} mode`); b.title = `Switch to ${other()} mode`;
    }
  };
  const press = () => {
    choice = other(); if (choice === (device.matches ? 'dark' : 'light')) choice = null;   // back to what the device uses: follow it again
    try { choice ? localStorage.setItem(KEY, choice) : localStorage.removeItem(KEY); } catch { /* the choice then lasts for this page only */ }
    show();
  };
  // Adds the button to any empty slot. The apps call it again after they load the methodology.
  window.addThemeButtons = () => {
    for (const slot of document.querySelectorAll('[data-theme-slot]:empty')) { const b = document.createElement('button'); b.type = 'button'; b.className = 'theme-button'; b.addEventListener('click', press); slot.append(b); }
    show();
  };
  const style = document.createElement('style');
  style.textContent = `[data-theme-slot]{display:inline-flex}.theme-button{display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:0 10px;margin:0;font:inherit;line-height:1.2;white-space:nowrap;color:inherit;background:none;border:1px solid currentColor;border-radius:6px;cursor:pointer}
.theme-button svg{flex:none;width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.theme-button:focus-visible{outline:3px solid #ff8a70;outline-offset:2px}
@media(max-width:620px){.small-theme .theme-button{width:40px;padding:0;justify-content:center}.small-theme .theme-button span{display:none}}
.navbar [data-theme-slot]{color:#fff;order:50;margin-left:12px}@media(max-width:991px){.navbar [data-theme-slot]{margin-left:0}.navbar .navbar-collapse{order:60}}@media print{.theme-button{display:none}}`;
  document.head.append(style); show();
  document.addEventListener('DOMContentLoaded', () => {
    const bar = document.querySelector('.navbar-container');   // the home page, whose menu Quarto makes
    if (bar) { const s = document.createElement('span'); s.dataset.themeSlot = ''; s.className = 'small-theme'; bar.append(s); }
    addThemeButtons();
  });
  const refresh = () => { choice = saved(); show(); };
  device.addEventListener('change', show); addEventListener('storage', refresh); addEventListener('pageshow', e => { if (e.persisted) refresh(); });   // other tabs, and the Back button
}
