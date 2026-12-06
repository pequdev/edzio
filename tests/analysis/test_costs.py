# tests/analysis/test_costs.py: the example-trade cost (BRO-232). Known parts add up; a part with no
# published unit makes the total UNKNOWN, never a guess; commission is charged per side; steps count actions.
from edzio.analysis.costs import part, steps, total

RAW = {"lots": 1, "pip_value": 10, "nights": 1}


def test_known_parts_add_up():
    got = total({**RAW, "parts": [part("spread", 0.1, "pip", "s"), part("commission", 3, "usd-per-lot", "c"),
                                  part("swap", -6.5, "usd", "w")]})
    assert got["state"] == "STATED" and got["total_usd"] == 13.5      # 1 + 6 + 6.5


def test_swap_without_a_unit_makes_the_total_unknown():
    got = total({**RAW, "parts": [part("spread", 0.1, "pip", "s"), part("swap", -6.5, None, "w")]})
    assert got["state"] == "UNKNOWN" and got["total_usd"] is None and got["unknown"] == ["swap"]
    assert got["parts"][0]["usd"] == 1.0                              # the known part is still shown


def test_no_night_no_swap():
    got = total({**RAW, "nights": 0, "parts": [part("swap", None, None, None)]})
    assert got["total_usd"] is None                                    # unknown stays unknown, even if unused


def test_unknown_unit_is_not_stated():
    assert part("spread", 1.0, "furlongs", "x")["state"] == "UNKNOWN"


def test_steps_count_actions():
    assert steps([{"do": "load"}, {"do": "scroll"}, {"do": "page"}]) == 3
