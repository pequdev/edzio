# src/edzio/lenses/portal_decalogue.py: the enterprise portal Decalogue EP1–EP10 as checks (BRO-284; rubric
# rubrics/enterprise-portal-decalogue.json). Inputs are what a study observed on public pages: matrix cells
# ("pass", "fail", with a qualifier), the tasks its help pages document with how each is done, and an accessibility
# audit. Each check returns (verdict, detail); a check without its input is UNKNOWN, never PASS. FAIL means the
# public pages don't show it, never that the product lacks it.
from __future__ import annotations

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"
TASKS = ("provision", "assign", "monitor", "alert", "bill", "report", "secure", "change", "integrate")


def _shown(cell: str | None, allow: tuple[str, ...] = ()) -> bool | None:
    """A matrix cell as shown or not: "pass" is shown; "pass (q)" only when q is allowed; None stays None."""
    if cell is None:
        return None
    if cell == "pass":
        return True
    q = cell[cell.find("(") + 1:-1] if "(" in cell else ""
    return cell.startswith("pass") and any(a in q for a in allow)


def _either(cell_shown: bool | None, documented: bool | None, what: str):
    if cell_shown is None and documented is None:
        return UNKNOWN, f"{what}: no evidence collected"
    if cell_shown or documented:
        return PASS, f"{what}: " + ("shown on public pages" if cell_shown else "documented in help")
    return FAIL, f"{what}: not shown on the public pages read"


def evaluate(cells: dict[str, str] | None, tasks: dict[str, list[str]] | None, audit: dict | None) -> dict:
    """cells: matrix row → cell label; tasks: task → ["self-service" | "people" | "both" | "not said", …] per page,
    or None when no help pages were found; audit: {"pages": n, "serious": n} or None. Returns {EPn: (verdict, detail)}."""
    c = cells or {}
    cell = (lambda row: c.get(row)) if cells is not None else (lambda row: None)
    has = (lambda t: bool(tasks.get(t))) if tasks is not None else (lambda t: None)
    out = {}
    portal = cell("Portal or dashboard")
    out["EP1"] = (UNKNOWN, "no matrix") if portal is None else \
        (PASS, portal) if _shown(portal, ("public tour", "device security only")) else (FAIL, portal)
    if tasks is None:
        out["EP2"] = (UNKNOWN, "no public business help pages found")
        out["EP3"] = (UNKNOWN, "no public business help pages found")
    else:
        n = sum(bool(tasks.get(t)) for t in TASKS)
        out["EP2"] = (PASS if n >= 5 else FAIL, f"{n} of {len(TASKS)} tasks documented")
        # people-only unless a page shows an explicit alternative: "not said" is no evidence of one
        only_people = sorted(t for t, hows in tasks.items()
                             if "people" in hows and not any(h in ("self-service", "both") for h in hows))
        out["EP3"] = (FAIL, "only through people: " + ", ".join(only_people)) if only_people else \
            (PASS, "no task documented as people-only") if any(tasks.values()) else (UNKNOWN, "no task documented")
    out["EP4"] = _either(_shown(cell("Usage and spend alerts")), has("alert"), "alerts")
    out["EP5"] = _either(_shown(cell("Invoices, one invoice")), has("bill"), "billing")
    roles = [_shown(cell(r), ("release notes",)) for r in ("User roles", "Single sign-on")]
    out["EP6"] = _either(None if all(r is None for r in roles) else any(roles), has("secure"), "roles or SSO")
    out["EP7"] = _either(_shown(cell("API for customers")), has("integrate"), "customer API")
    mdm = cell("MDM: Jamf and Intune")
    out["EP8"] = (UNKNOWN, "no matrix") if mdm is None else (PASS if _shown(mdm) else FAIL, mdm)
    price = cell("Public prices")
    out["EP9"] = (UNKNOWN, "no matrix") if price is None else (PASS if _shown(price) else FAIL, price)
    out["EP10"] = (UNKNOWN, "pages not audited") if not audit or not audit.get("pages") else \
        (PASS, f"{audit['pages']} pages, no serious violation") if audit["serious"] == 0 else \
        (FAIL, f"serious violations on {audit['serious']} of {audit['pages']} pages")
    return out
