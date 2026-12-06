# src/edzio/capture/crawl.py: polite category crawl over plain HTTP (BRO-202, saves tokens): category URLs
# from each shop's sitemaps, a sample of category pages with breadcrumbs, filters, sort and product counts,
# (filters render client-side on most shops: they come from the Chrome bridge, not from here),
# all written to tmp/out/research/<study>/crawl/<site>/; the conversation sees one line per site.
# robots.txt and the 2 s per-host delay come from fetch.Fetcher; three refusals in a row stop a site.
from __future__ import annotations

import json
import random
import re
from pathlib import Path
from urllib.parse import urlsplit

from selectolax.parser import HTMLParser

from edzio.capture.extract import breadcrumbs, products, structured
from edzio.capture.fetch import Fetcher
from edzio.paths import study_out

LOC = re.compile(r"<loc>\s*(.*?)\s*</loc>", re.S)
CATEGORY_MAP = re.compile(r"categor|kategor|group|listing|marketpages|category_sitemap", re.I)
PRODUCT_MAP = re.compile(r"product|produkt|offer|brand|marka|cms|news|campaign|content|definic|faceted|blog|poradnik", re.I)
COUNT = re.compile(r"(\d[\d\s ]{0,8})\s*(produkt(?:ów|y)?|wynik(?:ów|i)?|ofert)\b", re.I)


def sitemap_categories(f: Fetcher, index_urls: list[str], max_maps: int = 40) -> tuple[list[str], list[str]]:
    """Category page URLs from the sitemaps whose file name says category (never product sitemaps)."""
    queue, used, urls = list(index_urls), [], []
    seen = set()
    while queue and len(used) < max_maps:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        page = f.get(sm)
        if page.status != 200:
            continue
        locs = LOC.findall(page.text)
        if "<sitemapindex" in page.text[:500]:
            name = lambda u: u.rsplit("/", 1)[-1]  # noqa: E731
            queue += [u for u in locs if CATEGORY_MAP.search(name(u)) and not PRODUCT_MAP.search(name(u))]
            continue
        used.append(sm)
        urls += locs
    return sorted(set(urls)), used


def facets_html(tree: HTMLParser) -> list[dict]:
    groups: dict[str, list] = {}
    for inp in tree.css("input[type=checkbox], input[type=radio]"):
        label = ""
        iid = inp.attributes.get("id")
        if iid:
            lab = tree.css_first(f'label[for="{iid}"]')
            label = lab.text(strip=True) if lab else ""
        node = inp.parent
        if not label and node is not None and node.tag == "label":
            label = node.text(strip=True)
        label = label or inp.attributes.get("aria-label") or ""
        if not label or len(label) > 90:
            continue
        head = ""
        for _ in range(9):
            if node is None or head:
                break
            for child in node.iter():
                if child.tag in ("h2", "h3", "h4", "legend", "button") or "title" in (child.attributes.get("class") or "").lower():
                    t = child.text(strip=True)
                    if t and t != label:
                        head = t[:60]
                        break
            node = node.parent
        m = re.search(r"\((\d[\d\s]*)\)\s*$", label)
        groups.setdefault(head or "(no heading)", []).append(
            {"label": re.sub(r"\s*\(\d[\d\s]*\)\s*$", "", label), "count": int(m.group(1).replace(" ", "")) if m else None})
    return [{"group": g, "n": len(o), "options": o[:60]} for g, o in groups.items()]


def page_record(url: str, html: str) -> dict:
    data = structured(html, url)
    tree = HTMLParser(html)
    title = tree.css_first("title")
    h1 = tree.css_first("h1")
    body = tree.body.text(separator=" ", strip=True) if tree.body else ""
    m = COUNT.search(body)
    return {
        "url": url, "title": title.text(strip=True) if title else None, "h1": h1.text(strip=True) if h1 else None,
        "breadcrumbs": breadcrumbs(data, html), "products_jsonld": len(products(data)),
        "count_text": m.group(0) if m else None,     # raw text; may be products per page, not the total
        "sort": [o.text(strip=True) for o in tree.css("select option")][:20],
        "jsonld_types": sorted({t for item in data.get("json-ld", []) for t in ([item.get("@type")] if isinstance(item.get("@type"), str) else item.get("@type") or [])}),
    }


def crawl_site(study: str, site_id: str, home: str, sample: int = 60, include: list[str] | None = None,
               seed: int = 7, sitemaps: list[str] | None = None) -> str:
    out = study_out(study) / "crawl" / site_id
    (out / "pages").mkdir(parents=True, exist_ok=True)
    with Fetcher() as f:
        if sitemaps:      # pinned in study.yaml: used as they are
            used, urls = [], []
            for sm in sitemaps:
                page = f.get(sm)
                if page.status == 200:
                    used.append(sm)
                    urls += LOC.findall(page.text)
            urls = sorted(set(urls))
        else:
            urls, used = sitemap_categories(f, f.sitemap_urls(home) or [home.rstrip("/") + "/sitemap.xml"])
        host = urlsplit(home).netloc
        urls = [u for u in urls if urlsplit(u).netloc == host]
        (out / "category-urls.txt").write_text("\n".join(urls))
        (out / "sitemaps-used.txt").write_text("\n".join(used))
        picks = [u for u in urls if include and any(k in u for k in include)][:10]
        rest = [u for u in urls if u not in picks]
        random.Random(seed).shuffle(rest)
        picks += rest[: max(0, sample - len(picks))]
        ok, refused, streak = 0, 0, 0
        for u in picks:
            p = f.get(u)
            if p.status != 200 or not p.text:
                refused += 1
                streak += 1
                if streak >= 3:
                    break
                continue
            streak = 0
            try:
                rec = page_record(p.url, p.text)
            except Exception as e:   # recorded, never hidden
                rec = {"url": p.url, "error": f"{type(e).__name__}: {str(e)[:120]}"}
            name = re.sub(r"[^a-zA-Z0-9]+", "-", urlsplit(p.url).path).strip("-")[:90] or "root"
            (out / "pages" / f"{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
            ok += 1
    stopped = " (stopped: 3 refusals in a row)" if streak >= 3 else ""
    return f"{site_id}: {len(used)} category sitemaps, {len(urls)} category URLs, {ok} pages read, {refused} refused{stopped}"


def load_pages(study: str, site_id: str) -> list[dict]:
    folder = study_out(study) / "crawl" / site_id / "pages"
    return [json.loads(p.read_text()) for p in sorted(Path(folder).glob("*.json"))] if folder.exists() else []
