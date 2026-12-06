# src/edzio/text/readability.py: readability, a text-integrity gate and plain-language proxies (BRO-207).
#
# - Readability: Flesch reading ease, Flesch–Kincaid grade, SMOG (textstat; English formulas, so Polish text gets
#   only the length measures).
# - Integrity gate: the statistics are ported from ACHERON tools/acheron/text_integrity.py (WP-39: char and token
#   entropy, the SUSPECT_TOKEN_V1 rule, dictionary hit rate). Undefined statistics are None, never zero. The gate
#   catches cookie banners, menus and broken extraction before a text is profiled; a failed gate means "do not
#   profile", not "bad copy". Parity with the source is tested in tests/test_s3_toolkit.py.
# - Plain-language proxies for the automatable parts of AHRQ PEMAT and the CDC Clear Communication Index. They are
#   proxies (marked so in every output), not the instruments: those need a human rater (BRO-211).
from __future__ import annotations

import math
import re
import statistics
import unicodedata
from collections import Counter

from edzio.text.locales import pack

EDGE_PUNCTUATION = ".,;:!?\"'()[]{}«»“”‘’"

# ---- ported from acheron text_integrity.py (same definitions) ----


def normalize(text: str) -> str:
    """NFC normalization and whitespace collapse; the declared input of every statistic."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def tokens(text: str) -> list[str]:
    return normalize(text).split(" ") if normalize(text) else []


def shannon_bits(counts: Counter) -> float | None:
    """Plug-in Shannon entropy in bits; None when the support is empty (undefined, not zero)."""
    total = sum(counts.values())
    if total == 0:
        return None
    return -sum(c / total * math.log2(c / total) for c in counts.values() if c)


def char_entropy(text: str) -> float | None:
    return shannon_bits(Counter(ch for ch in normalize(text) if not ch.isspace()))


def token_entropy(text: str) -> float | None:
    return shannon_bits(Counter(t.casefold() for t in tokens(text)))


def suspect_token(token: str) -> bool:
    """SUSPECT_TOKEN_V1: no letter, a run of four identical characters, or under half alphanumeric."""
    if not any(ch.isalpha() for ch in token):
        return not token.strip(EDGE_PUNCTUATION).isdigit()
    if any(token[i] == token[i + 1] == token[i + 2] == token[i + 3] for i in range(len(token) - 3)):
        return True
    return sum(ch.isalnum() for ch in token) / len(token) < 0.5


def rate(numerator: int, denominator: int) -> float | None:
    return None if denominator == 0 else numerator / denominator


def suspect_token_rate(text: str) -> float | None:
    ts = tokens(text)
    return rate(sum(suspect_token(t) for t in ts), len(ts))


def lexical_form(token: str) -> str:
    return token.strip(EDGE_PUNCTUATION).casefold()


def dictionary_hit_rate(text: str, lexicon) -> float | None:
    """Share of alphabetic tokens found in a supplied, versioned lexicon; None without one."""
    if lexicon is None:
        return None
    words = [lexical_form(t) for t in tokens(text) if any(ch.isalpha() for ch in t)]
    return rate(sum(w in lexicon for w in words), len(words))

# ---- gate ----


GATE = {"min_words": 120, "max_suspect_rate": 0.08, "min_char_entropy": 3.8, "max_char_entropy": 5.2,
        "max_repeated_line_share": 0.5, "min_sentence_len": 5.0}


def repeated_line_share(text: str, others: list[str] | None = None) -> float | None:
    """Share of this text's lines that also occur in other pages of the same site (menus, footers, banners)."""
    lines = [normalize(x) for x in text.splitlines() if len(normalize(x)) > 2]
    if not lines or not others:
        return None
    seen = Counter(normalize(x) for o in others for x in set(o.splitlines()) if len(normalize(x)) > 2)
    return sum(1 for x in lines if seen[x] > 0) / len(lines)


def gate(text: str, lang: str = "en", others: list[str] | None = None, lexicon=None, limits: dict | None = None) -> dict:
    """Integrity statistics and a verdict: PASS, FAIL (with reasons) or UNKNOWN when a statistic is undefined."""
    lim = {**GATE, **(limits or {})}
    lp = pack(lang)
    words = lp.WORD.findall(text)
    sents = [len(lp.WORD.findall(s)) for s in lp.SENT.split(text) if lp.WORD.findall(s)]
    stats = {"words": len(words), "char_entropy_bits": char_entropy(text), "token_entropy_bits": token_entropy(text),
             "suspect_token_rate": suspect_token_rate(text), "dictionary_hit_rate": dictionary_hit_rate(text, lexicon),
             "repeated_line_share": repeated_line_share(text, others),
             "sentence_len": statistics.mean(sents) if sents else None}
    reasons, unknown = [], []
    if stats["words"] < lim["min_words"]:
        reasons.append(f"words {stats['words']} < {lim['min_words']}")
    for key, lo, hi in (("suspect_token_rate", None, lim["max_suspect_rate"]),
                        ("char_entropy_bits", lim["min_char_entropy"], lim["max_char_entropy"]),
                        ("repeated_line_share", None, lim["max_repeated_line_share"]),
                        ("sentence_len", lim["min_sentence_len"], None)):
        v = stats[key]
        if v is None:
            unknown.append(key)
        elif (lo is not None and v < lo) or (hi is not None and v > hi):
            reasons.append(f"{key} {v:.3f} outside [{lo}, {hi}]")
    verdict = "FAIL" if reasons else ("UNKNOWN" if any(k != "repeated_line_share" for k in unknown) else "PASS")
    return {"verdict": verdict, "reasons": reasons, "unknown": unknown,
            "stats": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in stats.items()}}

# ---- readability and plain-language proxies ----


PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being)\s+(\w+ly\s+)?\w+(ed|en)\b", re.I)
NUMBER_HARD = re.compile(r"\b\d+[.,]\d+\b|\b\d+\s?/\s?\d+\b|\bp\s?[<=]\s?0?\.\d+")


def readability(text: str, lang: str = "en") -> dict:
    lp = pack(lang)
    words = lp.WORD.findall(text)
    n = max(len(words), 1)
    sents = [len(lp.WORD.findall(s)) for s in lp.SENT.split(text) if lp.WORD.findall(s)]
    out = {"words": len(words), "sentence_len": round(statistics.mean(sents), 2) if sents else None,
           "long_words_share": round(sum(1 for w in words if len(w) >= 7) / n, 4)}
    if lang == "en":
        import textstat
        textstat.set_lang("en")
        out.update({"flesch_reading_ease": round(textstat.flesch_reading_ease(text), 2),
                    "fk_grade": round(textstat.flesch_kincaid_grade(text), 2),
                    "smog": round(textstat.smog_index(text), 2) if len(sents) >= 3 else None})
    return out


def plain_language(text: str, lang: str = "en") -> dict:
    """Proxies for automatable PEMAT understandability and CDC CCI items. Each is a rate or share with the item it
    stands in for; a human rater decides the item (BRO-211)."""
    lp = pack(lang)
    words = [w.lower() for w in lp.WORD.findall(text)]
    n = max(len(words), 1)
    sents = [s for s in lp.SENT.split(text) if lp.WORD.findall(s)]
    jargon = Counter(w for w in words if w in set(lp.JARGON))
    long_sents = sum(1 for s in sents if len(lp.WORD.findall(s)) > 25)
    return {
        "kind": "proxy",
        "jargon_per_1000": round(sum(jargon.values()) * 1000 / n, 2),            # PEMAT 3: medical terms defined
        "jargon_terms": dict(jargon.most_common(10)),
        "passive_share": round(len(PASSIVE.findall(text)) / max(len(sents), 1), 4),  # PEMAT 4: active voice
        "hard_numbers_per_1000": round(len(NUMBER_HARD.findall(text)) * 1000 / n, 2),  # PEMAT 5–6, CCI 4.x
        "long_sentence_share": round(long_sents / max(len(sents), 1), 4),          # CCI 3.x: plain language
        "first_sentence_words": len(lp.WORD.findall(sents[0])) if sents else None,  # CCI 1.x: main message first
    }
