# tests/text/test_identifiers.py: identifier consistency (BRO-282). One edit apart (a swap of neighbours, a
# substitution, an insertion or a deletion) is a variant; the rarer spelling is reported as the likely slip; short
# names and unrelated names are left alone.
from hypothesis import given
from hypothesis import strategies as st

from edzio.text.claims import _one_edit, identifier_variants

DOCS = ["SUBSCRIPTION_END fires once.", "On SUBSCRIPTION_END and SUBSCRIPTION_END,", "SUBSCRITPION_END is sent.",
        "SUBSCRIPTION_END closes it.", "ORDER_CANCELLED and ORDER_COMPLETED.", "CheckUsage and CheckUsages."]


def test_swapped_letters_are_found_with_counts():
    pairs = identifier_variants(DOCS)
    assert {"likely": "SUBSCRIPTION_END", "rare": "SUBSCRITPION_END", "count_likely": 4, "count_rare": 1} in pairs
    assert any(p["rare"] in ("CheckUsage", "CheckUsages") for p in pairs)
    assert not any("ORDER" in p["likely"] for p in pairs)


def test_short_names_are_ignored():
    assert identifier_variants("AB_C AB_D", min_len=6) == []


@given(st.text(alphabet="ABCDE_", min_size=2, max_size=12))
def test_one_edit_is_symmetric_and_never_self(s):
    assert not _one_edit(s, s)
    t = s[1:] + s[:1]
    assert _one_edit(s, t) == _one_edit(t, s)
