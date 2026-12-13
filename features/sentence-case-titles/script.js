// Normalize video titles without replacing their markup or touching links/tooltips.
(() => {
  'use strict';
  const selector = "#video-title, .yt-lockup-metadata-view-model__title, .yt-lockup-metadata-view-model-wiz__title, ytd-watch-metadata #title h1";
  const everyWord = false;
  const marker = 'data-ytf-title-capitalization';
  const queue = new Set();
  let pending = false;

  function format(text, state, everyWord) {
    let result = '';
    for (const char of text.toLowerCase()) {
      if (/\p{L}/u.test(char)) {
        result += state.capitalize ? char.toUpperCase() : char;
        state.capitalize = false;
      } else {
        result += char;
        if (everyWord && !/[\p{M}\p{N}'’]/u.test(char)) state.capitalize = true;
      }
    }
    return result;
  }

  function apply(el) {
    if (!el.isConnected || el.parentElement?.closest(selector) || el.closest('[data-ytf-dearrow]')) return;
    const state = { capitalize: true };
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      const next = format(node.data, state, everyWord);
      if (next !== node.data) node.data = next;
    }
  }

  function collect(node) {
    const el = node.nodeType === Node.ELEMENT_NODE ? node : node.parentElement;
    if (!el) return;
    const title = el.closest(selector);
    if (title) queue.add(title);
    if (node.nodeType === Node.ELEMENT_NODE) {
      for (const child of el.querySelectorAll(selector)) queue.add(child);
    }
  }

  function schedule() {
    if (pending || !queue.size) return;
    pending = true;
    setTimeout(() => {
      pending = false;
      for (const el of queue) apply(el);
      queue.clear();
    }, 100);
  }

  function start() {
    // Never run two capitalization observers against the same titles.
    if (document.documentElement.hasAttribute(marker)) return;
    document.documentElement.setAttribute(marker, everyWord ? 'title' : 'sentence');
    new MutationObserver(records => {
      for (const record of records) {
        const el = record.target.nodeType === Node.ELEMENT_NODE ? record.target : record.target.parentElement;
        const title = el?.closest(selector);
        if (title) queue.add(title);
        for (const node of record.addedNodes) collect(node);
      }
      schedule();
    }).observe(document.body, { childList: true, characterData: true, subtree: true });
    const scan = () => { collect(document.body); schedule(); };
    document.addEventListener('yt-navigate-finish', scan);
    scan();
  }

  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start, { once: true });
})();
