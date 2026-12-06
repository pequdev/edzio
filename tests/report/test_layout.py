# tests/report/test_layout.py: the PDF layout check (edzio.report.layout) on pages printed in the installed
# Chrome (marker `chrome`): a clean page passes; text printed over text, text past the right margin and a left edge
# that misses the margin by a point are each found.
import pytest

pytestmark = pytest.mark.chrome

BASE = ("<html><body style='margin:0;font:10pt Helvetica'><div style='position:relative;width:210mm;height:297mm;"
        "padding:20mm;box-sizing:border-box'>{}</div></body></html>")
PARA = "<p style='margin:0 0 2mm'>A line of body text that runs across the measure of the page, again.</p>"


def _pdf(tmp_path, body):
    from playwright.sync_api import sync_playwright
    out = tmp_path / "t.pdf"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        page = b.new_page()
        page.set_content(BASE.format(body))
        page.pdf(path=str(out), format="A4", print_background=True)
        b.close()
    return out


def kinds(tmp_path, body):
    from edzio.report.layout import check
    return {i["kind"] for i in check(_pdf(tmp_path, body))}


def test_clean_page(tmp_path):
    assert kinds(tmp_path, PARA * 6) == set()


def test_overlap_is_found(tmp_path):
    clash = "<div style='position:absolute;left:20mm;top:20mm'>Overlapping words here</div>"
    assert "overlap" in kinds(tmp_path, PARA * 6 + clash)


def test_text_past_the_margin_is_found(tmp_path):
    wide = "<p style='margin:0;width:200mm;white-space:nowrap'>" + "wide " * 60 + "</p>"
    assert "past-margin" in kinds(tmp_path, PARA * 6 + wide)


def test_a_hair_off_the_margin_is_found(tmp_path):
    off = "<p style='margin:0 0 0 0.5mm'>This line starts half a millimetre right of the margin.</p>"
    assert "misaligned" in kinds(tmp_path, PARA * 6 + off)


def test_text_that_reads_as_a_link_must_be_one(tmp_path):
    assert "dead-link" in kinds(tmp_path, PARA * 6 + "<p>Visit pequ.dev today.</p>")
    assert "dead-link" not in kinds(tmp_path, PARA * 6 + "<p>Visit <a href='https://pequ.dev/'>pequ.dev</a> today.</p>")
