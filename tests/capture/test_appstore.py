# tests/capture/test_appstore.py: store listing parsing (BRO-210) on synthetic fixtures; no network.
import json
from pathlib import Path

from edzio.capture import appstore as st

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "store"


def test_lookup_url_uses_the_allowed_root_path():
    url = st.lookup_url([111, 222], "pl")
    assert url.startswith("https://itunes.apple.com/lookup?") and "id=111%2C222" in url and "country=pl" in url


def test_parse_lookup_keeps_apps_only():
    apps = st.parse_lookup((FIX / "lookup.json").read_text())
    assert len(apps) == 1
    a = apps[0]
    assert (a["id"], a["name"], a["rating"], a["rating_count"]) == (111, "Pill Pal", 4.71, 1520)
    assert a["screenshots"] == ["https://example.org/1.png", "https://example.org/2.png"]


def test_parse_lookup_tolerates_junk():
    assert st.parse_lookup("nope") == [] and st.parse_lookup(json.dumps({"results": []})) == []


def test_apple_page():
    html = ("<html><body><h2>App Privacy</h2><p>Data Linked to You</p><p>Data Not Linked to You</p>"
            "<time datetime='2026-01-02'>2026-01-02</time><time>2025-12-01</time>"
            "<div class='we-customer-review'>Great reminders, it helps me take my evening tablets on time every day.</div>"
            "</body></html>")
    page = st.apple_page(html)
    assert page["privacy_labels"] == ["Data Linked to You", "Data Not Linked to You"]
    assert page["version_dates"] == ["2025-12-01", "2026-01-02"] and len(page["reviews"]) == 1


def test_play_text():
    text = "\n4.6\nstar\n120K reviews\n1M+\nDownloads\nUpdated on\nNov 3, 2026\nNo data shared with third parties\n"
    p = st.play_text(text)
    assert p == {"downloads": "1M+", "rating": 4.6, "reviews": "120K", "updated": "Nov 3, 2026",
                 "data_safety": ["No data shared with third parties"]}
    assert st.play_text("")["rating"] is None
    assert st.play_text("Updated on\n2 Dec 2024\n")["updated"] == "2 Dec 2024"
    assert st.play_text("Tablet\n3.0\n5 reviews\n5\n4\n")["rating"] == 3.0


def test_play_reviews_drop_the_name_and_mask_the_text():
    text = ("Sam Example\nmore_vert\n\nFlag inappropriate\nShow review history\n5 January 2026\n"
            "Worked for years, now I take 20 mg at night and the reminder fails. Mail me at a@b.co\n"
            "12 people found this review helpful\nAnother Person\nmore_vert\n\nFlag inappropriate\n"
            "Nov 3, 2026\nShort but long enough to count as a review.\n")
    got = st.play_reviews(text)
    assert [r["date"] for r in got] == ["5 January 2026", "Nov 3, 2026"]
    assert "Sam" not in str(got) and "[DOSE]" in got[0]["text"] and "[EMAIL]" in got[0]["text"]
    assert st.play_reviews("") == []


def test_cadence():
    c = st.cadence(["2026-01-01", "2026-01-31", "2026-03-02", "2026-03-02T10:00:00Z"])
    assert c == {"releases": 3, "median_days": 30.0, "first": "2026-01-01", "last": "2026-03-02"}
    assert st.cadence(["2026-01-01"])["median_days"] is None
