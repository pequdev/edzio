# tests/rubrics/test_rubrics.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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


class Rubrics(unittest.TestCase):
    def test_files(self):
        for n in rubrics.names():
            r = rubrics.load(n)
            ids = [i["id"] for i in r["items"]]
            self.assertEqual(len(ids), len(set(ids)), n)
            for k in ("id", "title", "source", "scale", "aggregate"):
                self.assertIn(k, r, n)
        self.assertEqual(len(rubrics.load("mars")["items"]), 23)
        self.assertEqual(len(rubrics.load("zhang")["items"]), 14)
        self.assertEqual(len(rubrics.load("psd")["items"]), 28)

    def test_krippendorff_reference(self):
        # Krippendorff (2011), "Computing Krippendorff's alpha-reliability", the 4-coder, 12-unit example.
        A = [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None]
        B = [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3]
        C = [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None]
        D = [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None]
        units = [dict(a=a, b=b, c=c, d=d) for a, b, c, d in zip(A, B, C, D)]
        self.assertAlmostEqual(rubrics.krippendorff_alpha(units, "nominal"), 0.743, places=3)
        self.assertAlmostEqual(rubrics.krippendorff_alpha(units, "ordinal"), 0.815, places=3)
        self.assertAlmostEqual(rubrics.krippendorff_alpha(units, "interval"), 0.849, places=3)

    def test_unknown_never_pass(self):
        r = rubrics.score(rubrics.load("design-decalogue"),
                          {"D1": {"casper": "PASS", "melchior": "UNKNOWN"}, "D2": {"casper": "PASS", "melchior": "PASS"}})
        self.assertEqual(r["items"]["D1"]["consensus"], "UNKNOWN")
        self.assertEqual(r["aggregate"]["PASS"], 1)
        self.assertEqual(r["aggregate"]["UNKNOWN"], 9)

    def test_mars(self):
        votes = {f"M{i}": {"casper": 4, "balthasar": 3} for i in range(1, 20)}
        r = rubrics.score(rubrics.load("mars"), votes)
        self.assertEqual(r["aggregate"]["quality"], 3.5)
        self.assertGreater(r["items"]["M1"]["eii"]["value"], 0)
