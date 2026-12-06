# tests/lenses/test_ds_decalogue.py: the Decalogue checks (BRO-218) return UNKNOWN without input, FAIL
# only on a stated breach, and never PASS.
from edzio.lenses.ds_decalogue import CHECKS, evaluate


def test_every_check_is_unknown_without_input():
    got = evaluate()
    assert [d["id"] for d in got] == list(CHECKS)
    assert {d["state"] for d in got} == {"UNKNOWN"}
    assert evaluate({}) == got


def test_breaches_fail_and_clean_evidence_stays_unknown():
    got = {d["id"]: d for d in evaluate({"D4": {"pill_radii": ["9984px", "9999px"]},
                                         "D8": {"axe_critical": 7, "statement_linked": False}})}
    assert got["D4"]["state"] == "FAIL" and "2 pill radii" in got["D4"]["why"]
    assert got["D8"]["state"] == "FAIL" and "no accessibility statement" in got["D8"]["why"]
    clean = {d["id"]: d["state"] for d in evaluate({"D4": {"variants": {"button": 6}},
                                                     "D8": {"axe_critical": 0, "statement_linked": True}})}
    assert clean["D4"] == clean["D8"] == "UNKNOWN"


def test_never_pass():
    for ev in ({}, {"D4": {"pill_radii": ["1px"]}}, {"D8": {"axe_critical": 0, "statement_linked": True}}):
        assert "PASS" not in {d["state"] for d in evaluate(ev)}
