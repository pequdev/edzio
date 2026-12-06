# tests/capture/test_capture.py: capture against the synthetic local site (BRO-213): robots.txt, the
# cache, the per-host wait, sitemap crawling, structured-data extraction and the bridge's guards. Offline.
import json
import threading
from http.server import ThreadingHTTPServer

import httpx
import pytest
from hypothesis import given, strategies as st

from edzio.capture import bridge, crawl, extract, fetch, robots
from edzio.util import origin, slug


@pytest.fixture
def fetcher(tmp_path, monkeypatch):
    monkeypatch.setattr(fetch, "OUT", tmp_path)
    with fetch.Fetcher(delay=0.0) as f:
        yield f


def test_robots_blocks_disallowed_pages(site, fetcher):
    assert fetcher.allowed(site + "kategorie/pralki.html")
    page = fetcher.get(site + "private/secret.html")
    assert (page.status, page.blocked, page.text) == (None, "robots", "")
    assert not fetcher.allowed(site + "search?q=pralka")


def test_robots_decision_shared():
    rules = robots.parse(200, "User-agent: *\nDisallow: /x\n")
    assert not robots.can_fetch(rules, "https://a.test/x/1") and robots.can_fetch(rules, "https://a.test/y")
    assert robots.can_fetch(robots.parse(404, ""), "https://a.test/x")   # unreadable robots.txt allows
    agent_only = robots.parse(200, f"User-agent: {robots.ROBOTS_AGENT}\nDisallow: /\n")
    assert not robots.can_fetch(agent_only, "https://a.test/")


def test_cache_serves_the_second_read(site, fetcher):
    first = fetcher.get(site + "kategorie/pralki.html")
    second = fetcher.get(site + "kategorie/pralki.html")
    assert first.status == 200 and not first.from_cache
    assert second.from_cache and second.text == first.text
    assert fetcher.get(site + "kategorie/pralki.html", refresh=True).from_cache is False


def test_missing_page_is_not_cached(site, fetcher):
    assert fetcher.get(site + "kategorie/missing.html").status == 404
    assert not fetcher.get(site + "kategorie/missing.html").from_cache


def test_network_error_is_recorded(fetcher):
    page = fetcher.get("http://127.0.0.1:9/never")
    assert page.status is None and page.blocked.startswith("error")


def test_per_host_wait(monkeypatch):
    clock = {"t": 100.0}
    slept = []
    monkeypatch.setattr(fetch.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(fetch.time, "sleep", lambda s: slept.append(round(s, 3)))
    f = fetch.Fetcher(delay=2.0, cache=False)
    f._wait("a.test")
    clock["t"] += 0.5
    f._wait("a.test")
    f._wait("b.test")
    assert slept == [1.5]
    f.close()


def test_sitemaps_and_category_crawl(site, fetcher):
    assert fetcher.sitemap_urls(site) == [site.rstrip("/") + "/sitemap-index.xml"]
    urls, used = crawl.sitemap_categories(fetcher, fetcher.sitemap_urls(site))
    assert [u.rsplit("/", 1)[-1] for u in used] == ["sitemap-kategorie.xml"]   # the product sitemap is skipped
    assert site + "kategorie/pralki.html" in urls


def test_crawl_site_writes_page_records(site, out_dir, monkeypatch):
    monkeypatch.setattr(crawl, "study_out", lambda study: out_dir / study)
    monkeypatch.setattr(fetch.Fetcher.__init__, "__defaults__", (0.0, False, 30.0))
    line = crawl.crawl_site("t", "shop", site, sample=10)
    assert "category URLs" in line and "1 refused" in line                  # missing.html; elsewhere.test dropped
    pages = crawl.load_pages("t", "shop")
    pralki = next(p for p in pages if p["url"].endswith("pralki.html"))
    assert pralki["h1"] == "Pralki" and pralki["products_jsonld"] == 1 and pralki["count_text"] == "377 produktów"
    assert pralki["breadcrumbs"] == ["AGD", "Pralki"]


def test_extract_products_breadcrumbs_links(site, fetcher):
    html = fetcher.get(site + "kategorie/pralki.html").text
    data = extract.structured(html, site)
    p = extract.products(data)[0]
    assert (p["name"], p["price"], p["currency"]) == ("Pralka Testowa 8 kg", "1999.00", "PLN")
    assert extract.breadcrumbs(data) == ["AGD", "Pralki"]
    home = fetcher.get(site).text
    hrefs = [l["href"] for l in extract.links(home, site)]
    assert site + "kategorie/pralki.html" in hrefs and len(hrefs) == len(set(hrefs))


def test_breadcrumbs_from_html_fallback():
    html = '<nav aria-label="Breadcrumb"><a href="/">Home</a><span>AGD</span></nav>'
    assert extract.breadcrumbs({"json-ld": [], "microdata": []}, html) == ["Home", "AGD"]


@given(st.text(max_size=200))
def test_slug_is_safe_and_idempotent(url):
    s = slug(url)
    assert s and set(s) <= set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-")
    assert len(s) <= 90
    assert slug(s) == s or s == "root"


def test_origin():
    assert origin("https://www.s3connectedhealth.com/about?x=1#y") == "https://www.s3connectedhealth.com"


@pytest.fixture
def bridge_server(out_dir, monkeypatch):
    monkeypatch.setattr(bridge, "OUT", out_dir)
    monkeypatch.setattr(bridge, "ALLOWED", {"https://shop.test"})
    server = ThreadingHTTPServer(("127.0.0.1", 0), bridge.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_bridge_guards_writes(bridge_server, out_dir):
    body = json.dumps({"url": "https://shop.test/pralki", "summary": {"n": 3}})
    post = lambda origin_h, token: httpx.post(f"{bridge_server}/save/euro/page?t={token}", content=body,  # noqa: E731
                                             headers={"Origin": origin_h, "Content-Type": "application/json"})
    assert post("https://evil.test", bridge.TOKEN).status_code == 403
    assert post("https://shop.test", "wrong").status_code == 403
    ok = post("https://shop.test", bridge.TOKEN)
    assert ok.status_code == 200 and ok.json()["n"] == 3
    saved = json.loads((out_dir / "euro" / "chrome" / "page" / "shop-test-pralki.json").read_text())
    assert saved["summary"] == {"n": 3} and "saved_at" in saved
    assert httpx.post(f"{bridge_server}/save/../x?t={bridge.TOKEN}", content=body,
                      headers={"Origin": "https://shop.test"}).status_code in (400, 404)


def test_bridge_serves_modules_only(bridge_server):
    assert httpx.get(f"{bridge_server}/ping").text == "ok"
    assert httpx.get(f"{bridge_server}/m/run.mjs").status_code == 200
    assert httpx.get(f"{bridge_server}/m/../../paths.py").status_code == 404
    pre = httpx.options(f"{bridge_server}/save/euro/page", headers={"Origin": "https://shop.test"})
    assert pre.headers["Access-Control-Allow-Origin"] == "https://shop.test"
    assert "Access-Control-Allow-Origin" not in httpx.options(f"{bridge_server}/x", headers={"Origin": "https://evil.test"}).headers


