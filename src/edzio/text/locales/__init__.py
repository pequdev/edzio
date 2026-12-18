# src/edzio/text/locales/__init__.py: language packs for stylometry and readability (BRO-207). Each pack
# has FEATURES (regex per 1,000-word rate), FUNCTION_WORDS (for Burrows' Delta), WORD and SENT patterns, JARGON.
from __future__ import annotations

import json
from importlib import import_module
from pathlib import Path

LANGS = ("pl", "en")
PACKS = Path(__file__).parent / "packs"


def pack(lang: str):
    if lang not in LANGS:
        raise ValueError(f"no language pack for {lang!r}; have {LANGS}")
    return import_module(f".{lang}", __name__)


def domains() -> list[str]:
    """The domain lexicon packs shipped in locales/packs/ (one JSON file each)."""
    return sorted(p.stem for p in PACKS.glob("*.json"))


def domain(name: str) -> dict[str, str]:
    """A domain lexicon pack: feature name → regex, counted per 1,000 words on lower-cased text. A pack adds
    features a market's copy needs (telecom: technical, cost, control, security, travel) to a language pack."""
    path = PACKS / f"{name}.json"
    if not path.is_file():
        raise ValueError(f"no domain pack {name!r}; have {domains()}")
    return json.loads(path.read_text())["features"]
