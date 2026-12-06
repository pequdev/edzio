# src/edzio/lenses/simulate.py: persona simulation after ACHERON pitch v2 § T.1–T.3
# (BRO-200): reaction tensor over journey steps with stop rules and Monte Carlo, translation tensor,
# frozen predictions and Brier scores. Judgments, not measurements: predictions are hypotheses.
"""Reaction tensor T[persona, step, state]. States on 0–10:

A attention, T trust, C desire, D anxiety (defensive activation), K intent,
F comprehension (fluency), R retellability.

A step's stimulus has 0–10 inputs: complexity, jargon, effort, price_shock,
trust_cues, reassurance, appeal, and time_min (minutes). The update rules are
transparent linear rules with the coefficients in COEF, so a reviewer can see and
change every assumption. Stop rules (pitch v2 § T.1 calibration anchor):
two consecutive steps with F <= 3, anxiety >= 8 with trust <= 3, attention <= 2,
or the time budget exhausted.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from edzio.lenses.personas import Persona

STATES = ("A", "T", "C", "D", "K", "F", "R")
STIMULI = ("complexity", "jargon", "effort", "price_shock", "trust_cues", "reassurance", "appeal")
COEF = {
    "jargon": 0.6, "complexity_f": 0.5, "carry": 0.6,
    "price": 0.6, "complexity_d": 0.3, "reassure_d": 0.5, "proof_d": 0.3,
    "trust_cue": 0.5, "anx_t": 0.25, "effort_a": 0.25, "appeal": 0.35,
    "stop_f": 3.0, "stop_d": 8.0, "stop_t": 3.0, "stop_a": 2.0,
}
START = {"A": 7.0, "T": 5.0, "C": 5.0, "D": 2.0, "K": 3.0, "F": 8.0, "R": 5.0}


def _c(x):
    return float(min(10.0, max(0.0, x)))


def step_states(prev: dict, s: dict, h: dict, k=COEF) -> dict:
    know = max(h["category_knowledge"], h["jargon_tolerance"]) / 10
    lit = h["digital_literacy"] / 10
    F = _c(10 - s.get("jargon", 0) * k["jargon"] * (1 - know) * 1.5 - s.get("complexity", 0) * k["complexity_f"] * (1 - lit) * 1.5)
    D = _c(prev["D"] * 0.5 + s.get("price_shock", 0) * k["price"] * h["price_sensitivity"] / 10
           + s.get("complexity", 0) * k["complexity_d"] * h["risk_aversion"] / 10
           + (3 if F <= 3 else 0) - s.get("reassurance", 0) * k["reassure_d"]
           - s.get("trust_cues", 0) * k["proof_d"] * h["social_proof"] / 10)
    T = _c(prev["T"] * k["carry"] + (1 - k["carry"]) * (s.get("trust_cues", 0) * (0.5 + h["social_proof"] / 20)
           + s.get("reassurance", 0) * k["trust_cue"]) * 1.4 - D * k["anx_t"])
    A = _c(prev["A"] * 0.75 + s.get("appeal", 0) * k["appeal"] - s.get("effort", 0) * k["effort_a"] * (1.2 - lit))
    C = _c(prev["C"] * 0.7 + s.get("appeal", 0) * 0.35 - D * 0.1)
    K = _c(prev["K"] * 0.6 + 0.4 * (C + T - D + 5) / 2)
    R = _c((F + s.get("appeal", 0)) / 2)
    return {"A": A, "T": T, "C": C, "D": D, "K": K, "F": F, "R": R}


def walk(steps: list[dict], h: dict, k=COEF) -> dict:
    """One persona draw through a journey. Returns states per step and where it stopped."""
    state, low_f, minutes, trace = dict(START), 0, 0.0, []
    for i, step in enumerate(steps):
        s = step.get("stimulus", {})
        state = step_states(state, s, h, k)
        minutes += s.get("time_min", 1.0)
        trace.append(state)
        low_f = low_f + 1 if state["F"] <= k["stop_f"] else 0
        reason = None
        if low_f >= 2:
            reason = "comprehension"
        elif state["D"] >= k["stop_d"] and state["T"] <= k["stop_t"]:
            reason = "anxiety"
        elif state["A"] <= k["stop_a"]:
            reason = "attention"
        elif minutes > h["time_budget_min"]:
            reason = "time"
        if reason:
            return {"trace": trace, "stopped_at": i, "reason": reason}
    return {"trace": trace, "stopped_at": None, "reason": None}


@dataclass
class Result:
    persona: str
    journey: str
    runs: int
    seed: int
    survival: list        # share still in the journey after each step
    drop_reasons: dict    # reason -> share of runs
    mean_states: list     # per step, mean of each state over runs that reached it
    completion: float


def monte_carlo(persona: Persona, journey: dict, runs: int = 2000, seed: int = 7,
                stimulus_noise: float = 0.75, k=COEF) -> Result:
    rng = np.random.default_rng(seed)
    steps = journey["steps"]
    n = len(steps)
    reached = np.zeros(n)
    sums = [dict.fromkeys(STATES, 0.0) for _ in range(n)]
    reasons: dict[str, int] = {}
    done = 0
    for _ in range(runs):
        h = persona.sample(rng)
        noisy = [{**st, "stimulus": {key: (_c(v + rng.normal(0, stimulus_noise)) if key in STIMULI else v)
                                     for key, v in st.get("stimulus", {}).items()}} for st in steps]
        out = walk(noisy, h, k)
        last = out["stopped_at"] if out["stopped_at"] is not None else n - 1
        for i, s in enumerate(out["trace"][: last + 1]):
            reached[i] += 1
            for key in STATES:
                sums[i][key] += s[key]
        if out["reason"]:
            reasons[out["reason"]] = reasons.get(out["reason"], 0) + 1
        else:
            done += 1
    survival, mean_states = [], []
    stopped_before = 0
    for i in range(n):
        stopped_here = reached[i] - (reached[i + 1] if i + 1 < n else done)
        stopped_before += stopped_here
        survival.append(round(1 - stopped_before / runs, 4))
        mean_states.append({key: round(sums[i][key] / reached[i], 2) if reached[i] else None for key in STATES})
    return Result(persona.id, journey["id"], runs, seed, survival,
                  {r: round(c / runs, 4) for r, c in sorted(reasons.items())}, mean_states, round(done / runs, 4))


# Translation tensor L[persona, concept, rung] (pitch v2 § T.3)
RUNGS = ("outcome", "analogy", "name", "mechanism")


def fluency(h: dict, difficulty: list[float]) -> list[float]:
    """difficulty: 0–10 per rung. Capacity: literacy for outcome and analogy, jargon tolerance for
    the name, category knowledge for the mechanism."""
    cap = [h["digital_literacy"], h["digital_literacy"], h["jargon_tolerance"], h["category_knowledge"]]
    return [round(_c(10 - d * (1 - c / 10) * 1.2), 1) for d, c in zip(difficulty, cap)]


def stop_rung(values: list[float], threshold: float = 6.0) -> str | None:
    """Deepest rung whose fluency stays at the threshold or above."""
    ok = [i for i, v in enumerate(values) if v >= threshold]
    return RUNGS[max(ok)] if ok else None


# Validation (§ 3.4, App. B): freeze before real tests, score afterwards
def freeze(predictions: dict, path: Path) -> str:
    body = json.dumps(predictions, sort_keys=True, ensure_ascii=False, indent=2)
    digest = "sha256:" + hashlib.sha256(body.encode()).hexdigest()
    Path(path).write_text(json.dumps({"frozen": digest, "predictions": predictions}, ensure_ascii=False, indent=2))
    return digest


def brier(predicted: list[float], observed: list[int]) -> float:
    p, o = np.asarray(predicted, float), np.asarray(observed, float)
    return float(np.mean((p - o) ** 2))
