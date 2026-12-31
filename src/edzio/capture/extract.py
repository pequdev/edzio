# src/edzio/capture/extract.py: structured data and navigation from captured HTML (BRO-200):
# JSON-LD and microdata (extruct), products and offers, breadcrumbs, menu links (selectolax).
from __future__ import annotations

from urllib.parse import urljoin

import extruct
from selectolax.parser import HTMLParser


def structured(html: str, url: str) -> dict:
    try:
        return extruct.extract(html, base_url=url, syntaxes=["json-ld", "microdata", "opengraph"], uniform=True)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}


def _walk(node):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v)


def _types(item) -> set[str]:
    t = item.get("@type") or []
    return set(t if isinstance(t, list) else [t])


def products(data: dict) -> list[dict]:
    out = []
    for item in _walk(data.get("json-ld", []) + data.get("microdata", [])):
        if "Product" in _types(item):
            offers = item.get("offers") or {}
            offers = offers[0] if isinstance(offers, list) and offers else offers
            out.append({
                "name": item.get("name"), "sku": item.get("sku"),
                "gtin": item.get("gtin13") or item.get("gtin") or item.get("gtin8"),
                "brand": (item.get("brand") or {}).get("name") if isinstance(item.get("brand"), dict) else item.get("brand"),
                "price": offers.get("price") or offers.get("lowPrice"),
                "currency": offers.get("priceCurrency"),
                "availability": offers.get("availability"),
                "rating": (item.get("aggregateRating") or {}).get("ratingValue"),
                "reviews": (item.get("aggregateRating") or {}).get("reviewCount"),
            })
    return out


def breadcrumbs(data: dict, html: str | None = None) -> list[str]:
    for item in _walk(data.get("json-ld", []) + data.get("microdata", [])):
        if "BreadcrumbList" in _types(item):
            elems = sorted(item.get("itemListElement") or [], key=lambda e: int(e.get("position") or 0))
            names = [e.get("name") or (e.get("item") or {}).get("name") for e in elems]
            return [n for n in names if n]
    if html:
        tree = HTMLParser(html)
        # selectolax ignores the CSS `i` flag, so match "breadcrumb" case-insensitively by hand (BRO-213 fix)
        nav = next((n for n in tree.css("nav[aria-label], [class]")
                    if "breadcrumb" in ((n.attributes.get("aria-label") or "") + " "
                                        + (n.attributes.get("class") or "")).lower()), None)
        if nav:
            return [a.text(strip=True) for a in nav.css("a, span") if a.text(strip=True)]
    return []


def links(html: str, base: str, selector: str = "nav a, header a") -> list[dict]:
    tree = HTMLParser(html)
    seen, out = set(), []
    for a in tree.css(selector):
        href = a.attributes.get("href")
        text = a.text(strip=True)
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")) or not text:
            continue
        absolute = urljoin(base, href)
        if (absolute, text) in seen:
            continue
        seen.add((absolute, text))
        out.append({"text": text, "href": absolute})
    return out


def hover_texts(html: str) -> dict[str, int]:
    """Texts a page shows only on hover, with how often: title and tooltip attributes, and elements classed as tooltips.
    Read from the code, so it says what is there, not whether the styles of the day showed it. Hidden ones are left out."""
    out: dict[str, int] = {}
    t = HTMLParser(html)
    for n in t.css("[title], [data-tooltip], [data-original-title], [class*=tooltip]"):
        a, up = n.attributes, n
        while up is not None and "hidden" not in (up.attributes.get("class") or "").split():
            up = up.parent
        if up is not None:
            continue
        said = a.get("title") or a.get("data-tooltip") or a.get("data-original-title")
        if not said and "tooltip" in (a.get("class") or ""):
            said = n.text(separator=" ", strip=True)
        if said := " ".join((said or "").split()):
            out[said] = out.get(said, 0) + 1
    return out
