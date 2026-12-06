# tests/evidence/test_acheron_parity.py: (BRO-213 split from test_s3_toolkit.py) tests for the BRO-207 extensions: parity with the ACHERON source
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


class Parity(unittest.TestCase):
    def test_text_integrity(self):
        lex = set(FIX["lexicon"])
        for row in FIX["text"]:
            t = row["text"]
            for name, got in (("char_entropy", rd.char_entropy(t)), ("token_entropy", rd.token_entropy(t)),
                              ("suspect_token_rate", rd.suspect_token_rate(t)),
                              ("dictionary_hit_rate", rd.dictionary_hit_rate(t, lex))):
                want = row[name]
                if want is None:
                    self.assertIsNone(got, (name, t))
                else:
                    self.assertAlmostEqual(got, want, places=12, msg=(name, t))

    def test_clocks(self):
        for s, us in FIX["instants"].items():
            self.assertEqual(lg.instant_us(s), us)
        for row in FIX["intervals"]:
            self.assertEqual(lg.overlaps(lg.interval(*row["a"]), lg.interval(*row["b"])), row["overlaps"], row)

