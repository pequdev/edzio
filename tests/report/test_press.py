# tests/report/test_press.py: the press typesetting pass (scripts/typeset/press.js, run before every
# print) in the installed Chrome (marker `chrome`): short words, numbers and separators are tied with a no-break
# space, a block's last two words are tied, Polish one-letter words never end a line, and a bare address becomes a
# link while text in code stays as it is.
import pytest

pytestmark = pytest.mark.chrome
NB = " "


def press(html, lang="en"):
    from playwright.sync_api import sync_playwright

    from edzio.report.render import PRESS
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        page = b.new_page()
        page.set_content(f"<html lang='{lang}'><head></head><body>{html}</body></html>")
        counts = page.evaluate(PRESS)
        out = {"counts": counts, "texts": page.eval_on_selector_all("p, h1, code", "els => els.map(e => e.textContent)"),
               "links": page.eval_on_selector_all("a", "els => els.map(e => [e.textContent, e.href])")}
        b.close()
    return out


def test_short_words_numbers_and_separators_are_tied():
    t = press("<h1>Design systems at scale: a benchmark for the role of Head</h1>"
              "<p>Published on 4 December 2026 with 15 launches ▩ pequ.dev</p>")["texts"]
    assert f"a{NB}benchmark" in t[0] and f"the{NB}role" in t[0] and f"of{NB}Head" in t[0]
    assert f"4{NB}December{NB}2026" in t[1] and f"15{NB}launches" in t[1] and f"{NB}▩" in t[1]


def test_no_runt_on_the_last_line():
    t = press("<p>A long paragraph that ends on one short word at the end</p>")["texts"]
    assert t[0].endswith(f"the{NB}end")


def test_polish_one_letter_words_are_tied():
    t = press("<p>Projekt w Berlinie i z zespołem o wysokiej jakości</p>", lang="pl")["texts"]
    assert f"w{NB}Berlinie" in t[0] and f"i{NB}z{NB}zespołem" in t[0] and f"o{NB}wysokiej" in t[0]


def test_bare_addresses_become_links_but_code_stays():
    out = press("<p>See pequ.dev and github.com/pequdev, or write to hello@example.com.</p><code>edzio.dev</code>")
    links = dict(out["links"])
    assert links["pequ.dev"] == "https://pequ.dev/" and links["github.com/pequdev"] == "https://github.com/pequdev"
    assert links["hello@example.com"] == "mailto:hello@example.com"
    assert "edzio.dev" not in links and out["texts"][-1] == "edzio.dev"
