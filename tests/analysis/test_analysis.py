# tests/analysis/test_analysis.py: IA graphs, ICE/RICE and the shared finding builder (BRO-213).
import pytest
from hypothesis import given, strategies as st

from edzio.analysis import findings, ia, score

PATHS = [["AGD", "Pralki"], ["AGD", "Lodówki"], ["RTV", "Telewizory"], ["Promocje", "Pralki"]]


def test_tree_metrics():
    g = ia.tree(PATHS)
    m = ia.metrics(g)
    assert (m["nodes"], m["max_depth"], m["leaves"], m["max_fan_out"]) == (7, 2, 4, 3)
    assert m["breadth_by_level"] == {1: 3, 2: 4}
    assert m["duplicate_labels"] == 1                       # "Pralki" under two parents


def test_mermaid_respects_limits():
    text = ia.mermaid(ia.tree(PATHS), max_depth=1)
    assert text.startswith("flowchart LR") and "Pralki" not in text and text.count("-->") == 3
    assert ia.mermaid(ia.tree([["a", str(i)] for i in range(20)]), max_children=5).count("-->") == 6


@given(st.integers(1, 10), st.integers(1, 10), st.integers(1, 10))
def test_ice_bounds(i, c, e):
    assert 1 <= score.ice(i, c, e) <= 10


def test_score_guards():
    with pytest.raises(ValueError):
        score.ice(0, 5, 5)
    with pytest.raises(ValueError):
        score.rice(100, 1, 1.5, 1)
    with pytest.raises(ValueError):
        score.rice(100, 1, 0.5, 0)
    assert score.rice(1000, 2, 0.5, 4) == 250.0


def _build(votes, adversary=()):
    return findings.build("F1", {"en": "t"}, site="s", page="menu", template="navigation", heuristics=["N1"],
                          votes=votes, recommendation={"en": "r"}, hypothesis={"en": "h"}, adversary=list(adversary),
                          provenance={"origin": "inferred"})


def test_finding_builder():
    f = _build({"casper": 3, "melchior": 3, "balthasar": None})
    assert f["severity"] == 3 and f["state"] == "nominal" and "checklist" not in f
    assert list(f)[:8] == ["id", "title", "site", "page", "viewport", "template", "heuristics", "severity"]
    split = _build({"casper": 1, "melchior": 4})
    assert split["state"] == "active"
    challenged = _build({"casper": 3, "melchior": 3}, [{"outcome": "unresolved"}])
    assert challenged["state"] == "active"
    with pytest.raises(ValueError):
        _build({"casper": None})
    with_list = findings.build("F2", {"en": "t"}, site="s", page="p", template="t", heuristics=[], votes={"a": 2},
                               recommendation={}, hypothesis={}, adversary=[], provenance={}, checklist=["EAA"])
    assert list(with_list).index("checklist") == list(with_list).index("heuristics") + 1
