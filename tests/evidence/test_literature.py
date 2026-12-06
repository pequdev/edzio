# tests/evidence/test_literature.py: the graded literature register (BRO-211). Every rubric cites
# register keys that exist and can be cited, and states the grade the register gives; uncited, unverified or
# mis-graded sources fail the build.
import copy
import json

import pytest

from edzio import rubrics
from edzio.evidence import literature as lit
from edzio.evidence.validate import validate_doc


@pytest.fixture
def register(repo_data):
    path = repo_data / "s3" / "literature.json"
    if not path.exists():
        pytest.skip("no S3 register in the data checkout")
    return json.loads(path.read_text())


def test_register_validates(register):
    assert validate_doc(register, "literature.schema.json") == []


def test_every_rubric_traces_to_a_graded_entry(register, repo_data):
    """Rubrics cite the register of the study they were built for (S3, Zalando...): check against all of them."""
    merged = {**register, "items": [e for f in sorted(repo_data.glob("*/literature.json"))
                                    for e in json.loads(f.read_text())["items"]]}
    assert lit.check_rubrics(merged) == []


def test_keys_unique_and_grades_defined(register):
    ids = [i["id"] for i in register["items"]]
    assert len(ids) == len(set(ids))
    assert {i["grade"] for i in register["items"]} <= set(register["grades"])
    assert {i["status"] for i in register["items"]} <= set(register["statuses"])


def test_own_method_is_never_evidence(register):
    """The owner's method (M) and normative texts (N) are never graded as empirical evidence."""
    for i in register["items"]:
        if i["kind"] == "method":
            assert i["grade"] == "M"
        if i["kind"] == "normative":
            assert i["grade"] == "N"


def test_grade_orders_strongest_first():
    reg = {"items": [{"id": "a", "grade": "P"}, {"id": "b", "grade": "C"}, {"id": "c", "grade": "C"}]}
    assert lit.grade(["a", "b", "c"], reg) == "C+P"


@pytest.mark.parametrize("change, message", [
    (lambda reg: reg["items"].remove(next(i for i in reg["items"] if i["id"] == "zhang-2003")), "unknown keys"),
    (lambda reg: next(i for i in reg["items"] if i["id"] == "zhang-2003").update(status="to-verify"), "cites unverified"),
    (lambda reg: next(i for i in reg["items"] if i["id"] == "zhang-2003").update(grade="B"), "grade C+P"),
])
def test_check_catches_broken_traces(register, change, message):
    reg = copy.deepcopy(register)
    change(reg)
    errors = lit.check_rubrics(reg, ["zhang"])
    assert errors and message in errors[0]


def test_rubric_without_keys_is_an_error(monkeypatch, register):
    bare = dict(rubrics.load("mars"), literature=[])
    monkeypatch.setattr(rubrics, "load", lambda name: bare)
    assert lit.check_rubrics(register, ["mars"]) == ["mars: no literature keys"]


def test_secondary_and_unverified_need_caveats(register):
    item = copy.deepcopy(next(i for i in register["items"] if i["status"] == "record"))
    item["status"] = "secondary"
    item.pop("caveats", None)
    doc = dict(register, items=[item])
    assert validate_doc(doc, "literature.schema.json")


def test_counts(register):
    c = lit.counts(register)
    assert sum(c["grade"].values()) == sum(c["status"].values()) == len(register["items"])
