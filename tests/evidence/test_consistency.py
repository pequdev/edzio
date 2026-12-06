# tests/evidence/test_consistency.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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



BOUNDS = st.lists(st.tuples(st.sampled_from(["x", "y"]), st.integers(0, 10), st.integers(0, 10)), min_size=1, max_size=6)

class ConsistencyProps(unittest.TestCase):
    def test_lower_bounds_compatible(self):
        c = [cs.from_claim("ad", "staff", 250, ">="), cs.from_claim("about", "staff", 300, ">=")]
        r = cs.report(c, ["same scope", "same date"])
        self.assertTrue(r["feasible"])
        self.assertEqual(r["conflicts"], [])
        self.assertEqual(r["precision_gaps"][0]["ids"], ["ad", "about"])

    def test_founding_years(self):
        c = [cs.bound("f1", "founded", 1986, 1986), cs.bound("f2", "founded", 2001, 2001),
             cs.bound("now", "now", 2026, 2026), cs.diff("age", "founded", "now", 20, None)]
        r = cs.report(c, ["one legal entity"])
        self.assertFalse(r["feasible"])
        self.assertEqual([x["ids"] for x in r["conflicts"]], [["f1", "f2"]])

    def test_cycle_away_from_zero(self):
        c = [cs.diff("a", "p", "q", 5, None), cs.diff("b", "q", "p", 0, None)]   # q ≥ p+5 and p ≥ q
        self.assertFalse(cs.feasible(c)[0])

    @settings(max_examples=60, deadline=None)
    @given(BOUNDS)
    def test_minimal_sets_are_minimal(self, rows):
        c = [cs.bound(f"c{i}", v, min(a, b), max(a, b)) for i, (v, a, b) in enumerate(rows)]
        res = cs.minimal_inconsistent(c, max_size=len(c))
        by = {x["id"]: x for x in c}
        for s in res["sets"]:
            self.assertFalse(cs.feasible([by[i] for i in s])[0])
            for k in range(1, len(s)):
                for sub in combinations(s, k):
                    self.assertTrue(cs.feasible([by[i] for i in sub])[0])
        self.assertEqual(res["feasible"], not res["sets"])
