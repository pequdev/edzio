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
