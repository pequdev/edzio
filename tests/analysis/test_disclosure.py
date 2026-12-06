# tests/analysis/test_disclosure.py: the risk-warning checks (BRO-232). Contrast follows WCAG; a missing
# measurement is UNKNOWN, never PASS; a pinned warning counts as on the first screen; the probe reads the fixture page.
import pytest

from edzio.analysis.disclosure import CHECKS, assess, contrast

HIT = {"text": "74% of retail investor accounts lose money", "loss": "74", "visible": True, "top": 0, "height": 20,
       "width": 300, "font_size": 12, "font_weight": 400, "color": "rgb(187, 187, 187)",
       "background": "rgb(34, 34, 34)", "pinned": "sticky", "tag": "span"}


def page(**hit):
    return {"viewport": {"width": 1440, "height": 900}, "page_height": 3000, "body_font_size": 16,
            "hits": [{**HIT, **hit}]}


def test_contrast_matches_wcag():
    assert contrast("rgb(0, 0, 0)", "rgb(255, 255, 255)") == 21.0
    assert contrast("rgb(255, 255, 255)", "rgb(255, 255, 255)") == 1.0
    assert contrast("nonsense", "rgb(0, 0, 0)") is None


def test_nothing_measured_is_unknown_never_pass():
    assert set(assess(None)["checks"].values()) == {"UNKNOWN"}
    assert set(assess({})["checks"]) == set(CHECKS)


def test_no_warning_on_a_measured_page_fails_present_only():
    got = assess({"viewport": {"height": 900}, "hits": []})["checks"]
    assert got["present"] == "FAIL" and {got[c] for c in CHECKS[1:]} == {"UNKNOWN"}


def test_pinned_small_warning():
    got = assess(page())
    assert got["checks"]["first_screen"] == "PASS"
    assert got["checks"]["size"] == "FAIL"              # 12 px against 16 px body text
    assert got["checks"]["contrast"] == "PASS"          # #bbb on #222 is above 4.5
    assert got["values"]["size_ratio"] == 0.75


def test_below_the_fold_and_low_contrast():
    got = assess(page(pinned=None, top=2000, font_size=16, color="rgb(204, 204, 204)", background="rgb(255, 255, 255)"))
    assert got["checks"]["first_screen"] == "FAIL" and got["checks"]["contrast"] == "FAIL"
    assert got["checks"]["size"] == "PASS"


def test_missing_body_size_is_unknown():
    p = page()
    p["body_font_size"] = None
    assert assess(p)["checks"]["size"] == "UNKNOWN"


@pytest.mark.chrome
def test_probe_reads_the_fixture_page(site):
    from edzio.capture.browser import probe
    from edzio.paths import INPAGE
    res = probe([site + "risk.html"], (INPAGE / "disclosure.js").read_text(), viewports=("desktop",))
    m = res[0]["result"]
    assert len(m["hits"]) == 3 and m["body_font_size"] == 16       # en sticky, en footer, de footer; not "100%"
    assert all(h["color"].startswith("rgb(") for h in m["hits"])   # oklch normalised
    got = assess(m)
    assert got["checks"]["present"] == "PASS" and got["values"]["pinned"] == "sticky"
    assert got["checks"]["contrast"] == "PASS"
