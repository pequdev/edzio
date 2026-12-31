# src/edzio/analysis/linear.py: the linear reader (BRO-381). A page as one line of stops, the way a screen reader or a
# Braille display meets it, and the distance between a claim ("-22%") and its ground ("lowest price of the last 30 days").
#
# ACHERON § 10.4: modality belongs to the way of observing. The same page is near by eye and far by ear.
#
# Input: the accessibility tree, either Playwright's aria snapshot (capture/browser.py saves one per page) or an
# indented tree of `role "name"` lines. What is counted is an estimate of the order, not a recording: real readers differ in
# verbosity and let people jump by heading or link. One Braille cell per character (uncontracted computer Braille);
# contracted Braille is shorter. A named group ("Offers", a region or list) counts as a stop of its own, though
# some readers speak it together with the next line.
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

import yaml

CONTROLS = frozenset("""link button checkbox radio switch tab textbox searchbox combobox listbox option slider spinbutton
menuitem menuitemcheckbox menuitemradio treeitem""".split())
# Read as plain running text; deletion and insertion keep their role, since an old price is told by it, if at all.
TEXT = frozenset("""text paragraph generic statictext strong emphasis code time superscript subscript caption blockquote
term definition""".split())
# Named after what is in them, so the name is spoken only when the content doesn't say it already.
FROM_CONTENT = frozenset("row rowgroup cell gridcell columnheader rowheader listitem article".split())
_HEAD = re.compile(r'^(?P<role>[A-Za-z]+)(?:\s+"(?P<name>(?:\\.|[^\\])*?)"(?=\s*(?:$|[\[(]|[a-z-]+=)))?(?P<rest>.*)$', re.S)
_ATTR = re.compile(r"\[([a-z-]+)(?:=([^\]]+))?\]")
_DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2212\ufe63\uff0d"), "-")
_UNSEEN = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff"))


@dataclass(frozen=True)
class Stop:
    index: int
    role: str
    text: str
    level: int | None = None

    @property
    def words(self) -> int:
        return len(self.text.split())

    @property
    def unnamed(self) -> bool:
        """A control with nothing to say: it is a stop, but the listener learns only its role."""
        return self.role in CONTROLS and not self.text


@dataclass
class _Node:
    role: str
    name: str = ""
    attrs: dict = field(default_factory=dict)
    kids: list = field(default_factory=list)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").translate(_UNSEEN)).strip()


def _key(s: str) -> str:
    """For comparing: one kind of dash, no case, no space before a percent or currency sign."""
    s = unicodedata.normalize("NFKC", _norm(s)).translate(_DASHES).casefold()
    return re.sub(r"\s+(?=[%€$£])", "", s)


def _node(s: str) -> _Node:
    m = _HEAD.match(s.strip())
    if not m:
        return _Node("text", _norm(s))
    return _Node(m["role"].lower(), _norm(re.sub(r"\\(.)", r"\1", m["name"] or "")), dict(_ATTR.findall(m["rest"])))


def _nodes(tree) -> list[_Node]:
    out = []
    for item in tree if isinstance(tree, list) else [tree]:
        if not isinstance(item, dict):
            out.append(_node(str(item)))
            continue
        for key, value in item.items():
            if str(key).startswith("/"):      # a property such as /url, not content
                continue
            n = _node(str(key))
            if isinstance(value, (list, dict)):
                n.kids = _nodes(value)
            elif n.role in TEXT:
                n.name = _norm(f"{n.name} {value or ''}")
            elif value and (n.role in CONTROLS or n.role in ("deletion", "insertion")):
                n.name = _norm(f"{n.name} {value}")       # a field speaks its name, then its value
            elif value:
                n.kids = [_Node("text", _norm(str(value)))]
            out.append(n)
    return out


def _walk(nodes: list[_Node], out: list, spoken: str) -> None:
    for n in nodes:
        is_text = n.role in TEXT
        said = bool(n.name) and _key(n.name) in _key(spoken)
        at = len(out)
        entry = ("text" if is_text else n.role, n.name, n.attrs.get("level"))
        if n.role in FROM_CONTENT:
            _walk(n.kids, out, spoken)
            inside = "".join(_key(t) for _, t, _ in out[at:]).replace(" ", "")
            if n.name and not said and _key(n.name).replace(" ", "") not in inside:
                out.insert(at, entry)
            continue
        if (n.name or n.role in CONTROLS) and not (said and n.name):
            out.append(entry)
        swallow = n.role in CONTROLS or n.role in ("heading", "img", "image")
        _walk(n.kids, out, f"{spoken} {n.name}" if swallow or is_text else spoken)


def _stops(nodes: list[_Node]) -> list[Stop]:
    out: list = []
    _walk(nodes, out, "")
    return [Stop(i, r, t, int(lv) if lv else None) for i, (r, t, lv) in enumerate(out)]


def from_aria(snapshot: str) -> list[Stop]:
    """Stops from Playwright's `aria_snapshot()` (YAML). Every scalar is kept as text: "19.90" never becomes 19.9."""
    return _stops(_nodes(yaml.load(snapshot, Loader=yaml.BaseLoader) or []))


def from_tree(text: str) -> list[Stop]:
    """Stops from an indented tree with one `role "name" [attributes]` a line. Lines marked (hidden) are left out, with
    everything under them."""
    root = _Node("document")
    stack, hidden = [(-1, root)], None
    for raw in text.splitlines():
        if not raw.strip():
            continue
        depth = len(raw) - len(raw.lstrip())
        if hidden is not None and depth > hidden:
            continue
        hidden = None
        if re.search(r"\(hidden\)\s*$", raw):
            hidden = depth
            continue
        while stack[-1][0] >= depth:
            stack.pop()
        n = _node(re.sub(r"^- ", "", raw.strip()))
        stack[-1][1].kids.append(n)
        stack.append((depth, n))
    return _stops(root.kids)


def braille_lines(text: str, cells: int = 40) -> list[str]:
    """The text as a display of `cells` shows it: words are kept whole, a longer word is cut."""
    if cells < 1:
        raise ValueError("cells must be at least 1")
    out, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) <= cells:
            cur += " " + word
            continue
        if cur:
            out.append(cur)
        while len(word) > cells:
            out.append(word[:cells])
            word = word[cells:]
        cur = word
    return out + ([cur] if cur else [])


def find(stops: list[Stop], text: str) -> list[int]:
    """Indexes of the stops that hold the text, ignoring case, spacing, the kind of dash and soft hyphens. A number is
    matched whole: 5,99 isn't found in 15,99."""
    t = _key(text)
    if not t:
        raise ValueError("nothing to look for")
    before = r"(?<!\d)(?<!\d[.,])" if t[0].isdigit() else ""
    after = r"(?!\d)(?![.,]\d)" if t[-1].isdigit() else ""
    rx = re.compile(before + re.escape(t) + after)
    return [s.index for s in stops if rx.search(_key(s.text))]


def distance(stops: list[Stop], claim: str, ground: str, *, nth: int = 0, cells: tuple[int, ...] = (40, 20)) -> dict:
    """How far the ground stands from the nth stop that holds the claim. The nearest ground is taken.

    stops_away: 0 in the same stop, 1 the next one. words_between: spoken after one and before the other.
    A text that isn't in the line gives found=False with no numbers: absent is never "far"."""
    claims, grounds = find(stops, claim), find(stops, ground)
    out = {"found": len(claims) > nth and bool(grounds), "claim_stops": len(claims), "ground_stops": len(grounds)}
    if not out["found"]:
        return {**out, "absent": [n for n, hit in (("claim", len(claims) > nth), ("ground", grounds)) if not hit]}
    a = claims[nth]
    b = min(grounds, key=lambda i: (abs(i - a), i < a))     # a tie goes to what is read next
    first, last = min(a, b), max(a, b)
    heard = " ".join(s.text for s in stops[first:last + 1] if s.text)
    return {**out, "order": "same" if a == b else "after" if b > a else "before", "stops_away": last - first,
            "words_between": sum(s.words for s in stops[first + 1:last]), "heard": heard,
            "braille": {c: {"lines": len(braille_lines(heard, c)), "one_line": len(heard) <= c} for c in cells}}


def summary(stops: list[Stop]) -> dict:
    return {"stops": len(stops), "words": sum(s.words for s in stops), "controls": sum(s.role in CONTROLS for s in stops),
            "unnamed_controls": sum(s.unnamed for s in stops), "headings": sum(s.role == "heading" for s in stops)}
