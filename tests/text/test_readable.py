# tests/text/test_readable.py: the readable text keeps the main content's sentences whole and drops chrome.
from edzio.text.readable import readable

PAGE = """<html><body><nav><a>Home</a></nav><header>Site</header>
<main><h1>Tokens</h1><p>Design   tokens are
 named values.</p><p>Design tokens are named values.</p><ul><li>Colour</li></ul>
<div aria-hidden="true">hidden</div><form><p>Sign up</p></form></main><footer>© 2026</footer></body></html>"""


def test_main_content_only_and_whole_sentences():
    assert readable(PAGE) == "Tokens\nDesign tokens are named values.\nColour"


def test_article_wins_over_main():
    assert readable("<main><p>a</p><article><p>b</p></article></main>") == "b"
