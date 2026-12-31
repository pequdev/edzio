# tests/capture/test_history.py: the Internet Archive reader (BRO-209) on a synthetic CDX answer served by
# the local test site. Parsing tolerates junk rows, unchanged digests collapse, the query asks for one 200 snapshot
# per year, and every request goes through the polite fetcher: a CDX endpoint robots.txt disallows is never read.
import pytest

from edzio.capture import history as hs
from edzio.capture.fetch import Fetcher, Page


@pytest.fixture
def fetcher(out_dir):
    with Fetcher(delay=0, cache=False) as f:
        yield f


def test_parse_skips_junk_and_sorts():
    text = '[["timestamp","original","statuscode","digest"],["20250101000000","u","200","B"],["20240101000000","u","200","A"],["x"]]'
    snaps = hs.parse_cdx(text)
    assert [s.timestamp for s in snaps] == ["20240101000000", "20250101000000"]
    assert snaps[0].instant == "2024-01-01T00:00:00Z"
    assert snaps[0].url().endswith("/20240101000000id_/u")


@pytest.mark.parametrize("text", ["", "not json", "{}", "[]"])
def test_parse_never_raises(text):
    assert hs.parse_cdx(text) == []


def test_distinct_keeps_first_of_each_run():
    snaps = [hs.Snapshot(t, "u", "200", d) for t, d in (("1", "A"), ("2", "A"), ("3", "B"), ("4", "A"))]
    assert [s.timestamp for s in hs.distinct(snaps)] == ["1", "3", "4"]


def test_query_is_yearly_and_200_only():
    q = hs.cdx_query("example.com/", 2014, 2026)
    assert "collapse=timestamp%3A4" in q and "filter=statuscode%3A200" in q and "from=2014" in q
    assert "collapse=timestamp%3A6" in hs.cdx_query("example.com/", 2014, 2026, per="month")


def test_snapshots_through_the_fetcher(site, fetcher):
    snaps, why = hs.snapshots(fetcher, "x", 2014, 2026, base=site + "cdx/index.json")
    assert why is None and len(hs.distinct(snaps)) == 2


def test_robots_blocks_the_cdx_endpoint(site, fetcher):
    snaps, why = hs.snapshots(fetcher, "x", 2014, 2026, base=site + "private/cdx.json")
    assert snaps == [] and why == "robots"


def test_missing_endpoint_is_reported(site, fetcher):
    snaps, why = hs.snapshots(fetcher, "x", 2014, 2026, base=site + "cdx/none.json")
    assert snaps == [] and why == "http-404"


def test_summary():
    html = ('<html><head><title>T</title><meta name="description" content=" D "></head>'
            "<body><h1>One</h1><h2>a</h2><h2></h2><h2>b</h2></body></html>")
    assert hs.summary(html) == {"title": "T", "description": "D", "h1": ["One"], "h2": ["a", "b"]}
    assert hs.summary("<p>x</p>")["title"] == ""


class Archive:
    """Answers like the archive: with the address of the snapshot it really has."""
    def __init__(self, url, status=200, blocked=None):
        self.page = Page(url, status, "<p>x</p>", "", False, blocked)

    def get(self, url):
        self.asked = url
        return self.page


def test_site_query_asks_for_one_year_of_pages():
    q = hs.site_query("example.com/list/*", 2015)
    assert "from=2015&to=2015" in q and "statuscode%3A200" in q and "mimetype%3Atext%2Fhtml" in q and "collapse=urlkey" in q


@pytest.mark.parametrize("final, year, why", [
    ("https://web.archive.org/web/20150304013029id_/http://example.com/a?b=1", 2015, None),
    ("https://web.archive.org/web/20160101000000id_/http://example.com/a", 2015, "other-year"),
    ("https://example.com/moved", 2015, "no-date")])
def test_the_date_served_counts_not_the_date_asked_for(final, year, why):
    a = Archive(final)
    snap, html, got = hs.read_in_year(a, "20150401000000", "http://example.com/a", year)
    assert got == why and bool(html) == (why is None) and "/20150401000000id_/" in a.asked
    if why is None:
        assert (snap.timestamp, snap.original) == ("20150304013029", "http://example.com/a?b=1")


def test_an_unanswered_page_says_why():
    assert hs.read_in_year(Archive("u", 404), "2015", "u", 2015)[2] == "http-404"
    assert hs.read_in_year(Archive("u", None, "robots"), "2015", "u", 2015)[2] == "robots"
