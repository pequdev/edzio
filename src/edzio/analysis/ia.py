# src/edzio/analysis/ia.py: category trees as graphs (BRO-200): build from label paths, then
# depth, breadth per level, leaves, duplicate labels and cross-listed categories (networkx).
from __future__ import annotations

from collections import Counter, defaultdict

import networkx as nx

from edzio.text.nlp import lemma_key


def tree(paths: list[list[str]], root: str = "ROOT") -> nx.DiGraph:
    g = nx.DiGraph()
    g.add_node(root, label=root, depth=0)
    for path in paths:
        parent = root
        for depth, label in enumerate(path, start=1):
            node = f"{parent}/{label}"
            if node not in g:
                g.add_node(node, label=label, depth=depth)
                g.add_edge(parent, node)
            parent = node
    return g


def metrics(g: nx.DiGraph, root: str = "ROOT") -> dict:
    depth = nx.single_source_shortest_path_length(g, root)
    levels = Counter(d for n, d in depth.items() if n != root)
    leaves = [n for n in g if g.out_degree(n) == 0 and n != root]
    by_label = defaultdict(list)
    for n in g:
        if n != root:
            by_label[lemma_key(g.nodes[n]["label"])].append(n)
    dup = {k: v for k, v in by_label.items() if len(v) > 1}
    fan = [g.out_degree(n) for n in g if g.out_degree(n) > 0]
    return {
        "nodes": g.number_of_nodes() - 1,
        "max_depth": max(levels) if levels else 0,
        "breadth_by_level": dict(sorted(levels.items())),
        "leaves": len(leaves),
        "mean_fan_out": round(sum(fan) / len(fan), 2) if fan else 0,
        "max_fan_out": max(fan) if fan else 0,
        "duplicate_labels": len(dup),
        "duplicates": {k: v[:5] for k, v in list(dup.items())[:50]},
    }


def mermaid(g: nx.DiGraph, root: str = "ROOT", max_depth: int = 2, max_children: int = 12) -> str:
    ids = {n: f"n{i}" for i, n in enumerate(g)}
    lines = ["flowchart LR"]
    for parent, child in nx.bfs_edges(g, root):
        if g.nodes[child]["depth"] > max_depth:
            continue
        siblings = list(g.successors(parent))
        if siblings.index(child) >= max_children:
            continue
        label = g.nodes[child]["label"].replace('"', "'")
        lines.append(f'  {ids[parent]}["{g.nodes[parent]["label"]}"] --> {ids[child]}["{label}"]')
    return "\n".join(lines)
