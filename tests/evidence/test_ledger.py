# tests/evidence/test_ledger.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
# modules, property tests (hypothesis) for the ledger and the consistency engine, and unit tests for claims,
# stylometry, readability, rubrics, packets and the runner.
import json
import unittest
from itertools import combinations
from pathlib import Path

from hypothesis import given, settings, strategies as st

from edzio.text import claims, readability as rd, stylometry

from edzio.evidence import consistency as cs, ledger as lg

from edzio import rubrics
from edzio.lenses import packets
from edzio.run import load

FIX = json.loads((Path(__file__).resolve().parents[1] / "fixtures" / "acheron-parity.json").read_text())



INST = st.integers(min_value=0, max_value=4_000_000_000).map(
    lambda s: __import__("datetime").datetime.fromtimestamp(s, __import__("datetime").timezone.utc)
    .strftime("%Y-%m-%dT%H:%M:%SZ"))

class LedgerProps(unittest.TestCase):
    @given(INST, INST, INST, INST)
    def test_overlap_symmetric(self, a, b, c, d):
        x = lg.interval(*sorted([a, b])); y = lg.interval(*sorted([c, d]))
        self.assertEqual(lg.overlaps(x, y), lg.overlaps(y, x))

    @given(INST, INST, INST)
    def test_contains_matches_bounds(self, a, b, t):
        lo, hi = sorted([a, b])
        self.assertEqual(lg.contains(lg.interval(lo, hi), lg.instant_us(t)),
                         lg.instant_us(lo) <= lg.instant_us(t) < lg.instant_us(hi))

    def test_unknown_is_none(self):
        self.assertIsNone(lg.interval(None, "unbounded"))
        self.assertIsNone(lg.contains(None, 0))
        self.assertIsNone(lg.overlaps(None, (0, 1)))

    def test_day_interval(self):
        a, b = lg.day_interval("2026-12-02")
        self.assertEqual((lg.instant_us(b) - lg.instant_us(a)) / 3.6e9, 50)
        a, b = lg.day_interval("2026-12-02", (1, 1))
        self.assertEqual((lg.instant_us(b) - lg.instant_us(a)) / 3.6e9, 24)

    def test_support_states(self):
        self.assertEqual([lg.support_state(*x) for x in ((1, 0), (0, 1), (1, 1), (0, 0))], list(lg.SUPPORT_STATES))

    def _e(self, id, tx, version="1", supersedes=None, subject="s3"):
        return lg.entry(id, subject, "scale.professionals", 300, source={"url": None, "family": "f", "domain": "site"},
                        valid_from="2026-01-01T00:00:00Z", tx_from=tx, version=version, supersedes=supersedes)

    def test_append_only_rules(self):
        L = lg.Ledger([self._e("a", "2026-12-01T00:00:00Z")])
        for bad in (self._e("a", "2026-12-02T00:00:00Z"),                                    # repeated id
                    self._e("b", "2026-11-30T00:00:00Z", "2", "a"),                           # earlier acceptance
                    self._e("b", "2026-12-02T00:00:00Z", "1", "a"),                           # same version
                    self._e("b", "2026-12-02T00:00:00Z", "2", "zz"),                          # unknown predecessor
                    self._e("b", "2026-12-02T00:00:00Z", "2", "a", subject="huma")):          # other subject
            with self.assertRaises(lg.LedgerError):
                lg.Ledger(L.entries).append(bad)
        L.append(self._e("b", "2026-12-02T00:00:00Z", "2", "a"))
        with self.assertRaises(lg.LedgerError):                                                # branching
            L.append(self._e("c", "2026-12-03T00:00:00Z", "3", "a"))
        self.assertEqual(L.as_of("2026-06-01T00:00:00Z", "2026-12-01T12:00:00Z")["visible"], ["a"])
        v = L.as_of("2026-06-01T00:00:00Z", "2026-12-05T00:00:00Z")
        self.assertEqual((v["visible"], v["superseded"]), (["b"], ["a"]))

