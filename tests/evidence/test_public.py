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


def test_polish_number_forms_only_in_a_polish_edition():
    text = public.normalise("Sklep A ma 21,5 mld zł i 122\u00a0992 ocen. Sklep B traci −2,6%. Ma 140 ocen.")
    claims = [claim("rev", 21.5), claim("ratings", 122992), claim("growth", -2.6), claim("app", 140)]
    pl = {c["id"]: c for c in public.propose(claims, text, "pl")}
    assert pl["rev"]["matched"] == ["21.5"] and pl["ratings"]["matched"] == ["122992"] and pl["app"]["matched"] == ["140"]
    assert pl["growth"]["matched"] == ["-2.6"]
    en = {c["id"] for c in public.propose(claims, text)}
    assert en == {"app"}                         # in English 21,5 is not 21.5 and 122 992 is two numbers
    allow = {**ALLOW, "publication": {**ALLOW["publication"], "lang": "pl"},
             "items": [{"id": "rev", "quote": "Sklep A ma 21,5 mld zł i 122 992 ocen."}]}
    doc = public.export("demo", [claim("rev", 21.5)], allow, text)
    assert doc["items"][0]["value"] == 21.5 and "lang" not in doc["publication"]


@pytest.mark.parametrize("name", ["../private/report.pdf", "/etc/report.pdf", "sub/report.pdf", "report.txt"])
def test_the_edition_must_be_a_pdf_inside_documents_public(tmp_path, name):
    (tmp_path / "documents" / "public").mkdir(parents=True)
    with pytest.raises(ValueError, match="must be a PDF in"):
        public.edition(tmp_path, name)
    assert public.edition(tmp_path, "report.pdf") == (tmp_path / "documents" / "public" / "report.pdf").resolve()


def test_the_allow_list_names_a_file_not_a_path():
    bad = {**ALLOW, "publication": {"url": "https://example.com/p/", "pdf": "../private/report.pdf"}}
    assert validate_doc(bad, schema_for("public-claims-allow.json"))


RECORDS = {
    "apps.json": b'{"captured_at": "2026-12-04T12:00:00Z", "items": [{"id": "alpha", "apple": '
                 b'{"url": "https://apps.example.com/alpha", "cadence": {"median_days": 286}}}]}',
    "findings.json": b'{"items": [{"id": "f1"}, {"id": "f2"}]}',
    "interview/notes.json": b'{"items": []}',
}


def supported(cid, value, *refs):
    return {**claim(cid, value), "support": {"for": [f"data/research/{r}" for r in refs], "against": []}}


def test_evidence_names_the_records_without_their_content():
    import hashlib
    ev = public.evidence(supported("days", 286, "apps.json:items[id=alpha].apple.cadence.median_days",
                                   "findings.json:items"), RECORDS)
    assert ev[0] == {"file": "apps.json", "path": "items[id=alpha].apple.cadence.median_days",
                     "sha256": hashlib.sha256(RECORDS["apps.json"]).hexdigest(), "value": 286,
                     "url": "https://apps.example.com/alpha", "captured": "2026-12-04T12:00:00Z"}
    assert ev[1] == {"file": "findings.json", "path": "items", "count": 2,
                     "sha256": hashlib.sha256(RECORDS["findings.json"]).hexdigest()}


@pytest.mark.parametrize("ref, why", [
    ("interview/notes.json:items", "people's words"),
    ("apps.json:items[id=beta].apple", "does not resolve"),
    ("gone.json:items", "missing from the study folder"),
])
def test_evidence_refuses_private_or_broken_support(ref, why):
    with pytest.raises(ValueError, match=why):
        public.evidence(supported("days", 286, ref), RECORDS)


def test_export_with_records_carries_valid_evidence():
    claims = [supported("days", 286, "apps.json:items[id=alpha].apple.cadence.median_days")]
    allow = {**ALLOW, "items": [{"id": "days", "quote": "Alpha's releases are 286 days apart"}]}
    doc = public.export("demo", claims, allow, TEXT, RECORDS)
    assert doc["items"][0]["evidence"][0]["value"] == 286
    assert not validate_doc(doc, schema_for("public-claims.json"))
    with pytest.raises(ValueError, match="does not resolve"):
        broken = [supported("days", 286, "apps.json:items[id=nobody].x")]
        public.export("demo", broken, allow, TEXT, RECORDS)


def test_evidence_reads_the_studies_path_conventions():
    records = {"r.json": '{"items": [{"target": "a", "rubric": "mars", "q": 3.7, "attributes": {"offer.ai": {"value": 0.7}}},'
                         ' {"target": "b", "rubric": "mars", "q": 3.9, "attributes": {}}]}'.encode()}
    ev = public.evidence(supported("x", 1, "r.json:items[target:rubric=b:mars].q",
                                   "r.json:items[target=a].attributes.offer․ai.value",
                                   "r.json:items[*].attributes.offer.ai.value"), records)
    assert [e.get("value", e.get("count")) for e in ev] == [3.9, 0.7, 1]


def test_evidence_never_publishes_the_note_a_number_was_read_from():
    records = {"f.json": b'{"items": [{"id": "a", "note": "private wording: 18 pages"}]}'}
    ev = public.evidence(supported("pages", 18, "f.json:items[id=a].note"), records)
    assert "value" not in ev[0] and ev[0]["path"] == "items[id=a].note"


def test_evidence_takes_the_url_of_the_record_the_path_ends_at():
    records = {"d.json": b'{"items": [{"url": "https://example.com/page", "values": {"loss": "74"}}]}'}
    ev = public.evidence(supported("x", 1, "d.json:items[0]"), records)
    assert ev[0]["url"] == "https://example.com/page" and ev[0]["count"] == 2
