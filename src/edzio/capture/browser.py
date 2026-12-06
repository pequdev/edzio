# src/edzio/capture/browser.py: page capture in the installed Chrome (BRO-200): full-page
# screenshots at 1440 and 375, rendered HTML, the ARIA snapshot and an axe-core run per viewport.
"""The consent banner is left untouched and recorded as such, so a finding can be
checked against the capture state later (ACHIRAL Samael). Nothing is clicked,
typed or submitted here."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from protego import Protego

from edzio.util import origin as origin_of, slug as _slug

from edzio.evidence.envelope import now
from edzio.capture.robots import can_fetch, parse
from edzio.paths import AXE, INPAGE

VIEWPORTS = {
    "desktop": {"viewport": {"width": 1440, "height": 900}, "device_scale_factor": 1, "is_mobile": False,
                "has_touch": False},
    "mobile": {"viewport": {"width": 375, "height": 812}, "device_scale_factor": 2, "is_mobile": True,
               "has_touch": True,
               "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 "
                             "(KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"},
}
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
CONSENT = re.compile(r"cookie|ciasteczk|zgod|consent|prywatno", re.I)


@dataclass
class Capture:
    url: str
    final_url: str
    viewport: str
    captured_at: str
    status: int | None
    title: str
    files: dict = field(default_factory=dict)
    axe: dict = field(default_factory=dict)
    consent_banner: str = "untouched"
    error: str | None = None
    skipped: str | None = None      # "robots" (disallowed) or "http-403" (refused): not evidence


def slug(url: str) -> str:
    return _slug(url, limit=80)   # capture file names keep their 80-character slugs


def capture(urls: list[str], out: Path, viewports=("desktop", "mobile"), axe: bool = True,
            wait_ms: int = 2500, full_page: bool = True, locale: str = "pl-PL",
            timezone: str = "Europe/Warsaw", styles: bool = False) -> list[Capture]:
    out.mkdir(parents=True, exist_ok=True)
    results = []
    axe_src = AXE.read_text() if axe and AXE.exists() else None
    styles_src = (INPAGE / "styles.js").read_text() if styles else None
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        try:
            robots = RobotsGuard(browser)
            for vp in viewports:
                ctx = browser.new_context(locale=locale, timezone_id=timezone, **VIEWPORTS[vp])
                page = ctx.new_page()
                for url in urls:
                    if not robots.allowed(url):
                        results.append(_skip(url, vp, out))
                        continue
                    results.append(_one(page, url, vp, out, axe_src, wait_ms, full_page, styles_src))
                    page.wait_for_timeout(2000)   # one page every few seconds per host
                ctx.close()
        finally:
            browser.close()
    return results


def probe(urls: list[str], script: str, viewports=("desktop", "mobile"), wait_ms: int = 2500,
          locale: str = "pl-PL", timezone: str = "Europe/Warsaw") -> list[dict]:
    """Runs one read-only in-page script (capture/js/*.js) on each page and viewport and returns its result, with no
    screenshot or files. robots.txt is honoured; a refusal (HTTP 400+) is recorded, never worked around."""
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        try:
            robots = RobotsGuard(browser)
            for vp in viewports:
                ctx = browser.new_context(locale=locale, timezone_id=timezone, **VIEWPORTS[vp])
                page = ctx.new_page()
                for url in urls:
                    row = {"url": url, "viewport": vp, "measured_at": now(), "status": None, "final_url": url,
                           "result": None, "skipped": None, "error": None}
                    if not robots.allowed(url):
                        results.append({**row, "skipped": "robots"})
                        continue
                    try:
                        resp = page.goto(url, wait_until="domcontentloaded", timeout=45000)
                        row["status"] = resp.status if resp else None
                        try:
                            page.wait_for_load_state("networkidle", timeout=15000)
                        except Exception:
                            pass
                        page.wait_for_timeout(wait_ms)
                        row["final_url"] = page.url
                        if row["status"] and row["status"] >= 400:
                            row["skipped"] = f"http-{row['status']}"
                        else:
                            row["result"] = page.evaluate(script)
                    except Exception as e:  # recorded, never hidden
                        row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
                    results.append(row)
                    page.wait_for_timeout(2000)
                ctx.close()
        finally:
            browser.close()
    return results


class RobotsGuard:
    """robots.txt read through the browser (some shops answer plain HTTP clients with 403).
    Unreadable robots.txt is recorded and treated as allowing public pages."""

    def __init__(self, browser):
        self.browser = browser
        self.rules: dict[str, Protego | None] = {}

    def allowed(self, url: str) -> bool:
        parts = urlsplit(url)
        origin = origin_of(url)
        if parts.path == "/robots.txt":
            return True
        if origin not in self.rules:
            ctx = self.browser.new_context()
            page = ctx.new_page()
            try:
                resp = page.goto(origin + "/robots.txt", timeout=30000)
                text = page.evaluate("document.body ? document.body.innerText : ''")
                self.rules[origin] = parse(resp.status if resp else None, text)
            except Exception:
                self.rules[origin] = None
            finally:
                ctx.close()
        return can_fetch(self.rules[origin], url)


def _skip(url, vp, out) -> Capture:
    cap = Capture(url=url, final_url=url, viewport=vp, captured_at=now(), status=None, title="", skipped="robots")
    (out / f"{slug(url)}--{vp}.json").write_text(json.dumps(cap.__dict__, indent=2, ensure_ascii=False))
    return cap


def _one(page, url, vp, out, axe_src, wait_ms, full_page, styles_src=None) -> Capture:
    base = out / f"{slug(url)}--{vp}"
    cap = Capture(url=url, final_url=url, viewport=vp, captured_at=now(), status=None, title="")
    try:
        resp = page.goto(url, wait_until="domcontentloaded", timeout=45000)
        cap.status = resp.status if resp else None
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(wait_ms)
        cap.final_url = page.url
        cap.title = page.title()
        cap.consent_banner = _consent_state(page)
        shot = base.with_suffix(".png")
        if cap.status and cap.status >= 400:
            # A block or error page: kept as a screenshot of the refusal, never audited or counted as evidence.
            # The toolkit does not work around bot defence (no disguised user agent, no stealth).
            cap.skipped = f"http-{cap.status}"
            page.screenshot(path=str(shot), full_page=False)
            cap.files["screenshot"] = shot.name
            base.with_suffix(".json").write_text(json.dumps(cap.__dict__, indent=2, ensure_ascii=False))
            return cap
        page.screenshot(path=str(shot), full_page=full_page)
        cap.files["screenshot"] = shot.name
        html = base.with_suffix(".html")
        html.write_text(page.content())
        cap.files["html"] = html.name
        aria = base.with_suffix(".aria.yml")
        aria.write_text(page.locator("body").aria_snapshot())
        cap.files["aria"] = aria.name
        if styles_src:   # observed tokens (BRO-218), read before axe injects its script
            sty = base.with_suffix(".styles.json")
            sty.write_text(json.dumps(page.evaluate(styles_src), ensure_ascii=False))
            cap.files["styles"] = sty.name
        if axe_src:
            page.add_script_tag(content=axe_src)
            res = page.evaluate("(tags) => axe.run(document, {runOnly: {type: 'tag', values: tags}})", AXE_TAGS)
            axe_file = base.with_suffix(".axe.json")
            axe_file.write_text(json.dumps(res, ensure_ascii=False))
            cap.files["axe"] = axe_file.name
            cap.axe = {
                "violations": len(res["violations"]),
                "nodes": sum(len(v["nodes"]) for v in res["violations"]),
                "by_impact": _by_impact(res["violations"]),
            }
    except Exception as e:  # recorded, never hidden
        cap.error = f"{type(e).__name__}: {str(e)[:200]}"
    meta = base.with_suffix(".json")
    meta.write_text(json.dumps(cap.__dict__, indent=2, ensure_ascii=False))
    return cap


def _consent_state(page) -> str:
    try:
        for frame in [page.main_frame, *page.frames]:
            dialogs = frame.locator("[role=dialog], [id*=cookie i], [class*=cookie i], [id*=consent i]")
            for i in range(min(dialogs.count(), 5)):
                el = dialogs.nth(i)
                if el.is_visible() and CONSENT.search(el.inner_text(timeout=1000) or ""):
                    return "visible-untouched"
    except Exception:
        return "unknown"
    return "not-seen"


def _by_impact(violations) -> dict:
    out: dict[str, int] = {}
    for v in violations:
        out[v.get("impact") or "none"] = out.get(v.get("impact") or "none", 0) + len(v["nodes"])
    return out
