# tests/evidence/test_matrix.py: the reference matrix (BRO-216). A row is backed only by quotes found
# verbatim at its pointers; a pointer that does not resolve backs nothing; a number counts only when a found quote
# holds it; a requirement with no supported row is a void, never covered.
from edzio.evidence import matrix

DOCS = {"projects.json": {"data": [
    {"title": "kasu", "description": {"en": ["Spool took a year and a half; KASU took three months.",
                                             "Cycles got 30% shorter."]}},
    {"title": "dh", "summary": [{"type": "outcome", "description": {"en": ["One token set per market"]}}]}]}}
REQS = [{"id": "M1", "text": "design systems"}, {"id": "M2", "text": "brands"}]


def row(**kw):
    base = {"id": "r", "case": "kasu", "lens": "design-system", "statement": "KASU took three months.",
            "evidence": [{"ptr": "projects.json:data[title=kasu].description.en", "quote": "KASU took three months"}],
            "ad": ["M1"], "zds": [], "zeos": [], "strength": "direct"}
    return {**base, **kw}


def test_text_at_joins_lists_and_misses_cleanly():
    assert "three months" in matrix.text_at(DOCS, "projects.json:data[title=kasu].description.en")
    assert matrix.text_at(DOCS, "projects.json:data[title=dh].summary[type=outcome].description.en[0]") == \
        "One token set per market"
    assert matrix.text_at(DOCS, "projects.json:data[title=zz].description.en") is None


def test_found_quote_supports_the_row():
    r = matrix.check(row(), DOCS)
    assert r["support_state"] == "support_for" and r["evidence"][0]["found"]


def test_unresolved_pointer_backs_nothing():
    r = matrix.check(row(evidence=[{"ptr": "projects.json:data[title=zz].x.en", "quote": "KASU"}]), DOCS)
    assert r["support_state"] == "neither" and not r["evidence"][0]["found"]


def test_a_quote_that_is_not_in_the_text_is_not_found():
    r = matrix.check(row(evidence=[{"ptr": "projects.json:data[title=kasu].description.en", "quote": "two months"}]), DOCS)
    assert r["support_state"] == "neither"


def test_mixed_evidence_is_both():
    ev = [{"ptr": "projects.json:data[title=kasu].description.en", "quote": "KASU took three months"},
          {"ptr": "projects.json:data[title=kasu].description.en", "quote": "KASU took two weeks"}]
    assert matrix.check(row(evidence=ev), DOCS)["support_state"] == "both"


def test_numbers_need_a_quote_that_holds_them():
    r = matrix.check(row(statement="Cycles 30% shorter, 40% cheaper.",
                         evidence=[{"ptr": "projects.json:data[title=kasu].description.en", "quote": "30% shorter"}]), DOCS)
    assert r["numbers"] == ["30"] and r["unbacked"] == ["40"]


def test_coverage_takes_the_strongest_supported_row_and_marks_voids():
    rows = [matrix.check(row(id="a", strength="analogous"), DOCS), matrix.check(row(id="b"), DOCS),
            matrix.check(row(id="c", ad=["M2"], evidence=[{"ptr": "projects.json:x[0].y", "quote": "q"}]), DOCS)]
    cov = {c["id"]: c for c in matrix.coverage(rows, REQS)}
    assert cov["M1"]["state"] == "direct" and cov["M1"]["rows"] == ["a", "b"]
    assert cov["M2"]["state"] == "void" and cov["M2"]["rows"] == []
