# tests/capture/test_styles.py: the observed-token capture (capture/js/styles.js, BRO-218) on the local
# fixture site in the installed Chrome (marker `chrome`): the root's custom properties and the computed values of
# visible elements come out the same on two runs, so a golden rerun can compare them.
import json

import pytest

from edzio.analysis import tokens as tk

pytestmark = pytest.mark.chrome


def _styles(site, out):
    from edzio.capture.browser import capture
    c = capture([site + "kategorie/tokeny.html"], out, viewports=("desktop",), axe=False, wait_ms=200,
                full_page=False, styles=True)[0]
    return json.loads((out / c.files["styles"]).read_text())


def test_custom_properties_and_computed_styles_are_deterministic(site, tmp_path):
    a, b = _styles(site, tmp_path / "a"), _styles(site, tmp_path / "b")
    assert a["custom"] == b["custom"] and a["counts"] == b["counts"]
    assert a["custom"]["--color-brand"] == "#ff4c00" and a["custom"]["--radius-pill"] == "9999px"
    assert a["counts"]["background-color"]["rgb(255, 76, 0)"] == 2      # two buttons on the brand colour
    assert "9999px" in a["counts"]["border-top-left-radius"]
    assert "#ff4c00" in tk.palette(a)
