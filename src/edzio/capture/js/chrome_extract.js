// src/edzio/capture/js/chrome_extract.js: in-page extractor for captures made in the owner's Chrome
// (BRO-200): run through Claude in Chrome's javascript_tool on a page the browser has loaded; returns a
// compact JSON the toolkit imports (research import-chrome). Reads only; clicks, types and submits nothing.
/* eslint-disable no-unused-expressions, no-underscore-dangle, max-len, max-statements */
// The result is kept in window.__rx; read it in slices of about 900 characters (the tool truncates longer
// returns): window.__rx.length, then window.__rx.slice(0, 900), window.__rx.slice(900, 1800), …
window.__rx = null;
await (async () => {
  const txt = (el) => (el ? el.textContent.replace(/\s+/g, " ").trim() : null);
  const all = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const body = document.body ? document.body.innerText : "";
  const has = (re) => re.test(body);
  const snippet = (re, n = 110) => {
    const m = body.match(re);
    if (!m) return null;
    const i = Math.max(0, m.index - 40);

    return body.slice(i, i + n).replace(/\s+/g, " ").trim();
  };

  // Structured data
  const ld = [];
  all("script[type=\"application/ld+json\"]").forEach((s) => {
    try { ld.push(JSON.parse(s.textContent)); }
    catch (e) { ld.push({ parseError: String(e).slice(0, 80) }); }
  });
  const flat = [];
  const walk = (n) => {
    if (Array.isArray(n)) n.forEach(walk);
    else if (n && typeof n === "object") { flat.push(n); Object.values(n).forEach(walk); }
  };
  walk(ld);
  const types = (n) => [].concat(n["@type"] || []);
  const products = flat.filter((n) => types(n).includes("Product")).slice(0, 3).map((p) => {
    const o = [].concat(p.offers || [])[0] || {};
    const r = p.aggregateRating || {};

    return {
      name         : p.name,
      sku          : p.sku,
      gtin         : p.gtin13 || p.gtin || null,
      brand        : (p.brand && p.brand.name) || p.brand || null,
      price        : o.price || o.lowPrice || null,
      currency     : o.priceCurrency || null,
      availability : o.availability || null,
      rating       : r.ratingValue || null,
      reviews      : r.reviewCount || r.ratingCount || null,
    };
  });
  const crumbsLd = flat.filter((n) => types(n).includes("BreadcrumbList")).slice(0, 1)
    .flatMap((b) => [].concat(b.itemListElement || []).map((e) => e.name || (e.item && e.item.name)));
  const crumbsDom = all("nav[aria-label*=\"readcrumb\" i] a, [class*=\"breadcrumb\" i] a").map(txt).filter(Boolean);

  // Headings and landmarks
  const headings = {
    h1    : all("h1").map(txt).slice(0, 2),
    h2    : all("h2").length,
    h3    : all("h3").length,
    empty : all("h1,h2,h3").filter((h) => !txt(h)).length,
  };

  // Listing signals
  const filterGroups = all("[class*=\"filter\" i] h3, [class*=\"filter\" i] legend, [class*=\"filter\" i] [class*=\"title\" i], [class*=\"facet\" i] [class*=\"title\" i]")
    .map(txt).filter((t) => t && t.length < 60);
  const sort = all("select option, [class*=\"sort\" i] li, [class*=\"sort\" i] button").map(txt).filter((t) => t && t.length < 50).slice(0, 15);
  const tiles = all("[class*=\"product-box\" i], [class*=\"product-tile\" i], [class*=\"product-item\" i], [data-product-id], article[class*=\"product\" i]").length;
  const resultCount = snippet(/\b\d[\d\s]*\s+(produkt(ów|y)?|wynik(ów|i)?)\b/i, 80);

  // Price, discount, Omnibus, installments, delivery, energy label, returns, manufacturer data
  const signals = {
    omnibus           : snippet(/najniższa cena (z|w ciągu) (ostatnich )?30 dni[^\n]{0,60}/i),
    discount          : snippet(/-\s?\d{1,2}\s?%/),
    installments      : snippet(/raty?\s*0\s?%|0\s?%[^\n]{0,30}rat|\d+\s*x\s*\d[\d\s]*,?\d*\s*zł/i),
    rrso              : snippet(/RRSO[^\n]{0,60}/i),
    delivery          : snippet(/(dostaw[a-ząę]*|kurier|odbi[oó]r)[^\n]{0,80}(jutro|dziś|dzisiaj|\d{1,2}\.\d{2}|godz|dni)/i),
    store_pickup      : snippet(/(odbi[oó]r w sklepie|dost[ęe]pn[ya] w sklep|sprawdź dostępność w sklepie)[^\n]{0,60}/i),
    energy_label      : !!document.querySelector("[class*=\"energy\" i], img[alt*=\"energ\" i], [aria-label*=\"energ\" i]") || has(/klasa energetyczna|etykieta energetyczna/i),
    returns           : snippet(/(zwrot|14 dni|30 dni na zwrot)[^\n]{0,60}/i),
    gpsr_manufacturer : snippet(/(producent|wytwórca|dane producenta|podmiot odpowiedzialny)[^\n]{0,80}/i),
    trade_in          : snippet(/(odkup|wymień stary|trade[- ]?in)[^\n]{0,60}/i),
    services          : snippet(/(ochrona|gwarancj[a-z]* \+|pakiet serwis|ubezpieczeni)[^\n]{0,60}/i),
    reviews           : snippet(/\d+([,.]\d)?\s*\/\s*5|\(\d+\s*(opini|recenz)/i),
  };

  // Consent banner (left untouched)
  const consentEl = all("[role=\"dialog\"], [id*=\"cookie\" i], [class*=\"cookie\" i], [id*=\"consent\" i], [class*=\"consent\" i]")
    .find((e) => e.offsetParent !== null && /cookie|ciasteczk|zgod|prywatno/i.test(e.innerText || ""));

  // Performance (buffered entries of this page load)
  const nav = performance.getEntriesByType("navigation")[0] || {};
  const lcp = await new Promise((res) => {
    let last = null;
    try {
      new PerformanceObserver((l) => { const e = l.getEntries(); if (e.length) last = e[e.length - 1]; })
        .observe({
          type     : "largest-contentful-paint", buffered : true,
        });
    }
    catch (e) { /* unsupported */ }
    setTimeout(() => res(last ? Math.round(last.startTime) : null), 300);
  });
  const cls = await new Promise((res) => {
    let v = 0;
    try {
      new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) v += e.value; }))
        .observe({
          type     : "layout-shift", buffered : true,
        });
    }
    catch (e) { /* unsupported */ }
    setTimeout(() => res(Math.round(v * 1000) / 1000), 300);
  });
  const resources = performance.getEntriesByType("resource");

  // Accessibility quick counts (axe runs separately where the page allows it)
  const a11y = {
    imgs_no_alt     : all("img:not([alt])").length,
    buttons_no_name : all("button").filter((b) => !txt(b) && !b.getAttribute("aria-label") && !b.getAttribute("title")).length,
    inputs_no_label : all("input:not([type=hidden])").filter((i) => !i.labels?.length && !i.getAttribute("aria-label") && !i.getAttribute("aria-labelledby")).length,
    h1              : all("h1").length,
    landmarks       : ["header",
      "nav",
      "main",
      "footer"].filter((t) => document.querySelector(t)).join(","),
    lang : document.documentElement.lang || null,
  };

  window.__rx = JSON.stringify({
    url         : window.location.href,
    title       : document.title,
    captured_at : new Date().toISOString(),
    viewport    : {
      width  : window.innerWidth, height : window.innerHeight, dpr    : window.devicePixelRatio,
    },
    blocked        : /access denied|zablokowan|captcha|verify you are human|request blocked/i.test(body.slice(0, 2000)),
    consent_banner : consentEl ? "visible-untouched" : "not-seen",
    products,
    breadcrumbs    : crumbsLd.length ? crumbsLd : crumbsDom.slice(0, 8),
    headings,
    listing        : {
      tiles, resultCount, filterGroups : [...new Set(filterGroups)].slice(0, 40), sort         : [...new Set(sort)],
    },
    signals,
    a11y,
    perf : {
      ttfb        : Math.round(nav.responseStart || 0) || null,
      dcl         : Math.round(nav.domContentLoadedEventEnd || 0) || null,
      load        : Math.round(nav.loadEventEnd || 0) || null,
      lcp,
      cls,
      requests    : resources.length,
      transfer_kb : Math.round(resources.reduce((s, r) => s + (r.transferSize || 0), (nav.transferSize || 0)) / 1024),
    },
    jsonld_types : [...new Set(flat.flatMap(types))].slice(0, 25),
  });
})();
window.__rx.length;
