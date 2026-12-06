# tests/honesty/test_honesty.py: ACHERON's honesty rules, enforced by code rather than by promise
# (BRO-213). Each test names the rule and the whitepaper section it comes from.
import datetime as dt
import json
import re

import pytest

from edzio import rubrics
from edzio.evidence import consistency as cs, ledger as lg
from edzio.evidence.envelope import is_evidence, missing, record
from edzio.lenses import invariants as inv
from edzio.text import readability as rd

UNKNOWN_CALLS = [
    lambda: inv.price_consistency({"listing": 1999.0, "product": None}),
    lambda: inv.omnibus(1999.0, 20.0, None),
    lambda: inv.installments(1999.0, None, 100.0),
    lambda: inv.delivery_promise(None, dt.datetime(2026, 12, 1, 10), dt.time(14)),
    lambda: inv.same_facts("capacity", {"listing": "8 kg"}),
    lambda: inv.required_info({"energy_label": None}),
]


@pytest.mark.parametrize("call", UNKNOWN_CALLS, ids=["price", "omnibus", "installments", "delivery", "facts", "required"])
def test_unknown_is_never_pass_in_invariants(call):
    """§ 11.3: a check without its input is UNKNOWN, never PASS."""
    assert call().status == inv.UNKNOWN


@pytest.mark.parametrize("name", [n for n in rubrics.names() if rubrics.load(n)["scale"]["type"] == "verdict"])
def test_unknown_is_never_pass_in_verdict_rubrics(name):
    r = rubrics.load(name)
    res = rubrics.score(r, {})
    assert res["aggregate"]["PASS"] == 0
    assert res["aggregate"]["UNKNOWN"] == len(r["items"])
    one = r["items"][0]["id"]
    mixed = rubrics.score(r, {one: {"a": "PASS", "b": "UNKNOWN"}})
    assert mixed["items"][one]["consensus"] == "UNKNOWN"


def test_system_unknown_counts_as_failing():
    assert inv.required_info({"gpsr": None}).failing


def test_synthetic_is_never_evidence():
    assert not is_evidence(record(3, origin="synthetic", source="simulate.py"))
    assert not is_evidence(missing("not_captured"))
    assert is_evidence(record(3, origin="observed", source="https://example.test/"))


def test_missing_is_not_zero():
    assert rd.shannon_bits(__import__("collections").Counter()) is None
    assert rd.rate(0, 0) is None
    assert rd.suspect_token_rate("") is None
    assert rd.dictionary_hit_rate("words here", None) is None
    assert rubrics.krippendorff_alpha([{"a": None, "b": 2}]) is None
    assert lg.interval(None, "unbounded") is None
    assert rubrics.score(rubrics.load("nielsen"), {})["aggregate"] is None


def test_not_found_is_not_false():
    """§ 4.1.2: no support found within scope is `neither`, never `support_against`."""
    e = lg.entry("x", "s3", "scale.professionals", 300, source={"url": None, "family": "f", "domain": "site"},
                 valid_from="2026-01-01T00:00:00Z", tx_from="2026-12-02T00:00:00Z")
    assert (e["support_state"], e["conflict_present"]) == ("neither", False)


def test_compatible_is_not_contradictory():
    """§ 7.3.2: two different lower bounds are a precision gap, not a conflict."""
    r = cs.report([cs.from_claim("a", "staff", 250, ">="), cs.from_claim("b", "staff", 300, ">=")], ["same scope"])
    assert r["feasible"] and not r["conflicts"] and r["precision_gaps"]
    assert "not evidence of dishonesty" in r["scope"]


EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?:\+\d{2,3}[\s-]?\d{2,4}[\s-]?\d{3}[\s-]?\d{3,4}|\btel\.?:?\s*\d[\d\s-]{7,})", re.I)
HANDLE = re.compile(r"(?<![\w.])@[A-Za-z][A-Za-z0-9_]{2,}")
PERSON_KEYS = {"author", "reviewer", "reviewer_name", "username", "email", "phone"}


def _walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield path + "/" + k, k, v
            yield from _walk(v, path + "/" + k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _walk(v, f"{path}/{i}")


def test_no_person_level_data(repo_data):
    """§ 10.8: no email address, phone number, handle or person field anywhere in the study data."""
    hits = []
    for f in sorted(repo_data.rglob("*.json")):
        for where, key, value in _walk(json.loads(f.read_text())):
            if key in PERSON_KEYS:
                hits.append(f"{f.name}{where}: key {key}")
            if isinstance(value, str):
                for rx in (EMAIL, PHONE, HANDLE):
                    if rx.search(value):
                        hits.append(f"{f.name}{where}: {rx.search(value).group(0)}")
    assert not hits, hits[:10]


def test_stylometry_describes_sites_not_people(repo_data):
    for f in repo_data.glob("*/stylometry.json"):
        for item in json.loads(f.read_text())["items"]:
            assert "site" in item and not PERSON_KEYS & set(item)


def test_one_model_agreement_is_declared(repo_data):
    """Agreement between lenses that share a model is not independent corroboration: every lens run names its
    model, and a study whose runs share one model says so in the file's note."""
    for f in repo_data.glob("*/lens-runs.json"):
        doc = json.loads(f.read_text())
        models = {r["config"]["model"] for r in doc["items"]}
        assert all(r["config"].get("model") for r in doc["items"])
        if len(models) == 1:
            assert "not independent" in doc.get("note", "")


def test_findings_never_cite_synthetic_records(repo_data):
    for f in repo_data.glob("*/findings.json"):
        for item in json.loads(f.read_text())["items"]:
            assert item["provenance"]["origin"] != "synthetic", item["id"]
            for ev in item.get("evidence", []):
                assert not (isinstance(ev, dict) and ev.get("origin") == "synthetic"), item["id"]


def test_no_person_level_claims(repo_data):
    """§ 10.8: team bios never enter a claims ledger or a history record."""
    from edzio.text.claims import personal
    for path in repo_data.glob("*/claims.json"):
        for e in json.loads(path.read_text())["items"]:
            assert not personal(e.get("quote") or ""), (path.parent.name, e["id"])
