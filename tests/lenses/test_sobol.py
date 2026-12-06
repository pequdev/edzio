# tests/lenses/test_sobol.py: the Sobol sensitivity in referee.sobol (BRO-212) against the Ishigami
# function, whose first-order and total indices are known in closed form (a = 7, b = 0.1; Ishigami and Homma 1990).
import math

import numpy as np

from edzio.lenses import referee

PI = math.pi
EXPECTED = {"x1": (0.3139, 0.5576), "x2": (0.4424, 0.4424), "x3": (0.0, 0.2437)}   # (S1, ST)


def ishigami(x, a=7.0, b=0.1):
    return np.sin(x[:, 0]) + a * np.sin(x[:, 1]) ** 2 + b * x[:, 2] ** 4 * np.sin(x[:, 0])


def test_ishigami_indices_match_the_closed_form():
    res = referee.sobol(ishigami, ["x1", "x2", "x3"], [[-PI, PI]] * 3, n=4096)
    for k, (s1, st) in EXPECTED.items():
        got = res["indices"][k]
        assert abs(got["S1"] - s1) < 0.04, (k, got)
        assert abs(got["ST"] - st) < 0.04, (k, got)
    assert res["runs"] == 4096 * 5


def test_constant_output_has_no_sensitivity():
    res = referee.sobol(lambda x: np.ones(len(x)), ["a", "b"], [[0, 1], [0, 1]], n=64)
    assert res["variance"] == 0.0 and all(v["ST"] == 0.0 for v in res["indices"].values())


def test_seeded_runs_repeat():
    a = referee.sobol(ishigami, ["x1", "x2", "x3"], [[-PI, PI]] * 3, n=256)
    b = referee.sobol(ishigami, ["x1", "x2", "x3"], [[-PI, PI]] * 3, n=256)
    assert a == b
