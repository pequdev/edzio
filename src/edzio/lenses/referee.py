# src/edzio/lenses/referee.py: the referee after ACHERON § 5.2, § 10.2, § 11.2, § 11.4
# and § 12 (BRO-200): severity vote distributions, lens divergence, the Epistemic Indeterminacy Index,
# rank stability under perturbation (Kendall tau), finding states and the similarity kernel K_AB.
from __future__ import annotations

import math
import warnings
from typing import Callable

import numpy as np
from scipy.stats import kendalltau

from edzio.lenses.achiral import perturb
from edzio.lenses.maths import normalised_divergence, normalised_entropy

LEVELS = 5  # Nielsen severity 0–4


def vote_distribution(votes: dict, smoothing: float = 0.0) -> list[float] | None:
    """Votes {lens: severity or None}; abstentions (None) are left out. None if nobody voted."""
    cast = [v for v in votes.values() if v is not None]
    if not cast:
        return None
    q = np.full(LEVELS, smoothing, dtype=float)
    for v in cast:
        q[int(v)] += 1
    return (q / q.sum()).tolist()


def one_hot(severity: int) -> list[float]:
    q = [0.0] * LEVELS
    q[int(severity)] = 1.0
    return q


def divergence(votes: dict) -> float | None:
    """j: normalised Jensen–Shannon divergence between the lenses' (one-hot) severity votes."""
    dists = [one_hot(v) for v in votes.values() if v is not None]
    return round(normalised_divergence(dists), 4) if len(dists) > 1 else None


def soft(severity: int, spread: float = 0.2) -> list[float]:
    """Ordinal vote: most mass on the level, some on its neighbours (declared kernel)."""
    q = [0.0] * LEVELS
    q[int(severity)] = 1 - 2 * spread
    for n in (int(severity) - 1, int(severity) + 1):
        if 0 <= n < LEVELS:
            q[n] += spread
        else:
            q[int(severity)] += spread
    return q


def eii(votes: dict | None = None, sensitivity: float | None = None, required=("h", "a", "j"),
        scale: str = "nominal") -> dict:
    """EII = max(h, a, t, j) over the available components (§ 11.4). A required component that is
    unavailable becomes a flag, never a zero. Triage score, not a probability.

    scale="ordinal" (declared adaptation for Nielsen severity 0–4): h and a are replaced by d, the standard
    deviation of the votes divided by its maximum on the scale (2), and j uses soft ordinal votes, so a
    one-level split counts as partial agreement."""
    comp: dict[str, float | str] = {}
    flags = []
    cast = [v for v in (votes or {}).values() if v is not None]
    if scale == "ordinal":
        required = tuple("d" if c in ("h", "a") else c for c in required)
        required = tuple(dict.fromkeys(required))
        if cast:
            comp["d"] = round(float(np.std(cast)) / 2, 4)
        j = round(normalised_divergence([soft(v) for v in cast]), 4) if len(cast) > 1 else None
    else:
        q = vote_distribution(votes or {})
        if q is not None:
            comp["h"] = round(normalised_entropy(q), 4)
            comp["a"] = round(1 - max(q), 4)
        j = divergence(votes or {}) if votes else None
    if j is not None:
        comp["j"] = j
    if sensitivity is not None:
        comp["t"] = round(float(sensitivity), 4)
    for c in required:
        if c not in comp:
            comp[c] = "unavailable"
            flags.append(f"{c}_unavailable")
    numeric = [v for v in comp.values() if isinstance(v, float)]
    return {"value": round(max(numeric), 4) if numeric else 1.0, "components": comp, "flags": flags}


def lane(eii_value: float, severity: float, fix_below: float = 0.34, park_severity: float = 1.0) -> str:
    if severity <= park_severity:
        return "park"
    return "fix_now" if eii_value < fix_below else "validate_first"


def lane_with_challenges(eii_value: float, severity: float, adversary: list | None = None, **kw) -> str:
    """lane(), plus: an adversary challenge left unresolved (e.g. Asmodeus' business case) keeps a finding out of
    fix_now, because the open question is for the team or for users, not for the reviewer."""
    base = lane(eii_value, severity, **kw)
    if base == "fix_now" and any(a.get("outcome") == "unresolved" for a in adversary or []):
        return "validate_first"
    return base


def rank_stability(score: Callable[[np.ndarray], np.ndarray], inputs: np.ndarray, runs: int = 500,
                   sigma: float = 0.75, low: float = 0, high: float = 10, seed: int = 11) -> dict:
    """T_U-style sensitivity of a ranking (§ 11.2): perturb the inputs, recompute the scores, compare
    ranks with Kendall tau. Returns the mean tau and, per item, how often its rank moved by more than one.
    A bounded search: a lower bound on instability, not a robustness certificate."""
    rng = np.random.default_rng(seed)
    base = score(inputs)
    base_rank = (-base).argsort().argsort()
    taus, moved = [], np.zeros(len(base))
    for _ in range(runs):
        s = score(perturb(inputs, rng, sigma, low, high))
        r = (-s).argsort().argsort()
        taus.append(kendalltau(base_rank, r).statistic)
        moved += np.abs(r - base_rank) > 1
    taus = np.nan_to_num(np.asarray(taus, dtype=float), nan=1.0)
    return {"tau_mean": round(float(taus.mean()), 4), "tau_p05": round(float(np.quantile(taus, 0.05)), 4),
            "moved_share": (moved / runs).round(4).tolist(), "runs": runs, "sigma": sigma}


def sobol(model: Callable[[np.ndarray], np.ndarray], names: list[str], bounds: list[list[float]], n: int = 1024,
          seed: int = 11) -> dict:
    """Variance-based sensitivity (Sobol, Saltelli sampling via SALib; TKF_30 next to § 11.2): which declared
    assumption drives a scalar output. `model` maps an (N, k) array of inputs to N outputs. S1 is the share of the
    output variance an input explains alone, ST the share including its interactions; ST − S1 is interaction.
    n is the base sample (a power of two); the cost is n·(k + 2) model runs. Indices carry 95% bootstrap halves."""
    from SALib.analyze import sobol as analyze
    from SALib.sample import sobol as sample

    problem = {"num_vars": len(names), "names": list(names), "bounds": [list(map(float, b)) for b in bounds]}
    with warnings.catch_warnings():   # SALib 1.5 calls pd.unique on a list (pandas FutureWarning)
        warnings.simplefilter("ignore", FutureWarning)
        x = sample.sample(problem, n, calc_second_order=False, seed=seed)
    y = np.asarray(model(x), dtype=float)
    if np.allclose(y, y[0]):   # a constant output has no variance to share out
        zero = {"S1": 0.0, "S1_conf": 0.0, "ST": 0.0, "ST_conf": 0.0}
        return {"indices": {k: dict(zero) for k in names}, "n": n, "runs": len(y), "variance": 0.0}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        si = analyze.analyze(problem, y, calc_second_order=False, seed=seed)
    r = lambda v: round(float(v), 4)  # noqa: E731
    return {"indices": {k: {"S1": r(si["S1"][i]), "S1_conf": r(si["S1_conf"][i]), "ST": r(si["ST"][i]),
                            "ST_conf": r(si["ST_conf"][i])} for i, k in enumerate(names)},
            "n": n, "runs": len(y), "variance": r(np.var(y))}


def sensitivity_from_moved(moved_share: float) -> float:
    """t for EII: the share of perturbed runs in which an item's rank moved by more than one."""
    return float(moved_share)


# Finding lifecycle after the controller of § 12 (reference table from the verification script)
def controller(state, *, stop=False, exhausted=False, fatal=False, ready=False, auto=False,
               action=False, complete=False):
    s = state.upper()
    if s in ("COMMITTED", "HALTED"):
        return s.lower(), "absorbing"
    if stop:
        return "halted", "g0"
    if s == "ESCALATED":
        return "escalated", "await_human"
    if exhausted:
        return "escalated", "g5_budget"
    if fatal:
        return "escalated", "g6"
    if s == "NOMINAL" and ready and auto:
        return "committed", "g2"
    if s == "NOMINAL" and ready:
        return "escalated", "g6_review"
    if s == "NOMINAL" and action:
        return "active", "g1"
    if s == "ACTIVE" and complete:
        return "nominal", "g4"
    if s == "ACTIVE" and action:
        return "active", "g3"
    return "escalated", "g5"


def kernel(t_a: float, t_b: float, e_a: np.ndarray, e_b: np.ndarray, sigma_t: float = 1.0,
           sigma_e: float = 1.0) -> float:
    """K_AB (§ 5.2.2): a ranking score for affinity, combining stage distance and text embeddings."""
    ea = e_a / (np.linalg.norm(e_a) or 1)
    eb = e_b / (np.linalg.norm(e_b) or 1)
    return math.exp(-((t_a - t_b) ** 2) / (2 * sigma_t ** 2)) * math.exp(-float(np.sum((ea - eb) ** 2)) / (2 * sigma_e ** 2))
