# src/edzio/rubrics/__init__.py: rubrics as data and their scoring (BRO-207).
#
# Each rubric (*.json here) names its source, its `literature` keys and their grade (BRO-211 register), a scale (ordinal, nominal or verdict)
# and an aggregate. Ratings come per lens (casper, melchior, balthasar, the owner), so every item also gets:
# - EII on the votes (ACHERON § 11.4; the ordinal form generalises the referee's d to any scale range);
# - agreement across items as Krippendorff's α (§ 3.4 calibration: the double-coded sample is reported with it).
# A verdict check without input is UNKNOWN, never PASS (§ 11.3). None means "not rated", never zero.
from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import numpy as np

from edzio.lenses.maths import normalised_divergence, normalised_entropy

HERE = Path(__file__).resolve().parent
SCORES_NOTE = ("Votes per lens (casper, melchior, balthasar) from one in-session model: their agreement is not independence, "
               "so α is not a reliability figure (§ 3.4). Each item's note says what it was scored on.")


def names() -> list[str]:
    return sorted(p.stem for p in HERE.glob("*.json") if not p.name.endswith(".schema.json"))


def load(name: str) -> dict:
    return json.loads((HERE / f"{name}.json").read_text())


def _span(scale: dict) -> float:
    return float(scale["max"] - scale["min"]) if scale["type"] == "ordinal" else 1.0


def item_eii(votes: dict, scale: dict) -> dict:
    """EII for one item's votes {lens: value or None}. Ordinal: d = sd / (span / 2) and the JS divergence of soft
    one-level votes; nominal and verdicts: entropy h, disagreement a = 1 − max share, and JS of one-hot votes."""
    cast = [v for v in votes.values() if v is not None and v != "na"]
    if len(cast) < 2:
        return {"value": 1.0, "components": {}, "flags": ["fewer_than_two_votes"]}
    if scale["type"] == "ordinal":
        lo, hi = scale["min"], scale["max"]
        levels = int(hi - lo + 1)

        def soft(v, spread=0.2):
            q = [0.0] * levels
            i = int(v - lo)
            q[i] = 1 - 2 * spread
            for n in (i - 1, i + 1):
                q[n if 0 <= n < levels else i] += spread
            return q
        comp = {"d": round(float(np.std(cast)) / (_span(scale) / 2), 4),
                "j": round(normalised_divergence([soft(v) for v in cast]), 4)}
    else:
        values = sorted({str(v) for v in cast})
        q = np.array([sum(str(v) == x for v in cast) for x in values], dtype=float)
        q /= q.sum()
        onehots = [[1.0 if str(v) == x else 0.0 for x in values] for v in cast]
        comp = {"h": round(normalised_entropy(q.tolist()) if len(values) > 1 else 0.0, 4),
                "a": round(1 - float(q.max()), 4),
                "j": round(normalised_divergence(onehots), 4) if len(values) > 1 else 0.0}
    return {"value": round(max(comp.values()), 4), "components": comp, "flags": []}


def krippendorff_alpha(units: list[dict], level: str = "ordinal") -> float | None:
    """Krippendorff's α over units = [{coder: value or None}]; level 'nominal', 'ordinal' or 'interval'. Ordinal
    distances use the cumulative-frequency metric (Krippendorff 2011). None when there is no pairable value."""
    pairable = [[v for v in u.values() if v is not None and v != "na"] for u in units]
    pairable = [vs for vs in pairable if len(vs) >= 2]
    if not pairable:
        return None
    values = sorted({v for vs in pairable for v in vs}, key=lambda x: (isinstance(x, str), x))
    idx = {v: i for i, v in enumerate(values)}
    k = len(values)
    o = np.zeros((k, k))
    for vs in pairable:
        m = len(vs)
        for a, b in ((x, y) for i, x in enumerate(vs) for j, y in enumerate(vs) if i != j):
            o[idx[a], idx[b]] += 1 / (m - 1)
    n_c = o.sum(axis=1)
    n = n_c.sum()
    if n <= 1:
        return None

    def delta2(c, kk):
        if level == "nominal":
            return 0.0 if c == kk else 1.0
        if level == "interval":
            return float(values[c] - values[kk]) ** 2
        lo, hi = min(c, kk), max(c, kk)
        return float(n_c[lo:hi + 1].sum() - (n_c[c] + n_c[kk]) / 2) ** 2
    d = np.array([[delta2(c, kk) for kk in range(k)] for c in range(k)])
    do = (o * d).sum() / n
    de = (np.outer(n_c, n_c) * d).sum() / (n * (n - 1))
    return 1.0 if de == 0 else round(float(1 - do / de), 4)


def consensus(votes: dict, scale: dict):
    cast = [v for v in votes.values() if v is not None and v != "na"]
    if not cast:
        return None
    if scale["type"] == "ordinal":
        return float(np.median(cast))
    if scale["type"] == "verdict":
        if "UNKNOWN" in cast or len(set(cast)) > 1:   # disagreement stays visible, never averaged into PASS
            return "FAIL" if "FAIL" in cast else "UNKNOWN"
        return cast[0]
    return max(set(cast), key=cast.count)


def expand(rubric: dict, block: dict, lenses: list[str]) -> dict:
    """Votes as written in a study file, {item: value or [one per lens]}, to ratings {item: {lens: value}}. A single
    value means the lenses agree. Items not listed stay unrated, except on a verdict rubric, where an unrated check
    is UNKNOWN for every lens (§ 11.3: never left out, never PASS)."""
    out = {}
    for item, v in block.items():
        vals = v if isinstance(v, list) else [v] * len(lenses)
        if len(vals) != len(lenses):
            raise ValueError(f"{rubric['id']}/{item}: {len(vals)} votes for {len(lenses)} lenses")
        out[item] = dict(zip(lenses, vals))
    ids = [it["id"] for it in rubric["items"]]
    unknown = sorted(set(out) - set(ids))
    if unknown:
        raise ValueError(f"{rubric['id']}: unknown items {unknown}")
    if rubric["scale"]["type"] == "verdict":
        out = {i: out.get(i, dict.fromkeys(lenses, "UNKNOWN")) for i in ids}
    return out


def score(rubric: dict, ratings: dict[str, dict]) -> dict:
    """ratings = {item_id: {lens: value}}. Returns per-item consensus and EII, the rubric aggregate and α."""
    scale = rubric["scale"]
    items = {}
    for it in rubric["items"]:
        votes = ratings.get(it["id"], {})
        items[it["id"]] = {"consensus": consensus(votes, scale), "eii": item_eii(votes, scale) if votes else None,
                           "votes": votes}
    agg = rubric["aggregate"]
    vals = {i: r["consensus"] for i, r in items.items()}
    if agg == "max":
        num = [v for v in vals.values() if isinstance(v, (int, float))]
        total = max(num) if num else None
    elif agg == "section_means":
        sec = {}
        for it in rubric["items"]:
            v = vals[it["id"]]
            if isinstance(v, (int, float)):
                sec.setdefault(it["section"], []).append(v)
        means = {s: round(float(np.mean(v)), 3) for s, v in sec.items()}
        q = [means[s] for s in rubric.get("quality_sections", []) if s in means]
        total = {"sections": means, "quality": round(float(np.mean(q)), 3) if q else None,
                 "sections_missing": [s for s in rubric.get("quality_sections", []) if s not in means]}
    elif agg in ("count", "count_complex"):
        target = 3 if agg == "count_complex" else 1
        total = sum(1 for v in vals.values() if v is not None and v >= target)
    elif agg == "section_counts":
        total = {}
        for it in rubric["items"]:
            if vals[it["id"]] == 1:
                total[it["section"]] = total.get(it["section"], 0) + 1
    elif agg == "verdicts":
        total = {k: sum(1 for v in vals.values() if (v or "UNKNOWN") == k) for k in ("PASS", "FAIL", "UNKNOWN")}
    else:
        total = vals
    level = {"ordinal": "ordinal", "nominal": "nominal", "verdict": "nominal"}[scale["type"]]
    alpha = krippendorff_alpha([r["votes"] for r in items.values() if r["votes"]], level)
    return {"rubric": rubric["id"], "items": items, "aggregate": total, "alpha": alpha}


def lens_pairs(ratings: dict[str, dict]) -> dict:
    """Pairwise exact agreement per lens pair: who disagrees with whom (dissent shown, not averaged away)."""
    lenses = sorted({l for v in ratings.values() for l in v})
    out = {}
    for a, b in combinations(lenses, 2):
        both = [(v[a], v[b]) for v in ratings.values() if v.get(a) is not None and v.get(b) is not None]
        out[f"{a}~{b}"] = round(sum(x == y for x, y in both) / len(both), 3) if both else None
    return out
