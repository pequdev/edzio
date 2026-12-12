# src/edzio/capture/faults.py: fault injection for a page under test (BRO-265): Playwright route interception with a
# small set of generic profiles, each run hashed. Nothing study-specific lives here: a study gives the URL, the
# faults, a probe (JavaScript) and a settle condition; the engine returns what the page did.
"""A fault is {kind, match, ...}. `match` is a regular expression searched in the request URL. Kinds:

  block         abort the request (connection refused)
  status        answer with `status` (default 404) and `body` (default an HTML page, like a static host)
  delay         wait `ms`, then let the request through
  json_patch    fetch the real JSON, set `set` = {"a.b": value} (dotted paths), answer with it (swapped manifest)
  body_replace  fetch the real text, apply `replace` = [[regex, replacement], ...] (older build, version skew)
  redirect      send the request to `to` (a regex replacement of the URL): an older build served elsewhere

`fired` counts how often each fault changed a response. A fault that never fired is not evidence of anything: the
caller must treat that run as UNKNOWN, never as a pass. Faults can be lifted during a run (`lift()`), for recovery."""
from __future__ import annotations

import hashlib
import json
import re
import time
from collections import Counter

from playwright.sync_api import sync_playwright

from edzio.paths import AXE

KINDS = {"block", "status", "delay", "json_patch", "body_replace", "redirect"}
HTML_404 = "<!doctype html><title>Not found</title>"
# layout shift accumulates in window.__edzio_cls (shifts right after input do not count, as in the CLS definition)
CLS_SCRIPT = """(() => { window.__edzio_cls = 0; try { new PerformanceObserver((l) => { for (const e of l.getEntries())
  if (!e.hadRecentInput) window.__edzio_cls += e.value; }).observe({type: 'layout-shift', buffered: true}); } catch (e) {} })();"""


def _canon(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(b: bytes | str) -> str:
    return hashlib.sha256(b.encode() if isinstance(b, str) else b).hexdigest()


def validate_faults(faults: list[dict]) -> list[dict]:
    for f in faults:
        if f.get("kind") not in KINDS:
            raise ValueError(f"unknown fault kind {f.get('kind')!r}; one of {sorted(KINDS)}")
        re.compile(f["match"])
        if f["kind"] == "delay" and not isinstance(f.get("ms"), int):
            raise ValueError("delay needs integer ms")
    return faults


def profile_hash(faults: list[dict]) -> str:
    """The same faults always hash alike: the profile is what a run is attributed to."""
    return sha(_canon(validate_faults(faults)))[:16]


def apply_replace(body: str, rules) -> tuple[str, int]:
    """Apply each (pattern, replacement) in turn. Only a rule that changes the text counts as fired: a match replaced
    by itself tested nothing, so its run must read as UNKNOWN, not as a run under the fault."""
    fired = 0
    for pat, rep in rules:
        new, n = re.subn(pat, rep, body)
        if new != body:
            fired += n
            body = new
    return body, fired


def _set_path(doc, path: str, value):
    keys = path.split(".")
    for k in keys[:-1]:
        doc = doc[int(k)] if isinstance(doc, list) else doc.setdefault(k, {})
    last = keys[-1]
    if isinstance(doc, list):
        doc[int(last)] = value
    else:
        doc[last] = value


class Injector:
    """Route handler for one browser context. `active` false lets everything through (lift)."""

    def __init__(self, faults: list[dict]):
        self.faults = validate_faults(faults)
        self.fired: Counter = Counter()
        self.active = True
        self.ledger: list[dict] = []     # every response seen: url, status, bytes, sha256 (script bodies only)

    def lift(self):
        self.active = False

    def handle(self, route):
        url = route.request.url
        hit = [(i, f) for i, f in enumerate(self.faults) if self.active and re.search(f["match"], url)]
        for i, f in hit:
            k = f["kind"]
            if k == "block":
                self.fired[i] += 1
                return route.abort("connectionrefused")
            if k == "status":
                self.fired[i] += 1
                return route.fulfill(status=f.get("status", 404), content_type=f.get("content_type", "text/html"),
                                     body=f.get("body", HTML_404))
            if k == "delay":
                self.fired[i] += 1
                try:
                    route.request.frame.page.wait_for_timeout(f["ms"])
                except Exception:   # the page was closed while the request waited: nothing left to answer
                    return
                continue
            if k == "redirect":
                self.fired[i] += 1
                return route.continue_(url=re.sub(f["match"], f["to"], url))
            if k in ("json_patch", "body_replace"):
                resp = route.fetch()
                body = resp.text()
                if k == "json_patch":
                    try:
                        doc = json.loads(body)
                        before = json.loads(body)
                        for path, val in f["set"].items():
                            _set_path(doc, path, val)
                        if doc != before:   # a patch that sets the values already there tested nothing
                            body = json.dumps(doc)
                            self.fired[i] += 1
                    except (ValueError, KeyError, IndexError, TypeError):
                        pass
                else:
                    body, n = apply_replace(body, f["replace"])
                    self.fired[i] += n
                return route.fulfill(response=resp, body=body)
        return route.continue_()

    def on_response(self, response):
        try:
            ctype = response.headers.get("content-type", "")
            body = response.body() if "javascript" in ctype else b""
            self.ledger.append({"url": response.url, "status": response.status, "bytes": len(body),
                                "sha256": sha(body) if body else None})
        except Exception:   # aborted or redirected: nothing to record
            pass


def duplicate_bytes(ledger: list[dict]) -> int:
    """Bytes of script bodies served under more than one URL with identical content: the same dependency loaded twice."""
    seen: dict[str, set] = {}
    size: dict[str, int] = {}
    for r in ledger:
        if r["sha256"] and r["bytes"] > 2000:
            seen.setdefault(r["sha256"], set()).add(r["url"].split("?")[0])
            size[r["sha256"]] = r["bytes"]
    return sum(size[h] * (len(u) - 1) for h, u in seen.items() if len(u) > 1)


def run_hash(profile: str, ledger: list[dict]) -> str:
    """What was served under this profile, without timings: same profile and same bytes give the same hash."""
    rows = sorted({(r["url"].split("?")[0], r["status"], r["sha256"] or "") for r in ledger})
    return sha(profile + _canon(rows))[:16]


def run_page(browser, url: str, faults: list[dict], *, width: int = 1440, height: int = 900,
             reduced_motion: bool = True, init_script: str = "", settle_js: str | None = None,
             settle_ms: int = 12000, probe_js: str = "null", drive=None, axe_when: str | None = None) -> dict:
    """Open `url` under `faults` in a fresh context and return what the page did.

    init_script  JavaScript run before the page's own (a study's observers)
    settle_js    expression polled until truthy (or settle_ms): the page has stopped changing
    probe_js     expression evaluated at the end; its JSON value is returned as `probe`
    drive        optional callable(page, injector) run after settling (lift faults, click retry), then settle again
    axe_when     JS expression: when truthy at the end, axe (WCAG 2.2 A/AA + best practice) runs; ids only are kept
    """
    inj = Injector(faults)
    profile = profile_hash(faults)
    ctx = browser.new_context(viewport={"width": width, "height": height},
                              reduced_motion="reduce" if reduced_motion else "no-preference")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)[:200]))
    page.on("response", inj.on_response)
    ctx.route("**/*", inj.handle)
    page.add_init_script(CLS_SCRIPT + init_script)
    t0 = time.monotonic()
    page.goto(url, wait_until="commit")
    def settle():
        if not settle_js:
            return True
        try:
            page.wait_for_function(settle_js, timeout=settle_ms, polling=50)
            return True
        except Exception:
            return False
    settled = settle()
    if drive:
        drive(page, inj)
        settled = settle() and settled
    out = {"profile": profile, "settled": settled, "page_errors": errors, "width": width,
           "reduced_motion": reduced_motion, "fired": {str(i): inj.fired.get(i, 0) for i in range(len(faults))},
           "cls": round(page.evaluate("window.__edzio_cls || 0"), 4), "probe": page.evaluate(probe_js),
           "axe_violations": None, "axe_ids": None}
    if axe_when and AXE.exists() and page.evaluate(axe_when):
        page.add_script_tag(content=AXE.read_text())
        ids = page.evaluate("""async () => (await window.axe.run(document, {runOnly: {type: 'tag', values:
          ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})).violations.map(v => v.id)""")
        out["axe_violations"], out["axe_ids"] = len(ids), sorted(ids)
    out["duplicate_dependency_bytes"] = duplicate_bytes(inj.ledger)
    out["requests"] = len(inj.ledger)
    out["run_hash"] = run_hash(profile, inj.ledger)
    out["elapsed_ms"] = round((time.monotonic() - t0) * 1000)
    ctx.unroute_all(behavior="ignoreErrors")
    ctx.close()
    return out


class browser:
    """`with faults.browser() as b:` the installed Chrome, headless."""

    def __enter__(self):
        self._p = sync_playwright().start()
        self.b = self._p.chromium.launch(channel="chrome", headless=True)
        return self.b

    def __exit__(self, *a):
        self.b.close()
        self._p.stop()
