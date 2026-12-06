// src/edzio/capture/js/consent.js: the consent state as a first-time visitor meets it (BRO-232). Read-only:
// whether a consent box is in the page and shown, the consent record the consent platform wrote (CookieYes or
// OneTrust, when present) and the names of known analytics and advertising cookies already set. Nothing is clicked.
/* eslint-disable no-unused-expressions */
() => {
  const box = document.querySelector(".cky-consent-container, #onetrust-banner-sdk, [id*='cookie-banner' i]");
  const style = box && getComputedStyle(box);
  const rect = box && box.getBoundingClientRect();
  const jar = document.cookie.split("; ").map((c) => c.split("=")[0]);

  return {
    box : box ? {
      shown : style.display !== "none" && style.visibility !== "hidden" && rect.width > 0, label : box.getAttribute("aria-label"),
    } : null,
    record   : (document.cookie.match(/cookieyes-consent=([^;]*)/) || [])[1] || (document.cookie.match(/OptanonConsent=([^;]*)/) || [])[1] || null,
    trackers : jar.filter((n) => /^(_ga|_gid|_gcl|_fbp|_ttp|_uet|_clck|__hs|hubspotutk|_hj)/.test(n)),
  };
};
