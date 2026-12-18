# src/edzio/text/claims.py: claim extraction and typing for vendor copy (BRO-207), Layer V.
#
# Rules first (ACHERON TKF_07: deterministic, replayable), Claude for what rules miss, and every extraction is an
# inference with provenance (whitepaper § 13.1): the record says what the page states, its origin is the extraction.
# Types: regulatory, scale, outcome, award, social_proof, date. Each claim records whether it carries a number and
# whether the page gives a source for it (a link, a citation or a footnote marker near the sentence).
# Precision and recall are measured on a frozen, hand-labelled set before use in the report (§ 3.4, BRO-211).
from __future__ import annotations

import re

from edzio.evidence.ledger import entry

PATTERNS: dict[str, list[tuple[str, str]]] = {
    "regulatory": [
        ("iso", r"\bISO\s?(\d{4,5})(?::(\d{4}))?\b"),
        ("iec", r"\bIEC\s?(\d{4,5}(?:-\d+)?)(?::(\d{4}))?\b"),
        ("ul", r"\bUL\s?(\d{4})\b"),
        ("regime", r"\b(MDR|IVDR|MDD|HIPAA|GDPR|CPRA|SOC ?2|FDA|510\(k\)|De Novo|CE[- ]mark(?:ed|ing)?)(?!\w)"),
        ("class", r"\b(?:SaMD\s+)?[Cc]lass\s+(I{1,3}|IIa|IIb)\b"),
    ],
    "scale": [
        ("count", r"(?:(over|more than|almost|nearly|around|about|up to)\s+)?(\d[\d,.]*)\s?(\+)?\s?"
                  r"(million|thousand|k)?\s*(professionals|employees|people|staff|experts|clinicians|countries|"
                  r"programs|programmes|projects|clients|partners|patients|users|therapy areas|years|devices)\b"),
    ],
    "outcome": [
        ("pct", r"\b(\d+(?:[.,]\d+)?)\s?(%|percent)\s+((?:\w+\s){0,4}?)(improv\w*|reduc\w*|increas\w*|higher|lower|"
                r"better|fewer|adherence|engagement|retention|decrease\w*)\b"),
        ("fold", r"\b(\d+(?:[.,]\d+)?)\s?(x|times|fold)\s+((?:\w+\s){0,3}?)(more|higher|faster|better|fewer)\b"),
        ("verb_pct", r"\b(improv\w*|reduc\w*|increas\w*|decreas\w*|rose|fell|grew|dropped|cut)\s+(?:by\s+)?(\d+(?:[.,]\d+)?)\s?(%|percent)"),
    ],
    "award": [("award", r"\b([A-Z][\w&.\- ]{2,60}?(?:Award|Awards|Company of the Year|Winner|Finalist))\b")],
    "social_proof": [("proof", r"\b(trusted by|chosen by|clients include|working with|partnered with|partners include)\b")],
    "date": [
        ("since", r"\b(since|founded in|established in|est\.)\s+((?:19|20)\d{2})\b"),
        ("years", r"\b(\d{1,3})\s?\+?\s?years?\s+(?:of\s+)?(experience|history|in business|track record)\b"),
    ],
}
COMPILED = {t: [(k, re.compile(rx, re.I if t != "award" else 0)) for k, rx in rules] for t, rules in PATTERNS.items()}
SOURCE_HINT = re.compile(r"(\[\d+\]|\(\d{4}\)|source:|according to|study|published|journal|doi\.org|†|\*)", re.I)
SENT = re.compile(r"(?<=[.!?])\s+|\n+")
QUALIFIER = {"over": ">=", "more than": ">=", "almost": "<=", "nearly": "<=", "up to": "<=", "around": "~",
             "about": "~"}


def _number(text: str) -> float | None:
    try:
        return float(text.replace(",", ""))
    except (TypeError, ValueError):
        return None


def extract(text: str, url: str | None = None, linked_sentences: set[int] | None = None) -> list[dict]:
    """All rule matches with their sentence, span, type, value, unit and comparator. `linked_sentences` are indexes
    of sentences that contain a hyperlink in the page (a source the reader can follow)."""
    out = []
    for si, sent in enumerate(s for s in SENT.split(text) if s.strip()):
        has_source = bool(SOURCE_HINT.search(sent)) or bool(linked_sentences and si in linked_sentences)
        for ctype, rules in COMPILED.items():
            for kind, rx in rules:
                for m in rx.finditer(sent):
                    c = {"type": ctype, "rule": f"{ctype}.{kind}", "text": m.group(0).strip(), "sentence": sent.strip(),
                         "sentence_index": si, "url": url, "has_source": has_source, "value": None, "unit": None,
                         "comparator": "="}
                    if ctype == "scale":
                        qual, num, plus, mult, unit = m.groups()
                        v = _number(num)
                        if v is not None and mult:
                            v *= {"million": 1e6, "thousand": 1e3, "k": 1e3}[mult.lower()]
                        c.update(value=v, unit=unit.lower(),
                                 comparator=">=" if plus else QUALIFIER.get((qual or "").lower(), "="))
                    elif ctype == "outcome" and kind == "verb_pct":
                        c.update(value=_number(m.group(2)), unit=m.group(3).lower(), metric=m.group(1).lower())
                    elif ctype == "outcome":
                        c.update(value=_number(m.group(1)), unit=m.group(2).lower(), metric=m.group(4).lower())
                    elif ctype == "regulatory":
                        c.update(value=m.group(1).upper() if kind in ("iso", "iec", "ul") else m.group(1),
                                 unit=kind, edition=(m.group(2) if kind in ("iso", "iec") and m.lastindex >= 2 else None))
                    elif ctype == "date" and kind == "since":
                        c.update(value=int(m.group(2)), unit="year", comparator="=")
                    elif ctype == "date" and kind == "years":
                        c.update(value=int(m.group(1)), unit="years", comparator=">=" if "+" in m.group(0) else "=")
                    c["has_number"] = c["value"] is not None and ctype in ("scale", "outcome", "date")
                    out.append(c)
    return dedupe(out)


PERSONAL = re.compile(r"\b(he|she|his|her|hers|him|himself|herself|wife|husband|lives in)\b", re.I)


def personal(sentence: str) -> bool:
    """A sentence about a person (a team bio): its claims describe someone, not the company, and stay out of the
    ledger (§ 10.8: no person-level data)."""
    return bool(PERSONAL.search(sentence or ""))


def drop_personal(claims: list[dict]) -> list[dict]:
    return [c for c in claims if not personal(c["sentence"])]


def dedupe(claims: list[dict]) -> list[dict]:
    """One claim per (sentence, type, text): overlapping rules on the same words count once (Lilith's rule)."""
    seen, out = set(), []
    for c in claims:
        key = (c["sentence_index"], c["type"], c["text"].lower())
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def evidence_density(claims: list[dict]) -> dict:
    """Outcome claims with a number and a source against all outcome-like claims; regulatory claims count apart."""
    outcomes = [c for c in claims if c["type"] == "outcome"]
    return {"claims": len(claims), "outcome": len(outcomes),
            "outcome_with_source": sum(c["has_source"] for c in outcomes),
            "regulatory": sum(c["type"] == "regulatory" for c in claims),
            "scale": sum(c["type"] == "scale" for c in claims),
            "unsourced_numbers": sum(c["has_number"] and not c["has_source"] for c in claims)}


def to_entries(claims: list[dict], subject: str, *, family: str, domain: str, valid_from: str, tx_from: str,
               prefix: str) -> list[dict]:
    """Ledger entries for claims; predicate = type.unit (e.g. scale.professionals). Valid from the page's
    publication or first-seen time (pass a day interval start when only a date is known)."""
    rows = []
    for i, c in enumerate(claims, 1):
        rows.append(entry(f"{prefix}-{i}", subject, f"{c['type']}.{c.get('unit') or c['rule'].split('.')[1]}",
                          c["value"] if c["value"] is not None else c["text"],
                          source={"url": c["url"], "family": family, "domain": domain},
                          valid_from=valid_from, tx_from=tx_from, unit=c.get("unit"), comparator=c["comparator"],
                          quote=c["sentence"][:300], claim_type=c["type"]))
    return rows


# Identifier consistency (BRO-282): the same identifier spelt two ways across a corpus, such as an event name with
# two letters swapped. Only UPPER_SNAKE or CamelCase names of 6 characters or more are compared; a pair is reported
# when one edit (a substitution, insertion, deletion or swap of neighbours) turns one into the other. The rarer
# spelling is the likely slip; both counts are kept, since the reader decides.
IDENT = re.compile(r"\b(?:[A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+|[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+)\b")


def _one_edit(a: str, b: str) -> bool:
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1
                                  and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    short, long_ = sorted((a, b), key=len)
    return any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def identifier_variants(texts: str | list[str], min_len: int = 6) -> list[dict]:
    """Pairs of near-identical identifiers: [{likely, rare, count_likely, count_rare}], most frequent first."""
    from collections import Counter
    corpus = texts if isinstance(texts, str) else "\n".join(texts)
    seen = Counter(m for m in IDENT.findall(corpus) if len(m) >= min_len)
    names = sorted(seen)
    pairs = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if _one_edit(a, b):
                likely, rare = (a, b) if seen[a] >= seen[b] else (b, a)
                pairs.append({"likely": likely, "rare": rare, "count_likely": seen[likely], "count_rare": seen[rare]})
    return sorted(pairs, key=lambda p: (-p["count_likely"], p["likely"]))
