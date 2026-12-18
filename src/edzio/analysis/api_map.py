# src/edzio/analysis/api_map.py: public API documentation mapped to product capabilities (BRO-282). Each capability
# lists what it needs as patterns ("needs"); a doc page backs a need when its text matches, and the sentence that
# matches is kept as the quote. covered: every need is backed; partial: some are; missing: none. Missing means the
# public docs don't show it, never that the platform lacks it. Endpoints ("GET /v1/…") and event names
# (UPPER_SNAKE) are listed per page, so a reader can check the map against the docs.
from __future__ import annotations

import re

ENDPOINT = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/[\w/{}:.-]+")
EVENT = re.compile(r"\b[A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+\b")
SENT = re.compile(r"(?<=[.!?])\s+|\n+")


def inventory(text: str) -> dict:
    """The endpoints and UPPER_SNAKE names a doc page states, each once, in order of appearance."""
    return {"endpoints": list(dict.fromkeys(m.group(0) for m in ENDPOINT.finditer(text))),
            "events": list(dict.fromkeys(EVENT.findall(text)))}


def _quote(text: str, rx: re.Pattern) -> str | None:
    return next((s.strip() for s in SENT.split(text) if rx.search(s)), None)


def map_capabilities(pages: list[dict], capabilities: dict[str, dict]) -> list[dict]:
    """pages: [{url, text}]; capabilities: name → {"needs": {need: regex}}. One row per capability with its state
    and, per need, the first page and sentence that back it (None when no page does)."""
    rows = []
    for cap, spec in capabilities.items():
        needs = {}
        for need, pattern in spec["needs"].items():
            rx = re.compile(pattern, re.IGNORECASE)
            hit = next(({"url": p["url"], "quote": q} for p in pages if (q := _quote(p["text"], rx))), None)
            needs[need] = hit
        backed = sum(v is not None for v in needs.values())
        state = "covered" if backed == len(needs) else "partial" if backed else "missing"
        rows.append({"capability": cap, "state": state, "needs": needs})
    return rows
