# src/edzio/analysis/calibration.py: calibration figures for a study (BRO-211, ACHERON § 3.4).
# - The claim extractor on the frozen labelled set: precision, recall (sensitivity) and specificity per claim type,
#   against the floors frozen with the set.
# - Agreement on the double-coded sample (two lens runs plus the owner) as Krippendorff's α per rubric, stored with
#   its inputs. Without a coded sample α is None and the status says why: missing is not zero.
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from edzio import rubrics
from edzio.evidence.envelope import now
from edzio.paths import DATA, ROOT, TOOLKIT
from edzio.text import claims

CLAIMS_SET = TOOLKIT / "tests" / "fixtures" / "claims-labelled.json"
RELIABLE, TENTATIVE = 0.800, 0.667        # Krippendorff's convention (register: hayes-krippendorff-2007)


def _key(ctype, value):
    if value is None or ctype in ("award", "social_proof"):
        return (ctype, None)
    if isinstance(value, (int, float)):
        return (ctype, float(value))
    return (ctype, str(value).lower())


def claim_scores(items: list[dict]) -> dict:
    """Per claim type: tp, fp, fn, tn (sentences where neither label nor extractor has the type), precision,
    recall and specificity; None where the denominator is empty."""
    tp, fp, fn, tn = Counter(), Counter(), Counter(), Counter()
    types = {t for it in items for t, _ in it["claims"]}
    for it in items:
        want = Counter(_key(t, v) for t, v in it["claims"])
        got = Counter(_key(c["type"], c["value"] if c["type"] not in ("award", "social_proof") else None)
                      for c in claims.extract(it["text"]))
        types |= {k[0] for k in got}
        for k in set(want) | set(got):
            hit = min(want[k], got[k])
            tp[k[0]] += hit
            fp[k[0]] += got[k] - hit
            fn[k[0]] += want[k] - hit
        seen = {k[0] for k in want} | {k[0] for k in got}
        for t in types - seen:
            tn[t] += 1
    out = {}
    for t in sorted(types):
        ratio = lambda a, b: round(a / (a + b), 4) if a + b else None   # noqa: E731
        out[t] = {"tp": tp[t], "fp": fp[t], "fn": fn[t], "tn": tn[t], "precision": ratio(tp[t], fp[t]),
                  "recall": ratio(tp[t], fn[t]), "specificity": ratio(tn[t], fp[t])}
    return out


def _label(path: Path) -> str:
    """Where the labelled set lives, as recorded in the study data: relative to the host repository, or to the
    engine for its bundled set, so the record (and every snapshot digest over it) doesn't depend on the machine."""
    path = Path(path).resolve()
    for base, prefix in ((ROOT, ""), (TOOLKIT, "edzio:")):
        if path.is_relative_to(base):
            return prefix + str(path.relative_to(base))
    return path.name


def extractor(path=CLAIMS_SET) -> dict:
    fix = json.loads(path.read_text())
    origin = lambda i: i.get("origin", fix.get("origin", "synthetic"))   # noqa: E731
    by_origin, low = {}, []
    for o in sorted({origin(i) for i in fix["items"]}):
        res = claim_scores([i for i in fix["items"] if origin(i) == o])
        for t, r in res.items():
            floor = fix["floors"].get(t)
            r["floor"] = floor
            for m in ("precision", "recall"):
                if floor and r[m] is not None and r[m] < floor[m]:
                    low.append(f"{o}/{t} {m}")
        by_origin[o] = res
    return {"set": _label(path), "frozen": fix["frozen"], "n": len(fix["items"]),
            "by_origin": by_origin, "below_floor": low, "meets_floors": not low}


def verdict(alpha: float | None) -> str:
    if alpha is None:
        return "not computable"
    return "reliable" if alpha >= RELIABLE else "tentative" if alpha >= TENTATIVE else "unreliable"


def agreement(coding: dict | None) -> dict:
    """coding = {"samples": [{"id", "rubric", "units": [{"unit": id, "votes": {coder: value}}]}]}."""
    if not coding or not coding.get("samples"):
        return {"status": "pending", "reason": "no double-coded sample yet: it is drawn from the BRO-209 and BRO-210 "
                "findings and screens", "samples": []}
    out = []
    for s in coding["samples"]:
        scale = rubrics.load(s["rubric"])["scale"]
        level = "ordinal" if scale["type"] == "ordinal" else "nominal"
        units = [u["votes"] for u in s["units"]]
        alpha = rubrics.krippendorff_alpha(units, level)
        coders = sorted({c for u in units for c in u})
        out.append({"id": s["id"], "rubric": s["rubric"], "level": level, "coders": coders, "n_units": len(units),
                    "alpha": alpha, "verdict": verdict(alpha), "units": s["units"]})
    return {"status": "computed", "samples": out}


def build(study: str, claims_set: Path = CLAIMS_SET) -> dict:
    """`claims_set`: the frozen labelled set; a study may pass its own frozen copy."""
    coded = DATA / study / "coding.json"
    coding = json.loads(coded.read_text()) if coded.exists() else None
    return {"study": study, "generated_at": now(),
            "note": "Calibration (§ 3.4): the claim extractor on the frozen labelled set, and agreement on the "
                    "double-coded sample as Krippendorff's α with its inputs. α ≥ .800 reliable, ≥ .667 tentative.",
            "extractor": extractor(claims_set), "agreement": agreement(coding)}
