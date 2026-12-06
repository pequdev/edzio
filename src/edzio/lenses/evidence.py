# src/edzio/lenses/evidence.py: the hypothesis ledger after ACHERON § 3.2.2, § 6.2.3 and
# Appendix D.10 (BRO-200): prior odds, likelihood ratios, log-odds, and source families counted once.
"""A likelihood ratio measures relative support for two stated propositions; it is
not the probability of either. Evidence from one source family (a press release
and its reprints, one capture read by three lenses) counts once: the family
contributes its single strongest ratio."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from rapidfuzz import fuzz

from edzio.lenses.maths import sigmoid


@dataclass
class Hypothesis:
    id: str
    statement: dict
    prior_odds: float = 1.0
    evidence: list = field(default_factory=list)

    def add(self, ref: str, source_family: str, likelihood_ratio: float, basis: str = ""):
        if likelihood_ratio <= 0:
            raise ValueError("likelihood ratio must be > 0")
        self.evidence.append({"ref": ref, "source_family": source_family, "likelihood_ratio": likelihood_ratio,
                              "basis": basis})

    def per_family(self) -> dict:
        best: dict[str, float] = {}
        for e in self.evidence:
            lr = math.log(e["likelihood_ratio"])
            fam = e["source_family"]
            if fam not in best or abs(lr) > abs(best[fam]):
                best[fam] = lr
        return best

    @property
    def log_odds(self) -> float:
        return math.log(self.prior_odds) + sum(self.per_family().values())

    @property
    def probability(self) -> float:
        return sigmoid(self.log_odds)

    def to_dict(self) -> dict:
        return {"id": self.id, "statement": self.statement, "prior_odds": self.prior_odds,
                "evidence": self.evidence, "log_odds": round(self.log_odds, 4),
                "probability": round(self.probability, 4)}


def families(texts: list[str], threshold: float = 85.0) -> list[int]:
    """Groups near-identical texts (a press release and its reprints) into family numbers."""
    fam: list[int] = []
    reps: list[str] = []
    for t in texts:
        for i, r in enumerate(reps):
            if fuzz.token_set_ratio(t, r) >= threshold:
                fam.append(i)
                break
        else:
            reps.append(t)
            fam.append(len(reps) - 1)
    return fam


def independent_count(families_of_sources: list[str]) -> int:
    return len(set(families_of_sources))
