# tests/analysis/test_calibration.py: calibration figures (BRO-211, § 3.4): extractor scores with
# specificity, α verdicts on Krippendorff's thresholds, and a pending α that stays None (missing is not zero).
import pytest

from edzio.analysis import calibration as cal
from edzio.evidence.validate import validate_doc


def test_claim_scores_count_true_negatives():
    items = [{"text": "Founded in 2005.", "claims": [["date", 2005]]},
             {"text": "We care about patients.", "claims": []}]
    res = cal.claim_scores(items)
    assert res["date"]["tp"] == 1 and res["date"]["tn"] == 1
    assert res["date"]["specificity"] == 1.0


@pytest.mark.parametrize("alpha, word", [(None, "not computable"), (0.9, "reliable"), (0.8, "reliable"),
                                         (0.7, "tentative"), (0.5, "unreliable")])
def test_verdict_thresholds(alpha, word):
    assert cal.verdict(alpha) == word


def test_pending_agreement_has_no_alpha():
    ag = cal.agreement(None)
    assert ag["status"] == "pending" and ag["samples"] == [] and ag["reason"]


def test_agreement_keeps_inputs():
    units = [{"unit": f"F{i}", "votes": {"casper": v, "melchior": v, "owner": v}} for i, v in enumerate([0, 1, 2, 3, 4])]
    ag = cal.agreement({"samples": [{"id": "s1", "rubric": "nielsen", "units": units}]})
    s = ag["samples"][0]
    assert s["alpha"] == 1.0 and s["verdict"] == "reliable" and s["level"] == "ordinal"
    assert s["units"] == units and s["coders"] == ["casper", "melchior", "owner"]


def test_build_validates(tmp_path, monkeypatch):
    monkeypatch.setattr(cal, "DATA", tmp_path)
    doc = cal.build("s3")
    assert validate_doc(doc, "calibration.schema.json") == []
    assert doc["extractor"]["meets_floors"] and doc["agreement"]["status"] == "pending"
