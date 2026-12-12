# tests/evidence/test_agreement.py: Cohen's kappa on known tables, per-class kappa with its floor and its None for
# too few units, and a stratified sample that is seeded, proportional and never empties a stratum.
import pytest
from hypothesis import given
from hypothesis import strategies as st

from edzio.evidence import agreement as ag


def table(cells):
    """Two label lists from a confusion table {(a, b): count}."""
    a, b = [], []
    for (x, y), n in cells.items():
        a += [x] * n
        b += [y] * n
    return a, b


def test_kappa_known_value():
    # Classic 2x2: 20 yes/yes, 5 yes/no, 10 no/yes, 15 no/no -> po 0.7, pe 0.5, kappa 0.4
    a, b = table({("y", "y"): 20, ("y", "n"): 5, ("n", "y"): 10, ("n", "n"): 15})
    assert ag.kappa(a, b) == pytest.approx(0.4)


def test_kappa_perfect_and_undefined():
    assert ag.kappa(["a", "b", "a"], ["a", "b", "a"]) == 1
    assert ag.kappa(["a", "a"], ["a", "a"]) is None          # chance agreement is 1
    assert ag.kappa([], []) is None
    with pytest.raises(ValueError):
        ag.kappa(["a"], [])


@given(st.lists(st.tuples(st.sampled_from("abc"), st.sampled_from("abc")), min_size=2, max_size=60))
def test_kappa_bounds(pairs):
    a, b = [p[0] for p in pairs], [p[1] for p in pairs]
    k = ag.kappa(a, b)
    assert k is None or -1 <= k <= 1


def test_per_class_floor_and_missing():
    a, b = table({("C1", "C1"): 10, ("C3", "C3"): 3, ("C3", "C1"): 3, ("C9", "C9"): 1})
    pc = ag.per_class(a, b)
    assert pc["C1"]["units"] == 13
    assert pc["C9"]["kappa"] is None and "fewer" in pc["C9"]["reason"]
    assert pc["C3"]["reliable"] == (pc["C3"]["kappa"] >= ag.FLOOR)


def test_report_shape():
    r = ag.report(["a", "b"], ["a", "a"])
    assert r["units"] == 2 and r["agreement"] == 0.5 and r["confusion"] == {"a": {"a": 1}, "b": {"a": 1}}


def test_stratified_is_seeded_proportional_and_keeps_small_strata():
    units = [{"id": f"x{i}", "repo": "big"} for i in range(100)] + [{"id": "y1", "repo": "small"}]
    s1 = ag.stratified(units, ("repo",), 0.15, seed=7)
    s2 = ag.stratified(units, ("repo",), 0.15, seed=7)
    assert s1 == s2
    assert sum(u["repo"] == "big" for u in s1) == 15 and sum(u["repo"] == "small" for u in s1) == 1
    assert ag.stratified(units, ("repo",), 0.15, seed=8) != s1
