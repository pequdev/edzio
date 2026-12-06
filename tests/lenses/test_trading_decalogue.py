# tests/lenses/test_trading_decalogue.py: the Trading-Surface Decalogue (BRO-232). Every check is UNKNOWN
# without input; a breach is FAIL; PASS needs complete evidence and no breach; partial evidence without a breach
# stays UNKNOWN.
from edzio.lenses.trading_decalogue import CHECKS, evaluate


def by_id(ev):
    return {d["id"]: d for d in evaluate(ev)}


def test_every_check_is_unknown_without_input():
    got = evaluate()
    assert [d["id"] for d in got] == list(CHECKS) and len(got) == 10
    assert {d["state"] for d in got} == {"UNKNOWN"}


def test_breaches_fail():
    got = by_id({"T1": {"pages": 60, "missing": ["https://my.example/login"], "complete": True},
                 "T2": {"views": 58, "size_fail": 39, "min_ratio": 0.67},
                 "T3": {"accounts": {"raw": "UNKNOWN"}, "unknown": {"raw": ["swap"]}},
                 "T4": {"steps": 5},
                 "T9": {"views": 6, "box_hidden": 6, "trackers_before_choice": ["_ga"]}})
    assert {got[k]["state"] for k in ("T1", "T2", "T3", "T4", "T9")} == {"FAIL"}
    assert "swap" in got["T3"]["why"] and "39 of 58" in got["T2"]["why"]


def test_pass_needs_complete_evidence():
    clean = {"pages": 10, "missing": [], "first_screen_fail": []}
    assert by_id({"T1": clean})["T1"]["state"] == "UNKNOWN"
    assert by_id({"T1": {**clean, "complete": True}})["T1"]["state"] == "PASS"
    assert by_id({"T4": {"steps": 2}})["T4"]["state"] == "PASS"


def test_t7_low_overlap_fails_unless_the_split_is_stated():
    assert by_id({"T7": {"jaccard": 0.12}})["T7"]["state"] == "FAIL"
    assert by_id({"T7": {"jaccard": 0.12, "split_stated": True}})["T7"]["state"] == "PASS"
    assert by_id({"T7": {"jaccard": 0.8}})["T7"]["state"] == "UNKNOWN"


def test_t8_never_passes():
    assert by_id({"T8": {"axe_critical_shared": 0, "statement_linked": True}})["T8"]["state"] == "UNKNOWN"


def test_t6_judges_entities_and_only_notes_builds():
    got = by_id({"T6": {"entities_differ": [], "builds": 2, "complete": True}})["T6"]
    assert got["state"] == "PASS" and "2 front-end builds" in got["why"]
    assert by_id({"T6": {"entities_differ": ["/uk palette"], "complete": True}})["T6"]["state"] == "FAIL"
