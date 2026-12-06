# src/edzio/lenses/trading_decalogue.py: the Trading-Surface Decalogue as checks (BRO-232, BRO-234). The
# checks are about a broker's public pages, so unlike the design-system Decalogue a check may PASS, but only when its
# evidence is marked complete (it covers every page in scope) and shows no breach. A breach anywhere is FAIL; any
# other case, and a check without input, is UNKNOWN. Each rule reads only the evidence it is given.
from __future__ import annotations

from edzio import rubrics

CHECKS = {it["id"]: f"{it['label']}: {it['check']}" for it in rubrics.load("trading-decalogue")["items"]}


def _verdict(breaches: list[str], complete: bool, clean: str) -> tuple[str, str]:
    if breaches:
        return "FAIL", "; ".join(breaches)
    return ("PASS", clean) if complete else ("UNKNOWN", "no breach seen in the pages measured; scope not complete")


def _t1(ev):   # {pages: n, first_screen_fail: [urls], missing: [urls], complete}
    b = []
    if ev.get("missing"):
        b.append(f"no warning on {len(ev['missing'])} page(s): {', '.join(ev['missing'][:3])}")
    if ev.get("first_screen_fail"):
        b.append(f"below the first screen on {len(ev['first_screen_fail'])} page view(s)")
    return _verdict(b, ev.get("complete", False), f"on the first screen of all {ev.get('pages')} page views")


def _t2(ev):   # {views: n, size_fail: n, min_ratio, contrast_fail: n, complete}
    b = []
    if ev.get("size_fail"):
        b.append(f"smaller than body text on {ev['size_fail']} of {ev['views']} views (down to {ev.get('min_ratio')})")
    if ev.get("contrast_fail"):
        b.append(f"below WCAG contrast on {ev['contrast_fail']} views")
    return _verdict(b, ev.get("complete", False), "body size or larger and WCAG contrast on every view")


def _t3(ev):   # {accounts: {id: "STATED"|"UNKNOWN"}, unknown: {id: [parts]}}
    b = [f"{a}: {', '.join(ev.get('unknown', {}).get(a, [])) or 'a part'} not stated" for a, s in ev["accounts"].items()
         if s != "STATED"]
    return _verdict(b, True, "every account's example trade adds up from stated figures")


def _t4(ev):   # {steps: n, limit: 3}
    limit = ev.get("limit", 3)
    b = [f"{ev['steps']} steps to the typical spread"] if ev["steps"] > limit else []
    return _verdict(b, True, f"{ev['steps']} steps")


def _t5(ev):   # {figures_without_account: [str]}
    b = [f"no account type on: {'; '.join(ev['figures_without_account'])}"] if ev.get("figures_without_account") else []
    return _verdict(b, ev.get("complete", False), "every cost figure names its account")


def _t6(ev):   # {entities_differ: [str], builds: n, complete}
    b = [f"entities or languages differ: {'; '.join(ev['entities_differ'])}"] if ev.get("entities_differ") else []
    note = f"; {ev['builds']} front-end builds inside it, the same on every entity" if ev.get("builds", 1) > 1 else ""
    return _verdict(b, ev.get("complete", False), "entity and language sites share one token set and header" + note)


def _t7(ev):   # {jaccard: float, split_stated: bool}
    if ev.get("split_stated"):
        return "PASS", "the split is stated"
    j = ev.get("jaccard")
    if j is None:
        return "UNKNOWN", "no client-area tokens"
    return ("FAIL", f"client area shares {j:.0%} of the palette; split not stated") if j < 0.5 else \
        ("UNKNOWN", f"palette overlap {j:.0%}: shared or similar, not decidable from colours alone")


def _t8(ev):   # {axe_critical_shared: n, statement_linked: bool}
    b = []
    if ev.get("axe_critical_shared"):
        b.append(f"{ev['axe_critical_shared']} critical axe nodes in shared components")
    if ev.get("statement_linked") is False:
        b.append("no accessibility statement linked")
    return ("FAIL", "; ".join(b)) if b else ("UNKNOWN", "no breach seen; axe covers part of WCAG only")


def _t9(ev):   # {views: n, box_hidden: n, trackers_before_choice: [str], complete}
    b = []
    if ev.get("box_hidden"):
        b.append(f"consent box not shown on {ev['box_hidden']} of {ev['views']} first visits")
    if ev.get("trackers_before_choice"):
        b.append(f"set before any choice: {', '.join(ev['trackers_before_choice'])}")
    return _verdict(b, ev.get("complete", False), "a choice shown and nothing set before it")


RULES = {"T1": _t1, "T2": _t2, "T3": _t3, "T4": _t4, "T5": _t5, "T6": _t6, "T7": _t7, "T8": _t8, "T9": _t9}


def evaluate(evidence: dict | None = None) -> list[dict]:
    """One state per check: PASS (complete evidence, no breach), FAIL with its reason, or UNKNOWN."""
    evidence = evidence or {}
    out = []
    for cid, label in CHECKS.items():
        rule, ev = RULES.get(cid), evidence.get(cid)
        state, why = rule(ev) if rule and ev else ("UNKNOWN", "no evidence given")
        out.append({"id": cid, "check": label, "state": state, "why": why})
    return out
