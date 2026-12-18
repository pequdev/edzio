# tests/evidence/test_matrix_cells.py: the capability matrix with quote-checked cells (BRO-282). A keyword hit
# passes only when its quote is on the page it names; an unconfirmed hit is dropped and counted; a reviewed "pass"
# without a found quote stays "fail"; a qualifier is kept in the label.
import pytest

from edzio.evidence import matrix

PAGES = {"https://a.example/biz": "Manage every line in one portal.\nRoles for admins and finance.",
         "https://b.example/biz": "Travel data in 190 countries."}


def test_found_quote_passes_and_keeps_its_source():
    c = matrix.cell({"url": "https://a.example/biz", "quote": "Roles  for admins"}, PAGES)
    assert c["state"] == "pass" and c["label"] == "pass" and c["url"] == "https://a.example/biz"


def test_unfound_quote_is_dropped_never_a_pass():
    c = matrix.cell({"url": "https://a.example/biz", "quote": "usage alerts"}, PAGES)
    assert c["state"] == "fail" and c["dropped"] and c["quote"] is None
    assert matrix.cell({"url": "https://c.example", "quote": "Roles"}, PAGES)["state"] == "fail"


def test_no_hit_is_a_plain_fail():
    c = matrix.cell(None, PAGES)
    assert c["state"] == "fail" and not c["dropped"]


def test_review_adds_qualifiers_but_cannot_force_a_pass():
    hit = {"url": "https://a.example/biz", "quote": "one portal"}
    assert matrix.cell(hit, PAGES, "release notes")["label"] == "pass (release notes)"
    assert matrix.cell(None, PAGES, "on request")["label"] == "fail (on request)"
    assert matrix.cell(None, PAGES, state="pass")["state"] == "fail"
    assert matrix.cell(hit, PAGES, state="fail")["state"] == "fail"
    with pytest.raises(ValueError):
        matrix.cell(hit, PAGES, state="maybe")


def test_matrix_counts_passes_and_dropped_hits():
    hits = {"A": {"Portal": {"url": "https://a.example/biz", "quote": "one portal"},
                  "Alerts": {"url": "https://a.example/biz", "quote": "usage alerts"}},
            "B": {"Portal": None, "Alerts": None}}
    m = matrix.capability_matrix(hits, PAGES, {("B", "Portal"): {"state": "fail", "qualifier": "not yet"}})
    rows = {r["capability"]: r for r in m["rows"]}
    assert rows["Portal"]["passes"] == 1 and rows["Alerts"]["passes"] == 0 and m["dropped"] == 1
    assert rows["Portal"]["cells"]["B"]["label"] == "fail (not yet)"
