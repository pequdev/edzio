# src/edzio/util.py: small helpers shared across the toolkit (BRO-207 cleanup): URL slugs, origins
# and writing a curated data file only after it validates against its schema (the contract in evidence/schemas).
from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

from edzio.paths import DATA


def slug(url: str, limit: int = 90) -> str:
    """A filesystem-safe name for a URL: no scheme, no fragment, non-alphanumerics as dashes."""
    s = re.sub(r"^https?://", "", url).split("#")[0].strip("/")
    return re.sub(r"[^a-zA-Z0-9]+", "-", s)[:limit] or "root"


def origin(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


def write_doc(study: str, name: str, doc: dict, indent: int = 1):
    """Validate `doc` against the schema contract.json maps `name` to, then write data/research/<study>/<name>.
    Raises with every error listed; nothing invalid reaches the data folder."""
    from edzio.evidence.validate import schema_for, validate_doc
    errors = validate_doc(doc, schema_for(name))
    if errors:
        raise ValueError(f"{study}/{name}: " + "; ".join(errors[:10]))
    path = DATA / study / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=indent, ensure_ascii=False) + "\n")
    return path


def merge_doc(study: str, name: str, doc: dict, key: tuple[str, ...], indent: int = 1):
    """Write `doc` like write_doc, but keep the items other steps wrote: an existing item whose `key` fields equal a new
    item's is replaced in place, other existing items stay, new ones are appended. Several steps share one file
    (rubric-scores.json: the vendor Decalogue from the surface review, app rubrics from the app benchmark)."""
    path = DATA / study / name
    old = json.loads(path.read_text())["items"] if path.exists() else []
    new = {tuple(i.get(k) for k in key): i for i in doc["items"]}
    merged = [new.pop(tuple(i.get(k) for k in key), i) for i in old]
    return write_doc(study, name, {**doc, "items": merged + list(new.values())}, indent=indent)
