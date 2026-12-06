# src/edzio/lenses/ds_decalogue.py: the Design-System Decalogue as checks (BRO-218). Each check reads
# only the evidence it is given; with none it returns UNKNOWN. From public pages a check can FAIL (the evidence shows
# a breach) but never PASS: absence of a breach on a public page is not proof (ACHERON § 11.3).
from __future__ import annotations

from edzio import rubrics

# the rubric file is the source of the checks (BRO-219): rubrics/ds-decalogue.json
CHECKS = {it["id"]: f"{it['label']}: {it['check']}" for it in rubrics.load("ds-decalogue")["items"]}


def _d4(ev: dict) -> tuple[str, str] | None:
    pills = ev.get("pill_radii")
    variants = ev.get("variants")   # {kind: distinct fingerprints on one surface}
    if pills is None and variants is None:
        return None
    seen = "; ".join(f"{n} {k} fingerprints" for k, n in sorted((variants or {}).items()) if n > 1)
    if pills and len(pills) > 1:   # two values for one purpose: a breach
        return "FAIL", f"{len(pills)} pill radii ({', '.join(pills)})" + (f"; {seen}" if seen else "")
    # several markup variants may be designed (primary, secondary) or duplicates: markup cannot tell which
    return "UNKNOWN", (f"{seen}: designed variants or duplicates, not decidable from markup" if seen
                       else "no duplicate seen; not proof of uniqueness")


def _d8(ev: dict) -> tuple[str, str] | None:
    critical, statement = ev.get("axe_critical"), ev.get("statement_linked")
    if critical is None and statement is None:
        return None
    breaches = []
    if critical:
        breaches.append(f"{critical} critical axe nodes")
    if statement is False:
        breaches.append("no accessibility statement linked")
    return ("FAIL", "; ".join(breaches)) if breaches else ("UNKNOWN", "no breach seen; axe covers part of WCAG only")


RULES = {"D4": _d4, "D8": _d8}


def evaluate(evidence: dict | None = None) -> list[dict]:
    """One state per check: FAIL with its reason, or UNKNOWN. Never PASS from outside."""
    evidence = evidence or {}
    out = []
    for cid, label in CHECKS.items():
        rule, ev = RULES.get(cid), evidence.get(cid)
        got = rule(ev) if rule and ev else None
        state, why = got if got else ("UNKNOWN", "no evidence given")
        out.append({"id": cid, "check": label, "state": state, "why": why})
    return out
