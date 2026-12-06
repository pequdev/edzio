// src/edzio/capture/js/disclosure.js: the risk warning as rendered (BRO-232). Read-only: finds the
// smallest elements whose text holds a retail-loss warning: a percentage in the same element as "CFD" (or the Arabic
// name for CFDs), so it works in every language the site serves. Colours are normalised to rgba through a 1×1 canvas
// (Chrome may report oklch() or color()). Returns their text, loss figure, document position, size, weight, colour, the
// first opaque background behind them, whether an ancestor is fixed or sticky, the page's body text size and the
// viewport. Nothing is clicked, scrolled or changed.
/* eslint-disable no-unused-expressions, no-restricted-syntax, no-continue, max-statements */
() => {
  const PCT = /(?:^|[^\d.,])(\d{1,2}(?:[.,]\d+)?)\s?%/;
  const CFD = /CFD|عقود الفروقات|العقود مقابل الفروقات/;
  const LOSS = { test: (t) => t.length < 1500 && CFD.test(t) && PCT.test(t) };
  const ctx = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgba = (c) => {
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = "rgba(0, 0, 0, 0)";
    ctx.fillStyle = c;
    ctx.fillRect(0, 0, 1, 1);
    const [r,
      g,
      b,
      a] = ctx.getImageData(0, 0, 1, 1).data;

    return {
      css   : `rgb(${r}, ${g}, ${b})`, alpha : a / 255,
    };
  };
  const background = (el) => {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const bg = rgba(getComputedStyle(n).backgroundColor);
      if (bg.alpha > 0.5) return bg.css;
    }

    return "rgb(255, 255, 255)";
  };
  const pinned = (el) => {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const p = getComputedStyle(n).position;
      if (p === "fixed" || p === "sticky") return p;
    }

    return null;
  };
  const shown = (el) => {
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();

    return s.display !== "none" && s.visibility !== "hidden" && Number(s.opacity) > 0 && r.width > 0 && r.height > 0;
  };
  const sizes = {};
  for (const p of Array.from(document.querySelectorAll("p, li")).slice(0, 2000)) {
    if (!shown(p) || (p.innerText || "").trim().length < 40) continue;
    const fs = getComputedStyle(p).fontSize;
    sizes[fs] = (sizes[fs] || 0) + 1;
  }
  const bodySize = Object.entries(sizes).sort((a, b) => b[1] - a[1])[0];
  const hits = [];
  for (const el of Array.from(document.querySelectorAll("body *"))) {
    const text = el.innerText || "";
    if (!LOSS.test(text)) continue;
    if (Array.from(el.children).some((c) => LOSS.test(c.innerText || ""))) continue; // keep the smallest holder
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    hits.push({
      text        : text.replace(/\s+/g, " ").trim().slice(0, 500),
      loss        : text.match(PCT)[1].replace(",", "."),
      visible     : shown(el),
      top         : Math.round(r.top + window.scrollY),
      height      : Math.round(r.height),
      width       : Math.round(r.width),
      font_size   : parseFloat(s.fontSize),
      font_weight : Number(s.fontWeight) || 400,
      color       : rgba(s.color).css,
      background  : background(el),
      pinned      : pinned(el),
      tag         : el.tagName.toLowerCase(),
    });
  }

  return {
    viewport : {
      width  : window.innerWidth, height : window.innerHeight,
    },
    page_height    : document.documentElement.scrollHeight,
    body_font_size : bodySize ? parseFloat(bodySize[0]) : null,
    lang           : document.documentElement.lang || null,
    hits,
  };
};
