# src/edzio/evidence/agreement.py: agreement between two coders on nominal labels (zero-trust inference: the model
# proposes, a person checks a blind sample, the figure is published as measured). Cohen's kappa overall and per class
# (one class against the rest), the confusion matrix, and a stratified, seeded sample so the draw is reproducible.
# A class with too few units for a kappa gets None with a reason: missing is not zero.
from __future__ import annotations

import random
from collections import Counter, defaultdict

FLOOR = 0.6      # below it a class is merged or marked unreliable (register: landis-koch-1977, cohen-1960-kappa)
MIN_UNITS = 5    # a per-class kappa needs at least this many units where either coder chose the class


def kappa(a: list, b: list) -> float | None:
    """Cohen's kappa for two equal-length label lists. None when it is undefined (no units, or chance agreement 1)."""
    if len(a) != len(b):
        raise ValueError("coders rated different numbers of units")
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe == 1:
        return None
    return (po - pe) / (1 - pe)


def per_class(a: list, b: list, min_units: int = MIN_UNITS) -> dict:
    """Kappa per class, each class against all others. Classes either coder used; too few units gives None."""
    out = {}
    for c in sorted(set(a) | set(b), key=str):
        units = sum(x == c or y == c for x, y in zip(a, b))
        if units < min_units:
            out[c] = {"kappa": None, "units": units, "reason": f"fewer than {min_units} units"}
            continue
        k = kappa([x == c for x in a], [y == c for y in b])
        out[c] = {"kappa": None if k is None else round(k, 3), "units": units,
                  **({} if k is None else {"reliable": k >= FLOOR})}
    return out


def confusion(a: list, b: list) -> dict:
    """{label of coder a: {label of coder b: count}}."""
    m: dict = defaultdict(Counter)
    for x, y in zip(a, b):
        m[x][y] += 1
    return {k: dict(v) for k, v in sorted(m.items(), key=lambda kv: str(kv[0]))}


def report(a: list, b: list, names=("model", "owner")) -> dict:
    k = kappa(a, b)
    return {"coders": list(names), "units": len(a), "agreement": round(sum(x == y for x, y in zip(a, b)) / len(a), 3) if a else None,
            "kappa": None if k is None else round(k, 3), "floor": FLOOR,
            "per_class": per_class(a, b), "confusion": confusion(a, b)}


def stratified(units: list[dict], by: tuple[str, ...], share: float, seed: int, minimum: int = 1) -> list[dict]:
    """A seeded sample of `share` of the units, drawn per stratum (the values of `by`), at least `minimum` per stratum
    while the stratum has units. Same inputs and seed, same sample."""
    groups: dict = defaultdict(list)
    for u in units:
        groups[tuple(u.get(k) for k in by)].append(u)
    rng = random.Random(seed)
    out = []
    for key in sorted(groups, key=str):
        g = sorted(groups[key], key=lambda u: str(u.get("id")))
        take = min(len(g), max(minimum, round(len(g) * share)))
        out += rng.sample(g, take)
    return sorted(out, key=lambda u: str(u.get("id")))
