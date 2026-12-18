# tests/text/test_domain_packs.py: domain lexicon packs and group z-scores (BRO-282). A pack adds its features to
# a language pack's profile; an unknown pack is an error; z-scores are against the group mean at 3 decimals, and a
# feature with no spread scores 0.
import pytest

from edzio.text import stylometry
from edzio.text.locales import domain, domains

TEXT = "Manage costs in one portal. Our network covers 190 countries. Save on roaming with real-time insights."


def test_telecom_pack_ships_and_adds_its_features():
    assert "telecom" in domains()
    assert set(domain("telecom")) == {"technical", "cost", "control", "security", "travel"}
    p = stylometry.profile(TEXT, "en", domains=("telecom",))
    assert p["cost"] > 0 and p["control"] > 0 and p["technical"] > 0 and "we" in p
    assert "cost" not in stylometry.profile(TEXT, "en")


def test_unknown_pack_is_an_error():
    with pytest.raises(ValueError, match="no domain pack"):
        domain("astrology")


def test_zscores_against_the_group():
    z = stylometry.zscores({"a": {"x": 1.0, "y": 5}, "b": {"x": 3.0, "y": 5}, "c": {"x": 5.0, "y": 5}}, ["x", "y"])
    assert z["a"]["x"] == -1.225 and z["b"]["x"] == 0.0 and z["c"]["x"] == 1.225
    assert {z[n]["y"] for n in z} == {0.0}
