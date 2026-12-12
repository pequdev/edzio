# tests/contract/test_synthesis_federation.py: (BRO-266) the synthesis schema takes a Federation Resilience Decalogue:
# FD ids, a state per pattern, taxonomy evidence and stages; predictions are optional. Run: uv run edzio test (pytest)
from edzio.evidence.validate import validate_doc

SHA = "sha256:" + "0" * 64


def doc(**over):
    d = {"study": "s", "generated_at": "2026-12-12", "snapshot": {"digest": SHA, "files": {}}, "one_liner": "x",
         "explain_back": "x", "audiences": [], "decisions": [], "acceptance": [], "caveats": [], "qa": [], "open": [],
         "decalogue": [{"id": f"FD{i}", "label": "L", "check": "c", "states": {"P0": "FAIL", "P3": "PASS"},
                        "evidence": {"classes": ["C1"], "reports": 3, "share": 0.1, "variants": ["F1a"], "note": "n"},
                        "stages": ["ci"]} for i in range(1, 11)]}
    d.update(over)
    return d


def test_federation_decalogue_validates_without_predictions():
    assert validate_doc(doc(), "synthesis.schema.json") == []


def test_federation_decalogue_rejects_unknown_state_and_stage():
    bad = doc()
    bad["decalogue"][0]["states"]["P1"] = "MAYBE"
    bad["decalogue"][1]["stages"] = ["staging"]
    assert validate_doc(bad, "synthesis.schema.json")
