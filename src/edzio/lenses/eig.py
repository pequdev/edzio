# src/edzio/lenses/eig.py: expected information gain and the acquisition objective after
# ACHERON § 4.1.4 and § 6.1.3 (BRO-200): rank research activities by G(a) = cost + risk − EIG.
"""A research method is modelled as a test of a binary hypothesis with a
sensitivity P(positive | H true) and a specificity P(negative | H false). These
are declared assumptions per method. EIG = H(q) − E_o[H(q | o)] in bits."""
from __future__ import annotations

import math
from dataclasses import dataclass


def h2(p: float) -> float:
    return 0.0 if p <= 0 or p >= 1 else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def eig(prior: float, sensitivity: float, specificity: float) -> float:
    p_pos = sensitivity * prior + (1 - specificity) * (1 - prior)
    p_neg = 1 - p_pos
    post_pos = sensitivity * prior / p_pos if p_pos > 0 else prior
    post_neg = (1 - sensitivity) * prior / p_neg if p_neg > 0 else prior
    return max(0.0, h2(prior) - (p_pos * h2(post_pos) + p_neg * h2(post_neg)))


@dataclass
class Action:
    id: str
    method: str
    cost: float                 # person-days
    risk: float = 0.0           # 0–1, declared
    targets: dict = None        # hypothesis id -> (sensitivity, specificity)


def objective(action: Action, priors: dict, lam_cost: float = 0.1, lam_risk: float = 1.0,
              lam_info: float = 1.0) -> dict:
    gain = sum(eig(priors[h], se, sp) for h, (se, sp) in (action.targets or {}).items() if h in priors)
    g = lam_cost * action.cost + lam_risk * action.risk - lam_info * gain
    return {"id": action.id, "method": action.method, "eig_bits": round(gain, 4), "cost": action.cost,
            "risk": action.risk, "G": round(g, 4), "eig_per_day": round(gain / action.cost, 4) if action.cost else None}


def rank(actions: list[Action], priors: dict, **lam) -> list[dict]:
    return sorted((objective(a, priors, **lam) for a in actions), key=lambda r: r["G"])
