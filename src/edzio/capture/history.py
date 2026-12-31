# src/edzio/capture/history.py: the public history of a page from the Internet Archive (BRO-209). The CDX
# API lists snapshots; one per year is read through capture/fetch.py, so robots.txt, the per-host wait, the generic
# user agent and the cache apply. `id_` snapshot URLs return the page as archived, without the Wayback toolbar.
# What a page said in a year is evidence of that year only (bitemporal: valid time = the snapshot's timestamp).
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from urllib.parse import urlencode

from selectolax.parser import HTMLParser

CDX = "https://web.archive.org/cdx/search/cdx"
WAYBACK = "https://web.archive.org/web"


@dataclass
class Snapshot:
    timestamp: str        # yyyymmddhhmmss, UTC
    original: str
    status: str
    digest: str

    @property
    def instant(self) -> str:
        return datetime.strptime(self.timestamp, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def url(self, base: str = WAYBACK) -> str:
        return f"{base}/{self.timestamp}id_/{self.original}"


def cdx_query(url: str, year_from: int, year_to: int, base: str = CDX, per: str = "year") -> str:
    """One snapshot per year (collapse on the first four digits) or per month (six), status 200 only."""
    params = {"url": url, "output": "json", "fl": "timestamp,original,statuscode,digest", "filter": "statuscode:200",
              "from": str(year_from), "to": str(year_to), "collapse": f"timestamp:{4 if per == 'year' else 6}"}
    return f"{base}?{urlencode(params)}"


def parse_cdx(text: str) -> list[Snapshot]:
    """CDX JSON: a header row, then rows. Empty or malformed answers give no snapshots, never an exception."""
    try:
        rows = json.loads(text) if text.strip() else []
    except json.JSONDecodeError:
        return []
    if not rows or not isinstance(rows, list):
        return []
    head = rows[0]
    out = []
    for row in rows[1:]:
        rec = dict(zip(head, row))
        if rec.get("timestamp") and rec.get("original"):
            out.append(Snapshot(rec["timestamp"], rec["original"], rec.get("statuscode", ""), rec.get("digest", "")))
    return sorted(out, key=lambda s: s.timestamp)


def distinct(snaps: list[Snapshot]) -> list[Snapshot]:
    """Consecutive snapshots with the same content digest say nothing new: keep the first of each run."""
    out = []
    for s in snaps:
        if not out or s.digest != out[-1].digest:
            out.append(s)
    return out


def summary(html: str) -> dict:
    """What a snapshot shows a first-time reader: title, meta description, the h1 and the first h2s."""
    t = HTMLParser(html)
    meta = t.css_first('meta[name="description"]')
    return {"title": (t.css_first("title").text(strip=True) if t.css_first("title") else ""),
            "description": (meta.attributes.get("content") or "").strip() if meta else "",
            "h1": [h.text(strip=True) for h in t.css("h1")][:3],
            "h2": [h.text(strip=True) for h in t.css("h2") if h.text(strip=True)][:6]}


def snapshots(fetcher, url: str, year_from: int, year_to: int, base: str = CDX) -> tuple[list[Snapshot], str | None]:
    page = fetcher.get(cdx_query(url, year_from, year_to, base=base))
    if page.blocked:
        return [], page.blocked
    if page.status != 200:
        return [], f"http-{page.status}"
    return parse_cdx(page.text), None


def site_query(prefix: str, year: int, limit: int = 400, base: str = CDX) -> str:
    """Which pages under an address the archive holds for one year (`example.com/list/*`): a pool to pick pages from."""
    return base + "?" + urlencode([("url", prefix), ("from", year), ("to", year), ("output", "json"), ("fl", "timestamp,original"),
                                   ("filter", "statuscode:200"), ("filter", "mimetype:text/html"), ("collapse", "urlkey"), ("limit", limit)])


def served(final_url: str) -> Snapshot | None:
    """The snapshot an archive address stands for. The archive answers with the nearest date it has, so the date asked for
    proves nothing: only the address it ends on does."""
    m = re.search(r"/web/(\d{14})(?:id_|if_)?/(.+)$", final_url)
    return Snapshot(m[1], m[2], "200", "") if m else None


def read_in_year(fetcher, timestamp: str, url: str, year: int, base: str = WAYBACK) -> tuple[Snapshot | None, str, str | None]:
    """(snapshot, html, why not). A page the archive served from another year is not evidence of this one: `other-year`."""
    page = fetcher.get(f"{base}/{timestamp}id_/{url}")
    if page.blocked or page.status != 200:
        return None, "", page.blocked or f"http-{page.status}"
    snap = served(page.url)
    if snap is None:
        return None, "", "no-date"
    return (snap, page.text, None) if snap.timestamp[:4] == str(year) else (snap, "", "other-year")


def to_dict(s: Snapshot) -> dict:
    return {**asdict(s), "instant": s.instant}
