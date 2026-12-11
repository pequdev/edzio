// src/edzio/capture/js/appstore.js: an App Store listing's ratings and reviews, read in the researcher's own browser
// the way a person reads them (Claude in Chrome javascript_tool on a loaded page). apps.apple.com's robots.txt
// (read 2026-12-08) disallows /WebObjects/*, /api/*, /includes/*, /v1/* and */search?*; only a listing page
// /<cc>/app/<name>/id<n> (optionally ?see-all=reviews) is read. Its Content-Security-Policy blocks the bridge's
// module import, so the result stays in window.__rx: read window.__rx.length, then slices of about 900 characters.
// Reviewer names (span.author) are never read; edzio.capture.appstore.chrome_reviews masks titles and bodies.
// Reads only: nothing is clicked, typed or submitted.
// Storefronts translate the labels ("4,5 sur 5", "915 notes", "4 étoiles"), so nothing is matched by wording: the
// summary comes from the listing's JSON-LD aggregateRating (numbers in every storefront), else from the first
// "<d.d> <word> 5 <count>" run of the text; a review's stars from the leading digit of its star list's aria-label.
/* eslint-disable no-underscore-dangle, max-len */
window.__rx = (() => {
  const u = new URL(window.location.href);
  const path = `${u.pathname}${u.search}`;
  const disallowed = [/^\/WebObjects\//, /^\/api\//, /^\/includes\//, /^\/v1\//, /\/search\?/].some((re) => re.test(path));
  if (u.hostname !== 'apps.apple.com' || !/^\/[a-z]{2}\/app\//.test(u.pathname) || disallowed) {
    return JSON.stringify({ refused: 'not a listing page robots.txt allows', url: window.location.href });
  }
  const txt = (el) => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '');
  const ld = Array.from(document.querySelectorAll('script[type="application/ld+json"]')).map((el) => {
    try { return JSON.parse(el.textContent); } catch (e) { return null; }
  }).find((j) => j && j.aggregateRating) || null;
  const agg = ld ? ld.aggregateRating : null;
  // Fallback, any language: "4.7 out of 5 4.7K", "4,5 sur 5 915", "4,7 von 5 1,2 Tsd."
  const text = agg ? null : txt(document.body).match(/(?<![\d.,])([0-5][.,]\d)\s+(?:\S+\s+){1,2}5\s+(\d[\d\s.,\u00a0\u202f]*(?:\s?[KkMm](?![A-Za-z\u00C0-\u024F]))?)(?!\d)/);
  const num = (v) => (v === undefined || v === null || v === '' || Number.isNaN(Number(v)) ? null : Number(v));
  const rating = agg ? num(agg.ratingValue) : (text ? Number(text[1].replace(',', '.')) : null);
  const ratingCount = agg ? num(agg.reviewCount ?? agg.ratingCount) : (text ? text[2].trim() : null);
  const reviews = Array.from(document.querySelectorAll('li')).filter((li) => li.querySelector('h3') && li.querySelector('time')).map((li) => {
    const stars = li.querySelector('ol.stars[aria-label], [class~=stars][aria-label]');
    const label = stars ? stars.getAttribute('aria-label') : '';
    const time = li.querySelector('time');
    return {
      title: txt(li.querySelector('h3')).slice(0, 200),
      rating: Number((label.match(/^\s*([1-5])(?!\d)/) || [])[1]) || null,
      date: time.getAttribute('datetime') || txt(time),
      body: txt(li.querySelector('p')).slice(0, 2000),
      developer_response: Boolean(li.querySelector('[class*=developer-response]')),
    };
  });
  return JSON.stringify({ url: window.location.href, captured_at: new Date().toISOString(),
    data: { name: (ld && ld.name) || txt(document.querySelector('h1')).replace(/ - Ratings & Reviews$/, ''), rating, rating_count: ratingCount, reviews } });
})();
window.__rx.length;
