# tests/lenses/test_agreement.py: Krippendorff's α (edzio.rubrics.krippendorff_alpha) against the worked
# examples published in Krippendorff, K. (2011) "Computing Krippendorff's Alpha-Reliability", Annenberg School for
# Communication, University of Pennsylvania (BRO-219). Missing values stay missing; a unit with one value is not
# pairable.
import pytest

from edzio.rubrics import krippendorff_alpha

N = None
# Section C: four coders, twelve units, values 1–5, with missing data. Published: nominal .743, ordinal .815,
# interval .849.
FOUR = {"A": [1, 2, 3, 3, 2, 1, 4, 1, 2, N, N, N],
        "B": [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, N, 3],
        "C": [N, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, N],
        "D": [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, N]}
# Section A: two coders, ten units, binary. Published: nominal .095.
TWO = {"A": [0, 1, 0, 0, 0, 0, 0, 0, 1, 0],
       "B": [1, 1, 1, 0, 0, 1, 0, 0, 0, 0]}


def units(table):
    coders = list(table)
    return [dict(zip(coders, vals)) for vals in zip(*table.values())]


@pytest.mark.parametrize("level, published", [("nominal", 0.743), ("ordinal", 0.815), ("interval", 0.849)])
def test_four_coders_with_missing_data(level, published):
    assert krippendorff_alpha(units(FOUR), level) == pytest.approx(published, abs=0.0005)


def test_two_coders_binary():
    assert krippendorff_alpha(units(TWO), "nominal") == pytest.approx(0.095, abs=0.0005)


def test_order_of_coders_and_units_does_not_matter():
    u = units(FOUR)
    flipped = [dict(reversed(list(x.items()))) for x in reversed(u)]
    assert krippendorff_alpha(flipped, "ordinal") == krippendorff_alpha(u, "ordinal")
