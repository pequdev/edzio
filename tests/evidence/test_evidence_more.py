# tests/evidence/test_evidence_more.py: the remaining branches of the envelope, ledger, consistency and
# manifest code, so the 95% gate on evidence/ measures behaviour rather than luck (BRO-213).
import json

import pytest

from edzio.evidence import consistency as cs, envelope as ev, ledger as lg, manifest


def test_record_rules():
    with pytest.raises(ValueError):
        ev.record(1, origin="guessed")
    with pytest.raises(ValueError):
        ev.record(1, origin="observed")                       # observed needs a source
    r = ev.record(1, origin="extracted", source="u", tool="t", lineage=["a"], note="n")
    assert (r["tool"], r["lineage"], r["note"]) == ("t", ["a"], "n")
    with pytest.raises(ValueError):
        ev.missing("lost")
    m = ev.missing("blocked", source="u", note="403")
    assert (m["value"], m["origin"], m["note"]) == (None, "observed", "403") and ev.is_missing(m)


def test_comparators():
    assert cs.from_claim("a", "x", 10, "<=") == cs.bound("a", "x", hi=10)
    assert cs.from_claim("b", "x", 100, "~")["lo"] == 90 and cs.from_claim("c", "x", 5, "=", 1)["hi"] == 6
    with pytest.raises(ValueError):
        cs.minimal_inconsistent([cs.bound(f"c{i}", "x", 0, 1) for i in range(16)])


def test_bounded_search_says_it_is_not_a_certificate():
    c = [cs.bound("a", "x", 0, 1), cs.bound("b", "y", 0, 1), cs.diff("d1", "x", "y", 5, None),
         cs.diff("d2", "y", "x", 0, None)]
    res = cs.minimal_inconsistent(c, max_size=1)
    assert not res["feasible"] and res["sets"] == [] and "not a consistency certificate" in res["note"]


def test_ledger_edges(tmp_path):
    with pytest.raises(lg.LedgerError):
        lg.instant_us("2026-12-02 10:00")
    with pytest.raises(lg.LedgerError):
        lg.interval("2026-12-02T00:00:00Z", "2026-12-01T00:00:00Z")
    src = {"url": None, "family": "f", "domain": "site"}
    a = lg.entry("a", "s3", "p", 1, source=src, valid_from="2026-01-01T00:00:00Z", tx_from="2026-12-01T00:00:00Z",
                 support={"for": ["x"], "against": ["y"]})
    b = lg.entry("b", "huma", "p", 2, source={**src, "family": "g"}, valid_from="2027-01-01T00:00:00Z",
                 tx_from="2026-12-01T00:00:00Z")
    L = lg.Ledger([a, b])
    assert a["conflict_present"] and a["support_state"] == "conflicting"
    assert [e["id"] for e in L.about("s3")] == ["a"] and L.about("s3", "q") == []
    s = L.summary()
    assert (s["entries"], s["conflicts"], s["families"], s["support_states"]["conflicting"]) == (2, 1, 2, 1)
    assert L.as_of("2026-06-01T00:00:00Z", "2026-12-02T00:00:00Z")["visible"] == ["a"]   # b not yet valid
    doc = L.to_doc("t", "2026-12-02", note="n")
    p = tmp_path / "claims.json"
    p.write_text(json.dumps(doc))
    assert lg.Ledger.load(p).entries == L.entries and doc["note"] == "n"
    assert "note" not in L.to_doc("t", "2026-12-02")


def test_manifest_helpers(monkeypatch):
    assert manifest._version("definitely-not-installed-pkg") is None
    monkeypatch.setattr(manifest.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(OSError()))
    assert manifest._git() is None
