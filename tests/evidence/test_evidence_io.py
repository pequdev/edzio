# tests/evidence/test_evidence_io.py: manifests, validation of data folders and write_doc (BRO-213).
import json

import pytest

from edzio.evidence import manifest, validate
from edzio.util import merge_doc, write_doc

SITE_DOC = {"study": "t", "generated_at": "2026-12-02",
            "items": [{"id": "a", "name": "A", "url": "https://a.test/", "role": "subject"}]}


def test_digests():
    assert manifest.digest("x") == manifest.digest(b"x") and manifest.digest("x").startswith("sha256:")
    assert manifest.digest("x") != manifest.digest("y")


def test_manifest_records_inputs_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "study_out", lambda s: tmp_path / s)
    out = tmp_path / "o.json"
    out.write_text("{}")
    m = manifest.Manifest("t", "step", {"k": 1})
    m.add_input("https://a.test/", "body", status=200)
    m.add_output(out)
    path = m.write()
    doc = json.loads(path.read_text())
    assert doc["inputs"][0]["digest"] == manifest.digest("body") and doc["outputs"][0]["digest"].startswith("sha256:")
    assert doc["finished_at"] and doc["python"] and "numpy" in doc["packages"]


def test_write_doc_validates_before_writing(tmp_path, monkeypatch):
    import edzio.util as util
    monkeypatch.setattr(util, "DATA", tmp_path)
    path = write_doc("t", "sites.json", SITE_DOC)
    assert json.loads(path.read_text()) == SITE_DOC
    with pytest.raises(ValueError):
        write_doc("t", "sites.json", {"study": "t"})
    with pytest.raises(KeyError):
        write_doc("t", "unknown.json", SITE_DOC)


def test_merge_doc_keeps_other_steps_items(tmp_path, monkeypatch):
    import edzio.util as util
    monkeypatch.setattr(util, "DATA", tmp_path)

    def item(target, rubric, agg):
        return {"target": target, "rubric": rubric, "origin": "observed", "result": {"items": {}, "aggregate": agg}}
    doc = {"study": "t", "generated_at": "2026-12-02"}
    merge_doc("t", "rubric-scores.json", {**doc, "items": [item("s3", "vendor-decalogue", 1)]}, key=("target", "rubric"))
    merge_doc("t", "rubric-scores.json", {**doc, "items": [item("app", "mars", 2)]}, key=("target", "rubric"))
    path = merge_doc("t", "rubric-scores.json", {**doc, "items": [item("s3", "vendor-decalogue", 3)]},
                     key=("target", "rubric"))
    got = json.loads(path.read_text())["items"]
    assert [(i["target"], i["result"]["aggregate"]) for i in got] == [("s3", 3), ("app", 2)]


def test_validate_all_reports_every_problem(tmp_path):
    (tmp_path / "t").mkdir()
    (tmp_path / "t" / "sites.json").write_text(json.dumps(SITE_DOC))
    assert validate.validate_all(tmp_path) == []
    (tmp_path / "t" / "stray.json").write_text("{}")
    (tmp_path / "t" / "findings.json").write_text("{not json")
    (tmp_path / "t" / "personas.json").write_text(json.dumps({"study": "t"}))
    errors = validate.validate_all(tmp_path)
    assert any("stray.json: no schema" in e for e in errors)
    assert any("findings.json: unreadable JSON" in e for e in errors)
    assert any("personas.json" in e for e in errors)
    assert validate.validate_all(tmp_path / "absent") == []


def test_snapshot_digest_ignores_format_and_timestamps(tmp_path):
    from edzio.evidence.manifest import snapshot
    (tmp_path / "a.json").write_text('{"generated_at": "2026-01-01", "items": [1, 2]}')
    first = snapshot(tmp_path, ["a.json"])
    (tmp_path / "a.json").write_text('{\n  "items": [1, 2],\n  "generated_at": "2027-05-05"\n}\n')
    assert snapshot(tmp_path, ["a.json"]) == first
    (tmp_path / "a.json").write_text('{"items": [1, 3]}')
    assert snapshot(tmp_path, ["a.json"])["digest"] != first["digest"]
