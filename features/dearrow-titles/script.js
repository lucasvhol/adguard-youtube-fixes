/* global __CONFIG__ */
// Replace video titles with DeArrow community titles.
//
// Privacy: uses the hash-prefix endpoint /api/branding/<sha256(videoID)[0:4]>,
// so the API only learns a 4-hex-char prefix shared by many videos.
//
// YouTube enforces Trusted Types, so only textContent is used, never innerHTML.
(() => {
  'use strict';
  const { api, show_original_on_hover: showOriginal, min_votes: minVotes } = __CONFIG__;

  const VIDEO_ID_RE = /[?&]v=([\w-]{11})/;
  const MARK = 'data-ytf-dearrow';

  const TITLE_ANCHORS = [
    'a#video-title-link',
    'a#video-title',
    'a.yt-lockup-metadata-view-model__title',
    'a.yt-lockup-metadata-view-model-wiz__title',
  ].join(',');

  /** @type {Map<string, Promise<Record<string, any>>>} prefix -> API response */
  const prefixCache = new Map();
  /** @type {Map<string, string | null>} videoId -> resolved title (null = none) */
  const titles = new Map();
  /** @type {Set<string>} videoIds currently being resolved */
  const inflight = new Set();

  const sha256Prefix = async (text) => {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return [...new Uint8Array(digest)]
      .slice(0, 2)
      .map((b) => b.toString(16).padStart(2, '0'))
      .join('');
  };

  const fetchPrefix = (prefix) => {
    let req = prefixCache.get(prefix);
    if (!req) {
      req = fetch(`${api}/api/branding/${prefix}`, { credentials: 'omit' })
        .then((res) => (res.ok ? res.json() : {}))
        .catch(() => ({}));
      prefixCache.set(prefix, req);
    }
    return req;
  };

  // DeArrow marks words that must keep their casing with a leading ">"
  const clean = (title) => title.replace(/(^|\s)>(\S)/g, '$1$2').trim();

  const pickTitle = (entry) => {
    const candidates = entry?.titles ?? [];
    const best = candidates.find((t) => !t.original && (t.locked || t.votes >= minVotes));
    return best ? clean(best.title) : null;
  };

  const resolve = async (videoId) => {
    if (titles.has(videoId) || inflight.has(videoId)) return;
    inflight.add(videoId);
    try {
      const data = await fetchPrefix(await sha256Prefix(videoId));
      titles.set(videoId, pickTitle(data[videoId]));
      schedule();
    } finally {
      inflight.delete(videoId);
    }
  };

  const textTarget = (el) => el.querySelector('yt-formatted-string, span') ?? el;

  const apply = (el, videoId) => {
    const title = titles.get(videoId);
    if (title === undefined) {
      resolve(videoId);
      return;
    }
    if (title === null) {
      // Node was recycled for a video without a DeArrow title, drop stale markers
      if (el.hasAttribute(MARK) && el.getAttribute(MARK) !== videoId) {
        el.removeAttribute(MARK);
        if (showOriginal) el.removeAttribute('title');
      }
      return;
    }

    const target = textTarget(el);
    if (target.textContent === title && el.getAttribute(MARK) === videoId) return;

    const original = target.textContent?.trim() ?? '';
    target.textContent = title;
    el.setAttribute(MARK, videoId);
    if (showOriginal && original && original !== title) el.setAttribute('title', original);
  };

  const scan = () => {
    for (const anchor of document.querySelectorAll(TITLE_ANCHORS)) {
      const match = anchor.getAttribute('href')?.match(VIDEO_ID_RE);
      if (match) apply(anchor, match[1]);
    }
    const watchId = location.pathname === '/watch' && new URLSearchParams(location.search).get('v');
    const heading = document.querySelector('ytd-watch-metadata #title h1');
    if (watchId && heading) apply(heading, watchId);
  };

  let pending = false;
  function schedule() {
    if (pending) return;
    pending = true;
    setTimeout(() => {
      pending = false;
      scan();
    }, 300);
  }

  const start = () => {
    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
    document.addEventListener('yt-navigate-finish', schedule);
    schedule();
  };

  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start, { once: true });
})();
