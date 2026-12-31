# tests/capture/test_browser_chrome.py: Playwright capture of the synthetic site in the installed Chrome
# (BRO-213, marker `chrome`, run locally: `edzio test -m chrome`).
import pytest

pytestmark = pytest.mark.chrome


def test_capture_local_site_both_viewports(site, tmp_path):
    from edzio.capture.browser import capture
    caps = capture([site + "kategorie/pralki.html", site + "private/secret.html"], tmp_path,
                   viewports=("desktop", "mobile"), axe=True, wait_ms=200, full_page=False)
    ok = [c for c in caps if c.url.endswith("pralki.html")]
    assert {c.viewport for c in ok} == {"desktop", "mobile"}
    assert all(c.status == 200 and c.title == "Pralki" and c.files.get("screenshot") for c in ok)
    assert all((tmp_path / c.files["screenshot"]).stat().st_size > 1000 for c in ok)
    assert any(c.axe for c in ok)
    blocked = [c for c in caps if c.url.endswith("secret.html")]
    assert blocked and all(c.skipped == "robots" and not c.files.get("screenshot") for c in blocked)


def test_linear_reader_on_a_captured_page(site, tmp_path):
    """The aria file a capture saves is what analysis/linear.py reads (BRO-381)."""
    from edzio.analysis import linear
    from edzio.capture.browser import capture
    cap, = capture([site + "kategorie/pralki.html"], tmp_path, viewports=("desktop",), axe=False, wait_ms=200, full_page=False)
    stops = linear.from_aria((tmp_path / cap.files["aria"]).read_text())
    assert linear.find(stops, "Pralki") and all(s.text or s.role in linear.CONTROLS for s in stops)
