# tests/lenses/test_teamgraph.py: the team graph's notation, routing and load per node (edzio#10)
import numpy as np
import pytest

from edzio.lenses.teamgraph import BOUNDARIES, POLICIES, Node, Team, entropy, route, simulate

A, B = Node("design", {"ui"}, 1.0), Node("build", {"fe", "ui"}, 2.0)
TEAM = Team((A, B), {("design", "build")})
rng = lambda: np.random.default_rng(1)  # noqa: E731


def test_nodes_and_edges_are_checked():
    for bad in (dict(kinds={"ui"}, capacity=-1), dict(kinds={"ui"}, capacity=float("nan")), dict(kinds="ui", capacity=1),
                dict(kinds={"ui"}, capacity=1, agent=True, pi=(0.1,)),
                dict(kinds={"ui"}, capacity=1, agent=True, pi=(0, 0, 0, 0, 2, 0))):
        with pytest.raises(ValueError):
            Node("x", **bad)
    assert Node("x", {"ui"}, 1, agent=True, pi=(0, 1, 0, 0, 0, -1)).pi[-1] == -1
    for nodes, edges in (((), ()), ((A, A), ()), ((A, B), {("design", "nobody")}), ((A,), {("design", "design")})):
        with pytest.raises(ValueError):
            Team(nodes, edges)


def test_only_a_software_agent_carries_pi():
    with pytest.raises(ValueError, match="software agent"):
        Node("design", {"ui"}, 1, pi=(0, 0, 0, 0, 0, 0))


def test_per_node_results_carry_their_boundaries():
    assert route(TEAM, [0.5], ["ui"]).explain()["boundaries"] == BOUNDARIES
    assert simulate(TEAM, ["ui"], periods=2, items=2).by_node("matched")["boundaries"] == BOUNDARIES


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
    top = r.explain()["nodes"][0]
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
    for cost in (-1, float("nan")):
        with pytest.raises(ValueError):
            route(TEAM, [0.5], ["ui"], hand_off_cost=cost)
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
        nodes, total = a.by_node(p)["nodes"], a.totals(p)["overload"].mean()
        assert sum(n["overload"] for n in nodes) == pytest.approx(total)
        assert sum(n["share"] for n in nodes) == pytest.approx(1 if total else 0)
        assert sum(n["items"] for n in nodes) == pytest.approx(8)
    assert sum(a.compare("matched", "kind-only").values()) == pytest.approx(1)
    # every policy routes the same drawn work
    assert a.load["matched"].sum(axis=1) == pytest.approx(a.load["round-robin"].sum(axis=1))


def test_ample_capacity_means_no_overload():
    roomy = Team(tuple(Node(n.role, n.kinds, 100) for n in TEAM.nodes))
    run = simulate(roomy, ["ui", "fe"], periods=20, items=10)
    assert all(run.overload[p].sum() == 0 and run.by_node(p)["nodes"][0]["share"] == 0 for p in POLICIES)


def test_the_first_studys_run_is_pinned():
    """The synthetic team of the first study, seed 4242: its published means and comparison (edzio#10)."""
    team = Team((Node("lead", {"design", "plan"}, 4), Node("design", {"design"}, 3), Node("front-end", {"fe"}, 3),
                 Node("back-end", {"be"}, 3), Node("model agent", {"fe", "be", "plan"}, 2, agent=True)))
    run = simulate(team, ["design", "plan", "fe", "be"], 2000, 30, 4242)
    mean = {p: (round(float(x["overload"].mean()), 2), round(float(x["hand_offs"].mean()), 2))
            for p in POLICIES for x in [run.totals(p)]}
    assert mean == {"random": (1.19, 18.02), "round-robin": (0.53, 18.05), "kind-only": (0.78, 0), "kind-balanced": (0.83, 0),
                    "matched": (0.17, 0)}
    assert {k: round(v, 3) for k, v in run.compare("matched", "kind-only").items()} == {
        "less": 0.895, "equal": 0.087, "greater": 0.018}


def test_the_policy_list_is_part_of_the_seed():
    a, b = (simulate(TEAM, ["ui", "fe"], 20, 8, 7, policies=p) for p in (("matched",), ("random", "matched")))
    assert not np.array_equal(a.load["matched"], b.load["matched"])
