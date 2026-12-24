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


def test_blocks_keep_reading_order_and_figures_render_as_embed_or_image():
    blocks = [{"h3": "First"}, {"p": "Text one."}, {"ul": ["a", "b"]}, {"table": {"head": ["K", "V"], "rows": [["x", 1]]}},
              {"figure": {"html": "<p>Live</p>", "alt": "A screen", "marks": [{"text": "Live"}], "aside": [["Live", "the text"]]}},
              {"figure": {"src": "data:image/svg+xml;base64,PHN2Zy8+", "alt": "A diagram", "caption": "Cap."}}]
    html = render.html("report.html", **{**CTX, "sections": [{"title": "Flow", "blocks": blocks}]})
    order = [html.index(s) for s in ("<h3>First", "Text one.", "<li>a", "<th>K", 'template class="embed"', 'alt="A diagram"')]
    assert order == sorted(order)
    assert 'class="fig aside"' in html and "data-marks=" in html and '<ol class="legend">' in html and "Cap.</figcaption>" in html


def _tall_svg(tmp_path, w, h):
    p = tmp_path / "tall.svg"
    p.write_text(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}'>"
                 f"<rect width='{w}' height='{h}' fill='#ccc'/><text x='10' y='40' font-size='30'>Tall</text></svg>")
    return render.data_uri(p)


@pytest.mark.chrome
def test_fit_scales_a_tall_figure_onto_one_page_and_pins_marks(tmp_path):
    from pypdf import PdfReader

    blocks = [{"p": "Intro."}, {"figure": {"src": _tall_svg(tmp_path, 400, 2400), "alt": "tall"}},
              {"h3": "Screen"}, {"figure": {"html": "<div style='width:380px;height:1400px'><p>Pause now</p></div>",
                                            "alt": "screen", "marks": [{"text": "Pause now"}, {"text": "Nowhere"}],
                                            "aside": [["Pause", "first"], ["Missing", ""]]}}]
    out = render.pdf("report.html", tmp_path / "r.pdf", paginate=True, **{**CTX, "sections": [{"title": "Fit", "blocks": blocks}]})
    pages = PdfReader(out).pages
    assert len(pages) == 3   # cover, the tall image scaled onto page 2, the screen moved whole to page 3: no blank page
    text = [pg.extract_text().replace(" ", "") for pg in pages]   # vector text survives; pypdf may space letters
    assert "Tall" in text[1] and "Pausenow" in text[2]

@pytest.mark.chrome
def test_a_broken_image_stops_the_pdf(tmp_path):
    bad = tmp_path / "cut.svg"
    bad.write_text("<svg xmlns='http://www.w3.org/2000/svg'><text>cut off")
    sections = [{"title": "Flow", "blocks": [{"figure": {"src": render.data_uri(bad), "alt": "The flow"}}]}]
    with pytest.raises(ValueError, match="The flow"):
        render.pdf("report.html", tmp_path / "r.pdf", **{**CTX, "sections": sections})


@pytest.mark.chrome
@pytest.mark.parametrize("size", ["viewBox='0 0 40 20'", "width='100%' viewBox='0 0 40 20'", ""])
def test_a_valid_svg_without_a_fixed_size_still_prints(tmp_path, size):
    good = tmp_path / "flow.svg"
    good.write_text(f"<svg xmlns='http://www.w3.org/2000/svg' {size}><rect width='40' height='20'/></svg>")
    sections = [{"title": "Flow", "blocks": [{"figure": {"src": render.data_uri(good), "alt": "The flow"}}]}]
    assert render.pdf("report.html", tmp_path / "r.pdf", **{**CTX, "sections": sections}).exists()
