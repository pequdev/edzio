# src/edzio/analysis/components.py: component fingerprints and the UI-copy register of a rendered page,
# read from saved HTML (BRO-218). A fingerprint is the element's tag, role and stable class words (hashes and
# utility values dropped); distinct fingerprints per component kind are its variants as markup shows them, not as a
# designer would name them. The copy register reads labels the company wrote (buttons, links, headings), never user
# content. Deterministic and offline, so a golden rerun reproduces it.
from __future__ import annotations

import re
from collections import Counter

from selectolax.parser import HTMLParser

KINDS = ("button", "product-card", "filter", "header", "tile")
_HASHY = re.compile(r"(?=.*\d)(?=.*[a-z])[a-z0-9_-]{5,}$|^[a-z]{1,3}[0-9a-z]{4,}$|^_|^css-|^sc-|^jsx-|^svelte-")
_UTILITY = re.compile(r"^(?:[a-z]{1,3}:)*-?(?:[mp][trblxy]?|w|h|gap|text|bg|flex|grid|items|justify|rounded|border|"
                      r"font|leading|tracking|shadow|opacity|z|top|left|right|bottom|inset|min|max|col|row|order|"
                      r"overflow|absolute|relative|fixed|sticky|block|inline|hidden|space|divide|ring|transition|"
                      r"duration|ease|cursor|select|pointer|sr|not|uppercase|lowercase|capitalize|truncate|"
                      r"whitespace|break|aspect|object|translate|scale|rotate)(?:-|$)")
_NOISE = ("script", "style", "noscript", "template", "svg")


def class_scheme(tokens: list[str]) -> str:
    """How a surface names its classes: hashed (CSS-in-JS or modules), utility-first, or semantic words."""
    if not tokens:
        return "none"
    hashed = sum(bool(_HASHY.search(t)) for t in tokens) / len(tokens)
    utility = sum(bool(_UTILITY.match(t)) for t in tokens) / len(tokens)
    if hashed >= 0.4:
        return "hashed"
    if utility >= 0.4:
        return "utility"
    return "semantic"


def _stable(classes: str) -> tuple[str, ...]:
    words = [c.lower() for c in classes.split() if c]
    return tuple(sorted({c for c in words if not _HASHY.search(c) and not _UTILITY.match(c)}))


def kind(node) -> str | None:
    tag, a = node.tag, node.attributes
    role = (a.get("role") or "").lower()
    cls = (a.get("class") or "").lower()
    label = (a.get("aria-label") or "").lower()
    if tag == "header" or role == "banner":
        return "header"
    if tag == "button" or role == "button" or (tag == "input" and (a.get("type") or "") in ("submit", "button")):
        return "button"
    if role in ("listbox", "combobox") or tag == "select" or "filter" in label or "filter" in cls:
        return "filter"
    if "product" in cls and ("card" in cls or "tile" in cls) or (a.get("data-testid") or "").lower().startswith("product"):
        return "product-card"
    if tag == "article" or "tile" in cls or "teaser" in cls or "card" in cls:
        return "tile"
    return None


def fingerprints(html: str) -> dict:
    """Per component kind: elements counted, distinct fingerprints (variants), and the page's class scheme."""
    tree = HTMLParser(html)
    for n in tree.css(",".join(_NOISE)):
        n.decompose()
    found = {k: Counter() for k in KINDS}
    all_classes = []
    for node in tree.css("body *"):
        cls = node.attributes.get("class") or ""
        all_classes += cls.split()
        k = kind(node)
        if k:
            fp = (node.tag, (node.attributes.get("role") or "").lower(), _stable(cls))
            found[k][fp] += 1
    return {"class_scheme": class_scheme(all_classes),
            "components": {k: {"count": sum(c.values()), "variants": len(c)} for k, c in found.items()}}


_DU = re.compile(r"\b(du|dein|deine|deinen|deinem|deiner|dich|dir)\b", re.I)
_SIE = re.compile(r"\b(Sie|Ihr|Ihre|Ihren|Ihrem|Ihrer|Ihnen)\b")
_YOU = re.compile(r"\b(you|your|yours)\b", re.I)


def copy_register(html: str) -> dict:
    """The register of the company's own UI labels: page language, address (du, Sie or you), label length,
    case and exclamations."""
    tree = HTMLParser(html)
    html_node = tree.css_first("html")
    lang = ((html_node.attributes.get("lang") if html_node else "") or "").split("-")[0].lower() or "unknown"
    for n in tree.css(",".join(_NOISE)):
        n.decompose()
    labels = []
    for n in tree.css("button, a, h1, h2, h3, [role=button], label"):
        t = " ".join((n.text(separator=" ") or "").split())
        if 1 <= len(t) <= 60:
            labels.append(t)
    text = " ".join(labels)
    words = [len(t.split()) for t in labels]
    du, sie, you = len(_DU.findall(text)), len(_SIE.findall(text)), len(_YOU.findall(text))
    if lang == "en":
        address = "you" if you else "none"
    else:
        address = "du" if du > sie else "Sie" if sie > du else "none"
    return {
        "lang": lang,
        "labels": len(labels),
        "words_per_label": round(sum(words) / len(words), 2) if words else 0.0,
        "address": address,
        "address_counts": {"du": du, "Sie": sie, "you": you},
        "upper_case_share": round(sum(t.isupper() for t in labels) / len(labels), 3) if labels else 0.0,
        "exclamations": text.count("!"),
        "top_labels": [t for t, _ in Counter(labels).most_common(8)],
    }
