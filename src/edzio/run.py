# src/edzio/run.py: the study-agnostic runner (BRO-207). A study is studies/<study>/ with study.yaml (checked
# against schemas/study.schema.json) and step scripts listed under `steps`. From the repo root:
#   uv run edzio run <study> list|all|<step id>...
# Each step runs as its own process from the repo root, so a step's prints stay its verdict lines.
from __future__ import annotations

import json
import subprocess
import sys
import time

import yaml
from jsonschema import Draft7Validator

from edzio.paths import ROOT, SCHEMAS, study_dir


def load(study: str) -> dict:
    doc = yaml.safe_load((study_dir(study) / "study.yaml").read_text())
    schema = json.loads((SCHEMAS / "study.schema.json").read_text())
    errors = [f"{'/'.join(map(str, e.absolute_path)) or '/'}: {e.message}" for e in Draft7Validator(schema).iter_errors(doc)]
    if errors:
        raise SystemExit(f"✖ {study}/study.yaml:\n  " + "\n  ".join(errors))
    for s in doc.get("steps", []):
        if not (study_dir(study) / s["script"]).exists():
            raise SystemExit(f"✖ {study}: step {s['id']} script {s['script']} not found")
    return doc


def subject(study):
    """The one site a study is about. None for a survey, whose sites are all `reference`: it compares nobody."""
    roles = [s["role"] for s in study["sites"]]
    if roles and set(roles) == {"reference"}:
        return None
    if roles.count("subject") != 1:
        raise SystemExit(f"✖ {study['study']}: needs exactly one subject, or only reference sites (a survey)")
    return study["sites"][roles.index("subject")]


def run(study: str, which: list[str]) -> int:
    doc = load(study)
    steps = doc.get("steps", [])
    if not which or which == ["list"]:
        for s in steps:
            print(f"{s['id']:<14} {s['script']:<26} {s.get('ticket', ''):<8} {s.get('needs', '')}")
        return 0
    chosen = steps if which == ["all"] else [s for s in steps if s["id"] in which]
    unknown = set(which) - {s["id"] for s in steps} - {"all"}
    if unknown:
        raise SystemExit(f"✖ unknown step(s): {', '.join(sorted(unknown))}")
    for s in chosen:
        t = time.time()
        code = subprocess.call([sys.executable, str(study_dir(study) / s["script"]), *s.get("args", [])], cwd=ROOT)
        print(f"{'✔' if code == 0 else '✖'} {study}/{s['id']} ({time.time() - t:.1f} s)", flush=True)
        if code:
            return code
    return 0
