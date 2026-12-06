# tests/rubrics/test_rubrics_more.py: aggregates for every rubric type, EII edge cases and lens-pair
# agreement (BRO-213).
import pytest
from hypothesis import given, strategies as st

from edzio import rubrics


def test_aggregates_by_type():
    nasss = rubrics.score(rubrics.load("nasss"), {"D1": {"a": 3, "b": 3}, "D2": {"a": 1, "b": 2}, "D3": {"a": 3, "b": 3}})
    assert nasss["aggregate"] == 2
    psd = rubrics.score(rubrics.load("psd"), {"P1": {"a": 1, "b": 1}, "P8": {"a": 1, "b": 0}, "P9": {"a": 1, "b": 1}})
    assert psd["aggregate"] == {"primary": 1, "dialogue": 1}
    bct = rubrics.score(rubrics.load("bct"), {"BCT7.1": {"a": 1, "b": 1}})
    assert bct["aggregate"] == 1
    tier = rubrics.score(rubrics.load("nice-tier"), {"C": {"a": "C", "b": "C"}})
    assert tier["aggregate"]["C"] == "C"
    nielsen = rubrics.score(rubrics.load("nielsen"), {"N1": {"a": 2, "b": 4}})
    assert nielsen["aggregate"] == 3.0


def test_eii_edges():
    one = rubrics.item_eii({"a": 3, "b": None}, rubrics.load("nielsen")["scale"])
    assert one["flags"] == ["fewer_than_two_votes"] and one["value"] == 1.0
    same = rubrics.item_eii({"a": "PASS", "b": "PASS"}, rubrics.load("design-decalogue")["scale"])
    assert same["value"] == 0.0
    split = rubrics.item_eii({"a": "PASS", "b": "FAIL"}, rubrics.load("design-decalogue")["scale"])
    assert split["value"] > 0.4


def test_alpha_needs_pairable_values():
    assert rubrics.krippendorff_alpha([{"a": 1}, {"b": 2}]) is None
    assert rubrics.krippendorff_alpha([{"a": 1, "b": 1}, {"a": 1, "b": 1}], "nominal") == 1.0


@given(st.lists(st.fixed_dictionaries({"a": st.integers(0, 4), "b": st.integers(0, 4), "c": st.integers(0, 4)}),
                min_size=2, max_size=12))
def test_alpha_at_most_one(units):
    a = rubrics.krippendorff_alpha(units, "ordinal")
    assert a is None or a <= 1.0


def test_lens_pairs():
    r = rubrics.lens_pairs({"N1": {"casper": 3, "melchior": 3, "balthasar": 1}, "N2": {"casper": 2, "melchior": None}})
    assert r == {"balthasar~casper": 0.0, "balthasar~melchior": 0.0, "casper~melchior": 1.0}


def test_expand_votes():
    lenses = ["casper", "melchior", "balthasar"]
    mars = rubrics.load("mars")
    got = rubrics.expand(mars, {"M1": 3, "M2": [2, 3, 4]}, lenses)
    assert got == {"M1": dict.fromkeys(lenses, 3), "M2": {"casper": 2, "melchior": 3, "balthasar": 4}}
    scored = rubrics.score(mars, got)
    assert scored["aggregate"]["sections"] == {"A": 3.0} and scored["items"]["M6"]["consensus"] is None
    assert set(scored["aggregate"]["sections_missing"]) == {"B", "C", "D"}
    with pytest.raises(ValueError):
        rubrics.expand(mars, {"M1": [1, 2]}, lenses)
    with pytest.raises(ValueError):
        rubrics.expand(mars, {"M99": 1}, lenses)


def test_unrated_verdict_is_unknown_and_dissent_shows():
    lenses = ["casper", "melchior", "balthasar"]
    deca = rubrics.load("design-decalogue")
    scored = rubrics.score(deca, rubrics.expand(deca, {"D4": "PASS", "D9": ["UNKNOWN", "FAIL", "UNKNOWN"]}, lenses))
    assert scored["aggregate"] == {"PASS": 1, "FAIL": 1, "UNKNOWN": 8}
    assert scored["items"]["D1"]["consensus"] == "UNKNOWN"
    assert rubrics.score(deca, rubrics.expand(deca, {}, lenses))["aggregate"]["PASS"] == 0


def test_presence_codes_count_only_what_was_seen():
    bct = rubrics.load("bct")
    scored = rubrics.score(bct, rubrics.expand(bct, {"BCT7.1": 1, "BCT10.4": [1, 0, 1]}, ["a", "b", "c"]))
    assert scored["aggregate"] == 2 and scored["items"]["BCT1.1"]["consensus"] is None
