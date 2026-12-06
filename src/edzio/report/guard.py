# src/edzio/report/guard.py: the report claims guard (BRO-212), after the pequ.dev fact guard. A report
# states a number only if the study's ledger holds it: each claim is read from the study data by a pointer, so its
# value is never typed by hand, and a report text is checked for numbers that no claim, declared target or
# allowed constant accounts for.
from __future__ import annotations

import re

from edzio.evidence import ledger

STEP = re.compile(r"^([^\[\]]+)?(?:\[(.+)\])?$")
CITATION = re.compile(r"§\s*\d+(?:\.\d+)*(?:[–-]\d+(?:\.\d+)*)?|WP-\d+(?:[–-]WP-\d+)?|§ T\.\d+(?:[–-]T\.\d+)?")
NUMBER = re.compile(r"(?<![\w.])(\d{4}-\d\d-\d\d|\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\w])")


def resolve(doc, path: str):
    """`items[id=nightbalance].apple.last_update`, `items[0].a`, `a.b`: list items by key=value or index.
    Raises KeyError when a step does not resolve."""
    node = doc
    for part in path.split("."):
        name, sel = STEP.match(part).groups()
        if name:
            node = node[name]
        if sel is None:
            continue
        if "=" in sel:
            k, v = sel.split("=", 1)
            hits = [x for x in node if str(x.get(k)) == v]
            if len(hits) != 1:
                raise KeyError(f"{part}: {len(hits)} matches")
            node = hits[0]
        else:
            node = node[int(sel)]
    return node


def claim(cid: str, subject: str, predicate: str, docs: dict, ref: str, *, unit: str | None = None,
          transform=None, quote: str | None = None, at: str, family: str = "study-data") -> dict:
    """A ledger entry whose value is read from `docs` at `ref` ("file.json:path"); `transform` may round or count.
    A pointer that does not resolve gives support_state "neither" and value None, never a guess."""
    name, path = ref.split(":", 1)
    try:
        value = resolve(docs[name], path)
        value = transform(value) if transform else value
        found = True
    except (KeyError, IndexError, TypeError, ValueError):
        value, found = None, False
    return ledger.entry(cid, subject, predicate, value, unit=unit, quote=quote,
                        source={"url": None, "family": family, "domain": "filing" if family == "study-data" else family},
                        valid_from=at, tx_from=at, origin="extracted" if transform is None else "inferred",
                        support={"for": [f"data/research/{ref}"] if found else [], "against": []})


def forms(value) -> set[str]:
    """The spellings a value may take in prose: 4.64, 13,483 and 13483, 3.0 and 3, a date as is."""
    out: set[str] = set()
    vals = value if isinstance(value, list) else [value]
    for v in vals:
        if isinstance(v, bool) or v is None:
            continue
        if isinstance(v, (int, float)):
            f = float(v)
            for s in (f"{f:g}", f"{f:,.0f}", f"{f:.0f}", f"{f:.1f}", f"{f:.2f}", f"{f:,.1f}"):
                out.add(s)
            if f.is_integer():
                out.add(f"{int(f):,}")
            if 0 < f <= 1:
                out.add(f"{f * 100:.0f}")
        elif isinstance(v, str):
            out.update(NUMBER.findall(v))
    return out


def numbers(text: str) -> list[str]:
    """Numeric tokens in prose; section citations (§ 10.1, WP-05, § T.1–T.5) are references, not claims."""
    return NUMBER.findall(CITATION.sub(" ", text))


def unbacked(text: str, claims: list[dict], declared: set[str] = frozenset(), allow: set[str] = frozenset()) -> list[str]:
    """Numbers in `text` that no supported claim, declared value or allowed constant accounts for."""
    known = set(allow) | set(declared)
    for c in claims:
        if c["support_state"] == "support_for":
            known |= forms(c["value"])
    return sorted({n for n in numbers(text) if n not in known})
