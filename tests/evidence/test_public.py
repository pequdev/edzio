# tests/evidence/test_public.py: the public claim set (pequdev/edzio#1): proposals rank prose over table rows and flag
# single-digit matches; the export admits only reviewed claims whose verbatim quote still states the value.
import pytest

from edzio.evidence import public
from edzio.evidence.validate import schema_for, validate_doc


def claim(cid, value, state="support_for", subject="app"):
    return {"id": cid, "subject": subject, "predicate": "x", "value": value, "unit": None, "support_state": state,
            "valid": {"from": "2026-12-04T12:00:00Z", "to": "unbounded"}}


TEXT = public.normalise(
    "APP SCORE DAYS Alpha 3.7 286 Beta 3.9 12.5. "
    "Alpha's releases are 286 days apart, while the others ship every 12.5 days. "
    "There are 5 apps in the set.")
ALLOW = {"study": "demo", "publication": {"url": "https://example.com/p/", "pdf": "p.pdf"},
         "reviewed": {"by": "owner", "at": "2026-12-06"}, "items": []}


def test_normalise_joins_soft_and_line_hyphens_and_spaces():
    assert public.normalise("pub­lic sen-\ntence here\n now") == "public sentence here now"


def test_running_header_and_footer_are_dropped():
    bodies = ["The market has twelve vendors.", "Four apps were rated.", "Ratings depend on the store.", "Caveats follow."]
    pages = [["Author ▩ site", f"Page {i}", body] for i, body in enumerate(bodies, 1)]
    text = public.without_furniture(pages)
    assert "Author" not in text and "Page" not in text and "Ratings depend on the store." in text


def test_propose_prefers_prose_and_flags_single_digits():
    out = {c["id"]: c for c in public.propose([claim("days", 286), claim("apps", 5), claim("none", 777)], TEXT)}
    assert out["days"]["quote"].startswith("Alpha's releases are 286 days") and out["days"]["prose"]
    assert out["apps"]["ambiguous"] and not out["days"]["ambiguous"]
    assert "none" not in out


def test_export_keeps_reviewed_claims_with_their_verdicts():
    claims = [claim("days", 286), claim("open", 12.5, state="neither"), claim("private", 3.9)]
    allow = {**ALLOW, "items": [{"id": "days", "quote": "Alpha's releases are 286 days apart"},
                                {"id": "open", "quote": "the others ship every 12.5 days", "text": "Others ship every 12.5 days."}]}
    doc = public.export("demo", claims, allow, TEXT)
    assert [i["id"] for i in doc["items"]] == ["demo:days", "demo:open"]
    assert [i["verdict"] for i in doc["items"]] == ["PASS", "UNKNOWN"]
    assert doc["items"][1]["claim"] == "Others ship every 12.5 days." and doc["items"][1]["quote"].endswith("12.5 days")
    assert not validate_doc(doc, schema_for("public-claims.json"))
    assert not validate_doc(allow, schema_for("public-claims-allow.json"))


@pytest.mark.parametrize("item, why", [
    ({"id": "ghost", "quote": "Alpha's releases are 286 days apart"}, "not in the study's ledger"),
    ({"id": "days", "quote": "a sentence the edition never printed"}, "quote not found"),
    ({"id": "days", "quote": "There are 5 apps in the set."}, "doesn't state the value"),
])
def test_export_refuses_what_the_edition_does_not_say(item, why):
    with pytest.raises(ValueError, match=why):
        public.export("demo", [claim("days", 286)], {**ALLOW, "items": [item]}, TEXT)


def test_signs_are_kept_both_ways():
    text = public.normalise("The swap is -6.5 per lot. Spreads run 12.5-22 days, read on 2021-10-19. There are 5 apps.")
    out = {c["id"]: c for c in public.propose([claim("neg", -6.5), claim("negtext", "-6.5 (no unit)"),
                                                claim("pos", 6.5), claim("range", 22)], text)}
    assert out["neg"]["quote"] == "The swap is -6.5 per lot." and out["negtext"]["matched"] == ["-6.5"]
    assert "pos" not in out                      # a printed -6.5 is not a claim of 6.5
    assert out["range"]["matched"] == ["22"]     # a hyphen after a digit is a range, not a sign
    allow = {**ALLOW, "items": [{"id": "neg", "quote": "The swap is -6.5 per lot."}]}
    assert public.export("demo", [claim("neg", -6.5)], allow, text)["items"][0]["value"] == -6.5


@pytest.mark.parametrize("name", ["../private/report.pdf", "/etc/report.pdf", "sub/report.pdf", "report.txt"])
def test_the_edition_must_be_a_pdf_inside_documents_public(tmp_path, name):
    (tmp_path / "documents" / "public").mkdir(parents=True)
    with pytest.raises(ValueError, match="must be a PDF in"):
        public.edition(tmp_path, name)
    assert public.edition(tmp_path, "report.pdf") == (tmp_path / "documents" / "public" / "report.pdf").resolve()


def test_the_allow_list_names_a_file_not_a_path():
    bad = {**ALLOW, "publication": {"url": "https://example.com/p/", "pdf": "../private/report.pdf"}}
    assert validate_doc(bad, schema_for("public-claims-allow.json"))
