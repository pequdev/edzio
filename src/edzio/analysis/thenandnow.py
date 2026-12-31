# src/edzio/analysis/thenandnow.py: the then-and-now test (BRO-381). Was a dated design ahead of its time? Three
# questions: was it rare then, is it common now, was it shown to help. It must be able to say no.
#
# ACHERON § 9.3.1: a date has a role. `shown` is when the page looked like that (an archive snapshot's own time,
# capture/history.py), `read` is when somebody looked. A page counts for the year it was shown in and for no other.
from __future__ import annotations

from dataclasses import dataclass

VERDICTS = {
    "ahead": "ahead of its time",
    "early": "early, benefit not shown",
    "different": "different, not ahead: the market didn't follow",
    "of_its_time": "of its time",
    "left_behind": "left behind",
    "unknown": "can't tell",
}


@dataclass(frozen=True)
class Seen:
    peer: str
    shown: str                 # ISO date or year the page was shown to visitors
    read: str                  # ISO date it was read
    present: bool | None       # None: couldn't be read
    source: str

    def __post_init__(self):
        if not self.source:
            raise ValueError(f"{self.peer}: an observation needs a source")
        if self.read[:4] < self.shown[:4]:
            raise ValueError(f"{self.peer}: read before it was shown")


def _count(seen: list[Seen], peers: list[str], year: int) -> dict:
    by: dict[str, bool | None] = dict.fromkeys(peers)
    if len(by) != len(peers) or not peers:
        raise ValueError("peers must be named once each, before anything is read")
    for s in seen:
        if s.peer not in by:
            raise ValueError(f"{s.peer} isn't one of the peers fixed beforehand")
        if s.present is None or int(s.shown[:4]) != year:
            continue
        if by[s.peer] is not None and by[s.peer] != s.present:
            raise ValueError(f"{s.peer}: two readings of {year} disagree; settle them first")
        by[s.peer] = s.present
    v = list(by.values())
    return {"yes": v.count(True), "no": v.count(False), "unread": v.count(None), "peers": by}


def rare(count: dict, at_most: int = 1, max_unread: int = 2) -> bool | None:
    if count["yes"] > at_most:
        return False
    return None if count["unread"] > max_unread else True


def common(count: dict, at_least: int = 2) -> bool | None:
    if count["yes"] >= at_least:
        return True
    return None if count["yes"] + count["unread"] >= at_least else False


def verdict(was_rare: bool | None, is_common: bool | None, helps: bool | None) -> str:
    """`helps` None means nobody looked; False means looked and nothing shown."""
    if was_rare is None or is_common is None:
        return "unknown"
    if not was_rare:
        return "of_its_time" if is_common else "left_behind"
    if not is_common:
        return "different"
    return "unknown" if helps is None else "ahead" if helps else "early"


def test(year: int, now: int, *, peers_then: list[str], seen_then: list[Seen], peers_now: list[str], seen_now: list[Seen],
         helps: bool | None, at_most: int = 1, max_unread: int = 2, at_least: int = 2) -> dict:
    """`fragile` is True when the unread peers of the time could have turned "rare" into "not rare"."""
    then, today = _count(seen_then, peers_then, year), _count(seen_now, peers_now, now)
    r, c = rare(then, at_most, max_unread), common(today, at_least)
    v = verdict(r, c, helps)
    return {"year": year, "now": now, "then": then, "today": today, "rare_then": r, "common_now": c, "helps": helps,
            "verdict": v, "says": VERDICTS[v], "fragile": bool(r) and then["yes"] + then["unread"] > at_most}


test.__test__ = False    # a function of the engine, not a pytest case
