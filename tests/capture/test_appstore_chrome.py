# tests/capture/test_appstore_chrome.py: capture/js/appstore.js in the installed Chrome on synthetic listings served
# at apps.apple.com by Playwright routing (nothing is fetched). Storefronts translate the labels, so the summary
# and each review's stars must be read the same way in French as in English (marker `chrome`, run locally).
import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.chrome

SCRIPT = (Path(__file__).parents[2] / "src" / "edzio" / "capture" / "js" / "appstore.js").read_text()


def _listing(lang, summary, review_stars, ld=True):
    agg = ('<script type="application/ld+json">{"@type":"SoftwareApplication","name":"Example App",'
           '"aggregateRating":{"@type":"AggregateRating","ratingValue":4.5,"reviewCount":915,'
           '"bestRating":"5","worstRating":"1"}}</script>') if ld else ""
    return f"""<!doctype html><html lang="{lang}"><head>{agg}</head><body>
<h1>Example App</h1><section><h2>Ratings</h2><p>{summary}</p></section>
<ul><li><ol class="stars" aria-label="{review_stars}"><li class="star"></li></ol>
<time datetime="2026-11-01T10:00:00.000Z">01/11/2026</time><span class="author">never read</span>
<h3>Synthetic title</h3><p>Synthetic body.</p></li></ul></body></html>"""


def _run(html, url):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.route("https://apps.apple.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=html))
        page.goto(url)
        page.evaluate(SCRIPT)
        out = json.loads(page.evaluate("window.__rx"))
        browser.close()
    return out


@pytest.mark.parametrize(("lang", "summary", "stars"), [
    ("en", "4.5 out of 5 915 Ratings", "4 Stars"),
    ("fr", "4,5 sur 5 915 notes", "4 étoiles"),
    ("pl", "4,5 na 5 915 ocen", "4 gwiazdki"),
])
def test_summary_and_stars_in_any_storefront(lang, summary, stars):
    out = _run(_listing(lang, summary, stars), f"https://apps.apple.com/{'gb' if lang == 'en' else lang}/app/x/id1")
    d = out["data"]
    assert (d["name"], d["rating"], d["rating_count"]) == ("Example App", 4.5, 915)
    assert [r["rating"] for r in d["reviews"]] == [4]
    assert "never read" not in json.dumps(out)


@pytest.mark.parametrize(("summary", "rating", "count"), [
    ("4.7 out of 5 4.7K Ratings", 4.7, "4.7K"),
    ("4,5 sur 5 915 notes", 4.5, "915"),
    ("4,7 von 5 1.234 Bewertungen", 4.7, "1.234"),
])
def test_text_fallback_without_structured_data(summary, rating, count):
    d = _run(_listing("xx", summary, "5", ld=False), "https://apps.apple.com/fr/app/x/id1")["data"]
    assert (d["rating"], d["rating_count"]) == (rating, count)
    assert [r["rating"] for r in d["reviews"]] == [5]


def test_refuses_a_disallowed_path():
    out = _run(_listing("en", "", "5"), "https://apps.apple.com/us/search?term=x")
    assert out.get("refused")
