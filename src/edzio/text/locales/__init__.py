# src/edzio/text/locales/__init__.py: language packs for stylometry and readability (BRO-207). Each pack
# has FEATURES (regex per 1,000-word rate), FUNCTION_WORDS (for Burrows' Delta), WORD and SENT patterns, JARGON.
from __future__ import annotations

from importlib import import_module

LANGS = ("pl", "en")


def pack(lang: str):
    if lang not in LANGS:
        raise ValueError(f"no language pack for {lang!r}; have {LANGS}")
    return import_module(f".{lang}", __name__)
