# src/edzio/lenses/packets.py: budgeted context packets for the hexad briefs (BRO-207).
#
# Ported from ACHERON tools/acheron/packets.py: a deterministic packet with a whole-output budget in UTF-8 bytes
# (a conservative upper bound on tokens for byte-level tokenizers), a snapshot digest of the inputs, items in
# priority order (task, authorities, evidence, context), cheap identifiers kept before full items, and explicit
# counts of what was omitted. A truncated packet says so; nothing is dropped silently. All six roles of one round
# get packets over the same frozen snapshot, so their agreement is about the evidence, not about what they saw.
from __future__ import annotations

import json
from pathlib import Path

ORDER = ("task", "authority", "evidence", "context")


def encoded(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def digest(paths: list[Path]) -> str:
    """One digest for a frozen snapshot: the manifest's digest over each file's name and content digest."""
    from edzio.evidence.manifest import digest as one
    return one("".join(f"{p.name}:{one(p.read_bytes())}\n" for p in sorted(Path(x) for x in paths)))


def packet(role: str, items: list[dict], budget: int = 12000, snapshot: str | None = None,
           excerpt_chars: int = 1200) -> dict:
    """items = [{kind: task|authority|evidence|context, id, text | fields}]. Authorities are clipped to
    excerpt_chars with total_chars and truncated recorded. Raises if the budget cannot hold the metadata."""
    for it in items:
        if it.get("kind") not in ORDER:
            raise ValueError(f"unknown item kind {it.get('kind')!r}")
    ranked = sorted(items, key=lambda it: (ORDER.index(it["kind"]), str(it.get("id", ""))))
    pk = {"version": 1, "role": role, "snapshot": snapshot,
          "budget": {"maximum": budget, "method": "UTF-8 bytes as a conservative token upper bound"},
          "items": [], "index": [], "omitted": {}, "truncated": False}
    counts: dict[str, int] = {}
    for it in ranked:
        counts[it["kind"]] = counts.get(it["kind"], 0) + 1
    pk["omitted"] = dict(counts)
    if len(encoded(pk)) + 100 > budget:
        raise ValueError("budget too small for the packet metadata")

    def fits() -> bool:
        return len(encoded(pk)) + 100 <= budget

    def include(it):
        c = dict(it)
        if c["kind"] == "authority" and isinstance(c.get("text"), str):
            c["total_chars"] = len(c["text"])
            c["truncated"] = len(c["text"]) > excerpt_chars
            c["text"] = c["text"][:excerpt_chars]
        pk["items"].append(c)
        if fits():
            counts[c["kind"]] -= 1
        else:
            pk["items"].pop()

    for it in ranked:
        if it["kind"] in ("task", "authority"):
            include(it)
    omitted_ids = 0
    for it in ranked:   # identifiers of everything else first: cheap and resolvable
        if it["kind"] in ("evidence", "context"):
            pk["index"].append(it.get("id"))
            if not fits():
                pk["index"].pop()
                omitted_ids += 1
    for it in ranked:
        if it["kind"] in ("evidence", "context"):
            include(it)
    pk["omitted"] = {k: v for k, v in counts.items() if v}
    if omitted_ids:
        pk["omitted"]["identifiers"] = omitted_ids
    pk["truncated"] = bool(pk["omitted"]) or any(i.get("truncated") for i in pk["items"])
    pk["budget"]["used_upper_bound"] = len(encoded(pk)) + 40
    if len(encoded(pk)) + 1 > budget:
        raise ValueError("budget exceeded by metadata")
    return pk
