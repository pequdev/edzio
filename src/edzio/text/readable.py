# src/edzio/text/readable.py: the readable text of a captured page (BRO-217, BRO-221): headings, paragraphs,
# list items, table cells, quotes and captions of the article or main element, without navigation, footer, forms,
# dialogs and hidden nodes; whitespace collapsed, repeated blocks kept once. Quotes in a claim ledger are checked
# against this text, so it must keep sentences whole.
import re

from selectolax.parser import HTMLParser

DROP = "script, style, noscript, svg, iframe, nav, footer, header, form, [aria-hidden=true], [role=dialog]"
BLOCKS = "h1, h2, h3, h4, p, li, td, th, blockquote, figcaption"


def readable(html: str) -> str:
    tree = HTMLParser(html)
    for n in tree.css(DROP):
        n.decompose()
    root = tree.css_first("article") or tree.css_first("main") or tree.body
    blocks = [re.sub(r"\s+", " ", n.text(separator=" ")).strip() for n in root.css(BLOCKS)] if root else []
    seen, out = set(), []
    for b in blocks:
        if b and b not in seen:
            seen.add(b)
            out.append(b)
    return "\n".join(out)
