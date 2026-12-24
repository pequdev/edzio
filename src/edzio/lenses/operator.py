# src/edzio/lenses/operator.py: operator decision log and intuition weight (edzio#9), after ACHERON v17
# § 10.8 (first judgement kept, departures measured from it) and § 12.4 (decision records), with the
# conditions for intuitive expertise of Kahneman and Klein (2009). A planning aid, not a score of a person.
"""Operator lens.

A decision record keeps the operator's first judgement unchanged, the model's proposal, the final
decision and, later, the outcome. Overrides are counted against the model proposal; departures
against the first judgement.

The operator weight is

    w = v * max(0, 2 * E[theta] - 1)

where theta is the hit rate with a Beta(a, b) prior updated by scored outcomes, retrospective
accounts counting `retro` (default 0.5) of a prospective one, and v in [0, 1] is the validity of
the environment for intuition: the geometric mean of regularity, feedback speed and practice
(Kahneman and Klein 2009). A 50% hit rate gives no weight; an environment with no feedback gives
no weight, whatever the track record.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

import numpy as np

SCORES = ("hit", "miss")
# Fields fixed when a record is made: only the decision, outcome and score may be added later (R-005).
KEPT = ("date", "first_judgement", "model_proposal", "expected", "check_date", "p", "retrospective", "words")
# Added later, then fixed: None may become a value once, a value never changes (R-005 rerun, D-034).
ONCE = ("decision", "outcome", "score")


@dataclass(frozen=True)
class Decision:
    id: str
    date: str
    first_judgement: str
    decision: str | None              # None while the record waits for the decision
    model_proposal: str | None = None
    expected: str | None = None
    check_date: str | None = None
    outcome: str | None = None
    score: str | None = None          # "hit", "miss" or None (pending, unscored)
    p: float | None = None            # stated probability of a hit, if one was given in advance
    retrospective: bool = False
    words: str | None = None          # the operator's own words, verbatim
    tags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def override(self) -> bool | None:
        """True when the decision departs from the model's proposal; None without a proposal or a decision yet."""
        return None if None in (self.model_proposal, self.decision) else self.decision.strip() != self.model_proposal.strip()

    @property
    def departure(self) -> bool | None:
        """True when the decision departs from the operator's own first judgement; None before the decision."""
        return None if self.decision is None else self.decision.strip() != self.first_judgement.strip()


class Log:
    """An append-only decision log: a record can gain an outcome, never a new first judgement."""

    def __init__(self, items=()):
        self._d: dict[str, Decision] = {}
        for x in items:
            self.add(x)

    def add(self, d: Decision) -> Decision:
        if d.score not in (None, *SCORES):
            raise ValueError(f"{d.id}: score must be hit, miss or None")
        if d.p is not None and not 0.0 <= d.p <= 1.0:
            raise ValueError(f"{d.id}: p must be in [0, 1]")
        old = self._d.get(d.id)
        if old is not None:
            for f in KEPT:
                if getattr(old, f) != getattr(d, f):
                    raise ValueError(f"{d.id}: {f} is kept unchanged once recorded (ACHERON v17 § 10.8)")
            for f in ONCE:
                if getattr(old, f) is not None and getattr(old, f) != getattr(d, f):
                    raise ValueError(f"{d.id}: {f} is written once; it was {getattr(old, f)!r}")
        self._d[d.id] = d
        return d

    def score(self, id: str, outcome: str, score: str) -> Decision:
        return self.add(replace(self._d[id], outcome=outcome, score=score))

    def __iter__(self):
        return iter(self._d.values())

    def __len__(self):
        return len(self._d)


def validity(regularity: float, feedback: float, practice: float) -> float:
    """Validity of the environment for intuition, each input in [0, 1]; geometric mean."""
    xs = np.clip([regularity, feedback, practice], 0.0, 1.0)
    return float(np.prod(xs) ** (1 / 3))


def weight(log, v: float, prior=(1.0, 1.0), retro: float = 0.5, draws: int = 20000, seed: int = 0) -> dict:
    """Operator weight from the track record and the environment's validity, with a 90% interval."""
    a, b = prior
    n_pro = n_retro = 0
    for d in log:
        if d.score not in SCORES:
            continue
        k = retro if d.retrospective else 1.0
        n_retro += d.retrospective
        n_pro += not d.retrospective
        if d.score == "hit":
            a += k
        else:
            b += k
    theta = np.random.default_rng(seed).beta(a, b, draws)
    w = v * np.maximum(0.0, 2 * theta - 1)
    return {"alpha": a, "beta": b, "hit_rate": float(a / (a + b)),
            "weight": float(v * max(0.0, 2 * a / (a + b) - 1)),
            "weight_90": [float(np.quantile(w, 0.05)), float(np.quantile(w, 0.95))],
            "validity": v, "scored_prospective": n_pro, "scored_retrospective": n_retro, "retro": retro,
            "label": f"retrospective prior, {n_retro} scored accounts, {n_pro} prospective outcomes"}


def brier(log) -> float | None:
    """Mean Brier score over scored records that stated a probability in advance (lower is better)."""
    xs = [(d.p - (d.score == "hit")) ** 2 for d in log if d.p is not None and d.score in SCORES]
    return float(np.mean(xs)) if xs else None


def rates(log) -> dict:
    ds = list(log)
    ov = [d.override for d in ds if d.override is not None]
    dep = [d.departure for d in ds if d.departure is not None]
    return {"records": len(ds), "scored": sum(d.score in SCORES for d in ds),
            "override_rate": float(np.mean(ov)) if ov else None,
            "departure_rate": float(np.mean(dep)) if dep else None}


HEAD = re.compile(r"^##\s*Decision log:?\s*(?P<id>[A-Z]-\d{2,})[ ,:]*(?P<title>[^\n]*)", re.M)


def parse_comments(comments) -> list[dict]:
    """Decision records from issue comments that start "## Decision log: D-nnn ...".

    `comments` are dicts with `body` and `createdAt` (as `gh issue view --json comments` returns them).
    """
    out = []
    for c in comments:
        body = (c.get("body") or "").lstrip()
        m = HEAD.match(body)
        if m:
            out.append({"id": m["id"], "title": m["title"].strip(), "date": (c.get("createdAt") or "")[:10],
                        "text": body})
    return out
