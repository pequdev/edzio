# tests/lenses/test_vendor_decalogue.py: the regulated-vendor Decalogue (BRO-209). Every V-check returns
# UNKNOWN without its input and never PASS; the observed cases give the verdicts the rubric describes.
import pytest

from edzio import rubrics
from edzio.lenses import vendor as vd


def test_checks_cover_the_rubric():
    assert set(vd.CHECKS) == {i["id"] for i in rubrics.load("vendor-decalogue")["items"]}


@pytest.mark.parametrize("vid", sorted(vd.CHECKS))
def test_no_input_is_unknown_never_pass(vid):
    fn = vd.CHECKS[vid]
    args = {"V3": (None, None)}.get(vid, (None,))
    verdict, detail = fn(*args)
    assert verdict == vd.UNKNOWN and detail


@pytest.mark.parametrize("fn, args, want", [
    (vd.v1_consistent, ([],), "PASS"), (vd.v1_consistent, ([{"ids": ["a", "b"]}],), "FAIL"),
    (vd.v2_certified, ("ISO 13485 certified",), "UNKNOWN"), (vd.v2_certified, ("ISO 13485, BSI certificate number MD 1",), "PASS"),
    (vd.v2_certified, ("", ["BSI directory"]), "PASS"),
    (vd.v3_outcomes, (0, 2.5), "FAIL"), (vd.v3_outcomes, (1.2, 2.5), "PASS"), (vd.v3_outcomes, (0, 0), "UNKNOWN"),
    (vd.v4_documents, ([{"url": "a.pdf", "tagged": True, "title": True}],), "PASS"),
    (vd.v4_documents, ([{"url": "a.pdf", "tagged": False, "title": True}],), "FAIL"),
    (vd.v5_consent, ([], 2), "PASS"), (vd.v5_consent, (["_ga"], 2), "FAIL"),
    (vd.v6_statement, (True,), "PASS"), (vd.v6_statement, (False, 18), "FAIL"),
    (vd.v7_contact, ({r: True for r in vd.ROLES},), "PASS"), (vd.v7_contact, ({"pharma": True, "press": False},), "FAIL"),
    (vd.v7_contact, ({"pharma": True},), "UNKNOWN"),
    (vd.v8_dated, (["Published 3 March 2025"],), "PASS"), (vd.v8_dated, (["Call +353 1 563 2000"],), "FAIL"),
    (vd.v9_intended_use, ("Developed as a medical device.",), "FAIL"),
    (vd.v9_intended_use, ("A class IIa medical device.",), "PASS"), (vd.v9_intended_use, ("A cloud platform.",), "UNKNOWN"),
])
def test_observed_cases(fn, args, want):
    assert fn(*args)[0] == want
