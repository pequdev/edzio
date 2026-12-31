# tests/report/test_style.py: documents, charts and diagrams take their look from the tokens file (BRO-329).
import json
import re

import pytest

from edzio.paths import TEMPLATES
from edzio.report import style

NAMES = ["report", "deck", "onepager"]


@pytest.mark.parametrize("name", NAMES)
def test_template_types_no_look_of_its_own(name):
    block = re.search(r"<style>(.*?)</style>", (TEMPLATES / f"{name}.html").read_text(), re.S).group(1)
    own = re.sub(r"/\*.*?\*/|\{\{.*?\}\}", "", block, flags=re.S)
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", own)
    assert not re.findall(r"(?:font-size|font-weight|letter-spacing|text-transform): *[^;} ]", own)
    assert not re.findall(r"line-height: *(?![\d.]+mm)[^;} ]", own)      # mm: a number centred in its circle


@pytest.mark.parametrize("name", NAMES)
def test_every_part_is_a_known_variant_and_is_used(name):
    text = (TEMPLATES / f"{name}.html").read_text()
    used = set(re.findall(r"tokens\.type\.(\w+)", text))
    assert used == set(style.FORMATS[name])
    assert {r["variant"] for r in style.FORMATS[name].values()} <= set(style.raw()["typography"])


def test_an_older_host_file_is_filled_from_the_bundled_one(tmp_path, monkeypatch):
    host = tmp_path / "tokens.json"
    host.write_text(json.dumps({"color": {"primary": "#123456"}, "fontStack": {"serif": ["Georgia"]}}))
    monkeypatch.setattr(style, "TOKENS", host)
    t = style.template("report.html")
    assert t["color"]["primary"] == "#123456" and "Georgia" in t["type"]["text"] and "font-weight" in t["type"]["cover"]


def test_passed_tokens_win():
    t = style.template("report.html", {"color": {"primary": "#010203"}, "sans": "Arial"})
    assert t["color"]["primary"] == "#010203" and "font-family: Arial;" in t["type"]["cover"]


def test_labels_read_on_every_lane():
    assert style.on(style.HIGHLIGHT) == style.INK and style.on(style.INK) == style.WHITE == style.on(style.FOCUS)


def test_diagram_theme_has_no_unfilled_colour():
    m = style.mermaid()
    assert "{white}" not in m["themeCSS"] and all(v.startswith("#") for k, v in m["themeVariables"].items()
                                                  if k not in ("fontFamily", "fontSize"))


def test_a_printed_label_has_no_outline():
    css = style.mermaid()["themeCSS"]
    assert css.rindex(".edgeLabel text { stroke: none; }") > css.rfind("stroke-width: 6px")   # last, so it wins


def test_a_printed_label_takes_the_hosts_white(monkeypatch):
    monkeypatch.setitem(style._T["color"], "white", "#fffaf0")
    assert "fill: #fffaf0 !important" in style.mermaid()["themeCSS"]
