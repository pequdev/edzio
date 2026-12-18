# src/edzio/evidence/matrix.py: the reference matrix (BRO-216). Source documents read against a list of
# themes, a design-system theme list and a business's modules. A row states one thing a case study shows; it is
# backed only by quotes that are found, verbatim, in the case-study text a pointer resolves to. A number in a row
# counts only if one of its quotes holds it. Four support states as in the ledger: a row whose quotes all resolve
# is "support_for"; one with no resolving quote is "neither", never "for" (ACHERON § 4.1.2).
from __future__ import annotations

import re

from edzio.report.guard import NUMBER, resolve

STRENGTH = ("direct", "analogous", "stretch")


def text_at(docs: dict, ptr: str):
    """The string (or list of strings, joined) at `ptr` ("projects.json:data[title=kasu].task.description.en"),
    or None when the pointer does not resolve."""
    name, path = ptr.split(":", 1)
    try:
        node = resolve(docs[name], path)
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    if isinstance(node, list) and all(isinstance(x, str) for x in node):
        return "\n".join(node)
    return node if isinstance(node, str) else None


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace(" ", " ")).strip()


def check(row: dict, docs: dict) -> dict:
    """The row with each evidence item marked found or not, its support state and the numbers its quotes back.
    Numbers in the statement that no found quote holds are listed as `unbacked`."""
    evidence, backed = [], set()
    for ev in row["evidence"]:
        text = text_at(docs, ev["ptr"])
        found = text is not None and norm(ev["quote"]) in norm(text)
        evidence.append({**ev, "found": found})
        if found:
            backed.update(NUMBER.findall(ev["quote"]))
    found = [e for e in evidence if e["found"]]
    state = "support_for" if found and len(found) == len(evidence) else ("both" if found else "neither")
    stated = NUMBER.findall(row["statement"])
    return {**row, "evidence": evidence, "support_state": state,
            "numbers": sorted(set(stated) & backed), "unbacked": sorted(set(stated) - backed)}


def coverage(rows: list[dict], requirements: list[dict]) -> list[dict]:
    """Per requirement: the strongest supported evidence. No supported row gives the state "void" (an epistemic
    void, § 13.1), stated in the report rather than hidden."""
    out = []
    for req in requirements:
        hits = [r for r in rows if req["id"] in r["ad"] and r["support_state"] == "support_for"]
        best = next((s for s in STRENGTH if any(r["strength"] == s for r in hits)), None)
        out.append({"id": req["id"], "text": req["text"], "state": best or "void",
                    "rows": sorted(r["id"] for r in hits)})
    return out


# Capability matrix with quote-checked cells (BRO-282). A keyword hit is a lead, not a finding: a cell is "pass"
# only when its quote is found, verbatim, in the text of the page it names. A hit whose quote is not found is
# dropped and counted, never shown as a pass. "fail" means the public pages don't show it, never that the product
# lacks it. A qualifier says where or how it was shown ("release notes", "on request").
CELL = ("pass", "fail")


def cell(hit: dict | None, pages: dict[str, str], qualifier: str | None = None, state: str | None = None) -> dict:
    """One cell from a keyword hit ({url, quote}) and the captured page texts (url → text). `state` forces a
    reviewed verdict ("pass" or "fail") but a forced "pass" still needs a found quote."""
    found = bool(hit) and hit.get("url") in pages and norm(hit["quote"]) in norm(pages[hit["url"]])
    verdict = state or ("pass" if found else "fail")
    if verdict not in CELL:
        raise ValueError(f"cell state must be one of {CELL}, not {verdict!r}")
    if verdict == "pass" and not found:
        verdict = "fail"
    label = f"{verdict} ({qualifier})" if qualifier else verdict
    return {"state": verdict, "label": label, "qualifier": qualifier, "found": found,
            "url": hit.get("url") if found else None, "quote": hit["quote"] if found else None,
            "dropped": bool(hit) and not found}


def capability_matrix(hits: dict[str, dict[str, dict | None]], pages: dict[str, str],
                      review: dict[tuple[str, str], dict] | None = None) -> dict:
    """hits: provider → capability → {url, quote} or None; review: (provider, capability) → {state, qualifier}.
    Returns rows per capability with one cell per provider, and how many keyword hits were dropped unconfirmed."""
    review = review or {}
    caps = list(dict.fromkeys(c for per in hits.values() for c in per))
    rows, dropped = [], 0
    for cap in caps:
        cells = {}
        for prov, per in hits.items():
            r = review.get((prov, cap), {})
            cells[prov] = cell(per.get(cap), pages, r.get("qualifier"), r.get("state"))
            dropped += cells[prov]["dropped"]
        rows.append({"capability": cap, "cells": cells, "passes": sum(c["state"] == "pass" for c in cells.values())})
    return {"rows": rows, "dropped": dropped}
