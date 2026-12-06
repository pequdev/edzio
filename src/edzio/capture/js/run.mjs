// src/edzio/capture/js/run.mjs: in-page extractors served by the localhost bridge (BRO-202). Each task
// reads the loaded page (no clicks, no typing, no submits), posts the full result to the bridge, which writes
// it to tmp/out/research/<study>/chrome/<task>/, and returns one short status line for the conversation.
//   (await import('http://127.0.0.1:8765/m/run.mjs?v=1')).run('euro', 'page', { token: '<printed by the bridge>' })
/* eslint-disable max-len, no-restricted-syntax, import/prefer-default-export */
const BRIDGE = 'http://127.0.0.1:8765';
const txt = (el) => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '');
const all = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const bodyText = () => (document.body ? document.body.innerText : '');

function jsonld() {
  const flat = [];
  const walk = (n) => {
    if (Array.isArray(n)) n.forEach(walk);
    else if (n && typeof n === 'object') { flat.push(n); Object.values(n).forEach(walk); }
  };
  all('script[type="application/ld+json"]').forEach((s) => { try { walk(JSON.parse(s.textContent)); } catch (e) { /* skip */ } });
  return flat;
}
const types = (n) => [].concat(n['@type'] || []);

function products(flat) {
  return flat.filter((n) => types(n).includes('Product')).map((p) => {
    const o = [].concat(p.offers || [])[0] || {};
    const r = p.aggregateRating || {};
    return { name: p.name, sku: p.sku, gtin: p.gtin13 || p.gtin || null, brand: (p.brand && p.brand.name) || p.brand || null, price: o.price || o.lowPrice || null, availability: o.availability || null, rating: r.ratingValue || null, reviews: r.reviewCount || r.ratingCount || null, url: p.url || o.url || null };
  });
}

function breadcrumbs(flat) {
  const b = flat.find((n) => types(n).includes('BreadcrumbList'));
  if (b) return [].concat(b.itemListElement || []).map((e) => e.name || (e.item && e.item.name)).filter(Boolean);
  return all('nav[aria-label*="readcrumb" i] a, [class*="breadcrumb" i] a').map(txt).filter(Boolean);
}

// Filter groups: checkbox and radio inputs grouped under their nearest heading-like ancestor label
function facets() {
  const groups = new Map();
  for (const input of all('input[type=checkbox], input[type=radio]')) {
    const label = txt(input.labels && input.labels[0]) || input.getAttribute('aria-label') || txt(input.closest('label'));
    if (!label || label.length > 90) continue;
    let node = input.parentElement;
    let head = '';
    for (let i = 0; i < 9 && node && !head; i += 1) {
      const h = node.querySelector(':scope > h2, :scope > h3, :scope > h4, :scope > legend, :scope > button, :scope > [class*="title" i], :scope > [class*="header" i]');
      if (h && !h.contains(input)) head = txt(h).slice(0, 60);
      node = node.parentElement;
    }
    const key = head || '(no heading)';
    if (!groups.has(key)) groups.set(key, []);
    const m = label.match(/\((\d[\d\s]*)\)\s*$/);
    groups.get(key).push({ label: label.replace(/\s*\(\d[\d\s]*\)\s*$/, ''), count: m ? Number(m[1].replace(/\s/g, '')) : null, checked: input.checked });
  }
  return [...groups.entries()].map(([group, options]) => ({ group, options: options.slice(0, 80), n: options.length }));
}

function sortOptions() {
  return [...new Set(all('select option, [class*="sort" i] li, [class*="sort" i] [role=option]').map(txt).filter((t) => t && t.length < 50))].slice(0, 20);
}

function perf() {
  const nav = performance.getEntriesByType('navigation')[0] || {};
  const res = performance.getEntriesByType('resource');
  const lcpE = performance.getEntriesByType('largest-contentful-paint');
  return { ttfb: Math.round(nav.responseStart || 0), load: Math.round(nav.loadEventEnd || 0), lcp: lcpE.length ? Math.round(lcpE[lcpE.length - 1].startTime) : null, requests: res.length, transfer_kb: Math.round(res.reduce((s, r) => s + (r.transferSize || 0), nav.transferSize || 0) / 1024) };
}

function a11y() {
  return {
    buttons_no_name: all('button').filter((b) => !txt(b) && !b.getAttribute('aria-label') && !b.getAttribute('title')).length,
    links_no_name: all('a[href]').filter((a) => !txt(a) && !a.getAttribute('aria-label') && !a.querySelector('img[alt]:not([alt=""])')).length,
    imgs_no_alt: all('img:not([alt])').length,
    inputs_no_label: all('input:not([type=hidden])').filter((i) => !(i.labels && i.labels.length) && !i.getAttribute('aria-label') && !i.getAttribute('aria-labelledby')).length,
    h1: all('h1').map(txt).slice(0, 3),
    empty_headings: all('h1,h2,h3,h4').filter((h) => !txt(h)).length,
    landmarks: ['header', 'nav', 'main', 'footer', '[role=main]', '[role=search]'].filter((t) => document.querySelector(t)),
    lang: document.documentElement.lang || null,
  };
}

// Navigation: every link in header/nav with its nesting depth in lists, for the menu tree
function menu() {
  const roots = all('header, nav, [role=navigation], [class*="menu" i], [class*="megamenu" i]');
  const seen = new Set();
  const items = [];
  for (const r of roots) {
    for (const a of all('a[href]', r)) {
      const href = a.href.split('#')[0];
      const text = txt(a) || a.getAttribute('aria-label') || '';
      if (!text || text.length > 80 || seen.has(`${href}|${text}`)) continue;
      seen.add(`${href}|${text}`);
      let depth = 0;
      let parentLabel = '';
      for (let n = a.parentElement; n && n !== r; n = n.parentElement) {
        if (n.tagName === 'UL' || n.tagName === 'OL') {
          depth += 1;
          if (!parentLabel) {
            const li = n.closest('li');
            const head = li && li !== a.closest('li') ? li.querySelector(':scope > a, :scope > span, :scope > button, :scope > div > a') : null;
            if (head) parentLabel = txt(head).slice(0, 60);
          }
        }
      }
      items.push({ text, href, depth, parent: parentLabel || null, visible: a.offsetParent !== null });
    }
  }
  return items;
}

const SERVICES = {
  inst0: /raty\s*0\s?%|0\s?%\s*rat|rrso\s*0/i, bnpl: /paypo|odroczon|kup teraz,? zapłać później|twisto/i, tradein: /odkup|trade[\s-]?in|wymień stary|skup sprzętu/i, install: /wniesienie|montaż|instalacj/i, recycle: /odbiór (zużytego|starego)|zużyty sprzęt/i, cnc: /odbiór w sklepie|odbierz w sklepie|click\s*&?\s*collect|odbiór osobisty/i, sameday: /dostawa (dziś|dzisiaj|w 90|w 2 ?h|tego samego dnia)|ekspresow|express/i, nextday: /dostawa jutro|jutro u ciebie|dostawa w 24/i, freedel: /darmowa dostawa/i, lockers: /paczkomat|automat(y)? paczkow|inpost|orlen paczka|one box/i, protect: /ochrona sprzętu|gwarancj[a-z]* (rozszerz|plus|\+)|ubezpieczeni/i, market: /marketplace|sprzedawc(a|y) zewnętrzn|sprzedaje i wysyła|partnerzy handlowi/i, outlet: /outlet|powystawow|odnowion|refurb/i, chat: /\bczat\b|\bchat\b|asystent/i, app: /aplikacj|app store|google play/i, loyalty: /program lojalno|klub [a-z]+|\bpunkty\b|club/i, business: /dla firm|\bb2b\b|leasing/i, stores: /sklepy stacjonarne|znajdź sklep|nasze sklepy|lista sklepów|salony/i, ai: /\bAI\b|asystent zakup|sztuczn/i,
};

function signals(body) {
  const snip = (re, n = 140) => { const m = body.match(re); return m ? body.slice(Math.max(0, m.index - 20), m.index + n).replace(/\s+/g, ' ').trim() : null; };
  return {
    omnibus: snip(/najniższa cena (z|w ciągu) (ostatnich )?30 dni[^\n]{0,60}/i),
    installments: snip(/\d+,\d{2}\s*zł[\s\S]{0,20}x\s*\d+\s*rat/i),
    delivery: snip(/(możliwa dostawa|dostawa)[^\n]{0,80}/i),
    store: snip(/(w sklepie|odbiór w sklepie|sprawdź dostępność w sklep)[^\n]{0,60}/i),
    result_count: snip(/\b\d[\d\s]*\s+(produkt(ów|y)?|wynik(ów|i)?|ofert)\b/i, 60),
    gpsr: snip(/(dane producenta|informacje o producencie|podmiot odpowiedzialny|producent:)[^\n]{0,100}/i),
  };
}

const TASKS = {
  page() {
    const flat = jsonld();
    const body = bodyText();
    const f = facets();
    const p = products(flat);
    return { data: { breadcrumbs: breadcrumbs(flat), products: p, facets: f, sort: sortOptions(), signals: signals(body), a11y: a11y(), perf: perf(), jsonld_types: [...new Set(flat.flatMap(types))] },
      summary: { products: p.length, facet_groups: f.length, options: f.reduce((s, g) => s + g.n, 0) } };
  },
  menu() {
    const m = menu();
    return { data: { items: m }, summary: { links: m.length, max_depth: Math.max(0, ...m.map((x) => x.depth)) } };
  },
  services() {
    const text = `${bodyText()}\n${all('a').map((a) => `${a.textContent} ${a.getAttribute('href') || ''}`).join(' \n ')}`;
    const flags = Object.fromEntries(Object.entries(SERVICES).map(([k, re]) => [k, re.test(text) ? 1 : 0]));
    return { data: { flags }, summary: { on: Object.values(flags).reduce((a, b) => a + b, 0) } };
  },
};

export async function run(study, task, opts = {}) {
  const body = bodyText();
  const head = `${document.title} ${body.slice(0, 1500)}`;
  if (/access denied|access blocked|captcha|verify you are human|request blocked|blokada|just a moment/i.test(head)) {
    return `BLOCKED ${document.title.slice(0, 60)}: not captured`;
  }
  const out = TASKS[task]();
  const payload = { url: window.location.href, title: document.title, task, captured_at: new Date().toISOString(), viewport: { width: window.innerWidth, height: window.innerHeight }, ...out };
  const r = await fetch(`${BRIDGE}/save/${study}/${task}?t=${encodeURIComponent(opts.token || '')}&url=${encodeURIComponent(window.location.href)}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload) });
  const j = await r.json();
  return `${r.status} ${j.saved} ${JSON.stringify(out.summary)}`;
}
