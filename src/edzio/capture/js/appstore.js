// src/edzio/capture/js/appstore.js: an App Store listing's ratings and reviews, read in the researcher's own browser
// the way a person reads them (Claude in Chrome javascript_tool on a loaded page). apps.apple.com's robots.txt
// (read 2026-12-08) disallows /WebObjects/*, /api/*, /includes/*, /v1/* and */search?*; only a listing page
// /<cc>/app/<name>/id<n> (optionally ?see-all=reviews) is read. Its Content-Security-Policy blocks the bridge's
// module import, so the result stays in window.__rx: read window.__rx.length, then slices of about 900 characters.
// Reviewer names (span.author) are never read; edzio.capture.appstore.chrome_reviews masks titles and bodies.
// Reads only: nothing is clicked, typed or submitted.
/* eslint-disable no-underscore-dangle, max-len */
window.__rx = (() => {
  const u = new URL(window.location.href);
  const path = `${u.pathname}${u.search}`;
  const disallowed = [/^\/WebObjects\//, /^\/api\//, /^\/includes\//, /^\/v1\//, /\/search\?/].some((re) => re.test(path));
  if (u.hostname !== 'apps.apple.com' || !/^\/[a-z]{2}\/app\//.test(u.pathname) || disallowed) {
    return JSON.stringify({ refused: 'not a listing page robots.txt allows', url: window.location.href });
  }
  const txt = (el) => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '');
  const summary = txt(document.body).match(/([0-5][.,]\d) out of 5\s*([\d,.]+[KM]?) Ratings?/i);
  const reviews = Array.from(document.querySelectorAll('li')).filter((li) => li.querySelector('h3') && li.querySelector('time')).map((li) => {
    const label = Array.from(li.querySelectorAll('[aria-label]')).map((n) => n.getAttribute('aria-label')).find((l) => /star|out of 5/i.test(l || '')) || '';
    const time = li.querySelector('time');
    return {
      title: txt(li.querySelector('h3')).slice(0, 200),
      rating: Number((label.match(/\b([1-5])\b/) || [])[1]) || null,
      date: time.getAttribute('datetime') || txt(time),
      body: txt(li.querySelector('p')).slice(0, 2000),
      developer_response: Boolean(li.querySelector('[class*=developer-response]')),
    };
  });
  return JSON.stringify({ url: window.location.href, captured_at: new Date().toISOString(),
    data: { name: txt(document.querySelector('h1')).replace(/ - Ratings & Reviews$/, ''), rating: summary ? Number(summary[1].replace(',', '.')) : null, rating_count: summary ? summary[2] : null, reviews } });
})();
window.__rx.length;
