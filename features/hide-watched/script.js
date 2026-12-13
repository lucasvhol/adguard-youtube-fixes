/* global __CONFIG__ */
// Hide feed items whose resume-progress bar is >= threshold percent.
// YouTube ships two renderers for the progress bar (legacy Polymer and the
// newer view-model one), so both are read. Items are re-evaluated on every
// scan because YouTube recycles DOM nodes for different videos.
(() => {
  'use strict';
  const { threshold, pages } = __CONFIG__;

  const ITEM_SELECTOR = [
    'ytd-rich-item-renderer',
    'ytd-grid-video-renderer',
    'ytd-video-renderer',
    'ytd-compact-video-renderer',
    'yt-lockup-view-model',
  ].join(',');

  const PROGRESS_SELECTOR = [
    'ytd-thumbnail-overlay-resume-playback-renderer #progress',
    'yt-thumbnail-overlay-progress-bar-view-model [class*="ProgressBarSegment"]',
    '[class*="thumbnail-overlay-progress-bar"] [style*="width"]',
  ].join(',');

  const MARK = 'data-ytf-watched';

  const isActivePage = () => pages.some((prefix) => location.pathname.startsWith(prefix));

  const progressOf = (item) => {
    const bar = item.querySelector(PROGRESS_SELECTOR);
    if (!bar) return 0;
    const pct = Number.parseFloat(bar.style.width);
    return Number.isFinite(pct) ? pct : 0;
  };

  const scan = () => {
    const active = isActivePage();
    for (const item of document.querySelectorAll(ITEM_SELECTOR)) {
      const hide = active && progressOf(item) >= Math.max(threshold, 0.01);
      if (hide && !item.hasAttribute(MARK)) {
        item.setAttribute(MARK, '');
        item.style.setProperty('display', 'none', 'important');
      } else if (!hide && item.hasAttribute(MARK)) {
        item.removeAttribute(MARK);
        item.style.removeProperty('display');
      }
    }
  };

  let pending = false;
  const schedule = () => {
    if (pending) return;
    pending = true;
    setTimeout(() => {
      pending = false;
      scan();
    }, 250);
  };

  const start = () => {
    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
    document.addEventListener('yt-navigate-finish', schedule);
    schedule();
  };

  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start, { once: true });
})();
