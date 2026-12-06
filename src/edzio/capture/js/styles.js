// src/edzio/capture/js/styles.js: observed design tokens of a rendered page (BRO-218). Read-only:
// the custom properties the root computes, and the values visible elements use (colour, background, border colour,
// font family, size and weight, line height, radius, shadow, transition), counted. Nothing is clicked or changed.
/* eslint-disable no-unused-expressions, max-statements, no-plusplus, no-restricted-syntax, no-continue */
() => {
  const root = getComputedStyle(document.documentElement);
  const custom = {};
  for (let i = 0; i < root.length; i++) {
    const name = root[i];
    if (name.startsWith("--")) custom[name] = root.getPropertyValue(name).trim();
  }
  const keys = ["color",
    "background-color",
    "border-top-color",
    "font-family",
    "font-size",
    "font-weight",
    "line-height",
    "border-top-left-radius",
    "box-shadow",
    "transition-duration",
    "transition-timing-function",
    "padding-top",
    "padding-left",
    "gap"];
  const counts = Object.fromEntries(keys.map((k) => [k, {}]));
  const els = Array.from(document.querySelectorAll("body *")).slice(0, 4000);
  let visible = 0;
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const s = getComputedStyle(el);
    if (s.visibility === "hidden" || s.display === "none") continue;
    visible++;
    for (const k of keys) {
      const v = s.getPropertyValue(k).trim();
      if (!v || v === "rgba(0, 0, 0, 0)" || v === "none" || v === "0px" || v === "0s" || v === "normal") continue;
      counts[k][v] = (counts[k][v] || 0) + 1;
    }
  }
  const role = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const s = getComputedStyle(el);

    return {
      selector   : sel,
      color      : s.color,
      background : s.backgroundColor,
      font       : s.fontFamily,
      size       : s.fontSize,
      weight     : s.fontWeight,
      radius     : s.borderTopLeftRadius,
      text       : (el.textContent || "").trim().slice(0, 40),
    };
  };

  return {
    custom,
    counts,
    visible,
    samples : ["h1",
      "h2",
      "button",
      "a[href]",
      "input",
      "body"].map(role).filter(Boolean),
  };
};
