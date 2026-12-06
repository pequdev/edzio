# src/edzio/evidence/consistency.py: the consistency engine (BRO-207), Layer VII.
#
# Whitepaper § 4.4.2: claims become difference constraints x_b − x_a ≤ c over named variables (a quantity at a
# date, an event's year). A set is infeasible exactly when the constraint graph has a negative cycle (Bellman–Ford,
# networkx). A minimal inconsistent subset M is infeasible while every proper subset is feasible ("minimal" =
# inclusion-minimal, verified here by construction). Reports state W, the background assumptions, because a
# conflict holds only under W. § 7.3.2: low similarity or different numbers are not a contradiction by themselves:
# "250+" and "300+" staff are compatible (both lower bounds) and are reported as a precision gap, not a conflict.
# § 10.8: a consistency report makes no statement about anyone's honesty.
#
# Search limits bound the work; failure to find a bounded inconsistent subset is not a consistency certificate.
from __future__ import annotations

from itertools import combinations

import networkx as nx

ZERO = "∅"   # the reference node: x − ZERO is the variable's value


def bound(id: str, var: str, lo: float | None = None, hi: float | None = None, note: str = "") -> dict:
    """lo ≤ var ≤ hi (either may be None)."""
    return {"id": id, "kind": "bound", "var": var, "lo": lo, "hi": hi, "note": note}


def diff(id: str, a: str, b: str, lo: float | None = None, hi: float | None = None, note: str = "") -> dict:
    """lo ≤ b − a ≤ hi, e.g. founded → today ≥ 20 years."""
    return {"id": id, "kind": "diff", "a": a, "b": b, "lo": lo, "hi": hi, "note": note}


def from_claim(id: str, var: str, value: float, comparator: str = "=", tolerance: float = 0.0) -> dict:
    """A ledger claim as a bound: '=' exact (± tolerance), '>=' lower, '<=' upper, '~' ± max(tolerance, 10%)."""
    if comparator == ">=":
        return bound(id, var, lo=value)
    if comparator == "<=":
        return bound(id, var, hi=value)
    tol = max(tolerance, abs(value) * 0.1) if comparator == "~" else tolerance
    return bound(id, var, lo=value - tol, hi=value + tol)


def _edges(c: dict):
    """Difference-constraint edges (u → v, w) meaning x_v − x_u ≤ w."""
    a, b = (ZERO, c["var"]) if c["kind"] == "bound" else (c["a"], c["b"])
    if c.get("hi") is not None:
        yield a, b, float(c["hi"])
    if c.get("lo") is not None:
        yield b, a, -float(c["lo"])


def graph(constraints: list[dict]) -> nx.MultiDiGraph:
    g = nx.MultiDiGraph()
    g.add_node(ZERO)
    for c in constraints:
        for u, v, w in _edges(c):
            g.add_edge(u, v, weight=w, cid=c["id"])
    return g


def feasible(constraints: list[dict]) -> tuple[bool, list[str]]:
    """(True, []) or (False, ids on one negative cycle)."""
    g = graph(constraints)
    # a simple digraph keeping the tightest parallel edge is enough for cycle detection
    s = nx.DiGraph()
    for u, v, d in g.edges(data=True):
        if not s.has_edge(u, v) or d["weight"] < s[u][v]["weight"]:
            s.add_edge(u, v, weight=d["weight"], cid=d["cid"])
    src = "__source__"   # reaches every node, so cycles away from ZERO are found too
    for n in list(s.nodes):
        s.add_edge(src, n, weight=0.0, cid=None)
    try:
        cycle = nx.find_negative_cycle(s, src, weight="weight")
    except nx.NetworkXError:
        return True, []
    ids = sorted({s[u][v]["cid"] for u, v in zip(cycle, cycle[1:])})
    return False, ids


def minimal_inconsistent(constraints: list[dict], max_size: int = 4, max_input: int = 15) -> dict:
    """Inclusion-minimal infeasible subsets up to max_size, by increasing size (supersets of found sets skipped)."""
    if len(constraints) > max_input:
        raise ValueError(f"{len(constraints)} constraints > max_input {max_input}: split by subject first")
    found: list[frozenset] = []
    by_id = {c["id"]: c for c in constraints}
    for k in range(1, max_size + 1):
        for combo in combinations(by_id, k):
            s = frozenset(combo)
            if any(f <= s for f in found):
                continue
            ok, _ = feasible([by_id[i] for i in combo])
            if not ok:
                found.append(s)
    feasible_all, _ = feasible(constraints)
    return {"feasible": feasible_all, "sets": [sorted(s) for s in found], "minimality_verified": True,
            "searched_up_to": max_size, "complete": feasible_all or bool(found),
            "note": "No set found within the bound is not a consistency certificate." if not feasible_all and not found
            else ""}


def precision_gaps(constraints: list[dict]) -> list[dict]:
    """Pairs of bounds on one variable that are compatible but differ, e.g. '250+' and '300+': a gap in precision
    or in date, to be reported as such, never as a contradiction."""
    out = []
    bounds = [c for c in constraints if c["kind"] == "bound"]
    for x, y in combinations(bounds, 2):
        if x["var"] != y["var"] or not feasible([x, y])[0]:
            continue
        if (x["lo"], x["hi"]) != (y["lo"], y["hi"]):
            out.append({"var": x["var"], "ids": [x["id"], y["id"]], "a": [x["lo"], x["hi"]], "b": [y["lo"], y["hi"]]})
    return out


def report(constraints: list[dict], background: list[str], max_size: int = 4) -> dict:
    """The consistency report: W, every minimal inconsistent set with its constraints, precision gaps, and the
    statement that no honesty judgement follows (§ 10.8)."""
    res = minimal_inconsistent(constraints, max_size=max_size)
    by_id = {c["id"]: c for c in constraints}
    return {"background": background, "constraints": len(constraints), "feasible": res["feasible"],
            "conflicts": [{"ids": s, "constraints": [by_id[i] for i in s]} for s in res["sets"]],
            "precision_gaps": precision_gaps(constraints), "minimality_verified": res["minimality_verified"],
            "searched_up_to": res["searched_up_to"], "note": res["note"],
            "scope": "A consistency report lists statements that cannot all be true under W. It is not evidence of "
                     "dishonesty (ACHERON § 10.8)."}
