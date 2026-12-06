# tests/text/test_calibration.py: calibration of the claim extractor on the frozen labelled set
# (BRO-213, whitepaper § 3.4). Precision and recall per claim type must stay above the floors in the fixture; a drop
# fails the build. Synthetic and real sentences are scored apart (BRO-211 adds the real ones).
import json
from pathlib import Path

import pytest

from edzio.analysis import calibration

FIX = json.loads((Path(__file__).resolve().parents[1] / "fixtures" / "claims-labelled.json").read_text())


scores = calibration.claim_scores


@pytest.mark.parametrize("origin", sorted({FIX.get("origin", "synthetic")} | {i.get("origin", FIX["origin"]) for i in FIX["items"]}))
def test_extractor_meets_floors(origin):
    items = [i for i in FIX["items"] if i.get("origin", FIX["origin"]) == origin]
    res = scores(items)
    low = []
    for ctype, floor in FIX["floors"].items():
        r = res.get(ctype)
        if r is None:
            continue
        for metric in ("precision", "recall"):
            if r[metric] is not None and r[metric] < floor[metric]:
                low.append(f"{ctype} {metric} {r[metric]:.2f} < {floor[metric]} ({r})")
    assert not low, low


def test_fixture_is_frozen_and_labelled():
    assert FIX["frozen"] and len(FIX["items"]) >= 40
    ids = [i["id"] for i in FIX["items"]]
    assert len(ids) == len(set(ids))
    assert all(t in FIX["floors"] for i in FIX["items"] for t, _ in i["claims"])
