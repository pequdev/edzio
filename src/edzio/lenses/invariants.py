# src/edzio/lenses/invariants.py: the shop's Decalogue after ACHERON § 11.3 (BRO-200):
# typed consistency and compliance checks over records that cannot all be true. A check without its
# input returns UNKNOWN, never PASS; for system-level checks UNKNOWN counts as a failure.
"""Compliance checks report observations, not legal conclusions."""
from __future__ import annotations

import datetime as dt
from dataclasses import asdict, dataclass, field

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"
INVARIANTS = {
    "D1": "Temporal: promises and validity dates are feasible",
    "D2": "Quantity: prices and totals add up",
    "D4": "Identity: one product has one set of facts across pages",
    "D8": "Statutory: required information is shown",
    "D10": "Dependence: sources are not counted twice",
}


@dataclass
class Check:
    id: str
    invariant: str
    status: str
    detail: str
    level: str = "object"           # object or system
    evidence: dict = field(default_factory=dict)

    @property
    def failing(self) -> bool:
        return self.status == FAIL or (self.level == "system" and self.status == UNKNOWN)


def _missing(*values) -> bool:
    return any(v is None for v in values)


def price_consistency(prices: dict, tolerance: float = 0.01, id: str = "price") -> Check:
    """prices: {"listing": 1999.0, "product": 1999.0, "cart": None, "json_ld": 1999.0}."""
    known = {k: v for k, v in prices.items() if v is not None}
    if len(known) < 2:
        return Check(id, "D2", UNKNOWN, "fewer than two prices captured", evidence=prices)
    spread = max(known.values()) - min(known.values())
    ok = spread <= tolerance * max(known.values())
    missing = [k for k, v in prices.items() if v is None]
    detail = "prices agree" if ok else f"prices differ by {spread:.2f}"
    if missing:
        detail += f"; not captured: {', '.join(missing)}"
    return Check(id, "D2", PASS if ok and not missing else (FAIL if not ok else UNKNOWN), detail, evidence=prices)


def omnibus(price: float | None, discount_pct_shown: float | None, lowest_30d: float | None,
            tolerance_pct: float = 1.0, id: str = "omnibus") -> Check:
    """EU Omnibus directive (in Polish law since 1 January 2023): a shown discount is computed against
    the lowest price of the last 30 days."""
    ev = {"price": price, "discount_pct_shown": discount_pct_shown, "lowest_30d": lowest_30d}
    if discount_pct_shown is None:
        return Check(id, "D8", PASS, "no discount shown", evidence=ev)
    if _missing(price, lowest_30d):
        return Check(id, "D8", UNKNOWN, "discount shown but the 30-day lowest price was not captured", evidence=ev)
    real = (lowest_30d - price) / lowest_30d * 100
    ok = abs(real - discount_pct_shown) <= tolerance_pct
    return Check(id, "D8", PASS if ok else FAIL,
                 f"shown {discount_pct_shown:.0f}%, against the 30-day lowest price {real:.1f}%", evidence=ev)


def installments(price: float | None, months: int | None, monthly: float | None,
                 apr_zero_claimed: bool = True, total: float | None = None, id: str = "installments") -> Check:
    ev = {"price": price, "months": months, "monthly": monthly, "total": total, "apr_zero_claimed": apr_zero_claimed}
    if _missing(price, months, monthly):
        return Check(id, "D2", UNKNOWN, "installment terms not fully captured", evidence=ev)
    paid = total if total is not None else monthly * months
    if apr_zero_claimed:
        ok = abs(paid - price) <= max(1.0, 0.005 * price)
        return Check(id, "D2", PASS if ok else FAIL, f"{months} × {monthly:.2f} = {paid:.2f} against price {price:.2f}",
                     evidence=ev)
    return Check(id, "D2", PASS, "no 0% claim; cost shown separately", evidence=ev)


def delivery_promise(promised: dt.date | None, ordered_at: dt.datetime | None, cutoff: dt.time | None,
                     min_business_days: int = 1, id: str = "delivery") -> Check:
    ev = {"promised": str(promised), "ordered_at": str(ordered_at), "cutoff": str(cutoff)}
    if _missing(promised, ordered_at, cutoff):
        return Check(id, "D1", UNKNOWN, "promise, order time or cut-off not captured", evidence=ev)
    day = ordered_at.date()
    if ordered_at.time() > cutoff:
        day += dt.timedelta(days=1)
    added = 0
    while added < min_business_days:
        day += dt.timedelta(days=1)
        if day.weekday() < 5:
            added += 1
    ok = promised >= day
    return Check(id, "D1", PASS if ok else FAIL, f"earliest feasible {day}, promised {promised}", evidence=ev)


def same_facts(attribute: str, values: dict, id: str | None = None) -> Check:
    """One attribute across pages or sources: {"product": "55", "json_ld": "55", "listing": "50"}."""
    known = {k: str(v).strip().lower() for k, v in values.items() if v is not None}
    cid = id or f"facts:{attribute}"
    if len(known) < 2:
        return Check(cid, "D4", UNKNOWN, f"{attribute}: fewer than two sources captured", evidence=values)
    ok = len(set(known.values())) == 1
    return Check(cid, "D4", PASS if ok else FAIL, f"{attribute}: {'consistent' if ok else 'conflicting values'}",
                 evidence=values)


def required_info(fields: dict, id: str = "required") -> Check:
    """fields: {"energy_label": True, "gpsr_manufacturer": None, "returns_14_days": True}; None = not checked.
    System-level: UNKNOWN is a failure."""
    absent = [k for k, v in fields.items() if v is False]
    unknown = [k for k, v in fields.items() if v is None]
    if absent:
        return Check(id, "D8", FAIL, f"not shown: {', '.join(absent)}", level="system", evidence=fields)
    if unknown:
        return Check(id, "D8", UNKNOWN, f"not checked: {', '.join(unknown)}", level="system", evidence=fields)
    return Check(id, "D8", PASS, "all required information shown", level="system", evidence=fields)


def report(checks: list[Check]) -> dict:
    counts = {s: sum(c.status == s for c in checks) for s in (PASS, FAIL, UNKNOWN)}
    return {"counts": counts, "failing": [c.id for c in checks if c.failing], "checks": [asdict(c) for c in checks]}
