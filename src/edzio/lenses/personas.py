# src/edzio/lenses/personas.py: shopper personas as (H, D, U, M) tuples, after ACHERON
# personas v1 (BRO-200). Archetypes built from public data; values are judgment ranges, not measurements.
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

RANGES = ("category_knowledge", "digital_literacy", "price_sensitivity", "jargon_tolerance",
          "social_proof", "risk_aversion")
DEFAULT = {"jargon_tolerance": [3, 6], "social_proof": [4, 7], "risk_aversion": [4, 7]}


@dataclass
class Persona:
    id: str
    name: dict
    H: dict
    D: dict = field(default_factory=dict)
    U: dict = field(default_factory=dict)
    M: dict = field(default_factory=dict)
    sources: list = field(default_factory=list)
    origin: str = "synthetic"

    def __post_init__(self):
        for k in RANGES:
            lo, hi = self.H.get(k, DEFAULT.get(k, [5, 5]))
            if not 0 <= lo <= hi <= 10:
                raise ValueError(f"{self.id}: H.{k} must be a [low, high] range in 0–10")
        if self.D:
            total = sum(self.D.values())
            if abs(total - 1) > 1e-6:
                raise ValueError(f"{self.id}: D must sum to 1 (got {total:.3f})")
        if self.origin != "synthetic":
            raise ValueError("personas are synthetic by definition")

    @classmethod
    def from_dict(cls, d: dict) -> "Persona":
        return cls(**{k: d[k] for k in ("id", "name", "H", "D", "U", "M", "sources", "origin") if k in d})

    def sample(self, rng: np.random.Generator) -> dict:
        """One draw of the human parameters inside their judgment ranges."""
        out = {k: float(rng.uniform(*self.H.get(k, DEFAULT.get(k, [5, 5])))) for k in RANGES}
        lo, hi = self.H.get("time_budget_min", [10, 30])
        out["time_budget_min"] = float(rng.uniform(lo, hi))
        out["regulatory_focus"] = self.H.get("regulatory_focus", "prevention")
        out["decision_rule"] = self.H.get("decision_rule", "compensatory")
        return out

    def mean(self) -> dict:
        out = {k: float(np.mean(self.H.get(k, DEFAULT.get(k, [5, 5])))) for k in RANGES}
        out["time_budget_min"] = float(np.mean(self.H.get("time_budget_min", [10, 30])))
        out["regulatory_focus"] = self.H.get("regulatory_focus", "prevention")
        out["decision_rule"] = self.H.get("decision_rule", "compensatory")
        return out
