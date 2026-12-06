# src/edzio/evidence/validate.py: validates data/research/<study>/*.json against the toolkit's
# schemas (BRO-200); the file-to-schema map is schemas/contract.json, shared with validate-data.mjs.
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft7Validator
from referencing import Registry, Resource

from edzio.paths import DATA, SCHEMAS


def registry() -> Registry:
    resources = []
    for f in SCHEMAS.glob("*.schema.json"):
        schema = json.loads(f.read_text())
        resources.append((schema["$id"], Resource.from_contents(schema)))
    return Registry().with_resources(resources)


def validator(schema_file: str) -> Draft7Validator:
    schema = json.loads((SCHEMAS / schema_file).read_text())
    return Draft7Validator(schema, registry=registry())


def schema_for(data_file: str) -> str:
    """The schema contract.json assigns to a data file name, e.g. findings.json → findings.schema.json."""
    contract = json.loads((SCHEMAS / "contract.json").read_text())
    if data_file not in contract:
        raise KeyError(f"{data_file}: no schema in contract.json")
    return contract[data_file]


def validate_doc(doc: dict, schema_file: str) -> list[str]:
    return [f"{'/'.join(map(str, e.absolute_path)) or '/'}: {e.message}"
            for e in validator(schema_file).iter_errors(doc)]


def validate_all(root: Path = DATA) -> list[str]:
    contract = json.loads((SCHEMAS / "contract.json").read_text())
    errors = []
    if not root.exists():
        return errors
    for study in sorted(p for p in root.iterdir() if p.is_dir()):
        for f in sorted(study.glob("*.json")):
            schema = contract.get(f.name)
            where = f"research/{study.name}/{f.name}"
            if not schema:
                errors.append(f"{where}: no schema in src/edzio/evidence/schemas/contract.json")
                continue
            try:
                doc = json.loads(f.read_text())
            except json.JSONDecodeError as e:
                errors.append(f"{where}: unreadable JSON ({e})")
                continue
            errors += [f"{where}: {m}" for m in validate_doc(doc, schema)]
    return errors
