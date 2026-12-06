# src/edzio/text/sanitise.py: masking before storage (BRO-210, whitepaper § 10.8). Store reviews and
# any user-written text lose emails, phone numbers, handles, links, names after a title or an introduction, and dose
# details before they are kept; only aggregates and masked quotes are stored. Masking is idempotent: masked text
# masks to itself.
from __future__ import annotations

import re

RULES = [   # (label, pattern); order matters: links and emails before handles
    ("LINK", re.compile(r"\bhttps?://\S+|\bwww\.\S+", re.I)),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+(\.[\w-]+)+\b")),
    ("HANDLE", re.compile(r"(?<![\w\]])@\w{2,}")),
    ("PHONE", re.compile(r"(?<!\w)\+?\d[\d ()./-]{6,}\d(?!\w)")),
    ("DOSE", re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:mg|mcg|µg|μg|g|ml|mL|units?|iu|IU|u|tablets?|pills?|capsules?|puffs?|drops?|mmol/l|mg/dl)\b", re.I)),
    ("NAME", re.compile(r"\b(?:Dr|Doctor|Mr|Mrs|Ms|Nurse|Prof)\.?\s+[A-Z][\w'-]+(?:\s+[A-Z][\w'-]+)?")),
    ("NAME", re.compile(r"\b(?:[Mm]y name is|I am|I'm)\s+[A-Z][a-z'-]+")),
]
TOKEN = re.compile(r"\[(LINK|EMAIL|HANDLE|PHONE|DOSE|NAME)\]")


def mask(text: str) -> str:
    """Replace personal and dosage details with [LABEL] tokens."""
    if not text:
        return text
    out = text
    for label, rx in RULES:
        out = rx.sub(f"[{label}]", out)
    return out


def leaks(text: str) -> list[str]:
    """Labels whose pattern still matches outside a mask token (should be empty after mask)."""
    bare = TOKEN.sub(" | ", text or "")   # a token separates words: "Doctor [EMAIL] Anna" is no titled name
    return sorted({label for label, rx in RULES if rx.search(bare)})
