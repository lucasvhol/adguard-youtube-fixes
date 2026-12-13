/* global __CONFIG__ */
// Redirect "/" to a configurable feed.
// Covers three entry points:
//   1. hard load of "/"            -> location.replace before render
//   2. logo / guide "Home" click   -> capture-phase listener, runs before YouTube's router
//   3. SPA history landing on "/"  -> yt-navigate-finish fallback
(() => {
  'use strict';
  const { target } = __CONFIG__;

  const isHome = (href) => {
    try {
      return new URL(href, location.origin).pathname === '/';
    } catch {
      return false;
    }
  };

  if (location.pathname === '/') {
    location.replace(target);
    return;
  }

  window.addEventListener(
    'click',
    (ev) => {
      if (ev.button !== 0 || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey) return;
      const anchor = ev.target instanceof Element ? ev.target.closest('a[href]') : null;
      if (!anchor || !isHome(anchor.getAttribute('href'))) return;
      ev.preventDefault();
      ev.stopImmediatePropagation();
      location.assign(target);
    },
    true,
  );

  document.addEventListener('yt-navigate-finish', () => {
    if (location.pathname === '/') location.replace(target);
  });
})();
