# tests/contract/test_contract.py: schemas, the data contract and study definitions agree, in Python and
# in ajv (BRO-213). The committed study data must get the same verdict from both validators, and so must deliberately
# broken copies of it, so the two implementations can't drift apart silently.
import copy
import json
import os
import shutil
import subprocess

import pytest
import yaml
from jsonschema import Draft7Validator

from edzio import rubrics
from edzio.evidence.validate import registry, schema_for, validate_doc
from edzio.paths import ROOT, SCHEMAS, TOOLKIT, studies
from edzio.run import load, subject

SCHEMA_FILES = sorted(SCHEMAS.glob("*.schema.json"))
CONTRACT = json.loads((SCHEMAS / "contract.json").read_text())
RUBRIC_SCHEMA = json.loads((rubrics.HERE / "rubric.schema.json").read_text())


@pytest.mark.parametrize("path", SCHEMA_FILES, ids=lambda p: p.name)
def test_schema_is_valid_draft7(path):
    schema = json.loads(path.read_text())
    Draft7Validator.check_schema(schema)
    assert schema["$id"] == f"https://pequ.dev/schemas/research/{path.name}"


def test_contract_points_at_existing_schemas():
    names = {p.name for p in SCHEMA_FILES}
    for data_file, schema in CONTRACT.items():
        assert data_file.endswith(".json") and schema in names, (data_file, schema)
        assert schema_for(data_file) == schema
    with pytest.raises(KeyError):
        schema_for("not-in-contract.json")


def test_registry_resolves_every_schema():
    reg = registry()
    for p in SCHEMA_FILES:
        assert reg.get_or_retrieve(json.loads(p.read_text())["$id"]).value.contents


@pytest.mark.parametrize("study", studies())
def test_study_definitions_validate(study):
    doc = load(study)
    assert doc["study"] == study
    ids = [s["id"] for s in doc["sites"]]
    assert len(ids) == len(set(ids))
    subject(doc)    # exactly one, or a survey of reference sites; anything else exits


@pytest.mark.parametrize("roles, expected", [
    (["subject", "competitor"], "s0"), (["reference", "reference"], None), (["reference", "subject"], "s1")])
def test_subject_or_survey(roles, expected):
    found = subject({"study": "toy", "sites": [{"id": f"s{i}", "role": r} for i, r in enumerate(roles)]})
    assert (found and found["id"]) == expected


@pytest.mark.parametrize("roles", [[], ["competitor"], ["reference", "competitor"], ["subject", "subject"]])
def test_study_without_one_subject_is_rejected(roles):
    with pytest.raises(SystemExit):
        subject({"study": "toy", "sites": [{"id": f"s{i}", "role": r} for i, r in enumerate(roles)]})


@pytest.mark.parametrize("name", rubrics.names())
def test_rubric_files_validate(name):
    errors = list(Draft7Validator(RUBRIC_SCHEMA).iter_errors(rubrics.load(name)))
    assert not errors, [e.message for e in errors]


def _committed(repo_data):
    out = []
    for study in sorted(p for p in repo_data.iterdir() if p.is_dir()):
        for f in sorted(study.glob("*.json")):
            out.append({"file": f"{study.name}/{f.name}", "schema": CONTRACT[f.name], "doc": json.loads(f.read_text())})
    return out


def _break(item):
    """A copy that must fail: the required `items` (or the first required key) removed."""
    doc = copy.deepcopy(item["doc"])
    req = json.loads((SCHEMAS / item["schema"]).read_text()).get("required", [])
    doc.pop("items" if "items" in req else req[0], None)
    return {**item, "file": item["file"] + "#broken", "doc": doc}


def _ajv(items):
    home = next((d for d in (TOOLKIT, ROOT) if (d / "node_modules" / "ajv").exists()), None)
    if not shutil.which("node") or home is None:
        pytest.skip("node or ajv not installed (npm install in the engine or the host)")
    res = subprocess.run(["node", str(TOOLKIT / "tests/contract/ajv_verdict.cjs")], input=json.dumps(items),
                         capture_output=True, text=True, check=True, env={**os.environ, "EDZIO_AJV_ROOT": str(home)})
    return {r["file"]: r["valid"] for r in json.loads(res.stdout)}


def test_python_and_ajv_agree_on_committed_data(repo_data):
    items = _committed(repo_data)
    items += [_break(i) for i in items]
    py = {i["file"]: not validate_doc(i["doc"], i["schema"]) for i in items}
    js = _ajv(items)
    assert py == js
    assert all(v for k, v in py.items() if not k.endswith("#broken"))
    assert not any(v for k, v in py.items() if k.endswith("#broken"))


def test_every_committed_file_is_in_the_contract(repo_data):
    for study in (p for p in repo_data.iterdir() if p.is_dir()):
        for f in study.glob("*.json"):
            assert f.name in CONTRACT, f"{study.name}/{f.name}"


def test_study_yaml_rejects_bad_role(tmp_path, monkeypatch):
    import edzio.run as run
    (tmp_path / "bad").mkdir()
    (tmp_path / "bad" / "study.yaml").write_text(yaml.safe_dump(
        {"study": "bad", "title": {"en": "x"}, "sites": [{"id": "a", "name": "A", "url": "https://a.test/", "role": "boss"}]}))
    monkeypatch.setattr(run, "study_dir", lambda s: tmp_path / s)
    with pytest.raises(SystemExit):
        run.load("bad")
