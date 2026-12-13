// Redirect /shorts/<id> to /watch?v=<id>, on hard load and on SPA navigation.
(() => {
  'use strict';
  const SHORTS_RE = /^\/shorts\/([\w-]{11})/;

  const redirect = () => {
    const match = location.pathname.match(SHORTS_RE);
    if (match) location.replace(`/watch?v=${match[1]}`);
  };

  redirect();
  document.addEventListener('yt-navigate-finish', redirect);
})();
