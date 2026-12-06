# src/edzio/evidence/identity.py: identity hypotheses as an overlay (BRO-208, after ACHERON § 9.6.1).
# Names that may denote one organisation or product (Medopad → Huma, Voluntis → Aptar Digital Health, Kaiku Health
# → Elekta) are never merged. The original nodes stay as they are; each link is a hypothesis with a relation, a
# valid-time interval (ledger semantics: half-open, "unbounded", a bare date as a day interval), sources, a support
# state (§ 4.1.2) and the alternatives it was weighed against. Resolution returns candidates with the path that
# supports each, so a reader always sees which hypothesis joined two names.
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass, field

from edzio.evidence.ledger import LedgerError, contains, instant_us, interval, support_state

RELATIONS = {
    "renamed_to": "the same organisation under a new name",
    "acquired_by": "a separate organisation now owned by the other",
    "division_of": "a unit or brand inside the other",
    "product_of": "a product sold by the other",
    "spun_out_of": "a separate organisation that left the other",
}
KINDS = ("organisation", "product", "brand")


@dataclass
class Node:
    id: str
    name: str
    kind: str = "organisation"
    sites: list[str] = field(default_factory=list)


@dataclass
class Link:
    id: str
    source: str               # node id
    target: str               # node id
    relation: str
    valid_from: str           # instant or "unbounded"; None = unknown
    valid_to: str = "unbounded"
    evidence_for: list[dict] = field(default_factory=list)       # [{url, family, domain, note}]
    evidence_against: list[dict] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)        # what else the evidence could mean
    note: str = ""

    @property
    def support(self) -> str:
        return support_state(bool(self.evidence_for), bool(self.evidence_against))


class Overlay:
    def __init__(self, nodes: list[Node] | None = None):
        self._nodes: dict[str, Node] = {}
        self.links: list[Link] = []
        for n in nodes or []:
            self.add_node(n)

    @property
    def nodes(self) -> dict[str, Node]:
        return copy.deepcopy(self._nodes)      # callers can never edit a node through the overlay

    def add_node(self, node: Node) -> "Overlay":
        if node.id in self._nodes:
            raise ValueError(f"duplicate node {node.id}")
        if node.kind not in KINDS:
            raise ValueError(f"unknown kind {node.kind}")
        self._nodes[node.id] = copy.deepcopy(node)
        return self

    def add(self, link: Link) -> "Overlay":
        if link.relation not in RELATIONS:
            raise ValueError(f"unknown relation {link.relation}")
        for end in (link.source, link.target):
            if end not in self._nodes:
                raise ValueError(f"{link.id}: unknown node {end}")
        if link.source == link.target:
            raise ValueError(f"{link.id}: a node cannot link to itself")
        if any(x.id == link.id for x in self.links):
            raise ValueError(f"duplicate link {link.id}")
        interval(link.valid_from, link.valid_to)          # raises LedgerError on a bad interval
        if not link.alternatives:
            raise ValueError(f"{link.id}: state the alternatives the evidence was weighed against")
        self.links.append(copy.deepcopy(link))
        return self

    def find(self, name: str) -> list[str]:
        """Node ids whose id or name equals `name` (case-insensitive); never fuzzy."""
        low = name.strip().lower()
        return [n.id for n in self._nodes.values() if low in (n.id.lower(), n.name.lower())]

    def resolve(self, node_id: str, at: str | None = None, accept: tuple[str, ...] = ("support_for",)) -> list[dict]:
        """Candidates reachable from `node_id` through links valid at `at` (all links when None) whose support is in
        `accept`. Each candidate carries its path of link ids and whether every link on it has a known valid time at
        `at` (an unknown interval is kept and flagged: not known is not false). The start node is always first."""
        if node_id not in self._nodes:
            raise ValueError(f"unknown node {node_id}")
        when = instant_us(at) if at else None
        out = [{"node": node_id, "path": [], "support": "self", "time_known": True}]
        seen, frontier = {node_id}, [(node_id, [], True)]
        while frontier:
            current, path, known = frontier.pop(0)
            for link in self.links:
                if link.support not in accept or current not in (link.source, link.target):
                    continue
                inside = contains(interval(link.valid_from, link.valid_to), when) if when is not None else True
                if inside is False:
                    continue
                other = link.target if link.source == current else link.source
                if other in seen:
                    continue
                seen.add(other)
                ok = known and inside is True
                out.append({"node": other, "path": path + [link.id], "support": link.support, "time_known": ok})
                frontier.append((other, path + [link.id], ok))
        return out

    def to_doc(self) -> dict:
        return {"nodes": [asdict(n) for n in self._nodes.values()],
                "links": [{**asdict(link), "support": link.support, "meaning": RELATIONS[link.relation]}
                          for link in self.links]}

    @classmethod
    def from_doc(cls, doc: dict) -> "Overlay":
        ov = cls([Node(**n) for n in doc["nodes"]])
        for raw in doc["links"]:
            ov.add(Link(**{k: v for k, v in raw.items() if k not in ("support", "meaning")}))
        return ov


__all__ = ["Node", "Link", "Overlay", "RELATIONS", "LedgerError"]
