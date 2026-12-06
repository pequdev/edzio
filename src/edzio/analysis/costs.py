# src/edzio/analysis/costs.py: cost transparency (BRO-232, BRO-233). The total cost of one example trade,
# worked out only from what a broker's public, signed-out pages state. A part whose figure or unit is not published is
# UNKNOWN, and so is the total: the study never fills a gap with an assumption. The path to each figure is counted in
# steps (a page load, a scroll to a section, a pagination or a filter), as a visitor would take them.
from __future__ import annotations

UNITS = {"pip", "usd", "usd-per-lot", "points", "percent-per-year"}


def part(name: str, value: float | None, unit: str | None, source: str | None, note: str = "") -> dict:
    known = value is not None and unit in UNITS
    return {"name": name, "value": value, "unit": unit, "source": source, "note": note,
            "state": "STATED" if known else "UNKNOWN"}


def usd(p: dict, lots: float, pip_value: float, nights: int) -> float | None:
    """One part in US dollars for `lots` standard lots held `nights` nights, or None when it cannot be converted
    without an assumption."""
    if p["state"] != "STATED":
        return None
    if p["name"] == "spread" and p["unit"] == "pip":
        return p["value"] * pip_value * lots
    if p["name"] == "commission" and p["unit"] == "usd-per-lot":
        return p["value"] * lots * 2                      # per side: open and close
    if p["name"] == "swap" and p["unit"] == "usd" and nights:
        return -p["value"] * lots * nights                # a negative swap is a charge
    if p["name"] == "swap" and not nights:
        return 0.0
    return None


def total(trade: dict) -> dict:
    """The example trade's cost: each part in USD, and the total only when every part is known."""
    lots, pip_value, nights = trade["lots"], trade["pip_value"], trade["nights"]
    parts = [{**p, "usd": usd(p, lots, pip_value, nights)} for p in trade["parts"]]
    unknown = [p["name"] for p in parts if p["usd"] is None]
    value = None if unknown else round(sum(p["usd"] for p in parts), 2)
    return {"parts": parts, "total_usd": value, "unknown": unknown, "state": "UNKNOWN" if unknown else "STATED"}


def steps(path: list[dict]) -> int:
    """Steps a signed-out visitor takes to reach a figure; each path item is one action."""
    return len(path)
