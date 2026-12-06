# tests/text/test_claims.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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


class Claims(unittest.TestCase):
    TEXT = ("Our team of over 300 professionals throughout Europe and the US. 20+ Years. ISO 13485 and IEC 62304 "
            "certified, HIPAA compliant. Patients saw 30% higher adherence. Since 1986 we have built devices.")

    def test_extract(self):
        got = {(c["type"], c["value"], c["comparator"]) for c in claims.extract(self.TEXT, "u")}
        for want in (("scale", 300.0, ">="), ("scale", 20.0, ">="), ("regulatory", "13485", "="),
                     ("regulatory", "62304", "="), ("outcome", 30.0, "="), ("date", 1986, "=")):
            self.assertIn(want, got)
        d = claims.evidence_density(claims.extract(self.TEXT))
        self.assertEqual((d["outcome"], d["outcome_with_source"]), (1, 0))

    def test_entries(self):
        rows = claims.to_entries(claims.extract(self.TEXT, "u"), "s3", family="s3-site", domain="site",
                                 valid_from="2026-12-01T10:00:00Z", tx_from="2026-12-02T10:00:00Z", prefix="s3")
        self.assertTrue(all(r["support_state"] == "neither" for r in rows))
        lg.Ledger(rows)
