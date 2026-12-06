# src/edzio/evidence/envelope.py: the record envelope every research record carries (BRO-200,
# after ACHERON WP-05 to WP-09): source, capture time, origin stage, typed missingness, lineage.
"""Every value the study keeps is wrapped so that its provenance travels with it.

- ``origin`` says how the value came to exist: observed (seen on a page or in a
  measurement), extracted (parsed from an observed artifact), inferred (computed
  from other records), synthetic (simulated: personas, adversaries). Synthetic
  records are never evidence.
- ``missing`` types an absent value instead of writing zero or false.
"""
from __future__ import annotations

import datetime as _dt
from typing import Any

ORIGINS = ("observed", "extracted", "inferred", "synthetic")
MISSING = ("not_captured", "blocked", "not_applicable", "declined", "unknown")


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def record(value: Any, *, origin: str, source: str | None = None, captured_at: str | None = None,
           tool: str | None = None, lineage: list[str] | None = None, note: str | None = None) -> dict:
    if origin not in ORIGINS:
        raise ValueError(f"origin must be one of {ORIGINS}, got {origin!r}")
    if origin in ("observed", "extracted") and not source:
        raise ValueError(f"an {origin} record needs a source")
    rec = {"value": value, "origin": origin, "captured_at": captured_at or now()}
    if source:
        rec["source"] = source
    if tool:
        rec["tool"] = tool
    if lineage:
        rec["lineage"] = list(lineage)
    if note:
        rec["note"] = note
    return rec


def missing(reason: str, *, source: str | None = None, note: str | None = None) -> dict:
    """An absent value with its reason. Never replace it with 0 or False."""
    if reason not in MISSING:
        raise ValueError(f"missing reason must be one of {MISSING}, got {reason!r}")
    rec = {"value": None, "missing": reason, "origin": "observed" if source else "inferred", "captured_at": now()}
    if source:
        rec["source"] = source
    if note:
        rec["note"] = note
    return rec


def is_missing(rec: dict) -> bool:
    return bool(rec.get("missing"))


def is_evidence(rec: dict) -> bool:
    """Synthetic and missing records never count as evidence."""
    return rec.get("origin") != "synthetic" and not is_missing(rec)
