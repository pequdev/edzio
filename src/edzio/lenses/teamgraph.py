# src/edzio/lenses/teamgraph.py: a team as a graph of roles, with entropy routing and load per node (edzio#10),
# after ACHERON v17 § 6.1 (blankets), § 10.4 (configuration vector) and § 11.4 (normalised entropy).
"""Team graph: notation and a simulator for planning.

A node is a role, never a person. It declares

- the kinds of work it takes and a capacity c for open uncertainty per period, agreed in advance;
- for a software agent only, a configuration vector Pi in the shape of § 10.4, a setting of that agent.

A node's blanket lists its neighbours in the graph, read from the edges only: the roles whose output
reaches it and those its own output reaches. "Sensory" and "active" are borrowed from § 6.1 as labels
for an interface, and claim no conditional independence. Routing doesn't use the edges.

Work items carry a normalised entropy h in [0, 1]. A policy routes each to a node, and

    load_i     = sum of h over the items routed to node i
    overload_i = max(0, load_i - c_i)
    hand-offs  = items routed to a node that doesn't take their kind
    surprise   = sum_i overload_i + hand_off_cost * hand-offs

Adding h across items and comparing the sum with a capacity is an assumption of this planning model.
§ 11.4 normalises entropy for one projection and doesn't say that such values add. `surprise` stands in
for the gap between plan and flow. It isn't a measured free energy.

Every result keeps load, overload, items and hand-offs per node, so a total can be traced to its nodes.
Per-node results carry BOUNDARIES: they describe a role in a planning model, never whoever fills it.
Code can't tell a role's name from a person's, so keeping people out of `role` is the caller's duty.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import numpy as np

from edzio.lenses.magi import AXES

HAND_OFF_COST = 0.1
BOUNDARIES = (   # § 10.8, Appendix E; returned with every per-node result
    "a node is a role in a planning model, and its figures never describe the person who fills it",
    "declared values only: nothing is inferred from text, voice, video or biometrics",
    "never used for hiring, pay, promotion, dismissal or any other evaluation of a person",
    "a synthetic run is a judgement, not evidence about real teams",
)


@dataclass(frozen=True)
class Node:
    role: str
    kinds: frozenset[str]
    capacity: float
    agent: bool = False                   # a software agent, the only kind of node that may carry Pi
    pi: tuple[float, ...] | None = None   # declared [DPI, PCS, TTH, PRI, SRV, RAL]

    def __post_init__(self):
        if isinstance(self.kinds, str):
            raise ValueError(f"{self.role}: kinds must be a set of names, not one string")
        object.__setattr__(self, "kinds", frozenset(self.kinds))
        if not (math.isfinite(self.capacity) and self.capacity >= 0):
            raise ValueError(f"{self.role}: capacity must be a finite number, 0 or more")
        if self.pi is not None:
            if not self.agent:
                raise ValueError(f"{self.role}: Pi is a setting of a software agent (§ 10.4); set agent=True or leave it out")
            object.__setattr__(self, "pi", tuple(self.pi))
            if len(self.pi) != len(AXES):
                raise ValueError(f"{self.role}: Pi needs {len(AXES)} entries: {', '.join(AXES)}")
            if not (all(0 <= x <= 1 for x in self.pi[:-1]) and -1 <= self.pi[-1] <= 1):
                raise ValueError(f"{self.role}: Pi entries lie in [0, 1], and RAL in [-1, 1]")


@dataclass(frozen=True)
class Team:
    """Nodes, and directed edges (from role, to role): what one role emits reaches the other."""
    nodes: tuple[Node, ...]
    edges: frozenset[tuple[str, str]] = field(default_factory=frozenset)

    def __post_init__(self):
        object.__setattr__(self, "nodes", tuple(self.nodes))
        object.__setattr__(self, "edges", frozenset(tuple(e) for e in self.edges))
        roles = [n.role for n in self.nodes]
        if not roles or len(set(roles)) != len(roles):
            raise ValueError("a team needs at least one node, and each role once")
        for a, b in self.edges:
            if a not in roles or b not in roles or a == b:
                raise ValueError(f"edge {a} -> {b}: both ends must be two different roles of the team")

    def fit(self, kind: str) -> list[int]:
        """Indices of the nodes that take this kind of work."""
        return [i for i, n in enumerate(self.nodes) if kind in n.kinds]

    def blanket(self, role: str) -> dict[str, list[str]]:
        """The roles whose output reaches this one (sensory) and those its own output reaches (active)."""
        if role not in {n.role for n in self.nodes}:
            raise KeyError(role)
        return {"sensory": sorted(a for a, b in self.edges if b == role),
                "active": sorted(b for a, b in self.edges if a == role)}


def entropy(p: Sequence[float]) -> float:
    """Normalised entropy of a distribution over the open alternatives (§ 11.4): 0 settled, 1 fully open."""
    q = np.asarray(p, dtype=float)
    if q.ndim != 1 or not q.size or not np.isfinite(q).all() or (q < 0).any() or not math.isclose(q.sum(), 1, abs_tol=1e-9):
        raise ValueError("p must be a probability distribution")
    if q.size == 1:
        return 0.0
    q = q[q > 0]
    return min(1.0, max(0.0, float(-(q * np.log(q)).sum() / math.log(len(p)))))


@dataclass(frozen=True)
class State:
    """What a policy sees when it places an item: the load and items so far, and the item's position."""
    team: Team
    load: np.ndarray
    items: np.ndarray
    position: int
    rng: np.random.Generator


Policy = Callable[[State, list[int]], int]


def _random(s: State, fit: list[int]) -> int:
    return int(s.rng.integers(len(s.team.nodes)))


def _round_robin(s: State, fit: list[int]) -> int:
    return s.position % len(s.team.nodes)


def _fewest_items(s: State, fit: list[int]) -> int:
    return min(fit, key=lambda i: (s.items[i], i))


def _least_load(s: State, fit: list[int]) -> int:
    return min(fit, key=lambda i: (s.load[i], i))


def _spare_capacity(s: State, fit: list[int]) -> int:
    return max(fit, key=lambda i: s.team.nodes[i].capacity - s.load[i])


# name: (policy, largest entropy first?). "matched" places by spare capacity, the quantity overload measures, so its
# lower overload checks the code and is not a finding.
POLICIES: dict[str, tuple[Policy, bool]] = {
    "random": (_random, False),
    "round-robin": (_round_robin, False),
    "kind-only": (_fewest_items, False),
    "kind-balanced": (_least_load, False),
    "matched": (_spare_capacity, True),
}
NEEDS_FIT = {"kind-only", "kind-balanced", "matched"}


@dataclass(frozen=True)
class Routing:
    """One routed period. Arrays run over the team's nodes; `assigned` over the items, in their given order."""
    team: Team
    assigned: np.ndarray
    load: np.ndarray
    items: np.ndarray
    hand_offs: np.ndarray
    hand_off_cost: float = HAND_OFF_COST

    @property
    def overload(self) -> np.ndarray:
        return np.maximum(0.0, self.load - np.array([n.capacity for n in self.team.nodes]))

    @property
    def surprise(self) -> float:
        return float(self.overload.sum() + self.hand_off_cost * self.hand_offs.sum())

    def explain(self) -> dict:
        """Per node, the largest overload first: where the total comes from. With BOUNDARIES."""
        rows = [{"role": n.role, "items": int(self.items[i]), "load": float(self.load[i]), "capacity": n.capacity,
                 "overload": float(self.overload[i]), "hand_offs": int(self.hand_offs[i])}
                for i, n in enumerate(self.team.nodes)]
        return {"nodes": sorted(rows, key=lambda r: -r["overload"]), "boundaries": BOUNDARIES}


def route(team: Team, h: Sequence[float], kinds: Sequence[str], policy: str = "matched",
          rng: np.random.Generator | None = None, hand_off_cost: float = HAND_OFF_COST) -> Routing:
    """Route items with entropies `h` and `kinds` through the team under a named policy."""
    h = np.asarray(h, dtype=float)
    if h.ndim != 1 or len(h) != len(kinds):
        raise ValueError("h and kinds must be two lists of the same length")
    if not ((h >= 0) & (h <= 1)).all():
        raise ValueError("entropy h must lie in [0, 1]")
    if policy not in POLICIES:
        raise ValueError(f"unknown policy {policy!r}; known: {', '.join(POLICIES)}")
    if not (math.isfinite(hand_off_cost) and hand_off_cost >= 0):
        raise ValueError("hand_off_cost must be a finite number, 0 or more")
    if policy == "random" and rng is None:
        raise ValueError("the random policy needs a seeded rng")
    fits = {k: team.fit(k) for k in set(kinds)}
    if policy in NEEDS_FIT and (orphans := sorted(k for k, f in fits.items() if not f)):
        raise ValueError(f"no node takes: {', '.join(orphans)}")
    choose, largest_first = POLICIES[policy]
    n = len(team.nodes)
    load, items, hand = np.zeros(n), np.zeros(n, dtype=int), np.zeros(n, dtype=int)
    assigned = np.full(len(h), -1)
    for position, t in enumerate(np.argsort(-h) if largest_first else range(len(h))):
        i = choose(State(team, load, items, position, rng), fits[kinds[t]])
        assigned[t] = i
        load[i] += h[t]
        items[i] += 1
        hand[i] += i not in fits[kinds[t]]
    return Routing(team, assigned, load, items, hand, hand_off_cost)


@dataclass(frozen=True)
class Run:
    """A Monte Carlo run: per policy, arrays of periods x nodes."""
    team: Team
    load: dict[str, np.ndarray]
    overload: dict[str, np.ndarray]
    items: dict[str, np.ndarray]
    hand_offs: dict[str, np.ndarray]
    hand_off_cost: float = HAND_OFF_COST

    def totals(self, policy: str) -> dict[str, np.ndarray]:
        over, hand = self.overload[policy].sum(axis=1), self.hand_offs[policy].sum(axis=1)
        return {"overload": over, "hand_offs": hand, "surprise": over + self.hand_off_cost * hand}

    def by_node(self, policy: str) -> dict:
        """Per node: mean items, load and overload, how often it is overloaded, and its share of the total overload.
        With BOUNDARIES."""
        total = self.overload[policy].sum()
        rows = [{"role": n.role, "capacity": n.capacity, "items": float(self.items[policy][:, i].mean()),
                 "load": float(self.load[policy][:, i].mean()), "overload": float(self.overload[policy][:, i].mean()),
                 "overloaded": float((self.overload[policy][:, i] > 1e-9).mean()),
                 "share": float(self.overload[policy][:, i].sum() / total) if total else 0.0}
                for i, n in enumerate(self.team.nodes)]
        return {"nodes": rows, "boundaries": BOUNDARIES}

    def compare(self, a: str, b: str) -> dict[str, float]:
        """Share of periods in which policy `a` has less, equal or greater total overload than `b`, on the same items."""
        d = self.totals(a)["overload"] - self.totals(b)["overload"]
        return {"less": float((d < -1e-9).mean()), "equal": float((abs(d) <= 1e-9).mean()),
                "greater": float((d > 1e-9).mean())}


def simulate(team: Team, kinds: Sequence[str], periods: int = 2000, items: int = 30, seed: int = 4242,
             h_beta: tuple[float, float] = (2.0, 3.0), policies: Sequence[str] = tuple(POLICIES),
             hand_off_cost: float = HAND_OFF_COST) -> Run:
    """Synthetic periods: every policy routes the same drawn items (h ~ Beta, kinds uniform).

    A run is fixed by the seed, the policy list and its order, and NumPy's generator: the random policy draws from the
    same stream as the items, so adding or dropping it changes the items of later periods."""
    if periods < 1 or items < 1:
        raise ValueError("periods and items must be 1 or more")
    rng = np.random.default_rng(seed)
    runs: dict[str, list[Routing]] = {p: [] for p in policies}
    for _ in range(periods):
        h, drawn = rng.beta(*h_beta, items), rng.choice(list(kinds), items)
        for p in policies:
            runs[p].append(route(team, h, drawn, p, rng, hand_off_cost))
    pick = lambda name: {p: np.array([getattr(r, name) for r in rs]) for p, rs in runs.items()}  # noqa: E731
    return Run(team, pick("load"), pick("overload"), pick("items"), pick("hand_offs"), hand_off_cost)
