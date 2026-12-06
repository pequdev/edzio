# tests/lenses/test_briefs.py: the six role briefs and Samael's capture checklist (BRO-213).
import numpy as np
import pytest

from edzio.lenses import achiral, magi


@pytest.mark.parametrize("lens", list(magi.LENSES) + list(achiral.ADVERSARIES))
def test_every_role_has_a_complete_brief(lens):
    text = magi.brief(lens, "s3 home", "manifest.json", ["a.png", "b.json"])
    assert "## This run" in text and "## Output" in text and "s3 home" in text and "  - a.png" in text
    assert all(f"{a}=" in text for a in magi.AXES)


def test_samael_flags():
    flags = achiral.capture_artefacts({"consent_banner": "unknown", "status": 403, "url": "https://a.test/",
                                       "final_url": "https://a.test/pl/", "error": "timeout"})
    assert len(flags) == 5 and flags[-1].startswith("lab capture")
    assert achiral.capture_artefacts({}) == ["lab capture: compare with field data (CrUX) before claiming performance"]


def test_perturb_stays_in_bounds():
    v = achiral.perturb(np.array([0.0, 2.0, 4.0]), np.random.default_rng(1), 3.0, 0, 4)
    assert v.min() >= 0 and v.max() <= 4
    assert achiral.duplicates(["one"], ["a"]) == []
