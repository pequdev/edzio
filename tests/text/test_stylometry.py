# tests/text/test_stylometry.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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


class Stylometry(unittest.TestCase):
    def test_delta(self):
        a = "We help the patients and the clinics with our platform. " * 5
        b = "You can see it in the data, and it is all in your report. " * 5
        r = stylometry.delta({"a": a, "a2": a, "b": b}, "en")
        m = r["matrix"]
        self.assertEqual(m[0][1], 0.0)
        self.assertTrue(all(m[i][j] == m[j][i] for i in range(3) for j in range(3)))
        self.assertEqual(stylometry.nearest(r)["a"][0], "a2")

    def test_profiles(self):
        self.assertGreater(stylometry.profile("ISO 13485 certified, HIPAA compliant, over 300 professionals.", "en")["regulatory"], 0)
        self.assertIn("promo", stylometry.profile("Promocja! Kup teraz taniej.", "pl"))
