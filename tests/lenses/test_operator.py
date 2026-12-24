import pytest

from edzio.lenses.operator import Decision, Log, brier, parse_comments, rates, validity, weight


def d(i, score=None, retro=False, p=None, first="a", dec="a", prop=None):
    return Decision(id=i, date="2026-12-19", first_judgement=first, decision=dec, model_proposal=prop,
                    score=score, retrospective=retro, p=p)


def test_first_judgement_is_kept():
    log = Log([d("D-1")])
    with pytest.raises(ValueError):
        log.add(d("D-1", first="b"))
    assert log.score("D-1", "done", "hit").first_judgement == "a"


def test_prospective_flag_and_expectation_are_kept():
    log = Log([d("D-1")])
    with pytest.raises(ValueError):
        log.add(d("D-1", retro=True))
    with pytest.raises(ValueError):
        log.add(d("D-1", p=0.9))


def test_decision_outcome_and_score_are_written_once():
    log = Log([d("D-1", dec=None)])
    log.add(d("D-1", dec="go"))                    # None to a value: allowed
    with pytest.raises(ValueError):
        log.add(d("D-1", dec="stop"))              # a value never changes
    log.score("D-1", "done", "hit")
    with pytest.raises(ValueError):
        log.score("D-1", "done", "miss")
    assert log.score("D-1", "done", "hit").score == "hit"   # the same value again is not a change


def test_bad_score_and_p_rejected():
    with pytest.raises(ValueError):
        Log([d("D-1", score="maybe")])
    with pytest.raises(ValueError):
        Log([d("D-1", p=1.5)])


def test_override_and_departure():
    x = d("D-1", first="a", dec="b", prop="b")
    assert x.override is False and x.departure is True
    assert d("D-2").override is None
    r = rates(Log([x, d("D-3", prop="c")]))
    assert r["override_rate"] == 0.5 and r["departure_rate"] == 0.5


def test_a_record_without_a_decision_counts_in_no_rate():
    waiting = d("D-4", dec=None, prop="c")
    assert waiting.override is None and waiting.departure is None
    assert rates(Log([waiting])) == {"records": 1, "scored": 0, "override_rate": None, "departure_rate": None}
    r = rates(Log([waiting, d("D-5", first="a", dec="b", prop="b")]))
    assert r["override_rate"] == 0.0 and r["departure_rate"] == 1.0


def test_validity_zero_kills_weight():
    assert validity(1, 0, 1) == 0
    log = Log([d(f"D-{i}", "hit") for i in range(10)])
    assert weight(log, validity(1, 0, 1))["weight"] == 0


def test_coin_flip_record_gives_no_weight():
    log = Log([d(f"D-{i}", "hit" if i % 2 else "miss") for i in range(20)])
    assert weight(log, 1.0)["weight"] == 0


def test_weight_rises_with_hits_and_retro_counts_less():
    pro = Log([d(f"D-{i}", "hit") for i in range(8)])
    ret = Log([d(f"D-{i}", "hit", retro=True) for i in range(8)])
    wp, wr = weight(pro, 1.0), weight(ret, 1.0)
    assert wp["weight"] > wr["weight"] > 0
    assert wr["label"] == "retrospective prior, 8 scored accounts, 0 prospective outcomes"
    lo, hi = wp["weight_90"]
    assert 0 <= lo <= wp["weight"] <= hi <= 1


def test_pending_records_do_not_count():
    assert weight(Log([d("D-1")]), 1.0)["alpha"] == 1.0


def test_brier():
    log = Log([d("D-1", "hit", p=0.8), d("D-2", "miss", p=0.3), d("D-3", "hit")])
    assert brier(log) == pytest.approx((0.04 + 0.09) / 2)
    assert brier(Log([d("D-1")])) is None


def test_parse_comments():
    cs = [{"body": "## Decision log: D-022, open inputs answered\n\ntext", "createdAt": "2026-12-19T08:00:00Z"},
          {"body": "a note", "createdAt": "2026-12-19T08:00:00Z"},
          {"body": "## Decision log: I-09 scored\n", "createdAt": "2026-12-21T15:00:00Z"},
          {"body": "## Decision log\n\nno id", "createdAt": "2026-12-19"}]
    out = parse_comments(cs)
    assert [(x["id"], x["title"], x["date"]) for x in out] == [("D-022", "open inputs answered", "2026-12-19"),
                                                              ("I-09", "scored", "2026-12-21")]
