# src/edzio/evidence/public.py: the public claim set (pequdev/edzio#1). A study's report-claims.json also holds claims
# from editions that are not public, so nothing leaves by default. Two steps:
# - propose: every claim whose value appears in the public edition's text, with the sentence that states it as a
#   verbatim quote; a match on a single digit is flagged, since it can be a coincidence;
# - export: only the claims a reviewer listed in the study's allow-list (public-claims-allow.json), and only while the
#   listed quote is still found verbatim in the public edition and still holds the claim's value.
# Verdicts come from the ledger's support states: a claim is PASS only when its source supports it (UNKNOWN is
# never PASS).
# Evidence: each exported claim names the study records that support it (file, path, the file's sha256 at export),
# with the value found there when it is a number, a flag or the claim's own value (never a note it was read from), a count when it is a list or object, and the nearest source
# address and capture time the study recorded. The records themselves stay private; the sha256 commits to them.
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

from edzio.evidence.envelope import now
from edzio.report.guard import CITATION, NUMBER, STEP, forms

VERDICT = {"support_for": "PASS", "support_against": "FAIL", "conflicting": "FAIL", "neither": "UNKNOWN"}
# Study records that may back a public claim but never be named in one: people's words and their consent.
PRIVATE = re.compile(r"(^|/)(interview|consent)(/|\.json$|-)", re.I)
SUPPORT = re.compile(r"^data/research/([^:]+):(.+)$")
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


# Polish number forms (an edition with publication.lang "pl"): a decimal comma, 21,5, and thousands split by a space,
# 122 992 (normalise() has already made no-break and thin spaces plain).
POLISH = re.compile(r"(?<![\w.,])(\d{1,3}(?: \d{3})+(?:,\d+)?|\d+,\d+)(?![\w,])")


def signed_numbers(text: str, lang: str = "en") -> list[str]:
    """Numeric tokens with their sign: '-6.5' and '−6.5' stay negative, so a claim of 5 doesn't match a printed -5 and
    a claim of -5 does. A hyphen after a letter or digit (a range, a date, a word) is not a sign. With lang "pl" the
    Polish forms are added in the guard's spelling (21,5 as 21.5, 122 992 as 122992); the plain tokens stay, so a
    Polish edition can only match more, never less."""
    text = CITATION.sub(" ", text).replace("\u2212", "-")
    out = []
    pattern = [(NUMBER, lambda s: s)] + ([(POLISH, lambda s: s.replace(" ", "").replace(",", "."))] if lang == "pl" else [])
    for rx, spell in pattern:
        for m in rx.finditer(text):
            i = m.start()
            signed = i > 0 and text[i - 1] == "-" and (i < 2 or not (text[i - 2].isalnum() or text[i - 2] in "._"))
            out.append(("-" if signed else "") + spell(m.group(1)))
    return out


def _forms(value) -> set[str]:
    """The guard's spellings of a value, with numbers inside text values read with their sign as well."""
    if isinstance(value, list):
        return set().union(*(_forms(v) for v in value)) if value else set()
    return set(signed_numbers(value)) if isinstance(value, str) else forms(value)


def _hits(value, sentence: str, lang: str = "en") -> set[str]:
    return _forms(value) & set(signed_numbers(sentence, lang))


def prose(sentence: str) -> bool:
    """A sentence a reader would quote: short enough, with words in lower case, ending as a sentence ends. Flattened
    table rows and headings fail this."""
    return (len(sentence) <= 280 and sentence[-1:] in ".!?" and len(re.findall(r"\b[a-ząćęłńóśźż]{3,}\b", sentence)) >= 4)


def _rank(hit: set[str], sentence: str) -> tuple:
    digits = max(len(re.sub(r"\D", "", h)) for h in hit)
    return (digits > 1, prose(sentence), digits, -len(sentence))


def propose(claims: list[dict], text: str, lang: str = "en") -> list[dict]:
    """Candidates for the allow-list: one per claim whose value the public text states, with the sentence that states
    it most specifically (prose before table rows, more digits before fewer). `ambiguous` marks a best match that rests
    on single digits only; `prose` is false when the best match is a table row or heading, which needs a closer look."""
    out = []
    parts = sentences(text)
    for c in claims:
        found = [(s, h) for s in parts if (h := _hits(c["value"], s, lang))]
        if not found:
            continue
        sentence, hit = max(found, key=lambda f: _rank(f[1], f[0]))
        out.append({"id": c["id"], "value": c["value"], "unit": c.get("unit"), "matched": sorted(hit),
                    "ambiguous": not _rank(hit, sentence)[0], "prose": prose(sentence), "quote": sentence,
                    "verdict": VERDICT[c["support_state"]]})
    return out


def _select(items, sel: str):
    """One list item by `key=value`, a composite `k1:k2=v1:v2` (the values joined by `:`), or an index."""
    if "=" not in sel:
        return items[int(sel)]
    keys, v = sel.split("=", 1)
    hits = [x for x in items if ":".join(str(x.get(k)) for k in keys.split(":")) == v]
    if len(hits) != 1:
        raise KeyError(f"[{sel}]: {len(hits)} matches")
    return hits[0]


_MISSING = object()


def _found(doc, path: str):
    try:
        return _trail(doc, path)[-1]
    except (KeyError, IndexError, TypeError, ValueError):
        return _MISSING


def _trail(doc, path: str) -> list:
    """The nodes a support path passes through, from the document to the value. Steps as guard.resolve, plus the
    studies' conventions: `․` (U+2024) for a dot inside a key (a key with a dot written plainly is matched too, when no
    shorter key fits), `[k1:k2=v1:v2]`, and `[*]` for every item (the value is then the list of what the rest of the
    path finds in the items that have it)."""
    nodes, node = [doc], doc
    parts = path.split(".")
    i = 0
    while i < len(parts):
        name, sel = STEP.match(parts[i]).groups()
        if name:
            key = name.replace("\u2024", ".")
            j = i
            while isinstance(node, dict) and key not in node and j + 1 < len(parts):
                j += 1
                key = f"{key}.{STEP.match(parts[j]).group(1) or ''}"
                sel = STEP.match(parts[j]).group(2)
            node = node[key]
            nodes.append(node)
            i = j
        if sel == "*":
            rest = ".".join(parts[i + 1:])
            node = [v for x in node if (v := _found(x, rest)) is not _MISSING] if rest else list(node)
            nodes.append(node)
            return nodes
        if sel is not None:
            node = _select(node, sel)
            nodes.append(node)
        i += 1
    return nodes


def evidence(claim: dict, records: dict[str, bytes]) -> list[dict]:
    """The study records behind a claim, as public metadata: file, path, the file's sha256, the value there (single
    values only; a list or object gives its size), the nearest `url` and the file's `captured_at`. `records` maps a
    file name in the study folder to its bytes. A support path into people's words, or one that no longer resolves,
    fails the export."""
    out = []
    for ref in claim.get("support", {}).get("for", []):
        m = SUPPORT.match(ref)
        if not m:
            raise ValueError(f"{claim['id']}: support {ref!r} is not a study record")
        name, path = m.groups()
        if PRIVATE.search(name):
            raise ValueError(f"{claim['id']}: {name} holds people's words and is never named in public")
        if name not in records:
            raise ValueError(f"{claim['id']}: {name} missing from the study folder")
        doc = json.loads(records[name])
        try:
            trail = _trail(doc, path)
        except (KeyError, IndexError, TypeError, ValueError) as e:
            raise ValueError(f"{claim['id']}: {ref} does not resolve ({e})") from e
        node = trail[-1]
        # The nearest address: the record the path ends at, when it carries one, else the closest enclosing one
        url = next((n["url"] for n in reversed(trail) if isinstance(n, dict) and isinstance(n.get("url"), str)
                    and n["url"].startswith("https://")), None)
        item = {"file": name, "path": path, "sha256": hashlib.sha256(records[name]).hexdigest()}
        if isinstance(node, (list, dict)):
            item["count"] = len(node)
        elif not isinstance(node, str) or node == str(claim["value"]):
            item["value"] = node   # a number, a flag, or the claim's own words; never a private note it was read from
        if url:
            item["url"] = url
        captured = doc.get("captured_at") if isinstance(doc, dict) else None
        if isinstance(captured, str):
            item["captured"] = captured
        out.append(item)
    return out


def export(study: str, claims: list[dict], allow: dict, text: str, records: dict[str, bytes] | None = None) -> dict:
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
        if not _hits(c["value"], quote, allow["publication"].get("lang", "en")):
            errors.append(f"{a['id']}: the quote doesn't state the value {c['value']!r}")
            continue
        items.append({"id": f"{study}:{c['id']}", "study": study, "check": a.get("check", c["subject"]),
                      "claim": a.get("text", quote), "quote": quote, "value": c["value"], "unit": c.get("unit"),
                      "source": {"url": allow["publication"]["url"], "captured": c["valid"]["from"]},
                      "verdict": VERDICT[c["support_state"]]})
        if records is not None:
            try:
                items[-1]["evidence"] = evidence(c, records)
            except ValueError as e:
                errors.append(str(e))
    if errors:
        raise ValueError(f"{study}: " + "; ".join(errors))
    publication = {k: v for k, v in allow["publication"].items() if k != "lang"}   # the claims contract has no lang
    return {"study": study, "generated_at": now(), "publication": publication,
            "reviewed": allow["reviewed"], "items": items}
