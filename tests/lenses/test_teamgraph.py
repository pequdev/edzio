# tests/lenses/test_teamgraph.py: the team graph's notation, routing and load per node (edzio#10)
import numpy as np
import pytest

from edzio.lenses.teamgraph import POLICIES, Node, Team, entropy, route, simulate

A, B = Node("design", {"ui"}, 1.0), Node("build", {"fe", "ui"}, 2.0)
TEAM = Team((A, B), {("design", "build")})
rng = lambda: np.random.default_rng(1)  # noqa: E731


def test_nodes_and_edges_are_checked():
    for bad in (dict(kinds={"ui"}, capacity=-1), dict(kinds={"ui"}, capacity=float("nan")), dict(kinds="ui", capacity=1),
                dict(kinds={"ui"}, capacity=1, pi=(0.1,)), dict(kinds={"ui"}, capacity=1, pi=(0, 0, 0, 0, 2, 0))):
        with pytest.raises(ValueError):
            Node("x", **bad)
    assert Node("x", {"ui"}, 1, pi=(0, 1, 0, 0, 0, -1)).pi[-1] == -1
    for nodes, edges in (((), ()), ((A, A), ()), ((A, B), {("design", "nobody")}), ((A,), {("design", "design")})):
        with pytest.raises(ValueError):
            Team(nodes, edges)


def test_blanket_reads_the_edges_both_ways():
    assert TEAM.blanket("build") == {"sensory": ["design"], "active": []}
    assert TEAM.blanket("design") == {"sensory": [], "active": ["build"]}
    with pytest.raises(KeyError):
        TEAM.blanket("nobody")


def test_entropy_is_normalised():
    assert entropy([1.0]) == 0 and entropy([1.0, 0.0]) == 0
    assert entropy([0.25] * 4) == pytest.approx(1)
    assert 0 < entropy([0.9, 0.1]) < entropy([0.6, 0.4]) < 1
    for bad in ([], [0.5, 0.6], [-0.5, 1.5], [float("nan"), 1.0]):
        with pytest.raises(ValueError):
            entropy(bad)


def test_overload_is_traced_to_its_node():
    r = route(TEAM, [0.9, 0.8, 0.7], ["ui", "ui", "fe"], "kind-only")
    assert r.assigned.tolist() == [0, 1, 1]
    assert r.load == pytest.approx([0.9, 1.5]) and r.overload.sum() == 0
    r = route(TEAM, [0.9] * 3, ["fe"] * 3, "kind-only")
    top = r.explain()[0]
    assert (top["role"], top["items"]) == ("build", 3) and top["overload"] == pytest.approx(0.7)
    assert r.surprise == pytest.approx(0.7)


def test_matched_places_the_largest_item_first_where_most_capacity_is_spare():
    r = route(TEAM, [0.2, 1.0, 0.9], ["ui"] * 3, "matched")
    assert r.assigned.tolist() == [1, 1, 0]


def test_a_hand_off_is_counted_on_the_node_that_gets_it():
    r = route(TEAM, [0.5, 0.5], ["fe", "fe"], "round-robin", hand_off_cost=0.2)
    assert r.hand_offs.tolist() == [1, 0] and r.surprise == pytest.approx(0.2)


def test_bad_work_is_refused():
    for args in (([0.5], ["ui", "ui"]), ([1.5], ["ui"]), ([float("nan")], ["ui"]), ([0.5], ["legal"]),
                 ([0.5], ["ui"], "best"), ([0.5], ["ui"], "random")):
        with pytest.raises(ValueError):
            route(TEAM, *args)
    assert route(TEAM, [0.5], ["legal"], "round-robin").hand_offs.sum() == 1   # a blind policy hands it off


@pytest.mark.parametrize("policy", POLICIES)
def test_no_entropy_or_item_is_lost(policy):
    g = rng()
    for _ in range(50):
        h, kinds = g.beta(2, 3, 12), g.choice(["ui", "fe"], 12)
        r = route(TEAM, h, kinds, policy, g)
        assert r.load.sum() == pytest.approx(h.sum()) and r.items.sum() == 12 and (r.assigned >= 0).all()
        assert (r.load == pytest.approx(np.bincount(r.assigned, weights=h, minlength=2)))
        assert (r.overload >= 0).all()


def test_the_run_is_seeded_and_its_nodes_add_up():
    a, b = (simulate(TEAM, ["ui", "fe"], periods=200, items=8, seed=7) for _ in range(2))
    for p in POLICIES:
        assert np.array_equal(a.load[p], b.load[p])
        nodes, total = a.by_node(p), a.totals(p)["overload"].mean()
        assert sum(n["overload"] for n in nodes) == pytest.approx(total)
        assert sum(n["share"] for n in nodes) == pytest.approx(1 if total else 0)
        assert sum(n["items"] for n in nodes) == pytest.approx(8)
    assert sum(a.compare("matched", "kind-only").values()) == pytest.approx(1)
    # every policy routes the same drawn work
    assert a.load["matched"].sum(axis=1) == pytest.approx(a.load["round-robin"].sum(axis=1))


def test_ample_capacity_means_no_overload():
    roomy = Team(tuple(Node(n.role, n.kinds, 100) for n in TEAM.nodes))
    run = simulate(roomy, ["ui", "fe"], periods=20, items=10)
    assert all(run.overload[p].sum() == 0 and run.by_node(p)[0]["share"] == 0 for p in POLICIES)
