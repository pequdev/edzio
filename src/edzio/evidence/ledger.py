# src/edzio/evidence/ledger.py: the bitemporal claim ledger (BRO-207), Layer VI of the study pipeline.
#
# Ported from ACHERON (whitepaper v17):
# - § 9.3.1 bitemporality and tools/acheron/clocks.py: timezone-bearing instants, half-open intervals with explicitly
#   unbounded ends, a bare date as a day interval widened by the admissible UTC offsets, append-only versions with a
#   supersession chain (no branching, a later transaction time, a new version), and as_of views;
# - § 4.1.2 four support states: support for, support against, conflicting support, neither within scope, with a
#   separate `conflict_present` flag. "Not found" never becomes "false".
#
# Valid time = when the claim applies in the world (a page's "300+ professionals" applies from its publication).
# Transaction time = when this study accepted the record (capture time). Unknown is None, never the Unix epoch.
from __future__ import annotations

import copy
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

INSTANT = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)\Z")
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
UNBOUNDED = "unbounded"
SUPPORT_STATES = ("support_for", "support_against", "conflicting", "neither")


class LedgerError(ValueError):
    pass


def instant_us(value: str) -> int:
    """Microseconds since the epoch for a timezone-bearing RFC 3339 instant (acheron clocks.instant_us)."""
    if not isinstance(value, str) or not INSTANT.fullmatch(value) or value.endswith("-00:00"):
        raise LedgerError(f"expected a timezone-bearing RFC 3339 instant, got {value!r}")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    delta = parsed - EPOCH
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


def interval(start, end) -> tuple[int | None, int | None] | None:
    """Half-open [start, end). "unbounded" is an explicit open end; None (not supplied) makes the interval unknown."""
    if start is None or end is None:
        return None
    lo = None if start == UNBOUNDED else instant_us(start)
    hi = None if end == UNBOUNDED else instant_us(end)
    if lo is not None and hi is not None and lo > hi:
        raise LedgerError("reversed interval")
    return lo, hi


def day_interval(day: str, offsets_h: tuple[float, float] = (-12, 14)) -> tuple[str, str]:
    """A bare date is the union of that local day over the admissible UTC offsets: 50 h for unknown zones,
    24 h for a known one (pass (z, z))."""
    d = date.fromisoformat(day)
    start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc) - timedelta(hours=offsets_h[1])
    end = datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + timedelta(hours=24 - offsets_h[0])
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    return start.strftime(fmt), end.strftime(fmt)


def contains(bounds, at: int) -> bool | None:
    if bounds is None:
        return None
    lo, hi = bounds
    return (lo is None or lo <= at) and (hi is None or at < hi)


def overlaps(left, right) -> bool | None:
    if left is None or right is None:
        return None
    for lo, hi in (left, right):
        if lo is not None and hi is not None and lo == hi:
            return False
    return not ((left[1] is not None and right[0] is not None and left[1] <= right[0]) or
                (right[1] is not None and left[0] is not None and right[1] <= left[0]))


def support_state(found_for: bool, found_against: bool) -> str:
    return {(True, False): "support_for", (False, True): "support_against",
            (True, True): "conflicting", (False, False): "neither"}[(bool(found_for), bool(found_against))]


def entry(id: str, subject: str, predicate: str, value, *, source: dict, valid_from, valid_to=UNBOUNDED,
          tx_from: str, tx_to=UNBOUNDED, version: str = "1", supersedes: str | None = None, unit: str | None = None,
          comparator: str = "=", quote: str | None = None, claim_type: str | None = None,
          support: dict | None = None, origin: str = "extracted") -> dict:
    """One assertion version. `source` = {url, family, domain}; `comparator` is how the value bounds the quantity
    ("=", ">=", "<=", "~"). `support` = {for: [...ids], against: [...ids]} (evidence found within scope)."""
    sup = support or {"for": [], "against": []}
    rec = {"id": id, "subject": subject, "predicate": predicate, "value": value, "unit": unit,
           "comparator": comparator, "claim_type": claim_type, "quote": quote, "source": source, "origin": origin,
           "valid": {"from": valid_from, "to": valid_to}, "tx": {"from": tx_from, "to": tx_to},
           "version": str(version), "supersedes": supersedes, "support": sup,
           "support_state": support_state(bool(sup.get("for")), bool(sup.get("against"))),
           "conflict_present": bool(sup.get("for")) and bool(sup.get("against"))}
    interval(rec["valid"]["from"], rec["valid"]["to"])
    interval(rec["tx"]["from"], rec["tx"]["to"])
    return rec


class Ledger:
    """Append-only. Closing an assertion appends a successor; nothing is overwritten (acheron clocks.append_version)."""

    def __init__(self, entries: list[dict] | None = None):
        self.entries: list[dict] = []
        for e in entries or []:
            self.append(e)

    def _index(self, entries: list[dict]):
        by_id, successors = {}, {}
        for e in entries:
            if e["id"] in by_id:
                raise LedgerError(f"record id {e['id']} repeated: versions are appended under new ids")
            by_id[e["id"]] = e
        for e in entries:
            prev_id = e.get("supersedes")
            if not prev_id:
                continue
            prev = by_id.get(prev_id)
            if prev is None:
                raise LedgerError(f"{e['id']} supersedes unknown {prev_id}")
            if prev_id in successors:
                raise LedgerError(f"branching supersession of {prev_id} needs an explicit resolution")
            if instant_us(e["tx"]["from"]) <= instant_us(prev["tx"]["from"]):
                raise LedgerError(f"{e['id']} must be accepted after {prev_id}")
            if e["version"] == prev["version"]:
                raise LedgerError(f"{e['id']} must declare a new version")
            if (e["subject"], e["predicate"]) != (prev["subject"], prev["predicate"]):
                raise LedgerError(f"{e['id']} supersedes a different subject or predicate")
            successors[prev_id] = e["id"]
        return by_id, successors

    def append(self, candidate: dict) -> "Ledger":
        trial = self.entries + [copy.deepcopy(candidate)]
        self._index(trial)
        self.entries = trial
        return self

    def as_of(self, valid_at: str, as_of: str) -> dict:
        """What the study believed at `as_of` about the world at `valid_at`."""
        by_id, successors = self._index(self.entries)
        valid, belief = instant_us(valid_at), instant_us(as_of)
        visible, indeterminate, superseded = [], [], []
        for eid, e in by_id.items():
            nxt = by_id.get(successors.get(eid))
            if nxt and instant_us(nxt["tx"]["from"]) <= belief:
                superseded.append(eid)
                continue
            tx = contains(interval(e["tx"]["from"], e["tx"]["to"]), belief)
            applies = contains(interval(e["valid"]["from"], e["valid"]["to"]), valid)
            if tx is False or applies is False:
                continue
            (indeterminate if tx is None or applies is None else visible).append(eid)
        return {"visible": visible, "indeterminate": indeterminate, "superseded": superseded}

    def about(self, subject: str, predicate: str | None = None) -> list[dict]:
        return [e for e in self.entries if e["subject"] == subject and (predicate is None or e["predicate"] == predicate)]

    def summary(self) -> dict:
        states = {s: 0 for s in SUPPORT_STATES}
        for e in self.entries:
            states[e["support_state"]] += 1
        return {"entries": len(self.entries), "support_states": states,
                "conflicts": sum(e["conflict_present"] for e in self.entries),
                "families": len({e["source"].get("family") for e in self.entries})}

    def to_doc(self, study: str, generated_at: str, note: str | None = None) -> dict:
        doc = {"study": study, "generated_at": generated_at, "items": self.entries}
        if note:
            doc["note"] = note
        return doc

    @classmethod
    def load(cls, path: Path) -> "Ledger":
        return cls(json.loads(Path(path).read_text())["items"])
