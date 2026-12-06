# src/edzio/analysis/findings.py: one builder for finding records (findings.schema.json), shared
# by every study (BRO-207 cleanup; was two copies in the euro scripts). Severity is the rounded mean of the lenses'
# votes, EII uses the ordinal form (ACHERON § 11.4), and an unresolved adversary challenge keeps a finding out of
# fix-now (referee.lane_with_challenges).
from __future__ import annotations

from edzio.lenses import referee


def build(id: str, title: dict, *, site: str, page: str, template: str, heuristics: list, votes: dict,
          recommendation: dict, hypothesis: dict, adversary: list, provenance: dict, effort: str = "M",
          evidence: list | None = None, mechanisms: list | None = None, checklist: list | None = None,
          sensitivity: float | None = None, viewport: str = "desktop") -> dict:
    cast = [v for v in votes.values() if v is not None]
    if not cast:
        raise ValueError(f"{id}: no votes")
    e = referee.eii(votes, sensitivity=sensitivity, scale="ordinal")
    sev = round(sum(cast) / len(cast))
    rec = {"id": id, "title": title, "site": site, "page": page, "viewport": viewport, "template": template,
           "heuristics": heuristics, **({"checklist": checklist} if checklist is not None else {}), "severity": sev, "effort": effort, "evidence": evidence or [],
           "recommendation": recommendation, "hypothesis": hypothesis, "mechanisms": mechanisms or [], "votes": votes,
           "divergence": referee.divergence(votes) or 0.0, "eii": e,
           "state": "nominal" if referee.lane_with_challenges(e["value"], sev, adversary) == "fix_now" else "active",
           "adversary": adversary, "provenance": provenance}
    return rec
