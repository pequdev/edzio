# tests/evidence/test_envelope.py: (BRO-213 split from test_lenses.py) unit tests of the ACHERON lenses and the shared helpers
# (BRO-200). Run: uv run edzio test (pytest)
import datetime as dt
import math
import unittest

import numpy as np

from edzio.evidence.envelope import is_evidence, missing, record
from edzio.lenses import eig, evidence, invariants as inv, maths, referee, simulate
from edzio.lenses.achiral import duplicates
from edzio.lenses.personas import Persona
from edzio.analysis.score import ice, rice
from edzio.evidence.validate import validate_doc

PERSONA = {"id": "planner", "name": {"pl": "Planujący", "en": "Planner"}, "origin": "synthetic",
           "H": {"category_knowledge": [3, 5], "digital_literacy": [5, 7], "price_sensitivity": [6, 8],
                 "time_budget_min": [20, 40], "regulatory_focus": "prevention",
                 "decision_rule": "compensatory"},
           "D": {"desktop": 0.5, "mobile_web": 0.3, "store": 0.2}, "U": {"job": "replace a washing machine"},
           "M": {"aov_pln": [1500, 2500], "installments": True}}
EASY = {"complexity": 2, "jargon": 1, "effort": 2, "price_shock": 1, "trust_cues": 6, "reassurance": 5,
        "appeal": 6, "time_min": 2}
HARD = {"complexity": 9, "jargon": 10, "effort": 8, "price_shock": 8, "trust_cues": 1, "reassurance": 0,
        "appeal": 2, "time_min": 4}


class Envelope(unittest.TestCase):
    def test_records(self):
        self.assertTrue(is_evidence(record(1999, origin="observed", source="https://example.com")))
        self.assertFalse(is_evidence(record(0.4, origin="synthetic")))
        self.assertFalse(is_evidence(missing("blocked", source="https://example.com")))
        with self.assertRaises(ValueError):
            record(1, origin="observed")

    def test_scores(self):
        self.assertEqual(ice(10, 10, 10), 10.0)
        self.assertEqual(rice(1000, 2, 0.5, 2), 500.0)
