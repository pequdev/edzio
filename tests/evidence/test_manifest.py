# tests/evidence/test_manifest.py: the evidence manifest schema (edzio#8): open entries carry a path and licence,
# held entries a reason and never a path.
from edzio.evidence.validate import validate_doc

H = "a" * 64
OPEN = {"id": "study-x/corpus/a.json", "study": "study-x", "tier": "open", "kind": "corpus", "path": "evidence/study-x/a.json",
        "sha256": H, "source_sha256": H, "bytes": 10, "rows": 2, "date": "2026-12-19", "licence": "CC-BY-4.0"}
HELD = {"id": "study-x/held/001", "study": "study-x", "tier": "held", "kind": "page capture", "sha256": H, "bytes": 5,
        "rows": None, "date": "2026-12-19", "reason": "third-party content (copyright)"}


def doc(*entries):
    return {"schema": "evidence-manifest/1", "generated_at": "2026-12-19", "source_commit": "3825f13",
            "licence": {"open_data": "CC-BY-4.0", "code": "MIT"}, "entries": list(entries)}


def test_open_and_held_entries_pass():
    assert validate_doc(doc(OPEN, HELD), "evidence-manifest.schema.json") == []


def test_held_entry_never_shows_a_path():
    assert validate_doc(doc({**HELD, "path": "evidence/study-x/secret.json"}), "evidence-manifest.schema.json")


def test_open_entry_needs_licence_and_no_reason():
    no_licence = {k: v for k, v in OPEN.items() if k != "licence"}
    assert validate_doc(doc(no_licence), "evidence-manifest.schema.json")
    assert validate_doc(doc({**OPEN, "reason": "x y z"}), "evidence-manifest.schema.json")


def test_open_entry_may_say_what_is_empty():
    assert validate_doc(doc({**OPEN, "content": "blank", "empty_fields": ["items.note"]}), "evidence-manifest.schema.json") == []
    assert validate_doc(doc({**OPEN, "content": "nothing"}), "evidence-manifest.schema.json")
    assert validate_doc(doc({**OPEN, "empty_fields": []}), "evidence-manifest.schema.json")
    assert validate_doc(doc({**HELD, "empty_fields": ["note"]}), "evidence-manifest.schema.json")


ERRATUM = {"id": "study-x/errata/1", "study": "study-x", "date": "2026-12-31", "wrong": {"en": "2.7%", "pl": "2,7%"},
           "found": {"en": "Counted again"}, "now": {"en": "2.6%"}}


def test_a_manifest_may_list_errata():
    schema = "evidence-manifest.schema.json"
    assert validate_doc({**doc(OPEN), "errata": [ERRATUM]}, schema) == []
    assert validate_doc({**doc(OPEN), "errata": [{**ERRATUM, "wrong": {"pl": "2,7%"}}]}, schema)   # English is always there
    assert validate_doc({**doc(OPEN), "errata": [{k: v for k, v in ERRATUM.items() if k != "now"}]}, schema)
