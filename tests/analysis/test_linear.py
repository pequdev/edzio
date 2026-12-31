# tests/analysis/test_linear.py: the linear reader on a made-up product page (BRO-381).
import pytest
from hypothesis import given, strategies as st

from edzio.analysis import linear as ln

PAGE = '''
- banner:
  - link "Shop home":
    - /url: /
    - img "Shop home"
- main:
  - heading "Kettle 1.7 l" [level=1]
  - text: "-22%"
  - deletion: 45.90 €
  - text: 35.80 €
  - button "Add to basket"
  - button
  - link "What does the old price mean?":
    - /url: /help
  - paragraph: Lowest price of the last 30 days
  - textbox "Postcode": "10115"
'''


def test_order_and_names():
    s = ln.from_aria(PAGE)
    assert [x.text for x in s] == ["Shop home", "Kettle 1.7 l", "-22%", "45.90 €", "35.80 €", "Add to basket", "",
                                   "What does the old price mean?", "Lowest price of the last 30 days", "Postcode 10115"]
    assert s[1].level == 1
    assert ln.summary(s) == {"stops": 10, "words": 28, "controls": 5, "unnamed_controls": 1, "headings": 1}


def test_numbers_stay_text():
    assert [x.text for x in ln.from_aria("- text: 19.90\n- paragraph: 0123\n- text: no")] == ["19.90", "0123", "no"]


def test_distance():
    s = ln.from_aria(PAGE)
    d = ln.distance(s, "-22%", "last 30 days")
    assert (d["order"], d["stops_away"], d["words_between"]) == ("after", 6, 13)
    assert d["braille"][40]["one_line"] is False and d["braille"][20]["lines"] > d["braille"][40]["lines"]
    near = ln.distance(ln.from_aria('- text: "-22% on the lowest price"'), "-22%", "lowest price")
    assert near["order"] == "same" and near["stops_away"] == 0 and near["braille"][40]["one_line"]
    assert ln.distance(s, "35.80", "-22%")["order"] == "before"


def test_absent_is_never_far():
    s = ln.from_aria(PAGE)
    d = ln.distance(s, "-22%", "recommended price")
    assert d["found"] is False and d["absent"] == ["ground"] and "stops_away" not in d
    assert ln.distance(s, "-22%", "35.80", nth=1)["absent"] == ["claim"]
    with pytest.raises(ValueError):
        ln.find(s, "  ")


def test_tree_and_hidden_parts():
    s = ln.from_tree('''main [ref_1]
  heading "Kettle" [level=2] [ref_2]
    link "Kettle" [ref_3]
  dialog "Help" [ref_4] (hidden)
    text "Not on screen"
  generic "35.80 €" [ref_5]
''')
    assert [(x.role, x.text) for x in s] == [("heading", "Kettle"), ("text", "35.80 €")]


def pairs(snapshot):
    return [(x.role, x.text) for x in ln.from_aria(snapshot)]


def test_a_table_of_offers_is_read_cell_by_cell():
    table = '''
- table "Offers":
  - row "Shop A 35.80 € Add to basket":
    - cell "Shop A"
    - cell "35.80 €"
    - cell "Add to basket":
      - button "Add to basket"
  - row "Cheapest offer":
    - cell "Shop B"
'''
    assert pairs(table) == [("table", "Offers"), ("cell", "Shop A"), ("cell", "35.80 €"), ("button", "Add to basket"),
                            ("row", "Cheapest offer"), ("cell", "Shop B")]


def test_a_named_group_is_heard():
    assert pairs('- region "Lowest price of the last 30 days":\n  - text: 35.80') == [
        ("region", "Lowest price of the last 30 days"), ("text", "35.80")]
    assert pairs('- tooltip "Lowest 30-day price"\n- listitem: Free returns') == [
        ("tooltip", "Lowest 30-day price"), ("text", "Free returns")]


def test_an_old_price_keeps_its_role():
    assert pairs("- deletion: 45.90 €\n- text: 35.80 €") == [("deletion", "45.90 €"), ("text", "35.80 €")]


def test_find_reads_numbers_whole_and_signs_loosely():
    s = ln.from_aria("- text: 15,99 €\n- text: 5,99 €\n- text: \"\u221222\u00a0%\"\n- text: \"Tief\u00adpreis\"")
    assert ln.find(s, "5,99") == [1] and ln.find(s, "15") == []
    assert ln.find(s, "-22 %") == ln.find(s, "-22%") == [2]
    assert ln.find(s, "Tiefpreis") == [3]


def test_a_quote_inside_a_name():
    assert ln.from_tree('link "24" monitor" [ref_1] href="/x"')[0].text == '24" monitor'


@given(st.text(alphabet="abc €19,", max_size=200), st.integers(1, 60))
def test_braille_keeps_every_character(text, cells):
    lines = ln.braille_lines(text, cells)
    assert all(0 < len(x) <= cells for x in lines)
    assert "".join("".join(lines).split()) == "".join(text.split())
