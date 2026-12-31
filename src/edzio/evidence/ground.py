# src/edzio/evidence/ground.py: the ground record (BRO-381). One label on a page ("Best price", "-22%"), what supports it,
# what speaks against it, how far that support stands from the label, and why something is missing.
#
# ACHERON § 4.1.2: support for and support against are kept apart, so there are four states (the ledger's) and a conflict
# isn't averaged away. The step describes a distance for one reader. It is no score of a shop and says nothing about legality.
from __future__ import annotations

from collections import Counter

from edzio.evidence.envelope import is_evidence, now
from edzio.evidence.ledger import support_state

READERS = ("eye", "ear", "finger", "machine")
STEPS = {"0": "no ground on the page", "1": "named, not explained", "2": "explained one step away",
         "3": "explained beside the label", "X": "contradicted by another fact on the page", "?": "can't tell"}
# Why a ground isn't there (after the ACHERON toolkit's missing-value states). Only `absent`, `explicit_null` and
# `empty_array` are findings about the page; the others are about the observation.
ABOUT_PAGE = ("absent", "explicit_null", "empty_array")
ABOUT_OBSERVATION = ("unavailable_source", "unauthorized", "parse_failure", "not_captured")
MISSING = ABOUT_PAGE + ABOUT_OBSERVATION + ("not_applicable",)


def _step(reader: str, step: str, state: str, missing: str | None) -> None:
    if step not in STEPS:
        raise ValueError(f"step must be one of {tuple(STEPS)}, got {step!r}")
    if step == "X" and state not in ("support_against", "conflicting"):
        raise ValueError(f"{reader}: step X needs evidence against the label")
    if step in "123" and state not in ("support_for", "conflicting"):
        raise ValueError(f"{reader}: step {step} needs evidence for the label")
    if step in "123" and state == "conflicting":
        raise ValueError(f"{reader}: a contradicted label is step X, however near its ground stands")
    if step == "0" and (missing not in ABOUT_PAGE or state in ("support_for", "conflicting")):
        raise ValueError(f"{reader}: step 0 says there is no ground, so nothing supports it and its reason is one of {ABOUT_PAGE}")
    if step == "?" and missing not in ABOUT_OBSERVATION + ("not_applicable",):
        raise ValueError(f"{reader}: step ? needs the reason the ground couldn't be read")
    if step not in "0?" and missing:
        raise ValueError(f"{reader}: step {step} was read, so nothing is missing")


def record(label: str, steps: dict[str, str], *, source: str, for_: dict[str, list[dict]] | None = None,
           against: dict[str, list[dict]] | None = None, missing: dict[str, str] | None = None,
           captured_at: str | None = None, note: str | None = None) -> dict:
    """Everything is keyed by reader: `steps`, `missing`, and the envelope records in `for_` and `against`. What the eye
    saw supports nothing for the machine. A reader who wasn't observed is left out, never filled in from another."""
    for_, against, missing = dict(for_ or {}), dict(against or {}), dict(missing or {})
    if not label.strip() or not source:
        raise ValueError("a ground record needs a label and a source")
    if set(steps) - set(READERS):
        raise ValueError(f"reader must be one of {READERS}")
    if (set(missing) | set(for_) | set(against)) - set(steps):
        raise ValueError("evidence and missing reasons belong to a reader with a step")
    if any(not is_evidence(r) for side in (for_, against) for rs in side.values() for r in rs):
        raise ValueError("synthetic or missing records can't support or contradict a label")
    states = {r: support_state(bool(for_.get(r)), bool(against.get(r))) for r in steps}
    for reader, step in steps.items():
        _step(reader, step, states[reader], missing.get(reader))
    rec = {"label": label.strip(), "source": source, "captured_at": captured_at or now(), "steps": dict(steps),
           "support_state": states, "for": for_, "against": against}
    if missing:
        rec["missing"] = missing
    if note:
        rec["note"] = note
    return rec


def tally(records: list[dict], reader: str) -> dict:
    """Labels per step for one reader, the unread ones apart. No average: the steps are an order, not a quantity."""
    seen = [r["steps"][reader] for r in records if reader in r["steps"]]
    c = Counter(seen)
    return {"reader": reader, "steps": {s: c[s] for s in STEPS if s != "?"}, "read": len(seen) - c["?"],
            "cant_tell": c["?"], "not_observed": len(records) - len(seen)}
