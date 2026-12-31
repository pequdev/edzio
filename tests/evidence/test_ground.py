# tests/evidence/test_ground.py: the ground record (BRO-381).
import pytest

from edzio.evidence import ground as g
from edzio.evidence.envelope import missing, record

URL = "https://shop.example/kettle"
YES = record("Lowest price of the last 30 days: 45.90", origin="observed", source=URL)
NO = record("The price was 34.90 last week", origin="observed", source=URL)


def test_each_reader_has_its_own_evidence():
    r = g.record("-22%", {"eye": "X", "machine": "1"}, source=URL, for_={"eye": [YES], "machine": [YES]}, against={"eye": [NO]})
    assert r["support_state"] == {"eye": "conflicting", "machine": "support_for"}


@pytest.mark.parametrize("steps,kw", [
    ({"eye": "3"}, {}),                                                  # a ground nobody saw
    ({"eye": "3", "machine": "3"}, {"for_": {"eye": [YES]}}),            # what the eye saw isn't in the data
    ({"eye": "X"}, {"for_": {"eye": [YES]}}),                            # a contradiction without evidence
    ({"eye": "3"}, {"for_": {"eye": [YES]}, "against": {"eye": [NO]}}),  # a contradiction left out
    ({"eye": "0"}, {}),                                                  # no reason
    ({"eye": "0"}, {"for_": {"eye": [YES]}, "missing": {"eye": "absent"}}),   # "no ground" with a ground in hand
    ({"eye": "0"}, {"missing": {"eye": "unauthorized"}}),                # not allowed to look isn't "not there"
    ({"eye": "?"}, {"missing": {"eye": "absent"}}),                      # looked and not there isn't "can't tell"
    ({"eye": "3"}, {"for_": {"eye": [YES]}, "missing": {"eye": "absent"}}),
    ({"eye": "3"}, {"for_": {"eye": [YES]}, "missing": {"ear": "absent"}}),
    ({"nose": "3"}, {"for_": {"nose": [YES]}}),
    ({"eye": "4"}, {"for_": {"eye": [YES]}}),
    ({"eye": "3"}, {"for_": {"eye": [record("simulated", origin="synthetic")]}}),
    ({"eye": "3"}, {"for_": {"eye": [missing("not_captured")]}}),
])
def test_refuses(steps, kw):
    with pytest.raises(ValueError):
        g.record("Best price", steps, source=URL, **kw)


def test_tally_keeps_the_unread_apart():
    rs = [g.record("-22%", {"eye": "3", "ear": "2"}, source=URL, for_={"eye": [YES], "ear": [YES]}),
          g.record("Best price", {"eye": "0"}, source=URL, missing={"eye": "absent"}),
          g.record("Top", {"eye": "?"}, source=URL, missing={"eye": "unavailable_source"})]
    t = g.tally(rs, "eye")
    assert (t["steps"]["3"], t["steps"]["0"], t["read"], t["cant_tell"]) == (1, 1, 2, 1)
    assert g.tally(rs, "ear")["not_observed"] == 2
