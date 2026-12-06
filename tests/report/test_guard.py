# tests/report/test_guard.py: the report claims guard (BRO-212). Claims are read from the data by a pointer;
# a pointer that does not resolve never yields a value; a number in a text passes only when a supported claim, a
# declared value or an allowed constant accounts for it; section citations are not claims.
import pytest

from edzio.report import guard

DOCS = {"apps.json": {"items": [{"id": "nb", "apple": {"last_update": "2021-10-19", "rating_count": 13483,
                                                       "median_days": 286}},
                                {"id": "ms", "apple": {"rating": 4.64}}]}}
AT = "2026-12-04T12:00:00Z"


def test_resolve_by_key_index_and_path():
    assert guard.resolve(DOCS["apps.json"], "items[id=nb].apple.last_update") == "2021-10-19"
    assert guard.resolve(DOCS["apps.json"], "items[1].apple.rating") == 4.64
    with pytest.raises(KeyError):
        guard.resolve(DOCS["apps.json"], "items[id=zz].apple")


def test_claim_reads_the_value_and_states_support():
    c = guard.claim("c1", "nb", "apple.rating_count", DOCS, "apps.json:items[id=nb].apple.rating_count", at=AT)
    assert c["value"] == 13483 and c["support_state"] == "support_for"
    assert c["support"]["for"] == ["data/research/apps.json:items[id=nb].apple.rating_count"]


def test_unresolved_claim_is_neither_and_has_no_value():
    c = guard.claim("c2", "nb", "play.rating", DOCS, "apps.json:items[id=nb].play.rating", at=AT)
    assert c["value"] is None and c["support_state"] == "neither"


def test_transform_marks_the_claim_inferred():
    c = guard.claim("c3", "nb", "count", DOCS, "apps.json:items", transform=len, at=AT)
    assert c["value"] == 2 and c["origin"] == "inferred"


def test_unbacked_finds_numbers_without_a_source():
    claims = [guard.claim("a", "nb", "d", DOCS, "apps.json:items[id=nb].apple.last_update", at=AT),
              guard.claim("b", "nb", "n", DOCS, "apps.json:items[id=nb].apple.rating_count", at=AT),
              guard.claim("c", "ms", "r", DOCS, "apps.json:items[id=ms].apple.rating", at=AT)]
    text = "Last update 2021-10-19, 13,483 ratings at 4.64, and 286 days. Install base 52,000 (§ 10.1, WP-05)."
    assert guard.unbacked(text, claims) == ["286", "52,000"]
    assert guard.unbacked(text, claims, declared={"286"}, allow={"52,000"}) == []


def test_unsupported_claims_back_nothing():
    c = guard.claim("x", "nb", "play.rating", DOCS, "apps.json:items[id=nb].play.rating", at=AT)
    c["value"] = 3.0   # a value typed in by hand on an unsupported claim
    assert guard.unbacked("rated 3.0", [c]) == ["3.0"]


def test_forms_cover_prose_spellings():
    assert {"0.93", "93", "13,483", "13483", "3.0", "3"} <= guard.forms([0.93, 13483, 3.0])
    assert "2021-10-19" in guard.forms("2021-10-19")


def test_citations_are_not_numbers():
    assert guard.numbers("see § 11.4, § 3.2.2 and WP-05–WP-09, § T.1–T.5") == []
