# src/edzio/evidence/literature.py: the graded literature register (BRO-211, columns after ACHERON
# Appendix H). A study's register is data/research/<study>/literature.json. Rubrics cite it by key (`literature`)
# and carry the grade it gives, so no criterion reaches a report without a graded source.
from __future__ import annotations

import json

from edzio import rubrics
from edzio.paths import DATA

ORDER = ("A", "B", "C", "WP", "N", "P", "M")      # strongest empirical first; N, P, M are not evidence of effect
CITABLE = ("record", "catalogue", "secondary")    # `to-verify` entries cannot be cited


def load(study: str) -> dict:
    return json.loads((DATA / study / "literature.json").read_text())


def index(register: dict) -> dict:
    return {i["id"]: i for i in register["items"]}


def grade(keys: list[str], register: dict) -> str:
    """The grade a set of entries gives, strongest first, joined with + (e.g. C+P)."""
    idx = index(register)
    return "+".join(sorted({idx[k]["grade"] for k in keys}, key=ORDER.index))


def check_rubrics(register: dict, names: list[str] | None = None) -> list[str]:
    """Errors: a rubric cites an unknown or uncitable key, or states a grade other than the register's."""
    idx, errors = index(register), []
    for name in names or rubrics.names():
        r = rubrics.load(name)
        keys = r.get("literature", [])
        if not keys:
            errors.append(f"{name}: no literature keys")
            continue
        unknown = [k for k in keys if k not in idx]
        if unknown:
            errors.append(f"{name}: unknown keys {unknown}")
            continue
        blocked = [k for k in keys if idx[k]["status"] not in CITABLE]
        if blocked:
            errors.append(f"{name}: cites unverified {blocked}")
        if r["grade"] != grade(keys, register):
            errors.append(f"{name}: grade {r['grade']} ≠ register {grade(keys, register)}")
    return errors


def counts(register: dict) -> dict:
    """Entries per grade and per status, for the report's method page."""
    out = {"grade": {}, "status": {}}
    for i in register["items"]:
        out["grade"][i["grade"]] = out["grade"].get(i["grade"], 0) + 1
        out["status"][i["status"]] = out["status"].get(i["status"], 0) + 1
    return out
