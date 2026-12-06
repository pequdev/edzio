// src/edzio/capture/js/chrome_services.js: service signals on a shop's home page, read in the owner's
// Chrome (BRO-201): which offers the visible page mentions (0% installments, trade-in, click & collect…).
// A present flag means the page text mentions it; an absent flag is "not seen on the home page", never
// "not offered". Run through javascript_tool; returns a short JSON string.
/* eslint-disable no-unused-expressions, max-len */
(() => {
  const body = document.body ? document.body.innerText : "";
  const links = Array.from(document.querySelectorAll("a")).map((a) => `${a.textContent} ${a.getAttribute("href") || ""}`).join(" \n ");
  const text = `${body}\n${links}`;
  const S = {
    inst0    : /raty\s*0\s?%|0\s?%\s*rat|rrso\s*0/i,
    bnpl     : /paypo|odroczon|kup teraz,? zapłać później|twisto/i,
    tradein  : /odkup|trade[\s-]?in|wymień stary|skup sprzętu/i,
    install  : /wniesienie|montaż|instalacj/i,
    recycle  : /odbiór (zużytego|starego)|zużyty sprzęt/i,
    cnc      : /odbiór w sklepie|odbierz w sklepie|click\s*&?\s*collect|odbiór osobisty/i,
    sameday  : /dostawa (dziś|dzisiaj|w 90|w 2 ?h|tego samego dnia)|ekspresow|express/i,
    nextday  : /dostawa jutro|jutro u ciebie|dostawa w 24/i,
    freedel  : /darmowa dostawa/i,
    lockers  : /paczkomat|automat(y)? paczkow|inpost|orlen paczka|one box/i,
    protect  : /ochrona sprzętu|gwarancj[a-z]* (rozszerz|plus|\+)|ubezpieczeni/i,
    market   : /marketplace|sprzedawc(a|y) zewnętrzn|sprzedaje i wysyła|partnerzy handlowi/i,
    outlet   : /outlet|powystawow|odnowion|refurb/i,
    chat     : /\bczat\b|\bchat\b|asystent/i,
    app      : /aplikacj|app store|google play/i,
    loyalty  : /program lojalno|klub [a-z]+|\bpunkty\b|club/i,
    business : /dla firm|\bb2b\b|leasing/i,
    longret  : /(30|60|100|365) dni na zwrot|zwrot do (30|60|100) dni/i,
    compare  : /porównaj|porównywark/i,
    stores   : /sklepy stacjonarne|znajdź sklep|nasze sklepy|lista sklepów|salony/i,
    ai       : /\bAI\b|asystent zakup|sztuczn/i,
  };
  const flags = Object.fromEntries(Object.entries(S).map(([k, re]) => [k, re.test(text) ? 1 : 0]));

  return JSON.stringify({
    url     : window.location.href,
    title   : document.title.slice(0, 80),
    at      : new Date().toISOString(),
    blocked : /access denied|captcha|verify you are human|request blocked|zablokowan/i.test(body.slice(0, 1500)),
    flags,
  });
})();
