# src/edzio/capture/fetch.py: polite HTTP for public pages (BRO-200): robots.txt (protego), one
# request per host every 2 s, a generic user agent, a disk cache under tmp/out/research/cache/.
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from urllib.parse import urlsplit

import httpx
from protego import Protego

from edzio.capture.robots import ROBOTS_AGENT, can_fetch, parse

from edzio.evidence.envelope import now
from edzio.paths import OUT
from edzio.util import origin as origin_of

USER_AGENT = "Mozilla/5.0 (compatible; research-toolkit/0.1; public pages only)"
DELAY = 2.0


@dataclass
class Page:
    url: str
    status: int | None
    text: str
    fetched_at: str
    from_cache: bool
    blocked: str | None = None     # "robots" or an error; the page was not fetched


class Fetcher:
    def __init__(self, delay: float = DELAY, cache: bool = True, timeout: float = 30.0):
        self.delay = delay
        self.cache = cache
        self.client = httpx.Client(headers={"User-Agent": USER_AGENT, "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.5"},
                                   follow_redirects=True, timeout=timeout, http2=False)
        self._robots: dict[str, Protego | None] = {}
        self._last: dict[str, float] = {}

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def _wait(self, host: str):
        gap = time.monotonic() - self._last.get(host, 0.0)
        if gap < self.delay:
            time.sleep(self.delay - gap)
        self._last[host] = time.monotonic()

    def robots(self, url: str) -> Protego | None:
        parts = urlsplit(url)
        origin = origin_of(url)
        if origin not in self._robots:
            self._wait(parts.netloc)
            try:
                r = self.client.get(origin + "/robots.txt")
                self._robots[origin] = parse(r.status_code, r.text)
            except httpx.HTTPError:
                self._robots[origin] = None
        return self._robots[origin]

    def allowed(self, url: str) -> bool:
        return can_fetch(self.robots(url), url)

    def _cache_path(self, url: str):
        host = urlsplit(url).netloc
        key = hashlib.sha256(url.encode()).hexdigest()[:24]
        folder = OUT / "cache" / host
        folder.mkdir(parents=True, exist_ok=True)
        return folder / f"{key}.html", folder / f"{key}.json"

    def get(self, url: str, refresh: bool = False) -> Page:
        body, meta = self._cache_path(url)
        if self.cache and not refresh and body.exists() and meta.exists():
            m = json.loads(meta.read_text())
            return Page(m.get("url", url), m["status"], body.read_text(), m["fetched_at"], True)   # the address it ended on, as when fetched
        if not self.allowed(url):
            return Page(url, None, "", now(), False, blocked="robots")
        self._wait(urlsplit(url).netloc)
        try:
            r = self.client.get(url)
        except httpx.HTTPError as e:
            return Page(url, None, "", now(), False, blocked=f"error: {type(e).__name__}")
        page = Page(str(r.url), r.status_code, r.text, now(), False)
        if self.cache and r.status_code == 200:
            body.write_text(r.text)
            meta.write_text(json.dumps({"url": page.url, "status": r.status_code, "fetched_at": page.fetched_at}))
        return page

    def get_bytes(self, url: str) -> tuple[int | None, bytes, str | None]:
        """(status, body, blocked) for a binary resource (an image); robots.txt and the per-host wait apply, no cache."""
        if not self.allowed(url):
            return None, b"", "robots"
        self._wait(urlsplit(url).netloc)
        try:
            r = self.client.get(url)
        except httpx.HTTPError as e:
            return None, b"", f"error: {type(e).__name__}"
        return r.status_code, r.content, None

    def sitemap_urls(self, url: str) -> list[str]:
        rules = self.robots(url)
        return list(rules.sitemaps) if rules else []
