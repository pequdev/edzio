# tests/evidence/test_identity.py: identity hypotheses as an overlay (BRO-208, § 9.6.1). The overlay
# keeps the original nodes, every link carries support, alternatives and a valid time, and there is never a silent
# merge: resolution returns candidates with the path that joins them.
import pytest
from hypothesis import given, settings, strategies as st

from edzio.evidence.identity import Link, Node, Overlay
from edzio.evidence.ledger import LedgerError

T2019, T2021, T2025 = "2019-06-01T00:00:00Z", "2021-06-01T00:00:00Z", "2025-06-01T00:00:00Z"


def base():
    ov = Overlay([Node("medopad", "Medopad"), Node("huma", "Huma"), Node("aluna", "Aluna"), Node("acme", "Acme")])
    ov.add(Link("I1", "medopad", "huma", "renamed_to", "2020-04-15T00:00:00Z",
                evidence_for=[{"url": "https://example.org/a", "family": "a", "domain": "press"}],
                alternatives=["an asset purchase"]))
    ov.add(Link("I2", "aluna", "huma", "acquired_by", None,
                evidence_for=[{"url": "https://example.org/b", "family": "b", "domain": "press"}],
                alternatives=["a partnership"]))
    ov.add(Link("I3", "acme", "huma", "division_of", "unbounded", alternatives=["a reseller"]))   # no evidence
    return ov


def test_resolution_keeps_paths_and_never_merges():
    ov = base()
    before = ov.nodes
    got = ov.resolve("medopad")
    assert got[0] == {"node": "medopad", "path": [], "support": "self", "time_known": True}
    assert {c["node"]: c["path"] for c in got} == {"medopad": [], "huma": ["I1"], "aluna": ["I1", "I2"]}
    assert ov.nodes == before and len(ov.nodes) == 4


def test_unsupported_link_is_not_followed_unless_asked():
    ov = base()
    assert "acme" not in {c["node"] for c in ov.resolve("huma")}
    assert "acme" in {c["node"] for c in ov.resolve("huma", accept=("support_for", "neither"))}


def test_valid_time_filters_and_unknown_time_is_flagged():
    ov = base()
    assert [c["node"] for c in ov.resolve("medopad", at=T2019)] == ["medopad"]
    later = {c["node"]: c for c in ov.resolve("medopad", at=T2025)}
    assert later["huma"]["time_known"] is True
    assert later["aluna"]["time_known"] is False          # I2 has no known start: kept, flagged


def test_nodes_cannot_be_edited_through_the_overlay():
    ov = base()
    ov.nodes["huma"].name = "changed"
    assert ov.nodes["huma"].name == "Huma"


@pytest.mark.parametrize("link, error", [
    (Link("X", "medopad", "nobody", "renamed_to", "unbounded", alternatives=["x"]), ValueError),
    (Link("X", "huma", "huma", "renamed_to", "unbounded", alternatives=["x"]), ValueError),
    (Link("X", "medopad", "huma", "merged_into", "unbounded", alternatives=["x"]), ValueError),
    (Link("X", "medopad", "huma", "renamed_to", "unbounded"), ValueError),
    (Link("I1", "medopad", "huma", "renamed_to", "unbounded", alternatives=["x"]), ValueError),
    (Link("X", "medopad", "huma", "renamed_to", "2020-04-15", alternatives=["x"]), LedgerError),
    (Link("X", "medopad", "huma", "renamed_to", T2025, valid_to=T2019, alternatives=["x"]), LedgerError),
])
def test_bad_links_are_refused(link, error):
    with pytest.raises(error):
        base().add(link)


def test_bad_nodes_and_lookup():
    ov = base()
    with pytest.raises(ValueError):
        ov.add_node(Node("huma", "Huma again"))
    with pytest.raises(ValueError):
        ov.add_node(Node("x", "X", kind="person"))
    with pytest.raises(ValueError):
        ov.resolve("nobody")
    assert ov.find("HUMA") == ["huma"] and ov.find("Hum") == []


def test_conflicting_evidence_is_conflicting():
    link = Link("X", "a", "b", "renamed_to", "unbounded", evidence_for=[{"url": "u", "family": "f", "domain": "site"}],
                evidence_against=[{"url": "v", "family": "g", "domain": "press"}], alternatives=["x"])
    assert link.support == "conflicting"


def test_round_trip():
    ov = base()
    again = Overlay.from_doc(ov.to_doc())
    assert again.to_doc() == ov.to_doc()


@settings(max_examples=60)
@given(st.lists(st.tuples(st.integers(0, 5), st.integers(0, 5), st.booleans()), max_size=12))
def test_property_overlay_never_merges(edges):
    ov = Overlay([Node(f"n{i}", f"N{i}") for i in range(6)])
    for k, (a, b, has_evidence) in enumerate(edges):
        if a == b:
            continue
        ov.add(Link(f"L{k}", f"n{a}", f"n{b}", "acquired_by", "unbounded", alternatives=["other"],
                    evidence_for=[{"url": "u", "family": f"f{k}", "domain": "press"}] if has_evidence else []))
    for i in range(6):
        got = ov.resolve(f"n{i}")
        names = [c["node"] for c in got]
        assert names[0] == f"n{i}" and len(names) == len(set(names))
        assert all(ov.links[[x.id for x in ov.links].index(p)].support == "support_for" for c in got for p in c["path"])
    assert sorted(ov.nodes) == [f"n{i}" for i in range(6)]
