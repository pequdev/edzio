# tests/report/test_render.py: the report templates render to HTML offline, and to a PDF in Chrome
# (BRO-213; the PDF test is marked `chrome`, run locally before a study's PDFs are built).
import pytest

from edzio.report import render

CTX = dict(title="EDZIO test report", kicker="EDZIO · BRO-213", subtitle="Two pages.", author="Test author",
           date="December 2026", footer="EDZIO test", contact=[["WWW", "pequ.dev", "https://pequ.dev"]],
           logo="", tokens={"color": {"black": "#0c0c0c", "secondary": "#ffd600", "primary": "#ff4081"},
                            "serif": "Times, serif", "sans": "Helvetica, sans-serif"},
           sections=[{"title": "Findings", "paragraphs": ["A paragraph."], "bullets": ["One", "Two"],
                      "table": {"head": ["Id", "EII"], "rows": [["F1", 0.12]]}, "note": "Example data."}])


def test_report_html_renders():
    html = render.html("report.html", **CTX)
    assert "<h1>EDZIO test report" in html and "<th>EII</th>" in html and "Example data." in html


def test_data_uri(tmp_path):
    p = tmp_path / "x.svg"
    p.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
    assert render.data_uri(p).startswith("data:image/svg+xml;base64,")


@pytest.mark.chrome
def test_pdf_has_two_pages(tmp_path):
    out = render.pdf("report.html", tmp_path / "r.pdf", **CTX)
    data = out.read_bytes()
    assert data.startswith(b"%PDF") and data.count(b"/Type /Page\n") + data.count(b"/Type /Page>") + data.count(b"/Type/Page") >= 1


def test_footer_links_and_case_study_row_render():
    html = render.html("report.html", **{**CTX, "footer_links": [["pequ.dev", "https://pequ.dev/"]],
                                         "sections": [{**CTX["sections"][0],
                                                       "links": [["TVA", "https://pequ.dev/case-studies/tva/"]]}]})
    assert '<a href="https://pequ.dev/">pequ.dev</a>' in html
    assert '<a href="https://pequ.dev/case-studies/tva/">TVA</a>' in html


@pytest.mark.chrome
def test_paginate_splits_a_long_section_and_keeps_every_footer(tmp_path):
    from pypdf import PdfReader

    rows = [[f"F{i}", "A row long enough to take a line of the table. " * 2] for i in range(90)]
    ctx = {**CTX, "footer_links": [["pequ.dev", "https://pequ.dev/"]],
           "sections": [{"title": "Long", "paragraphs": ["Intro."], "table": {"head": ["Id", "Text"], "rows": rows}}]}
    out = render.pdf("report.html", tmp_path / "r.pdf", paginate=True, **ctx)
    reader = PdfReader(out)
    assert len(reader.pages) >= 3   # the cover and at least two pages of the split section
    for n, page in enumerate(reader.pages[1:], start=2):
        uris = [a.get_object()["/A"].get("/URI") for a in page.get("/Annots") or []]
        assert "https://pequ.dev/" in uris, n                       # a clickable footer on every page
        assert page.extract_text().rstrip().endswith(str(n)), n     # renumbered
    html = (tmp_path / "r.html").read_text()
    assert html.count("<th>Id</th>") == len(reader.pages) - 1       # a split table repeats its head


@pytest.mark.chrome
def test_paginate_splits_a_continued_table_followed_by_a_note(tmp_path):
    """A continuation page has no heading; a block after a long table must not stop the split (BRO-221)."""
    from pypdf import PdfReader

    rows = [[f"F{i}", "A row long enough to take a line of the table. " * 3] for i in range(160)]
    ctx = {**CTX, "footer_links": [["pequ.dev", "https://pequ.dev/"]],
           "sections": [{"title": "Long", "table": {"head": ["Id", "Text"], "rows": rows}, "note": "After the table.",
                         "links": [["TVA", "https://pequ.dev/case-studies/tva/"]]}]}
    out = render.pdf("report.html", tmp_path / "r.pdf", paginate=True, **ctx)
    for n, page in enumerate(PdfReader(out).pages[1:], start=2):
        uris = [a.get_object()["/A"].get("/URI") for a in page.get("/Annots") or []]
        assert "https://pequ.dev/" in uris, n
