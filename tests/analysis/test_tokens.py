# tests/analysis/test_tokens.py: observed tokens (BRO-218). Colours normalise to #rrggbb from hex, rgb()
# and CSS lab(); transparent values drop out; a near colour is "similar", never "shared"; a palette with nothing
# close is "distinct", never called a fork; the token scheme is read from the custom properties.
from edzio.analysis import tokens as t


def test_to_hex_handles_hex_rgb_lab_and_transparency():
    assert t.to_hex("#FF4C00") == "#ff4c00" and t.to_hex("#fff") == "#ffffff"
    assert t.to_hex("rgb(255, 76, 0)") == "#ff4c00"
    assert t.to_hex("rgba(0, 0, 0, 0)") is None and t.to_hex("#00000000") is None
    assert t.to_hex("lab(100% 0 0)") == "#ffffff" and t.to_hex("lab(0 0 0)") == "#000000"
    assert t.to_hex("var(--x)") is None


def test_relate_keeps_shared_similar_and_distinct_apart():
    r = t.relate(["#000000", "#ff4c00", "#0000ff"], ["#000000", "#ff4d01"])
    assert r["shared"] == ["#000000"]
    assert r["similar"] == [["#ff4c00", "#ff4d01"]]
    assert r["distinct"] == ["#0000ff"]


def test_family_normalises_vendor_names():
    assert t.family('"Zalando Sans Regular", Helvetica') == "zalandosans"
    assert t.family("__ZalandoSansVariable_c1d8f2, ui-sans-serif") == "zalandosans"
    assert t.family("ZalandoSans, Helvetica, sans-serif") == "zalandosans"
    assert t.family('"ABC Whyte", sans-serif') == "abcwhyte"


def test_architecture_reads_the_scheme():
    sem = {"custom": {"--color-text-primary": "#000", "--color-background-default": "#fff",
                      "--deprecated-color-n200": "#eee", "--component-button-radius": "4px"}}
    a = t.architecture(sem)
    assert a["scheme"] == "semantic" and a["deprecated"] == 1 and a["component"] == 1
    assert t.architecture({"custom": {f"--tw-x{i}": "0" for i in range(12)}})["scheme"] == "utility"
    assert t.architecture({"custom": {}})["scheme"] == "none-exposed"


def test_palette_counts_use_and_adds_colour_tokens():
    s = {"counts": {"color": {"rgb(0, 0, 0)": 9, "rgba(0, 0, 0, 0)": 50}, "background-color": {"rgb(255, 255, 255)": 3}},
         "custom": {"--color-brand": "#ff4c00", "--spacing-s": "4px"}}
    assert t.palette(s) == ["#000000", "#ffffff", "#ff4c00"]
