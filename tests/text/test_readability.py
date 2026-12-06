# tests/text/test_readability.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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


class Readability(unittest.TestCase):
    def test_gate(self):
        self.assertEqual(rd.gate("Accept cookies", "en")["verdict"], "FAIL")
        good = ("Our platform helps people living with diabetes manage their medication every day. " * 20)
        g = rd.gate(good, "en")
        self.assertEqual(g["verdict"], "PASS", g)
        self.assertIn("repeated_line_share", g["unknown"])

    def test_plain_language(self):
        p = rd.plain_language("The SaMD was validated by the QMS. Results were reported.", "en")
        self.assertEqual(p["kind"], "proxy")
        self.assertGreater(p["passive_share"], 0)
        self.assertGreater(p["jargon_per_1000"], 0)
