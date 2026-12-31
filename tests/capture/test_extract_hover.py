# tests/capture/test_extract_hover.py: hover texts from the page code, on made-up markup.
from edzio.capture.extract import hover_texts


def test_attributes_and_tooltip_elements_count_and_hidden_ones_do_not():
    html = ('<ul><li><b title="Pays 5% back">5%</b></li><li><b title="Pays  5% back">5%</b></li>'
            '<li><div class="mark hidden"><b title="Pays 5% back">0%</b></div></li>'
            '<li><i class="my-tooltip">Open <b>till ten</b></i></li><li><i data-tooltip="Fresh">*</i></li></ul>')
    assert hover_texts(html) == {"Pays 5% back": 2, "Open till ten": 1, "Fresh": 1}


def test_a_page_without_hover_texts_gives_none():
    assert hover_texts('<p class="tip">x</p><a title="">y</a>') == {}
