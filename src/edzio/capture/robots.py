# src/edzio/capture/robots.py: one robots.txt decision for both capture paths (BRO-207 cleanup).
# fetch.py reads robots.txt over HTTP, browser.py through Chrome (some shops refuse plain clients); both decide here.
# An unreadable robots.txt is recorded by the caller and treated as allowing public pages.
from __future__ import annotations

from protego import Protego

ROBOTS_AGENT = "research-toolkit"


def parse(status: int | None, text: str) -> Protego | None:
    return Protego.parse(text) if status == 200 else None


def can_fetch(rules: Protego | None, url: str) -> bool:
    """Allowed for our agent and for every agent ("*"); None (no readable robots.txt) allows."""
    return rules is None or (rules.can_fetch(url, ROBOTS_AGENT) and rules.can_fetch(url, "*"))
