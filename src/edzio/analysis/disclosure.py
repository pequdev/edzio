# src/edzio/analysis/disclosure.py: the risk warning, judged (BRO-232). Reads what capture/js/disclosure.js
# measured on a rendered page and returns one verdict per check: PASS, FAIL or UNKNOWN. A missing measurement is
# UNKNOWN, never PASS (ACHERON § 12). The checks are the study's, not a regulator's: present, a dated loss figure,
# readable on the first screen (or pinned), at least the body text size, and WCAG 2.2 contrast (1.4.3).
from __future__ import annotations

import re

RGB = re.compile(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+))?\s*\)")
CHECKS = ("present", "loss_figure", "first_screen", "size", "contrast")


def rgb(css: str | None) -> tuple[float, float, float] | None:
    m = RGB.match(css or "")
    return tuple(float(x) for x in m.groups()[:3]) if m else None


def luminance(c: tuple[float, float, float]) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg: str | None, bg: str | None) -> float | None:
    a, b = rgb(fg), rgb(bg)
    if a is None or b is None:
        return None
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _large(hit: dict) -> bool:
    """WCAG large text: 24 px, or 18.66 px bold."""
    return hit["font_size"] >= 24 or (hit["font_size"] >= 18.66 and hit["font_weight"] >= 700)


def best(measure: dict | None) -> dict | None:
    """The warning a visitor is most likely to read: visible, then highest on the page."""
    hits = [h for h in (measure or {}).get("hits", []) if h.get("visible")]
    return min(hits, key=lambda h: (h["pinned"] is None, h["top"])) if hits else None


def assess(measure: dict | None) -> dict:
    """One verdict per check for one page and viewport, with the values behind it."""
    if not measure:
        return {"checks": {c: "UNKNOWN" for c in CHECKS}, "values": {}}
    hit = best(measure)
    if hit is None:
        state = "FAIL" if "hits" in measure else "UNKNOWN"
        return {"checks": {"present": state, **{c: "UNKNOWN" for c in CHECKS[1:]}}, "values": {"hits": 0}}
    vh = (measure.get("viewport") or {}).get("height")
    body = measure.get("body_font_size")
    ratio = contrast(hit["color"], hit["background"])
    need = 3.0 if _large(hit) else 4.5
    checks = {
        "present": "PASS",
        "loss_figure": "PASS" if hit.get("loss") else "FAIL",
        "first_screen": ("PASS" if hit["pinned"] or hit["top"] + hit["height"] <= vh else "FAIL") if vh else "UNKNOWN",
        "size": ("PASS" if hit["font_size"] >= body else "FAIL") if body else "UNKNOWN",
        "contrast": ("PASS" if ratio >= need else "FAIL") if ratio is not None else "UNKNOWN",
    }
    values = {"loss": hit.get("loss"), "top": hit["top"], "pinned": hit["pinned"], "font_size": hit["font_size"],
              "body_font_size": body, "size_ratio": round(hit["font_size"] / body, 2) if body else None,
              "contrast": ratio, "contrast_needed": need, "viewport_height": vh, "hits": len(measure["hits"]),
              "text": hit["text"]}
    return {"checks": checks, "values": values}
