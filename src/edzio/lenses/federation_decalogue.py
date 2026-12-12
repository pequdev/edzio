# src/edzio/lenses/federation_decalogue.py: the federation Decalogue as checks (BRO-265). Generic: it reads the outcome
# of fault-matrix cells for one failure-handling pattern, whatever the host. Each check gets
#   evidence[check_id] = {"required": <cells the check needs>, "cells": [{"id": str, "ok": True | False | None}]}
# `ok` True: the cell ran and met the check; False: it ran and breached it; None: no valid run (UNKNOWN).
# A breach is a FAIL even when other cells are missing; PASS needs every required cell run and ok; anything else, and
# no input at all, is UNKNOWN (ACHERON § 11.3: absence of evidence is not a pass).
from __future__ import annotations

from edzio import rubrics

CHECKS = {it["id"]: f"{it['label']}: {it['check']}" for it in rubrics.load("federation-decalogue")["items"]}


def judge(ev: dict | None) -> tuple[str, str]:
    cells = (ev or {}).get("cells") or []
    required = (ev or {}).get("required") or 0
    if not cells or not required:
        return "UNKNOWN", "no evidence given"
    bad = [c["id"] for c in cells if c.get("ok") is False]
    if bad:
        return "FAIL", f"{len(bad)} of {required} cells breach it ({', '.join(bad[:6])}{', …' if len(bad) > 6 else ''})"
    good = [c for c in cells if c.get("ok") is True]
    if len(good) >= required and len(good) == len(cells):
        return "PASS", f"all {required} cells ran and meet it"
    return "UNKNOWN", f"{len(good)} of {required} cells ran valid and meet it; the rest have no valid run"


def evaluate(evidence: dict | None = None) -> list[dict]:
    """One state per check: PASS, FAIL with its reason, or UNKNOWN."""
    evidence = evidence or {}
    out = []
    for cid, label in CHECKS.items():
        state, why = judge(evidence.get(cid))
        out.append({"id": cid, "check": label, "state": state, "why": why})
    return out
