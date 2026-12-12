# tests/lenses/test_federation_decalogue.py: the federation Decalogue (BRO-265): every check is UNKNOWN without input,
# a breach is a FAIL, PASS needs every required cell run and ok.
from edzio.lenses.federation_decalogue import CHECKS, evaluate, judge


def cells(*oks):
    return {"required": len(oks), "cells": [{"id": f"c{i}", "ok": ok} for i, ok in enumerate(oks)]}


def test_ten_checks_all_unknown_without_input():
    got = evaluate()
    assert [d["id"] for d in got] == [f"FD{i}" for i in range(1, 11)] == list(CHECKS)
    assert {d["state"] for d in got} == {"UNKNOWN"} and evaluate({}) == got


def test_empty_or_zero_required_is_unknown():
    for ev in ({"required": 3, "cells": []}, {"required": 0, "cells": [{"id": "a", "ok": True}]}, {}, None):
        assert judge(ev)[0] == "UNKNOWN"


def test_pass_needs_every_required_cell():
    assert judge(cells(True, True))[0] == "PASS"
    assert judge({"required": 3, "cells": cells(True, True)["cells"]})[0] == "UNKNOWN"
    assert judge(cells(True, None))[0] == "UNKNOWN"


def test_a_breach_fails_even_with_missing_cells():
    assert judge(cells(True, False))[0] == "FAIL"
    assert judge({"required": 5, "cells": cells(False)["cells"]})[0] == "FAIL"
    assert judge(cells(None, False))[0] == "FAIL"


def test_evaluate_uses_each_checks_own_evidence():
    got = {d["id"]: d["state"] for d in evaluate({"FD1": cells(True), "FD2": cells(False)})}
    assert got["FD1"] == "PASS" and got["FD2"] == "FAIL" and got["FD3"] == "UNKNOWN"
