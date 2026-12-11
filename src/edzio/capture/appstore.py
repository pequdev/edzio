# src/edzio/capture/appstore.py: public app-store listings (BRO-210). Apple through the iTunes Lookup API
# at the root path (robots.txt disallows /search, /*/lookup? and /*/rss/*, so neither search nor the review feeds
# are used) and the apps.apple.com listing page; Google Play through one rendered listing page (the data-safety page
# is disallowed). Everything goes through capture/fetch.py or the browser capture, so robots.txt applies.
from __future__ import annotations

import json
import re
import statistics
from datetime import date
from urllib.parse import urlencode

from selectolax.parser import HTMLParser

from edzio.text.sanitise import mask

LOOKUP = "https://itunes.apple.com/lookup"
FIELDS = {"trackId": "id", "trackName": "name", "sellerName": "seller", "version": "version",
          "currentVersionReleaseDate": "current_version_date", "releaseDate": "first_release",
          "averageUserRating": "rating", "userRatingCount": "rating_count", "primaryGenreName": "genre",
          "contentAdvisoryRating": "content_rating", "minimumOsVersion": "min_os", "fileSizeBytes": "size_bytes",
          "releaseNotes": "release_notes", "description": "description", "screenshotUrls": "screenshots",
          "ipadScreenshotUrls": "ipad_screenshots", "trackViewUrl": "url", "price": "price", "languageCodesISO2A": "languages"}
PRIVACY = ("Data Used to Track You", "Data Linked to You", "Data Not Linked to You", "Data Not Collected")


def lookup_url(ids: list[int | str], country: str = "gb") -> str:
    return f"{LOOKUP}?{urlencode({'id': ','.join(map(str, ids)), 'country': country, 'entity': 'software'})}"


def parse_lookup(text: str) -> list[dict]:
    try:
        doc = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return []
    out = []
    for r in doc.get("results", []):
        if r.get("wrapperType") not in (None, "software") and r.get("kind") != "software":
            continue
        rec = {new: r.get(old) for old, new in FIELDS.items()}
        rec["rating"] = round(rec["rating"], 2) if isinstance(rec["rating"], (int, float)) else None
        out.append(rec)
    return out


def apple_page(html: str) -> dict:
    """What the public listing page shows beyond the API: privacy-label headings, version history dates, and the
    reviews it displays (for masking before storage)."""
    tree = HTMLParser(html)
    text = tree.body.text(separator="\n", strip=True) if tree.body else ""
    privacy = [p for p in PRIVACY if p.lower() in text.lower()]
    dates = sorted({d for d in re.findall(r"\b(20\d\d-\d\d-\d\d)\b", html)})
    reviews = []
    for node in tree.css("[class*=review]"):
        body = node.text(separator=" ", strip=True)
        if 40 <= len(body) <= 1500:
            reviews.append(body)
    return {"privacy_labels": privacy, "version_dates": dates, "reviews": list(dict.fromkeys(reviews))[:30]}


def play_text(text: str) -> dict:
    """Facts from the rendered Google Play listing's visible text (numbers only; no reviews are stored raw)."""
    def find(rx):
        m = re.search(rx, text, re.I)
        return m.group(1) if m else None
    downloads = find(r"\n([\d.,]+[KMB]?\+)\s*\n\s*Downloads")
    rating = find(r"\n(\d\.\d)\s*\n?\s*star") or find(r"\n(\d\.\d)\s*\n\s*[\d.,]+[KMBkmb]?\s+reviews")
    reviews = find(r"\n([\d.,]+[KMB]?)\s+reviews")
    updated = find(r"Updated on\s*\n?\s*(\d{1,2} [A-Z][a-z]{2} \d{4}|[A-Z][a-z]{2} \d{1,2}, \d{4})")
    safety = [s for s in ("No data shared with third parties", "Data isn't shared with third parties",
                          "This app may share these data types with third parties", "No data collected",
                          "This app may collect these data types", "Data is encrypted in transit",
                          "You can request that data be deleted") if s.lower() in text.lower()]
    return {"downloads": downloads, "rating": float(rating) if rating else None, "reviews": reviews,
            "updated": updated, "data_safety": safety}


def cadence(dates: list[str]) -> dict:
    """Median days between releases from ISO dates; None when fewer than two dates (missing is not zero)."""
    ds = sorted({date.fromisoformat(d[:10]) for d in dates if d})
    gaps = [(b - a).days for a, b in zip(ds, ds[1:])]
    return {"releases": len(ds), "median_days": statistics.median(gaps) if gaps else None,
            "first": ds[0].isoformat() if ds else None, "last": ds[-1].isoformat() if ds else None}


REVIEW = re.compile(r"Flag inappropriate\n(?:Show review history\n)?(\d{1,2} [A-Z][a-z]+ \d{4}|[A-Z][a-z]+ \d{1,2}, \d{4})\n([^\n]{20,})")


def play_reviews(text: str) -> list[dict]:
    """The reviews a rendered Play listing shows (usually three), masked before they leave this function. The
    reviewer's name sits before the flag button and is never read (§ 10.8)."""
    return [{"date": d, "text": mask(body.strip())} for d, body in REVIEW.findall(text or "")]


def chrome_reviews(payload: dict) -> dict:
    """An App Store listing read in the researcher's own browser with capture/js/appstore.js: the
    rating, its count and the reviews the page shows, with titles and bodies masked before they are kept. Reviewer
    names are never read in the page. A payload from another host or a disallowed path is rejected."""
    url = payload.get("url", "")
    if not re.match(r"^https://apps\.apple\.com/[a-z]{2}/app/", url) or re.search(r"(/search\?|/api/|/v1/)", url):
        raise ValueError(f"not an allowed App Store listing: {url[:80]}")
    data = payload.get("data") or {}
    reviews = [{"title": mask(r.get("title") or ""), "rating": r.get("rating"), "date": r.get("date"),
                "text": mask(r.get("body") or "")} for r in data.get("reviews", [])]
    return {"url": url, "read_at": payload.get("captured_at"), "via": "researcher-chrome", "name": data.get("name"),
            "rating": data.get("rating"), "rating_count": data.get("rating_count"), "reviews": reviews,
            "note": "Only the reviews the listing page shows; a sample, never a count of opinion."}
