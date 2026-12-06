# src/edzio/evidence/public.py: the public claim set (pequdev/edzio#1). A study's report-claims.json also holds claims
# from editions that are not public, so nothing leaves by default. Two steps:
# - propose: every claim whose value appears in the public edition's text, with the sentence that states it as a
#   verbatim quote; a match on a single digit is flagged, since it can be a coincidence;
# - export: only the claims a reviewer listed in the study's allow-list (public-claims-allow.json), and only while the
#   listed quote is still found verbatim in the public edition and still holds the claim's value.
# Verdicts come from the ledger's support states: a claim is PASS only when its source supports it (UNKNOWN is
# never PASS).
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from edzio.evidence.envelope import now
from edzio.report.guard import CITATION, NUMBER, forms

VERDICT = {"support_for": "PASS", "support_against": "FAIL", "conflicting": "FAIL", "neither": "UNKNOWN"}
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9„\"(])")


def normalise(text: str) -> str:
    """PDF text as one comparable string: soft hyphens and line-break hyphens joined, no-break and thin spaces made
    plain, runs of white space collapsed. The same function runs on quotes, so a quote and its source compare equal."""
    text = unicodedata.normalize("NFC", text).replace("­", "")
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    text = re.sub(r"[    ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def pdf_text(path: Path) -> str:
    """The edition's text without its running header and footer: a line repeated on at least half of the pages
    (byline, links, page furniture) is layout, not a statement."""
    import logging

    import pdfplumber
    logging.getLogger("pdfminer").setLevel(logging.ERROR)
    with pdfplumber.open(path) as pdf:
        pages = [(page.extract_text() or "").splitlines() for page in pdf.pages]
    return without_furniture(pages)


def without_furniture(pages: list[list[str]]) -> str:
    """Pages as lines, joined without the lines repeated on at least half of the pages (three pages or more)."""
    from collections import Counter
    strip = lambda line: re.sub(r"\d+", "#", line.strip())   # noqa: E731  (page numbers differ, the line doesn't)
    seen = Counter(k for lines in pages for k in {strip(line) for line in lines if line.strip()})
    furniture = {k for k, n in seen.items() if len(pages) > 2 and n >= len(pages) / 2}
    return normalise("\n".join(line for lines in pages for line in lines if strip(line) not in furniture))


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE.split(text) if s.strip()]


def edition(folder: Path, pdf: str) -> Path:
    """The public edition's file: a PDF directly inside the study's documents/public/. A name that resolves anywhere
    else (an absolute path, `..`, a link out) is refused, so private text can never stand in as public evidence."""
    base = (folder / "documents" / "public").resolve()
    path = (base / pdf).resolve()
    if path.parent != base or path.suffix.lower() != ".pdf":
        raise ValueError(f"the public edition must be a PDF in {base}: {pdf!r}")
    return path


def signed_numbers(text: str) -> list[str]:
    """Numeric tokens with their sign: '-6.5' and '−6.5' stay negative, so a claim of 5 doesn't match a printed -5 and
    a claim of -5 does. A hyphen after a letter or digit (a range, a date, a word) is not a sign."""
    text = CITATION.sub(" ", text).replace("\u2212", "-")
    out = []
    for m in NUMBER.finditer(text):
        i = m.start()
        signed = i > 0 and text[i - 1] == "-" and (i < 2 or not (text[i - 2].isalnum() or text[i - 2] in "._"))
        out.append(("-" if signed else "") + m.group(1))
    return out


def _forms(value) -> set[str]:
    """The guard's spellings of a value, with numbers inside text values read with their sign as well."""
    if isinstance(value, list):
        return set().union(*(_forms(v) for v in value)) if value else set()
    return set(signed_numbers(value)) if isinstance(value, str) else forms(value)


def _hits(value, sentence: str) -> set[str]:
    return _forms(value) & set(signed_numbers(sentence))


def prose(sentence: str) -> bool:
    """A sentence a reader would quote: short enough, with words in lower case, ending as a sentence ends. Flattened
    table rows and headings fail this."""
    return (len(sentence) <= 280 and sentence[-1:] in ".!?" and len(re.findall(r"\b[a-ząćęłńóśźż]{3,}\b", sentence)) >= 4)


def _rank(hit: set[str], sentence: str) -> tuple:
    digits = max(len(re.sub(r"\D", "", h)) for h in hit)
    return (digits > 1, prose(sentence), digits, -len(sentence))


def propose(claims: list[dict], text: str) -> list[dict]:
    """Candidates for the allow-list: one per claim whose value the public text states, with the sentence that states
    it most specifically (prose before table rows, more digits before fewer). `ambiguous` marks a best match that rests
    on single digits only; `prose` is false when the best match is a table row or heading, which needs a closer look."""
    out = []
    parts = sentences(text)
    for c in claims:
        found = [(s, h) for s in parts if (h := _hits(c["value"], s))]
        if not found:
            continue
        sentence, hit = max(found, key=lambda f: _rank(f[1], f[0]))
        out.append({"id": c["id"], "value": c["value"], "unit": c.get("unit"), "matched": sorted(hit),
                    "ambiguous": not _rank(hit, sentence)[0], "prose": prose(sentence), "quote": sentence,
                    "verdict": VERDICT[c["support_state"]]})
    return out


def export(study: str, claims: list[dict], allow: dict, text: str) -> dict:
    """The public claim set from the reviewed allow-list. Fails on an id that isn't in the ledger, a quote that the
    public edition no longer contains, or a quote that no longer states the claim's value."""
    by_id = {c["id"]: c for c in claims}
    errors, items = [], []
    for a in allow["items"]:
        c = by_id.get(a["id"])
        if c is None:
            errors.append(f"{a['id']}: not in the study's ledger")
            continue
        quote = normalise(a["quote"])
        if quote not in text:
            errors.append(f"{a['id']}: quote not found in the public edition")
            continue
        if not _hits(c["value"], quote):
            errors.append(f"{a['id']}: the quote doesn't state the value {c['value']!r}")
            continue
        items.append({"id": f"{study}:{c['id']}", "study": study, "check": a.get("check", c["subject"]),
                      "claim": a.get("text", quote), "quote": quote, "value": c["value"], "unit": c.get("unit"),
                      "source": {"url": allow["publication"]["url"], "captured": c["valid"]["from"]},
                      "verdict": VERDICT[c["support_state"]]})
    if errors:
        raise ValueError(f"{study}: " + "; ".join(errors))
    return {"study": study, "generated_at": now(), "publication": allow["publication"],
            "reviewed": allow["reviewed"], "items": items}
