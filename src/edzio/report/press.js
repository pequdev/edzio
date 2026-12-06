// src/edzio/report/press.js: press typesetting for printed documents, run in the page right before printing (a copy
// of pequ.dev's scripts/typeset/press.js; a host may point edzio.paths.PRESS at its own). Rules, as in print:
// - no dangling short word: articles, short prepositions and conjunctions (Polish one-letter words always) are tied
//   to the next word with a no-break space;
// - a number stays with what it counts (15 launches, 4 December, December 2026, § 3, €30 bn);
// - a separator (▩, em or en dash) never opens a line;
// - no runt: the last line of a paragraph, item, cell or heading keeps at least two words;
// - headings, kickers and leads are balanced; running text is wrapped by Chrome's `text-wrap: pretty`; orphans and
//   widows are kept at three lines;
// - text that reads as an address (www., pequ.dev, github.com/…, an e-mail) becomes a link, so print never shows a
//   dead link.
// Returns counts per rule. Text inside links, code, scripts and SVG is left alone.
/* eslint-disable no-unused-expressions, no-restricted-syntax, no-continue, no-plusplus, no-param-reassign, max-statements, max-len */
(opts = {}) => {
  const NB = " ";
  const lang = (document.documentElement.lang || "en").slice(0, 2).toLowerCase();
  const SHORT = {
    en : ["a",
      "an",
      "the",
      "of",
      "to",
      "in",
      "on",
      "at",
      "by",
      "or",
      "as",
      "is",
      "if",
      "so",
      "no",
      "my",
      "we",
      "I",
      "&",
      "vs"],
    pl : ["a",
      "i",
      "o",
      "u",
      "w",
      "z",
      "we",
      "ze",
      "na",
      "do",
      "od",
      "po",
      "za",
      "że",
      "to",
      "nie",
      "jak",
      "się",
      "oraz",
      "lub"],
  };
  const short = new Set((SHORT[lang] || SHORT.en).map((w) => w.toLowerCase()));
  const MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia|styczeń|luty|marzec|kwiecień|maj|czerwiec|lipiec|sierpień|wrzesień|październik|listopad|grudzień";
  const count = {
    short     : 0, number    : 0, separator : 0, runt      : 0, links     : 0,
  };
  const rx = (re, fn, key) => (t) => t.replace(re, (...m) => {
    count[key]++;

    return fn(...m);
  });
  const rules = [
    rx(/(?<=^|[\s(„“"'‘])([^\s\d]{1,4}) (?=\S)/g, (m, w) => (short.has(w.toLowerCase()) ? w + NB : (count.short--, m)), "short"),
    rx(new RegExp(`(\\d) (?=(?:${MONTHS})\\b)`, "g"), (m, d) => d + NB, "number"),
    rx(new RegExp(`\\b(${MONTHS}) (?=\\d{4}\\b)`, "g"), (m, mo) => mo + NB, "number"),
    rx(/(\d) (?=[%‰€$£]|[A-Za-zÀ-žąćęłńóśźż]{1,14}\b)/g, (m, d) => d + NB, "number"),
    rx(/(§|No\.|nr|p\.|pp\.|€|\$|£) (?=\d)/g, (m, s) => s + NB, "number"),
    rx(/ (?=[▩—–](?:\s|$))/g, () => NB, "separator"),
  ];
  const SKIP = "a, code, pre, script, style, svg, textarea, .nopress";
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode : (n) => (n.parentElement && !n.parentElement.closest(SKIP) && n.nodeValue.trim()
    ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const n of nodes) {
    let t = n.nodeValue;
    for (let pass = 0; pass < 2; pass++) for (const r of rules) t = r(t); // twice: "a to b" ties both
    if (t !== n.nodeValue) n.nodeValue = t;
  }
  // runts: tie the last two words of each block
  const BLOCKS = "p, li, td, th, h1, h2, h3, h4, figcaption, blockquote, .lead, .kicker, .headline, .note, .meta";
  for (const el of document.querySelectorAll(BLOCKS)) {
    if (el.closest(SKIP) || el.querySelector(BLOCKS)) continue;
    const words = el.textContent.trim().split(/\s+/);
    if (words.length < 4) continue;
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, { acceptNode: (x) => (x.parentElement.closest(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
    let last = null;
    while (tw.nextNode()) if (/\S/.test(tw.currentNode.nodeValue)) last = tw.currentNode;
    if (!last) continue;
    const v = last.nodeValue.replace(/\s+$/, "");
    const i = v.lastIndexOf(" ");
    if (i > 0 && v.length - i <= 14) { last.nodeValue = `${v.slice(0, i)}${NB}${v.slice(i + 1)}${last.nodeValue.slice(v.length)}`; count.runt++; }
  }
  // dead links: an address in plain text becomes an anchor
  if (opts.autolink !== false) {
    const ADDR = /\b((?:https?:\/\/)?(?:www\.)?[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:com|dev|de|eu|org|io|net|pl|uk|fr)(?:\/[^\s,;)"”]*[^\s,;.)"”])?)\b|([\w.+-]+@[\w-]+\.[\w.]+\w)/gi;
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement && !n.parentElement.closest(SKIP) && ADDR.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
    const hits = [];
    while (tw.nextNode()) hits.push(tw.currentNode);
    for (const n of hits) {
      const frag = document.createDocumentFragment();
      let at = 0;
      ADDR.lastIndex = 0;
      for (const m of n.nodeValue.matchAll(ADDR)) {
        if (m.index > 0 && n.nodeValue[m.index - 1] === "@") continue;
        frag.append(n.nodeValue.slice(at, m.index));
        const [text,
          web,
          mail] = m;
        const a = document.createElement("a");
        a.textContent = text;
        if (mail) a.href = `mailto:${mail}`;
        else a.href = /^https?:/i.test(web) ? web : `https://${web}`;
        frag.append(a);
        at = m.index + m[0].length;
        count.links++;
      }
      frag.append(n.nodeValue.slice(at));
      n.replaceWith(frag);
    }
  }
  const css = document.createElement("style");
  css.textContent = "h1, h2, h3, h4, .kicker, .headline, .lead, figcaption, th { text-wrap: balance; }"
    + " p, li, td, blockquote, .note { text-wrap: pretty; } p, li, blockquote { orphans: 3; widows: 3; }";
  document.head.append(css);

  return count;
};
