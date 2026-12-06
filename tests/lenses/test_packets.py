# tests/lenses/test_packets.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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


class Packets(unittest.TestCase):
    def test_budget(self):
        items = [{"kind": "task", "id": "t", "text": "Rate the screens."},
                 {"kind": "authority", "id": "zhang", "text": "x" * 5000}] + \
                [{"kind": "evidence", "id": f"e{i}", "text": "y" * 400} for i in range(40)]
        pk = packets.packet("casper", items, budget=6000, snapshot="abc")
        self.assertLessEqual(len(packets.encoded(pk)), 6000)
        self.assertTrue(pk["truncated"])
        self.assertTrue(pk["items"][1]["truncated"])
        self.assertGreater(pk["omitted"]["evidence"], 0)
        self.assertEqual(pk["items"][0]["id"], "t")
