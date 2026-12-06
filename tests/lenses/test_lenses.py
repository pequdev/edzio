# tests/lenses/test_lenses.py: (BRO-213 split from test_lenses.py) unit tests of the ACHERON lenses and the shared helpers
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


class Maths(unittest.TestCase):
    def test_entropy(self):
        self.assertAlmostEqual(maths.entropy([0.5, 0.5]), math.log(2))
        self.assertAlmostEqual(maths.normalised_entropy([0.25] * 4), 1.0)
        self.assertEqual(maths.normalised_entropy([1.0]), 0.0)

    def test_majority_and_mi(self):
        self.assertAlmostEqual(maths.majority_accuracy([0.6, 0.6, 0.6]), 0.648)
        self.assertAlmostEqual(maths.mutual_information(maths.joint_binary(0.6, 0.7, 0.0)), 0.0)
        self.assertGreater(maths.mutual_information(maths.joint_binary(0.6, 0.7, 0.05)), 8 * 0.05 ** 2 - 1e-12)

    def test_divergence(self):
        self.assertAlmostEqual(maths.jensen_shannon([[1, 0], [1, 0]]), 0.0)
        self.assertAlmostEqual(maths.normalised_divergence([[1, 0], [0, 1]]), 1.0)


class Referee(unittest.TestCase):
    def test_eii_agreement_and_dissent(self):
        agree = referee.eii({"casper": 3, "melchior": 3, "balthasar": 3})
        split = referee.eii({"casper": 1, "melchior": 3, "balthasar": 4})
        self.assertEqual(agree["value"], 0.0)
        self.assertGreater(split["value"], 0.5)
        self.assertEqual(referee.lane(agree["value"], 3), "fix_now")
        self.assertEqual(referee.lane(split["value"], 3), "validate_first")

    def test_ordinal_scale_treats_neighbours_as_close(self):
        near = referee.eii({"casper": 3, "melchior": 2, "balthasar": 3}, scale="ordinal")
        far = referee.eii({"casper": 1, "melchior": 3, "balthasar": 4}, scale="ordinal")
        self.assertLess(near["value"], 0.34)
        self.assertGreater(far["value"], 0.34)
        self.assertIn("d", near["components"])

    def test_missing_component_is_a_flag_not_zero(self):
        out = referee.eii({"casper": 3, "melchior": None})
        self.assertEqual(out["components"]["j"], "unavailable")
        self.assertIn("j_unavailable", out["flags"])

    def test_rank_stability(self):
        inputs = np.array([[9, 9, 9], [5, 5, 5], [1, 1, 1.0]])
        out = referee.rank_stability(lambda x: x.prod(axis=1), inputs, runs=100, sigma=0.3)
        self.assertGreater(out["tau_mean"], 0.9)

    def test_controller(self):
        self.assertEqual(referee.controller("nominal", action=True), ("active", "g1"))
        self.assertEqual(referee.controller("committed", stop=True), ("committed", "absorbing"))


class Invariants(unittest.TestCase):
    def test_prices(self):
        self.assertEqual(inv.price_consistency({"listing": 1999, "product": 1999, "json_ld": 1999}).status, "PASS")
        self.assertEqual(inv.price_consistency({"listing": 1999, "product": 2099}).status, "FAIL")
        self.assertEqual(inv.price_consistency({"listing": 1999, "cart": None}).status, "UNKNOWN")

    def test_omnibus_and_installments(self):
        self.assertEqual(inv.omnibus(800, 20, 1000).status, "PASS")
        self.assertEqual(inv.omnibus(800, 20, 900).status, "FAIL")
        self.assertEqual(inv.omnibus(800, 20, None).status, "UNKNOWN")
        self.assertEqual(inv.installments(2000, 20, 100).status, "PASS")
        self.assertEqual(inv.installments(2000, 20, 110).status, "FAIL")

    def test_delivery_and_required(self):
        friday_late = dt.datetime(2026, 12, 4, 18, 0)
        self.assertEqual(inv.delivery_promise(dt.date(2026, 12, 5), friday_late, dt.time(14, 0)).status, "FAIL")
        self.assertEqual(inv.delivery_promise(dt.date(2026, 12, 8), friday_late, dt.time(14, 0)).status, "PASS")
        unknown = inv.required_info({"energy_label": True, "gpsr_manufacturer": None})
        self.assertEqual(unknown.status, "UNKNOWN")
        self.assertTrue(unknown.failing)   # system level: UNKNOWN is a failure


class Evidence(unittest.TestCase):
    def test_family_counts_once(self):
        h = evidence.Hypothesis("h1", {"pl": "Wyszukiwarka jest główną barierą"}, prior_odds=1.0)
        for i in range(5):
            h.add(f"article-{i}", "press-release-A", 3.0)
        self.assertAlmostEqual(h.log_odds, math.log(3.0))
        h.add("usability-test", "test-1", 2.0)
        self.assertAlmostEqual(h.log_odds, math.log(6.0))

    def test_families(self):
        fam = evidence.families(["Euro otwiera 10 sklepów w 2026", "Euro otwiera 10 nowych sklepów w 2026 roku",
                                 "Media Expert raportuje przychody"])
        self.assertEqual(fam[0], fam[1])
        self.assertNotEqual(fam[0], fam[2])


class Eig(unittest.TestCase):
    def test_perfect_test_gives_full_entropy(self):
        self.assertAlmostEqual(eig.eig(0.5, 1.0, 1.0), 1.0)
        self.assertAlmostEqual(eig.eig(0.5, 0.5, 0.5), 0.0)

    def test_rank_prefers_informative_cheap(self):
        acts = [eig.Action("tree", "tree test", 5, 0.0, {"h1": (0.85, 0.8)}),
                eig.Action("survey", "survey", 5, 0.0, {"h1": (0.6, 0.55)})]
        self.assertEqual(eig.rank(acts, {"h1": 0.5})[0]["id"], "tree")


class Simulation(unittest.TestCase):
    def test_easy_journey_mostly_completes_hard_one_drops(self):
        p = Persona.from_dict(PERSONA)
        easy = {"id": "easy", "steps": [{"id": f"s{i}", "stimulus": EASY} for i in range(5)]}
        hard = {"id": "hard", "steps": [{"id": f"s{i}", "stimulus": HARD} for i in range(5)]}
        a = simulate.monte_carlo(p, easy, runs=300)
        b = simulate.monte_carlo(p, hard, runs=300)
        self.assertGreater(a.completion, 0.8)
        self.assertLess(b.completion, 0.2)
        self.assertEqual(a, simulate.monte_carlo(p, easy, runs=300))   # seeded, reproducible

    def test_translation_stop_rung(self):
        h = Persona.from_dict(PERSONA).mean()
        values = simulate.fluency(h, [1, 2, 8, 9])
        self.assertEqual(simulate.stop_rung(values), "analogy")
        self.assertAlmostEqual(simulate.brier([1.0, 0.0], [1, 0]), 0.0)

    def test_persona_validation(self):
        with self.assertRaises(ValueError):
            Persona.from_dict({**PERSONA, "D": {"desktop": 0.9}})


class Lilith(unittest.TestCase):
    def test_duplicates(self):
        groups = duplicates(["Brak filtra ceny na liście pralek", "Brak filtra ceny na liście lodówek",
                             "Koszyk nie pokazuje daty dostawy"], ["a", "b", "c"], threshold=0.4)
        self.assertEqual(groups, [["a", "b"]])
